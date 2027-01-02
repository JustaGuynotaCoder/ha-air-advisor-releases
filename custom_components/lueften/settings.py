"""Room defaults, validation and explicit inheritance."""

from math import isfinite

from . import DOMAIN
from .engine import DEFAULTS, FIRE, LIMITS

GROUPS = {
    "comfort": dict(zip(LIMITS, DEFAULTS["living"], strict=True)) | {"protect": False},
    "summer": {
        "cooling": False,
        "priority": "balanced",
        "cool_start": 24,
        "cool_target": 21,
        "cool_delta": 2,
        "cool_cap": 65,
        "ppm": 1200,
        "spike": 1.0,
    },
    "delay": {"positive": 3, "neutral": 2, "negative": 1},
    "quality": {
        "warn": 240,
        "strong": 480,
        "age": 720,
        "learn": True,
        "skew": 180,
        "cross_skew": 180,
        "strict": False,
    },
    "spread": {"spread_t": 3, "spread_a": 1.5},
    "trends": {"trend_t": 1.0, "trend_r": 3.0, "trend_a": 0.6},
    "closing": {
        "advise_close": True,
        "record": True,
        "drop": 3,
        "duration_max": 20,
        "flat": 5,
        "after": 30,
    },
    "bands": {
        "dry": 50,
        "normal": 55,
        "wet": 60,
        "very": 65,
        "start1": 1,
        "stop1": 0.8,
        "start2": 0.5,
        "stop2": 0.3,
        "start3": 0.3,
        "stop3": 0.1,
        "need_stop": 52,
    },
    "hearth": {k: x[0] for k, x in FIRE.items()},
}
SHARED = ("quality", "spread", "trends", "delay", "closing")
BASE = {k: v for g in GROUPS.values() for k, v in g.items()}
RANGES = {
    **{k: (1, 45, 0.1) if k.startswith("t_") else (10, 95, 0.5) for k in LIMITS},
    **{k: v[1:] for k, v in FIRE.items()},
    "cool_start": (10, 45, 0.5),
    "cool_target": (5, 40, 0.5),
    "cool_delta": (0.5, 15, 0.5),
    "cool_cap": (20, 95, 1),
    "ppm": (450, 5000, 50),
    "spike": (0, 10, 0.1),
    **dict.fromkeys(GROUPS["trends"], (0.1, 20, 0.1)),
    "warn": (1, 1440, 1),
    "strong": (1, 1440, 1),
    "age": (1, 1440, 1),
    "skew": (1, 1440, 1),
    "cross_skew": (1, 1440, 1),
    "spread_t": (0.1, 15, 0.1),
    "spread_a": (0.1, 10, 0.1),
    "drop": (0, 15, 0.5),
    "duration_max": (0, 240, 1),
    "flat": (0, 60, 1),
    "after": (0, 120, 1),
    **dict.fromkeys(GROUPS["delay"], (0, 120, 1)),
    **{
        k: ((0, 20, 0.1) if k.startswith(("start", "stop")) else (1, 99, 1))
        for k in GROUPS["bands"]
    },
}
EXT = {
    "start_sensor": None,
    "dryer_activity": None,
    "fan_activity": None,
    "fan": "switch",
    "automation": "automation",
    "wait_reason": "sensor",
    "dryer": "switch",
    "need": None,
    "locked": None,
    "priority_until": None,
    "location": None,
    "stop_sensor": None,
    "co2": "sensor",
}
VENT = ("vent_fan", "vent_power", "vent_door", "vent_t", "vent_h", "out_t", "out_h")
LISTS = ("windows", "route", "influences")


def inherited(c):
    # Old entries intentionally keep already stored values.
    return set(c.get("inherit", [])) | {k for k in BASE if k not in c}


def central(hass, profile, shared=None):
    if shared is None:
        shared = hass.data.get(DOMAIN, {}).get("defaults", {})
    return (
        BASE
        | dict(
            zip(
                LIMITS,
                DEFAULTS["living" if profile == "reference" else profile],
                strict=True,
            )
        )
        | shared.get(profile, {})
        | shared.get("_global", {})
    )


def effective(hass, c, shared=None):
    base = central(hass, c["profile"], shared)
    return {**base, **c, **{k: base[k] for k in inherited(c) if k in base}}


def valid(c):
    for k in BASE:
        val = c[k]
        if k in RANGES:
            lo, hi, step = RANGES[k]
            if (
                type(val) not in (int, float)
                or not isfinite(val)
                or not lo <= val <= hi
                or (step == 1 and int(val) != val)
            ):
                return False
        elif k == "priority":
            if val not in ("balanced", "dry", "cool"):
                return False
        elif type(val) != bool:
            return False
    return (
        c["warn"] < c["strong"]
        and c["t_min"] < c["t_target"] < c["t_max"]
        and c["rh_min"] < c["rh_target"] < c["rh_max"]
        and (c.get("profile") != "living" or c["rh_max"] <= 90)
        and c["cool_target"] < c["cool_start"]
        and c["dry"] < c["normal"] < c["wet"] < c["very"]
        and all(c["stop" + str(i)] < c["start" + str(i)] for i in (1, 2, 3))
        and c["extend"] <= c["rise"] < c["override"]
        and c["interval"] < c["duration"]
        and c["freeze"] < c["cool"]
        and c["hard_time"] >= c["soft_time"]
    )


def ids(c):
    result = {
        s[k]
        for s in [c, *c["sources"], *c.get("members", [])]
        for k in (
            "temperature",
            "humidity",
            "absolute",
            "second_t",
            "second_h",
            "signal",
            *EXT,
            *VENT,
        )
        if s.get(k)
    }
    for k in LISTS:
        result.update(c.get(k, []))
    return result
