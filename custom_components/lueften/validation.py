"""Structural checks for /1, including legacy positional source identifiers."""

import re
from math import isfinite

from homeassistant.core import valid_entity_id
from homeassistant.helpers import entity_registry as er

from . import DOMAIN
from .settings import BASE, EXT, LISTS, RANGES, VENT

MAX_MEMBERS = 128
MAX_SOURCES = 64
MAX_ROOMS = 512
CLIMATE = {"temperature", "humidity", "absolute"}
PAIR = CLIMATE | {"second_t", "second_h"}
TYPES = {
    "temperature": ("temperature", ("°C", "°F")),
    "humidity": ("humidity", ("%",)),
    "absolute": ("absolute_humidity", ("g/m³", "g/m3")),
    "co2": ("carbon_dioxide", ("ppm",)),
}
ALIASES = {
    "second_t": "temperature",
    "second_h": "humidity",
    "out_t": "temperature",
    "out_h": "humidity",
    "vent_t": "temperature",
    "vent_h": "humidity",
}
from .equipment import DEVICE_FIELDS, validate_device

DOMAINS = {
    "start_sensor": ["sensor", "number", "input_number"],
    "dryer_activity": ["sensor", "binary_sensor"],
    "fan_activity": ["sensor", "binary_sensor"],
    "signal": ["timer", "binary_sensor", "switch", "input_boolean", "sensor"],
    "vent_fan": ["fan", "switch", "binary_sensor"],
    "vent_door": ["binary_sensor"],
    "influences": [
        "switch",
        "binary_sensor",
        "humidifier",
        "fan",
        "input_boolean",
        "climate",
    ],
    "windows": ["binary_sensor"],
    "route": ["binary_sensor", "input_boolean", "switch"],
    "fan": ["switch", "fan", "binary_sensor"],
    "dryer": ["switch", "humidifier", "binary_sensor"],
    "need": ["input_boolean", "binary_sensor"],
    "locked": ["input_boolean", "binary_sensor"],
    "automation": ["automation", "input_boolean", "switch"],
    "stop_sensor": ["sensor", "number", "input_number"],
    "wait_reason": ["sensor", "input_text", "input_select", "text", "select"],
    "location": [
        "sensor",
        "input_text",
        "input_select",
        "select",
        "text",
        "device_tracker",
    ],
    "priority_until": ["sensor", "input_datetime", "datetime", "timer"],
    **{
        key: ["sensor"]
        for key in CLIMATE | ALIASES.keys() | {"vent_power", "co2", "slope"}
    },
}
COMMON = {"room", "profile", "sources", "inherit"} | BASE.keys()
SENSORS = CLIMATE | EXT.keys() | {"signal", "slope"}
ROOM = (
    COMMON
    | set(DEVICE_FIELDS)
    | SENSORS
    | set(LISTS)
    | {
        "use_route",
        "infer",
        "appliances",
        "area_id",
        "alternate",
        "fire_mode",
        "ignore",
        "hidden_rooms",
        "hysteresis",
    }
)
REFERENCE = COMMON | {"rid", "method", "humidity_method", "members"}


def require(ok):
    if not ok:
        raise ValueError


def label(value, limit=255):
    require(
        isinstance(value, str)
        and value.strip()
        and len(value) <= limit
        and value.isprintable()
    )


def token(value):
    require(isinstance(value, str) and re.fullmatch(r"[a-zA-Z0-9_-]{1,128}", value))


def array(value, limit):
    require(isinstance(value, list) and len(value) <= limit)
    return value


def sensor(hass, key, eid):
    label(eid)
    require(valid_entity_id(eid) and eid.split(".", 1)[0] in DOMAINS[key])
    entry = er.async_get(hass).async_get(eid)
    require(not entry or entry.platform != DOMAIN)
    state = hass.states.get(eid)
    if state is None:
        return
    attrs = state.attributes
    require(not attrs.get("lueften"))
    kind = ALIASES.get(key, key)
    if kind in TYPES and state.state not in ("unknown", "unavailable"):
        cls, units = TYPES[kind]
        require(
            attrs.get("device_class") in (None, cls)
            and attrs.get("unit_of_measurement") in (None, *units)
        )


