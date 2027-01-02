"""Read-only device context and independent humidity demand."""

from math import isfinite

from homeassistant.util import dt as dt_util

DEMAND = (
    "need",
    "stop_sensor",
    "start_sensor",
    "demand_start",
    "demand_stop",
    "demand_id",
)
ACTIVITY = ("dryer_activity", "fan_activity")
DEVICE_FIELDS = (*DEMAND, *ACTIVITY, "dryer_watts", "fan_watts", "location_value")


def valid_pair(start, stop):
    return (
        all(type(x) in (float, int) for x in (start, stop)) and 40 <= stop < start <= 70
    )


def validate_device(c):
    native = bool(c.get("demand_id"))
    if native or "demand_start" in c or "demand_stop" in c or "start_sensor" in c:
        if (
            not native
            or c.get("need")
            or not valid_pair(c.get("demand_start"), c.get("demand_stop"))
        ):
            raise ValueError("pair")
        if bool(c.get("start_sensor")) != bool(c.get("stop_sensor")) or (
            c.get("start_sensor") and c["start_sensor"] == c["stop_sensor"]
        ):
            raise ValueError("pair")
    if c.get("location_value") and not c.get("location"):
        raise ValueError("position")
    for kind in ("fan", "dryer"):
        watts = c.get(kind + "_watts", 5)
        if type(watts) not in (int, float) or not 0 < watts <= 10000:
            raise ValueError("power")


def live(hass, eid):
    state = hass.states.get(eid) if eid else None
    if (
        state
        and state.state not in ("unknown", "unavailable", "")
        and not state.attributes.get("restored")
    ):
        return state
    return None


def signal(hass, eid):
    st = live(hass, eid)
    if st and st.state in ("on", "off"):
        return st.state == "on"
    return None


def humidity_pair(hass, c):
    if c.get("start_sensor"):
        try:
            values = []
            for key in ("start_sensor", "stop_sensor"):
                st = live(hass, c[key])
                if not st or st.attributes.get("unit_of_measurement") != "%":
                    raise ValueError
                values.append(float(st.state))
            if valid_pair(*values):
                return (*values, False)
        except (ValueError, TypeError):
            pass
    return c["demand_start"], c["demand_stop"], bool(c.get("start_sensor"))


def latch(previous, rh, start, stop):
    if rh is None or not 0 < rh <= 100:
        return None
    if rh >= start:
        return True
    if rh <= stop:
        return False
    return previous


def demand(hass, c, data, stats):
    start, stop, fallback = humidity_pair(hass, c)
    key = c["demand_id"]
    last = stats.get("humidity_demand", {})
    previous = last.get("on") if last.get("id") == key else None
    rh = data.get("relative")
    if data["details"].get(c["humidity"], {}).get("issue") not in (
        None,
        "aging",
        "notice",
    ):
        rh = None
    state = latch(previous, rh, start, stop)
    if state is not None:
        stats["humidity_demand"] = {"id": key, "on": state}
    data.update(
        demand=state,
        dehumidification_demand=state,
        need_stop=stop,
        need_start=start,
        demand_fallback=fallback,
    )
    if fallback:
        data["issues"].append(c["start_sensor"])
    return state


def activity(hass, c, kind):
    eid = c.get(kind + "_activity") or c.get(kind)
    if not eid or not eid.startswith("sensor."):
        return signal(hass, eid)
    st = live(hass, eid)
    if st and st.attributes.get("unit_of_measurement") == "W":
        try:
            watts = float(st.state)
            if isfinite(watts) and watts >= 0:
                return watts >= c.get(kind + "_watts", 5)
        except (TypeError, ValueError):
            pass
    return None


def device_context(hass, c):
    """None means uncertain. A known remote appliance cannot affect this room."""
    where = c.get("location_value")
    location = live(hass, c.get("location"))
    places = location.attributes.get("options") if location else None
    place = location.state if location else None
    if places is not None and (place not in places or where not in places):
        place = None
    values = {}
    for kind in ("dryer", "fan"):
        if not (c.get(kind) or c.get(kind + "_activity")):
            continue
        if where and kind == "dryer" and place != where:
            values[kind] = None if not place else "away"
        else:
            values[kind] = activity(hass, c, kind)
    return place if where else None, values


def priority(st):
    if st.domain == "timer":
        if st.state == "active" and st.attributes.get("finishes_at"):
            end = dt_util.parse_datetime(str(st.attributes["finishes_at"]))
            if end:
                return "priority_until", dt_util.as_local(end).strftime("%d.%m. %H:%M")
        if st.state == "paused" and st.attributes.get("remaining"):
            return "priority_paused", str(st.attributes["remaining"])[:24]
        return "priority_timer", st.state
    return "priority_until", st.state[:80]


def source_key(spec, index):
    from uuid import NAMESPACE_URL, uuid5

    if spec.get("ref"):
        return spec["ref"]
    if spec.get("uid") and not spec["uid"].isdigit():
        return spec["uid"]
    return uuid5(
        NAMESPACE_URL,
        "lueften/"
        + "/".join(spec.get(k, "") for k in ("temperature", "humidity", "absolute")),
    ).hex
