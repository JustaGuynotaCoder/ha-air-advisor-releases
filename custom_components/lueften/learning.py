"""Empirical window observations. Never drive an actuator or change advice."""

from math import ceil, exp, floor, log
from statistics import median

from .engine import saturation

MIN_EVENTS = 5
TAIL = 300
YEAR = 365 * 86400
PROFILES = ("living", "pantry", "utility")


def equivalent(a, t, target):
    """Compare vapour densities at one temperature (isobaric approximation)."""
    return a * (273.15 + t) / (273.15 + target)


def fit(span, change, minutes):
    fraction = change / span if span > 0 else 0
    if not 0.05 <= fraction <= 0.95:
        return None
    return -minutes / log(1 - fraction)


def stable(values):
    """Require both a compact centre and enough supporting observations."""
    if len(values) < MIN_EVENTS:
        return []
    centre = median(values)
    good = sorted(v for v in values if 0.65 * centre <= v <= 1.35 * centre)
    if len(good) < max(MIN_EVENTS, 0.75 * len(values)):
        return []
    return good


def estimate(c, d, events, windows):
    t, a = d["temperature"], d["absolute"]
    z = d["source_temperature"]
    delta = t - z
    span = a - equivalent(d["source_absolute"], z, t)
    similar = [
        r
        for r in events
        if abs(r["delta"] - delta) <= 5
        and abs(r["span"] - span) <= 2
        and abs(r["temp"] - t) <= 3
    ]
    patterns = {tuple(r["windows"]) for r in similar}
    if not windows and len(c["windows"]) == 1:
        windows = c["windows"]
    if windows:
        similar = [r for r in similar if r["windows"] == windows]
    elif len(patterns) > 1:
        return {"state": "combination"}
    humidity = [r["h"] for r in similar if r["h"]]
    cooling = [r["t"] for r in similar if r["t"]]
    hs, ts = stable(humidity), stable(cooling)
    out = {
        "h": len(humidity),
        "t": len(cooling),
        "state": "ready"
        if hs
        else "vary"
        if len(humidity) >= MIN_EVENTS
        else "collect",
    }
    if len(c["windows"]) > 1 and patterns:
        out["pattern"] = list(next(iter(patterns)))
    if (
        not hs
        or d["status"] not in ("short", "air")
        or d.get("opened")
        or d.get("close")
    ):
        return out
    if d.get("co2_high") or d.get("cooling_now") or d.get("spike_now"):
        return out | {"state": "other"}
    needed = a - saturation(t) * c["rh_target"] / 100
    if span < 1 or not 0.2 <= needed < 0.95 * span:
        return out | {"state": "goal"}
    scale = -log(1 - needed / span)
    low = floor(min(hs) * scale)
    high = ceil(max(hs) * scale)
    # Do not project far beyond previously observed times.
    if (
        low < 3
        or t <= c["t_min"]
        or high
        > min(
            c["duration_max"] or 60,
            60,
            1.5 * max(r["minutes"] for r in similar if r["h"]),
        )
    ):
        return out | {"state": "limit"}
    if delta > 0:
        if not ts:
            return out | {"state": "cooling"}
        loss = delta * (1 - exp(-high / min(ts)))
        if loss >= min(c["drop"] or 100, t - c["t_min"]):
            return out | {"state": "limit"}
        out["loss"] = [round(delta * (1 - exp(-low / max(ts))), 1), round(loss, 1)]
    out["range"] = [low, high]
    return out