def options(c):
    for k in c.keys() & BASE.keys():
        v = c[k]
        if k in RANGES:
            lo, hi, step = RANGES[k]
            require(
                type(v) in (float, int)
                and lo <= v <= hi
                and isfinite(v)
                and (step != 1 or int(v) == v)
            )
        elif k == "priority":
            require(v in ("dry", "cool", "balanced"))
        else:
            require(type(v) is bool)


def check(hass, obj):
    require(
        isinstance(obj, dict)
        and obj.keys() == {"format", "defaults", "rooms"}
        and obj["format"] == "lueften/1"
    )
    require(isinstance(obj["defaults"], dict))
    for key, cfg in obj["defaults"].items():
        if key == "_preferred":
            token(cfg)
        else:
            require(isinstance(cfg, dict))
            options(cfg)
    refs = set()
    for c in array(obj["rooms"], MAX_ROOMS):
        require(isinstance(c, dict))
        label(c["room"])
        options(c)
        require(set(array(c.get("inherit", []), len(BASE))) <= BASE.keys())
        sources = array(c["sources"], MAX_SOURCES)
        if c["profile"] == "reference":
            require(c.keys() <= REFERENCE)
            token(c["rid"])
            for m in array(c["members"], MAX_MEMBERS):
                require(isinstance(m, dict) and m.keys() <= CLIMATE | {"weight", "tag"})
                require(type(m["weight"]) in (int, float) and 1 <= m["weight"] <= 100)
                if "tag" in m and m["tag"] != "":
                    label(m["tag"], 32)
                for k in m.keys() & CLIMATE:
                    sensor(hass, k, m[k])
                if m.get("humidity") or m.get("absolute"):
                    refs.add(c["rid"])
            continue
        keys = ROOM
        if c["profile"] == "vent":
            keys = keys | set(VENT) | {"vent_learn", "vent_default"}
            for t, h in (("vent_t", "vent_h"), ("out_t", "out_h")):
                require((t in c) == (h in c) and (t not in c or c[t] != c[h]))
        require(c.keys() <= keys)
        validate_device(c)
        if "demand_id" in c:
            token(c["demand_id"])
        if "location_value" in c:
            label(c["location_value"])
        require(set(array(c.get("appliances", []), 3)) <= {"dryer", "fan", "ac"})
        for k in ("use_route", "infer", "vent_learn", "vent_default", "hysteresis"):
            if k in c:
                require(type(c[k]) is bool)
        if c["profile"] in ("monitor", "vent"):
            require(not ({"route", "alternate", "hysteresis"} & c.keys()))
        if c.get("fire_mode", "none") != "none":
            require(c["profile"] == "living")
        if "signal" in c:
            require(c.get("fire_mode") == "external")
        for k in ("area_id", "alternate"):
            if k in c:
                label(c[k])
        for k in c.keys() & (SENSORS | set(VENT)):
            sensor(hass, k, c[k])
        for k in (*LISTS, "ignore", "hidden_rooms"):
            values = array(c.get(k, []), 256)
            require(len(set(values)) == len(values))
            for v in values:
                if k in LISTS:
                    sensor(hass, k, v)
                else:
                    label(v)
        seen = set()
        names = set()
        for i, s in enumerate(sources):
            require(isinstance(s, dict))
            # /1 sources without a UID already use their index in entity IDs.
            uid = s.get("uid", str(i))
            token(uid)
            label(s["name"])
            require(uid not in seen and s["name"].casefold() not in names)
            seen.add(uid)
            names.add(s["name"].casefold())
            if "ref" in s:
                require(
                    s.keys() <= {"ref", "uid", "name", "keep_name"}
                    and type(s.get("keep_name", False)) is bool
                )
                token(s["ref"])
            else:
                require(s.keys() <= PAIR | {"uid", "name"})
                require(len({s[k] for k in s.keys() & PAIR}) == len(s.keys() & PAIR))
                for k in s.keys() & PAIR:
                    sensor(hass, k, s[k])
    for c in obj["rooms"]:
        require(all(s["ref"] in refs for s in c["sources"] if "ref" in s))
