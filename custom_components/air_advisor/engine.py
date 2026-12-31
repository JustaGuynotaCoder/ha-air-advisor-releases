"""Air Advisor. °C, %, g/m³. Decisions use unrounded inputs."""

from math import exp, isfinite
from statistics import mean

# Temperature low, target and high. Humidity low, target and high.
DEFAULTS = {
    "living": (18, 21, 25, 50, 55, 60),
    "pantry": (15, 17, 20, 60, 65, 70),
    "utility": (12, 16, 25, 40, 50, 60),
    "extract": (16, 20, 25, 45, 55, 65),
    "compare": (12, 16, 25, 50, 55, 60),
    "monitor": (18, 21, 25, 50, 55, 60),
    "vent": (18, 21, 25, 50, 55, 60),
}
LIMITS = ("t_min", "t_target", "t_max", "rh_min", "rh_target", "rh_max")


def number(x, low, high):
    x = float(x)
    if not isfinite(x) or not low <= x <= high:
        raise ValueError("range")
    return x


def saturation(t):
    return 216.7 * 6.112 * exp(17.62 * t / (243.12 + t)) / (273.15 + t)


def air(t, rh=None, ah=None):
    t = number(t, -40, 60)
    if rh is None and ah is None:
        raise ValueError("missing")
    h = number(rh, 0.001, 100) if rh is not None else None
    a = number(ah, 0, 130) if ah is not None else saturation(t) * h / 100
    return t, h if h is not None else 100 * a / saturation(t), a


def combine(pairs):
    if len(pairs) == 1:
        return pairs[0]
    return air(mean(p[0] for p in pairs), ah=mean(p[2] for p in pairs))


def decide(cfg, inside, source, month, fire=False):
    t, r, a = inside
    z, _, b = source
    d, dt = a - b, z - t
    p = r * b / a * (z + 273.15) / (t + 273.15)
    profile = cfg["profile"]
    low, target, high, floor, mid, wet = (
        cfg.get(k, v) for k, v in zip(LIMITS, DEFAULTS[profile])
    )

    def result(status, reason):
        return {
            "status": status,
            "reason": reason,
            "potential": round(p, 3),
            "relative_difference": round(r - p, 4),
            "difference": round(d, 4),
            "delta_temperature": round(t - z, 3),
            "drier": round(d, 4) > 0,
            "source_temperature": round(z, 2),
            "source_absolute": round(b, 3),
            "source_relative": round(source[1], 2),
        }

    if profile == "compare":
        return result("compare", "dry" if d > 0 else "damp" if d < 0 else "equal")
    if profile == "extract":
        if d < -0.3:
            return result("avoid", "damp")
        if r >= wet:
            return result("extract", "dry") if d >= 0.5 else result("optional", "small")
        if r >= mid:
            if d >= 1:
                return result("extract", "dry")
            return (
                result("optional", "dry") if d >= 0.3 else result("unneeded", "small")
            )
        return result("optional", "dry") if d >= 1.5 else result("unneeded", "fine")

    if profile == "pantry":
        d = round(d, 3)
        brief = t < low or z <= 5
        if r >= mid:
            if d < (0.5 if r >= wet else 1):
                return result("no", "watch")
            return result("short" if brief or r < wet else "air", "wet")
        if t >= high and z >= 15 and dt <= -2 and d >= 0.8 and month in (6, 7, 8):
            return result("air", "summer")
        if r < floor:
            return result("no", "fine")
        if d < 1:
            return result("no", "small")
        return result("no", "cold") if brief else result("optional", "dry")

    if profile == "utility":
        if t >= high and dt > 0:
            return result("no", "warm")
        if r < floor:
            return result("no", "low")
        if d < -0.3:
            return result("no", "damp")
        threshold = 1.5 if r >= wet else 2.5 if r >= mid else 3
        return result("air", "dry") if d >= threshold else result("optional", "small")

    if cfg.get("protect"):
        if t <= low and z < t and r < wet:
            return result("no", "cold")
        if t >= high and z > t:
            return result("no", "warm")
    strong = d >= 0.3 and p < floor
    mode = (
        "short"
        if strong or z <= 5 or (cfg.get("protect") and t < target and z < t)
        else "air"
    )
    if r < floor:
        return result("no", "low")
    if dt >= 1.5:
        return result("optional" if r >= wet + 5 and d >= 1.5 else "no", "warm")
    if fire:
        if r >= wet + 10 and d >= 1.5:
            return result(mode, "fire_wet")
        return result("optional" if r >= wet and d >= -0.3 else "no", "fire")
    if d < -0.3:
        return result("no", "damp")
    if r < mid:
        return result("optional", "near" if strong else "fine")
    if d >= (1.5 if r >= wet else 2.5):
        return result(
            mode, "strong" if strong else "cold_air" if mode == "short" else "dry"
        )
    return result("optional", "small")