class Observer:
    """Transient session state is deliberately never restored as a complete event."""

    def __init__(self):
        self.opened = None
        self.session = None
        self.points = []
        self.last = None
        self.dirty = False

    def inferred(self, store, d, now, binding, stamps, block):
        if block or self.last != binding:
            self.points.clear()
        self.last = binding
        if not block:
            self.points = [p for p in self.points if 0 <= now - p[0] <= 900]
            a, t, z = d["absolute"], d["temperature"], d["source_temperature"]
            if not self.points or self.points[-1][1] != stamps:
                for when, old, ah, temp in self.points:
                    if (
                        now - when < 120
                        or min(stamps) <= when
                        or old == stamps
                        or max(stamps) - min(stamps) > 120
                    ):
                        continue
                    if (
                        ah - d["source_absolute"] >= 1
                        and ah - a >= 0.6
                        and (ah - a >= 1.5 or (temp - t >= 1 and z < t))
                    ):
                        if now - store.get("suspected", -3600) >= 1800:
                            store["suspected"] = now
                            store["suspected_count"] = (
                                store.get("suspected_count", 0) + 1
                            )
                            self.dirty = True
                        self.points.clear()
                        break
                self.points.append((now, stamps, a, t))
                self.points = self.points[-120:]
        return {
            "state": block or "inferred",
            "suspected": store.get("suspected"),
            "suspected_count": store.get("suspected_count", 0),
        }

    def save(self, store, now, reason, h=None, t=None):
        store["last"] = {"at": now, "reason": reason, "h": bool(h), "t": bool(t)}
        self.dirty = True
        self.session = None

    def finish(self, store, now):
        s = self.session
        minutes = (s["end"] - s["start"]) / 60
        if not 3 <= minutes <= 60:
            return self.save(store, now, "length")
        if not s.get("sample"):
            return self.save(store, now, "reports")
        a, t = s["sample"]
        dt = s["temp"] - t
        da = s["a"] - equivalent(a, t, s["temp"])
        h = fit(s["span"], da, minutes) if s["span"] >= 1 and da >= 0.3 else None
        k = fit(s["delta"], dt, minutes) if s["delta"] >= 5 and dt >= 0.3 else None
        if not h and not k:
            return self.save(store, now, "weak")
        rec = {key: s[key] for key in ("binding", "windows", "span", "delta", "temp")}
        rec.update(at=now, h=h, t=k, minutes=minutes)
        store["events"] = (store.get("events", []) + [rec])[-200:]
        self.save(store, now, "used", h, k)

    def update(self, store, c, d, now, binding, windows, stamps, block):
        if not c.get("windows"):
            return self.inferred(store, d, now, binding, stamps, block)
        opened = d.get("opened")
        prev = self.opened
        self.opened = opened
        s = self.session
        if s and not block:
            if (
                s["binding"] != binding
                or abs(d["source_absolute"] - s["b"]) > 0.8
                or abs(d["source_temperature"] - s["z"]) > 2
            ):
                block = "source"
            elif opened and ("end" in s or windows != s["windows"]):
                block = "changed"
            elif d["absolute"] > s["a"] + 0.4:
                block = "disturbed"
        if block or opened is None:
            if s or opened and prev is False:
                self.save(store, now, block or "contact")
            return {"state": block or "contact", "last": store.get("last")}
        if opened and not s:
            if prev is False:
                t, z = d["temperature"], d["source_temperature"]
                a, b = d["absolute"], d["source_absolute"]
                self.session = {
                    "start": now,
                    "windows": windows,
                    "binding": binding,
                    "temp": t,
                    "z": z,
                    "a": a,
                    "b": b,
                    "delta": t - z,
                    "span": a - equivalent(b, z, t),
                }
            elif prev is None:
                self.save(store, now, "partial")
        if s:
            if not opened and "end" not in s:
                s["end"] = now
            # Require both readings to have actually reported near closing.
            end = s.get("end", now)
            if (
                min(stamps) > s["start"]
                and min(stamps) >= end - 120
                and max(stamps) <= end + TAIL
                and max(stamps) - min(stamps) <= 120
            ) and (max(stamps) <= end or "sample" not in s or s["stamp"] < end):
                s.update(sample=(d["absolute"], d["temperature"]), stamp=min(stamps))
            if not opened:
                if s.get("stamp", 0) < end - 120:
                    s.pop("sample", None)
                if now - end >= TAIL:
                    self.finish(store, now)
        # Do not keep old samples after a long break in observation.
        if store.get("events") and now - store["events"][0]["at"] > YEAR:
            store["events"] = [r for r in store["events"] if now - r["at"] <= YEAR]
            self.dirty = True
        events = [
            r
            for r in store.get("events", [])
            if 0 <= now - r["at"] <= YEAR and r["binding"] == binding
        ]
        result = estimate(c, d, events, windows)
        if opened and not self.session:
            result["state"] = "suspended"
        if self.session:
            result.pop("range", None)
            result.pop("loss", None)
            result["state"] = "observing" if opened else "tail"
        return result | {"last": store.get("last"), "total": len(events)}
