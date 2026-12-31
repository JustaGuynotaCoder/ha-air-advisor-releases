"""Look for related devices only in the same HA area or by an explicit room name."""

from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from . import DOMAIN
from .discovery import norm


def proposals(hass, c):
    out = {}
    reg = er.async_get(hass)
    devices = dr.async_get(hass)
    area = ar.async_get(hass).async_get_area(c.get("area_id", ""))
    if not area:
        area = ar.async_get(hass).async_get_area_by_name(c["room"])
    for state in hass.states.async_all():
        eid = state.entity_id
        dom = state.domain
        if dom not in (
            "binary_sensor",
            "sensor",
            "timer",
            "fan",
            "switch",
            "humidifier",
        ):
            continue
        row = reg.async_get(eid)
        if row and (
            row.platform == DOMAIN
            or row.disabled_by
            or row.hidden_by
            or row.entity_category
        ):
            continue
        dev = devices.async_get(row.device_id) if row and row.device_id else None
        aid = (row.area_id if row else None) or (dev.area_id if dev else None)
        text = norm(eid + " " + state.name)
        if aid:
            if not area or aid != area.id:
                continue
        elif " " + norm(c["room"]) + " " not in " " + text + " ":
            continue
        dc = state.attributes.get("device_class")
        if dom == "binary_sensor" and (
            dc == "window"
            or ("fenster" in text or "window" in text)
            and dc in (None, "door", "opening")
        ):
            key = "windows"
        elif dom == "sensor" and (
            dc == "carbon_dioxide"
            or "co 2" in text
            and state.attributes.get("unit_of_measurement") == "ppm"
        ):
            key = "co2"
        elif (
            dom == "timer"
            and ("kamin" in text or "fireplace" in text)
            and "sperr" not in text
        ):
            key = "signal"
        elif dom in ("switch", "humidifier") and (
            "entfeucht" in text or "dehumid" in text
        ):
            key = "dryer"
        elif (
            dom == "fan"
            or dom == "switch"
            and any(w in text for w in ("lufter", "luftung", "fan", "abluft"))
        ):
            key = "fan"
        else:
            continue
        if (
            eid not in c.get("ignore", [])
            and eid not in c.get("windows", [])
            and c.get(key) != eid
        ):
            out[eid] = key
    return out


def apply_suggestions(c, detected, chosen):
    copy = dict(c)
    keys = set()
    for eid in chosen:
        k = detected[eid]
        if k == "windows":
            copy[k] = list(dict.fromkeys([*copy.get(k, []), eid]))
        else:
            if k in keys:
                return None
            if k == "signal":
                if c["profile"] != "living" or c.get("fire_mode") == "auto":
                    return None
                copy["fire_mode"] = "external"
            keys.add(k)
            copy[k] = eid
    return copy