# default, minimum, maximum, step. Rates are in °C/h, times in minutes.
FIRE = {
    "duration": (180, 5, 1440, 1),
    "window": (20, 2, 120, 1),
    "rise": (0.8, 0.05, 20, 0.05),
    "confirmation": (5, 1, 60, 1),
    "extend": (0.2, 0, 10, 0.05),
    "interval": (15, 1, 120, 1),
    "cool": (-0.8, -20, -0.05, 0.05),
    "freeze": (-3, -40, -0.1, 0.05),
    "cool_confirmation": (5, 1, 60, 1),
    "soft_time": (45, 1, 360, 1),
    "hard_time": (90, 1, 720, 1),
    "override": (1.6, 0.1, 40, 0.05),
}


def fire_options(c):
    return {k: c.get(k, v[0]) for k, v in FIRE.items()}


class Fire:
    """One room. Persist deadlines, never infer a trend across missing data."""

    def __init__(self, saved=None, config=None):
        self.deadlines = dict(saved or {})
        self.pending = {}
        self.samples = []
        self.cfg = fire_options(config or {})

    def advance(self, now, temp):
        c = self.cfg
        ends = self.deadlines
        samples = self.samples
        if temp is None or (samples and not 0 <= now - samples[-1][0] <= 150):
            samples.clear()
            self.pending.clear()
        if temp is None:
            return None
        if samples and now == samples[-1][0]:
            samples.pop()
        if not samples or temp != samples[-1][1] or now - samples[-1][0] >= 50:
            samples.append((now, temp))
        span = c["window"] * 60
        start = now - span
        while len(samples) > 1 and samples[1][0] <= start:
            samples.pop(0)
        ts, first = samples[0]
        if ts > start:
            return None
        # Interpolate just the boundary segment of the rolling time window.
        ts2, second = samples[1]
        first += (second - first) * (start - ts) / (ts2 - ts)
        slope = round((temp - first) * 3600 / span, 2)

        def confirmed(key, active, minutes):
            if not active:
                self.pending.pop(key, None)
            elif now - self.pending.setdefault(key, now) >= minutes * 60:
                self.pending[key] = float("inf")
                return True
            return False

        if confirmed(
            "mild", slope < c["cool"], c["cool_confirmation"]
        ) and now >= ends.get("hard", 0):
            ends["soft"] = now + c["soft_time"] * 60
        if confirmed("strong", slope < c["freeze"], c["cool_confirmation"]):
            ends["hard"] = now + c["hard_time"] * 60
            ends.pop("soft", None)
        burning = ends.get("until", 0) > now
        limit = c["override"] if ends.get("soft", 0) > now else c["rise"]
        if confirmed(
            "rise",
            not burning and now >= ends.get("hard", 0) and slope > limit,
            c["confirmation"],
        ):
            ends["until"] = now + c["duration"] * 60
            self.pending.pop("rise", None)
        period = c["interval"] * 60
        slot = int(now // period) * period
        if (
            burning
            and now - slot < 65
            and ends.get("checked", -1) < slot
            and slope > c["extend"]
        ):
            ends.update(until=now + c["duration"] * 60, checked=slot)
        return slope
