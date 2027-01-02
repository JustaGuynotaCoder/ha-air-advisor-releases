"""Shared outdoor readings. Temperature-only members are allowed."""

import logging
from datetime import timedelta
from statistics import mean, median

from homeassistant.core import callback, valid_entity_id
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import (
    async_track_state_change_event,
    async_track_time_interval,
)
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from . import DOMAIN, entries
from .advisor import dew
from .engine import air, number
from .quality import inspect, notes
from .settings import effective, ids

METHODS = ["auto", "mean", "median", "weighted", "primary"]
SIGNAL = "lueften_reference_"


def catalog(hass):
    return [
        {"ref": c["rid"], "name": c["room"]}
        for e in entries(hass)
        if (c := e.options or e.data)["profile"] == "reference"
        and any(m.get("humidity") or m.get("absolute") for m in c["members"])
    ]


def validate_reference(hass, c):
    if (
        not isinstance(c["rid"], str)
        or not c["rid"]
        or c["method"] not in [*METHODS, "paired_mean"]
        or c.get("humidity_method", "same") not in [*METHODS, "same", "maximum"]
        or not isinstance(c["members"], list)
        or not c["members"]
        or c.get("sources") != []
    ):
        raise ValueError
    from .validation import MAX_MEMBERS

    if len(c["members"]) > MAX_MEMBERS:
        raise ValueError
    seen = set()
    for m in c["members"]:
        if (
            not isinstance(m.get("tag", ""), str)
            or len(m.get("tag", "")) > 32
            or not m.get("temperature")
            or not 1 <= m["weight"] <= 100
            or m.get("humidity")
            and m.get("absolute")
        ):
            raise ValueError
        for k in ("temperature", "humidity", "absolute"):
            eid = m.get(k)
            if not eid:
                continue
            if (
                not isinstance(eid, str)
                or not valid_entity_id(eid)
                or not eid.startswith("sensor.")
                or eid in seen
            ):
                raise ValueError
            item = er.async_get(hass).async_get(eid)
            if item and item.platform == DOMAIN:
                raise ValueError
            seen.add(eid)


def aggregate(values, limit, method):
    # Each tuple contains (value, weight, member index).
    if not values:
        return None, []
    if method == "maximum":
        best = max(values, key=lambda x: x[0])
        return best[0], [best[2]]
    if method == "primary":
        return values[0][0], [values[0][2]]
    if method == "auto" and len(values) > 1:
        if len(values) == 2 and abs(values[0][0] - values[1][0]) > limit:
            return None, []
        # A strict majority must agree within the configured spread.
        ordered = sorted(values)
        # Sorted sliding window. Equal best clusters are ambiguous.
        right = best = start = 0
        tie = False
        for left, (low, _, _) in enumerate(ordered):
            if left and ordered[left - 1][0] == low:
                continue
            while right < len(ordered) and ordered[right][0] <= low + limit:
                right += 1
            size = right - left
            if size > best:
                start, best, tie = left, size, False
            elif size == best:
                tie = True
        if best <= len(values) / 2 or tie:
            return None, []
        values = ordered[start : start + best]
    if method == "weighted":
        result = sum(v * w for v, w, _ in values) / sum(w for _, w, _ in values)
    elif method == "median":
        result = median(v for v, _, _ in values)
    else:
        result = mean(v for v, _, _ in values)
    return result, [i for _, _, i in values]


def tags(members):
    reserved = {m.get("tag") for m in members}
    used = set()
    n = 1
    for m in members:
        name = m.get("tag")
        if not name or name in used:
            while str(n) in reserved:
                n += 1
            name = str(n)
            n += 1
        used.add(name)
        yield name


def tag(members, i):
    return list(tags(members))[i]


