"""Stateful advice. Values are measurements, not commands."""

from collections import Counter
from math import log

from .engine import decide

POS = ("air", "short", "extract")


def surface80(t, r):
    """Temperature at 80% surface RH under constant vapour pressure."""
    if not (-40 <= t <= 60 and 0 < r <= 100):
        return None
    g = log(r / 80) + 17.62 * t / (243.12 + t)
    result = 243.12 * g / (17.62 - g)
    return result if -45 <= result <= 60 else None


def dew(t, r):
    g = log(r / 100) + 17.62 * t / (243.12 + t)
    return round(243.12 * g / (17.62 - g), 2)


def bands(c, r, d, need, prior, stop):
    d = round(d, 3)
    if r < c["dry"]:
        return "no", "low", None, None
    tier = (
        3
        if r >= c["very"]
        else 2
        if r >= c["wet"] or (need and r > stop)
        else 1
        if r >= c["normal"]
        else 0
    )
    if not tier:
        return ("optional" if d >= 1.5 else "no"), "fine", None, None
    start, end = c["start" + str(tier)], c["stop" + str(tier)]
    if d >= start or prior and d > end:
        return "air", ("hold" if d < start else "dry"), start, end
    return (
        ("optional" if d >= (0.3 if tier == 1 else 0.1) else "no"),
        "small",
        start,
        end,
    )


class Advice:
    def __init__(self, stats=None):
        self.stats = stats or {}
        self.samples = []
        self.prior = False
        self.active = None
        self.confirmed = None
        self.candidate = None
        self.cool = False
        self.session = None
        self.follow = None
        self.was_open = None
        self.last = None
        self.previous = None
        self.since = None

    def trend(self, now, data):
        t, r, a = (data[k] for k in ("temperature", "relative", "absolute"))
        if self.samples and now - self.samples[-1][0] > 155:
            self.samples.clear()
        if not self.samples or now - self.samples[-1][0] >= 50:
            self.samples.append((now, t, r, a))
        while len(self.samples) > 1 and self.samples[1][0] <= now - 600:
            self.samples.pop(0)
        if now - self.samples[0][0] >= 599:
            ts, x, y, z = self.samples[0]
            factor = 3600 / (now - ts)
            data.update(
                temp_rate=round((t - x) * factor, 2),
                rh_rate=round((r - y) * factor, 2),
                ah_rate=round((a - z) * factor, 2),
            )

    def evaluate(self, c, data, inside, source, month, prior=False):
        fire = data.get("fire", False)
        out = decide(c, inside, source, month, fire)
        t, r, _a = inside
        z, h, _b = source
        delta = out["difference"]
        out["source_dew"] = dew(z, h) if h > 0 else None
        if c.get("hysteresis") and c["profile"] == "compare":
            status, reason, start, end = bands(
                c,
                r,
                delta,
                data.get("demand"),
                prior,
                data.get("need_stop", c["need_stop"]),
            )
            out.update(status=status, reason=reason, start=start, stop=end)
            return out
        if c["profile"] == "compare":
            return out
        if c["profile"] == "living":
            out["start"] = 1.5 if r >= c["rh_max"] else 2.5
        elif c["profile"] == "utility":
            out["start"] = (
                1.5 if r >= c["rh_max"] else 2.5 if r >= c["rh_target"] else 3
            )
        if out.get("start") is not None:
            out["gap"] = round(max(0, out["start"] - delta), 3)
        if fire or c["profile"] == "extract":
            return out
        cooling = (
            c["cooling"]
            and (t >= c["cool_start"] or self.cool and t > c["cool_target"])
            and t > c["t_min"]
            and t - z >= c["cool_delta"]
        )
        if (
            cooling
            and out["potential"] <= c["cool_cap"]
            and (delta >= 0 or c["priority"] != "dry")
        ):
            out.update(
                status="short" if z <= 5 or out["potential"] < c["rh_min"] else "air",
                reason="cool_dry" if delta > 0 else "cool_wet",
                cooling_now=True,
            )
        elif (
            cooling
            and c["priority"] == "cool"
            and r < c["rh_max"]
            and out["status"] not in POS
        ):
            out.update(status="optional", reason="cool_limit")
        if (
            c["spike"] > 0
            and data.get("ah_rate", 0) >= 6 * c["spike"]
            and delta >= 0.5
            and r >= c["rh_min"]
            and out["reason"] not in ("cold", "warm")
            and z < t + 1.5
        ):
            if out["status"] not in POS:
                out.update(status="short")
            out["spike_now"] = True
            if not out.get("cooling_now"):
                out["reason"] = "spike"
        if data.get("co2_high"):
            if out["status"] not in POS or delta < 0 or t <= c["t_min"]:
                out["status"] = "short"
            out["reason"] = "co2_cool" if out.get("cooling_now") else "co2"
        return out

    def confirm(self, c, data, now):
        state = data["status"]
        if self.previous != state:
            self.previous = state
            self.since = now
        data["since"] = self.since
        if self.candidate != state:
            self.candidate = state
            self.pending = now
        delay = (
            c["positive"]
            if state in POS
            else c["neutral"]
            if state == "optional"
            else c["negative"]
        )
        if (
            state in ("error", "compare")
            or data["reason"] in ("cold", "damp", "warm", "fire", "low")
            or (state not in POS and data.get("difference", 0) < -0.3)
            or data.get("close")
        ):
            delay = 0
        if now - self.pending >= delay * 60:
            self.confirmed = state
        # A previous positive indication never grants continued permission on an adverse change.
        data["confirmed"] = self.confirmed
        data["recommended"] = state in POS
        data["stable"] = self.confirmed in POS and state in POS
        if state == "error":
            data["stable"] = data["recommended"] = None
        if self.confirmed != state:
            data["confirm_at"] = self.pending + delay * 60

    def windows(self, c, data, now):
        opened = data.get("opened")
        ok = data["status"] != "error"
        stats = self.stats
        if opened is None:
            self.session = None
            self.was_open = None
            self.follow = None
            return
        if opened:
            self.follow = None
        if not ok:
            self.session = None
            self.follow = None
            self.was_open = opened
            data["close"] = None
            return
        vals = [data["temperature"], data["relative"], data["absolute"]]
        t, _r, a = vals
        if opened:
            if not self.session:
                self.session = {
                    "at": now,
                    "before": vals,
                    "full": self.was_open is False,
                    "min": a,
                    "progress": now,
                    "reason": data["reason"],
                }
            s = self.session
            minutes = (now - s["at"]) / 60
            if a <= s["min"] - 0.05:
                s.update(min=a, progress=now)
            data.update(
                opened_at=s["at"],
                minutes=round(minutes, 1),
                partial_session=not s["full"],
            )
            why = None
            if c["drop"] and t <= s["before"][0] - c["drop"] or t <= c["t_min"]:
                why = "cold"
            elif c["duration_max"] and minutes >= c["duration_max"]:
                why = "time"
            elif not data.get("co2_high") and not (c.get("co2") and "co2" not in data):
                if data.get("cooling_now"):
                    pass
                elif data["difference"] < -0.3:
                    why = "damp"
                elif data["status"] not in POS and data["status"] != "compare":
                    why = "goal"
                elif data["difference"] <= 0.05:
                    why = "small"
                elif c["flat"] and now - s["progress"] >= c["flat"] * 60:
                    why = "flat"
            if c["advise_close"]:
                data.update(close=bool(why), close_reason=why)
        else:
            data["close"] = False
            if self.session and self.session["full"] and c["record"]:
                s = self.session
                elapsed = now - s["at"]
                stats["longest"] = max(stats.get("longest", 0), round(elapsed))
                stats["count"] = stats.get("count", 0) + 1
                stats["seconds"] = round(stats.get("seconds", 0) + elapsed)
                reasons = Counter(stats.get("reasons", {}))
                reasons[s["reason"]] += 1
                stats["reasons"] = dict(reasons)
                stats["last"] = {
                    "at": s["at"],
                    "end": now,
                    "before": s["before"],
                    "after": vals,
                }
                if c["after"]:
                    self.follow = now + 60 * c["after"]
            self.session = None
            if self.follow and now >= self.follow:
                stats["last"]["later"] = vals
                stats["last"]["later_at"] = now
                self.follow = None
        self.was_open = opened

    def finish(self, c, d, now):
        ok = d["status"] != "error"
        key = d.get("decision_channel", d.get("active_idx"))
        if self.active != key or (not ok and self.previous != "error"):
            self.confirmed = self.candidate = self.previous = None
            self.cool = False
        self.active = key
        self.prior = ok and d["status"] == "air"
        self.cool = bool(d.get("cooling_now"))
        if c.get("windows"):
            self.windows(c, d, now)
        if d.get("close"):
            d["status"] = "no"
            d["reason"] = d["close_reason"]
        self.confirm(c, d, now)
        if ok:
            if self.last and 0 <= now - self.last[0] <= 150:
                elapsed = now - self.last[0]
                self.stats["observed"] = self.stats.get("observed", 0) + elapsed
                if self.last[1]:
                    self.stats["positive"] = self.stats.get("positive", 0) + elapsed
            self.last = (now, d["recommended"])
            if d["recommended"]:
                self.stats["last_positive"] = int(now // 60) * 60
        else:
            self.last = None
        total = self.stats.get("observed", 0)
        if total:
            d["share"] = round(100 * self.stats.get("positive", 0) / total, 1)
        if c.get("record") and c.get("windows"):
            d["stats"] = {
                k: v
                for k, v in self.stats.items()
                if k in ("count", "seconds", "last", "reasons", "longest")
            }
        d["last_positive"] = self.stats.get("last_positive")