def calculate(hass, c, now, record=True):
    details = {}
    tvals = []
    avals = []
    stations = []
    labels = list(tags(c["members"]))
    for i, m in enumerate(c["members"]):
        station = {
            "tag": labels[i],
            "temp_id": m["temperature"],
            "rh_id": m.get("humidity"),
            "abs_id": m.get("absolute"),
            "pair": bool(m.get("humidity") or m.get("absolute")),
        }
        stations.append(station)
        eid = m["temperature"]
        try:
            inspect(hass, c, [eid], now, details, record)
            state = hass.states.get(eid)
            unit = state.attributes.get("unit_of_measurement")
            if unit not in ("°F", "°C", None):
                raise ValueError
            t = float(state.state)
            t = number((t - 32) / 1.8 if unit == "°F" else t, -40, 60)
            station["temperature"] = t
            tvals.append((t, m["weight"], i))
            h = m.get("humidity") or m.get("absolute")
            if not h:
                continue
            eid = h
            inspect(hass, c, [m["temperature"], h], now, details, record)
            state = hass.states.get(h)
            unit = state.attributes.get("unit_of_measurement")
            if unit is not None and (
                not isinstance(unit, str)
                or unit.replace("3", "³") != ("%" if m.get("humidity") else "g/m³")
            ):
                raise ValueError
            a = (
                air(t, state.state)[2]
                if m.get("humidity")
                else number(state.state, 0, 130)
            )
            station.update(
                absolute=a,
                relative=float(state.state) if m.get("humidity") else air(t, ah=a)[1],
            )
            station["dew"] = (
                dew(t, station["relative"]) if station["relative"] else None
            )
            avals.append((a, m["weight"], i))
        except (ValueError, TypeError, OverflowError) as err:
            row = details.setdefault(eid, {})
            if row.get("issue") not in ("lost", "stale", "uncertain", "missing"):
                row["issue"] = "skew" if str(err) == "skew" else "missing"
    tm = c["method"]
    preferred = [v for v in tvals if stations[v[2]]["pair"]]
    if tm == "paired_mean":
        t, it = aggregate(
            preferred or tvals, c["spread_t"], "mean" if preferred else "primary"
        )
    else:
        t, it = aggregate(tvals, c["spread_t"], tm)
    hm = c.get("humidity_method", "same")
    if hm == "same":
        hm = "mean" if tm == "paired_mean" else tm
    a, ia = aggregate(avals, c["spread_a"], hm)
    used = set(it + ia)
    chosen = []
    for i, m in enumerate(c["members"]):
        if i in used:
            chosen.append(m["temperature"])
        if i in ia:
            chosen.append(m.get("humidity") or m.get("absolute"))
    partial = False
    for vals, indices, kind in [(tvals, it, "temperature"), (avals, ia, "humidity")]:
        for _, _, i in vals:
            if (
                i not in indices
                and (hm if kind == "humidity" else c["method"]) == "auto"
            ):
                m = c["members"][i]
                details[m.get(kind) or m["absolute"]]["issue"] = "spread"
                partial = True
    # Pair checks above are per location. A group-wide span cannot
    # identify a bad thermometer. Keep it separate from per-entity issues.
    stamps = [details[eid]["reported"] for eid in chosen]
    span = (max(stamps) - min(stamps)) / 60 if stamps else 0
    conflict = bool(c["strict"] and span > c["skew"])
    problem = notes(details)
    if conflict:
        problem.append("skew")
    has_h = any(m.get("humidity") or m.get("absolute") for m in c["members"])
    failed = conflict or t is None or (has_h and a is None)
    if conflict:
        a = None
    if t is not None and a is not None:
        r = air(t, ah=a)[1]
    else:
        r = None
    return {
        "stations": stations,
        "group_gap": round(span, 1) if span > c["skew"] else None,
        "group_blocked": conflict,
        "group": c["room"],
        "lueften_preferred": hass.data.get(DOMAIN, {})
        .get("defaults", {})
        .get("_preferred")
        == c["rid"],
        "temperature": round(t, 3) if t is not None else None,
        "absolute": round(a, 4) if a is not None else None,
        "relative": round(r, 2) if r is not None else None,
        "dew": dew(t, r) if r else None,
        "count": len(used),
        "excluded": len(c["members"]) - len(used),
        "fault": bool(problem or failed),
        "backup": bool(
            (tm == "paired_mean" and not preferred and bool(it))
            or (c["method"] == "primary" and it and it[0] != 0)
            or (
                hm == "primary"
                and ia
                and ia[0]
                != next(
                    (
                        i
                        for i, m in enumerate(c["members"])
                        if m.get("humidity") or m.get("absolute")
                    ),
                    None,
                )
            )
        ),
        "quality": "error" if failed else "limited" if problem or partial else "ok",
        "spread_temperature": spread(tvals),
        "spread_absolute": spread(avals),
        "used_temperature": [c["members"][i]["temperature"] for i in it],
        "used_humidity": [
            c["members"][i].get("humidity") or c["members"][i].get("absolute")
            for i in ia
        ],
        "readings": chosen,
        "details": details,
        "issues": problem,
        "method": c["method"],
        "humidity_method": hm,
    }


def spread(values):
    xs = [x for x, _, _ in values]
    return round(max(xs) - min(xs), 3) if len(xs) > 1 else None


class Reference(DataUpdateCoordinator):
    def __init__(self, hass, entry):
        super().__init__(
            hass, logging.getLogger(__name__), name=DOMAIN, config_entry=entry
        )
        self.cfg = effective(hass, entry.options or entry.data)
        self.rid = self.cfg["rid"]

    @callback
    def refresh_room(self, *_):
        from homeassistant.util import dt

        self.async_set_updated_data(
            calculate(self.hass, self.cfg, dt.now().timestamp())
        )
        async_dispatcher_send(self.hass, SIGNAL + self.rid)

    async def start(self, entry):
        self.hass.data[DOMAIN].setdefault("references", {})[self.rid] = self
        entry.async_on_unload(
            async_track_state_change_event(self.hass, ids(self.cfg), self.refresh_room)
        )
        entry.async_on_unload(
            async_track_time_interval(
                self.hass, self.refresh_room, timedelta(minutes=1)
            )
        )
        self.refresh_room()

    def preview(self, c):
        from homeassistant.util import dt

        return calculate(self.hass, c, dt.now().timestamp(), False)
