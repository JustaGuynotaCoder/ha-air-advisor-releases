"""Event-driven room sensors. Shared coordinator."""

import logging
from datetime import timedelta

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.core import callback
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import label_registry as lr
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.event import (
    async_track_state_change_event,
    async_track_time_interval,
)
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import (
    CoordinatorEntity,
    DataUpdateCoordinator,
)
from homeassistant.util import dt as dt_util

from . import DOMAIN
from .advisor import Advice, dew, surface80
from .engine import Fire, air, combine, fire_options, number
from .equipment import (
    demand,
    device_context,
    live,
    priority,
    signal,
    source_key,
)
from .learning import PROFILES, Observer
from .settings import EXT, effective, ids

_LOGGER = logging.getLogger(__name__)
STATES = [
    "air",
    "short",
    "optional",
    "no",
    "extract",
    "avoid",
    "unneeded",
    "monitor",
    "compare",
    "error",
]


def issue(err):
    return (
        str(err)
        if str(err)
        in ("lost", "uncertain", "stale", "skew", "signal", "contact", "route")
        else "missing"
    )


class Room(DataUpdateCoordinator):
    def __init__(self, hass, entry):
        super().__init__(hass, _LOGGER, name=DOMAIN, config_entry=entry)
        self.cfg = effective(hass, entry.options or entry.data)
        self.entry_id = entry.entry_id
        self.testing = False
        self.statistics = Store(hass, 1, f"{DOMAIN}.stats.{entry.entry_id}")
        self.store = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}")
        self.fire = Fire()
        self.observer = Observer()

    def read(self, entity):
        state = self.hass.states.get(entity)
        if (
            state is None
            or not isinstance(state.state, str)
            or state.attributes.get("restored")
            or state.state in ("unknown", "unavailable")
        ):
            raise ValueError(entity)
        return state.state

    def temperature(self, temp):
        t = float(self.read(temp))
        unit = self.hass.states.get(temp).attributes.get("unit_of_measurement")
        if unit == "°F":
            t = (t - 32) / 1.8
        elif unit not in ("°C", None):
            raise ValueError(temp)
        if not -40 <= t <= 60:
            raise ValueError(temp)
        return t

    def climate(self, spec, second=False):
        temp = spec["second_t" if second else "temperature"]
        rel = spec.get("second_h" if second else "humidity")
        absolute = None if second else spec.get("absolute")
        self.check_time([temp, rel, absolute], self.clock)
        try:
            t = self.temperature(temp)
        except (ValueError, TypeError):
            unit = self.hass.states.get(temp).attributes.get("unit_of_measurement")
            self.details[temp]["problem"] = (
                "unit" if unit not in (None, "°C", "°F") else "invalid_value"
            )
            raise
        for entity, expected in ((rel, "%"), (absolute, "g/m³")):
            if entity:
                unit = self.hass.states.get(entity).attributes.get(
                    "unit_of_measurement"
                )
                if unit is not None and str(unit).replace("3", "³") != expected:
                    self.details[entity]["problem"] = "unit"
                    raise ValueError(entity)
                try:
                    number(
                        self.read(entity),
                        *((0.001, 100) if expected == "%" else (0, 130)),
                    )
                except (ValueError, TypeError):
                    self.details[entity]["problem"] = "invalid_value"
                    raise
        return air(
            t,
            self.read(rel) if rel else None,
            self.read(absolute) if absolute else None,
        )

    def alerts(self, d):
        """Keep diagnostic labels out of the decision logic."""
        alerts = []

        def inspect_inputs(spec, name, details, partial=False):
            for key in ("temperature", "humidity", "absolute", "second_t", "second_h"):
                eid = spec.get(key)
                if not eid:
                    continue
                info = details.get(eid, {})
                reason = (
                    info.get("problem")
                    or info.get("issue")
                    or ("skew" if info.get("skew") else None)
                )
                if reason:
                    if reason == "missing":
                        st = self.hass.states.get(eid)
                        reason = (
                            "not_found"
                            if st is None
                            else st.state
                            if st.state in ("unavailable", "unknown")
                            else "missing"
                        )
                    alerts.append(
                        {
                            "name": name,
                            "key": key,
                            "id": eid,
                            "reason": reason,
                            "partial": partial,
                        }
                    )

        c = self.cfg
        inspect_inputs(c, c["room"], self.details)
        for i, src in sorted(enumerate(d["sources"]), key=lambda x: not x[1]["active"]):
            spec = c["sources"][i]
            before = len(alerts)
            if spec.get("ref"):
                ref = self.hass.data[DOMAIN].get("references", {}).get(spec["ref"])
                if ref and (src.get("active") or not src["count"]):
                    for station in ref.data.get("stations", []):
                        inspect_inputs(
                            {
                                "temperature": station.get("temp_id"),
                                "humidity": station.get("rh_id"),
                                "absolute": station.get("abs_id"),
                            },
                            src["name"] + " · " + station["tag"],
                            ref.data["details"],
                        )
            else:
                inspect_inputs(spec, src["name"], self.details, src["partial"])
            if not src["count"] and (
                len(alerts) == before or src["reason"] == "spread"
            ):
                alerts.append({"name": src["name"], "reason": src["reason"]})
        if alerts:
            d["measurement_alerts"] = alerts

    def fireplace(self, now, temp):
        c = self.cfg
        if c.get("fire_mode") == "external":
            value = self.read(c["signal"]).lower()
            if value not in ("on", "active", "off", "idle", "paused"):
                raise ValueError(c["signal"])
            return value in ("on", "active"), None
        if c.get("fire_mode") != "auto":
            return False, None
        before = self.fire.deadlines.copy()
        slope = self.fire.advance(now, temp)
        if not self.testing and before != self.fire.deadlines:
            self.store.async_delay_save(lambda: self.fire.deadlines.copy(), 1)
        return self.fire.deadlines.get("until", 0) > now, slope

    def check_time(self, entities, now, cross=False):
        from .quality import inspect

        cfg = dict(self.cfg, skew=self.cfg["cross_skew"]) if cross else self.cfg
        inspect(self.hass, cfg, entities, now, self.details, not self.testing)

    def contacts(self, ids):
        values = [self.hass.states.get(i) for i in ids]
        if any(
            not x or x.attributes.get("restored") or x.state not in ("on", "off")
            for x in values
        ):
            return None
        return any(x.state == "on" for x in values)

    def inputs(self, d, ts):
        c = self.cfg
        d["external"] = {}
        if c.get("demand_id"):
            d["external"]["need"] = (
                "unknown" if d["demand"] is None else "on" if d["demand"] else "off"
            )
            if (
                d["demand"] is None
                and c.get("hysteresis")
                and c["profile"] == "compare"
            ):
                raise ValueError("missing")
        _, local = device_context(self.hass, c)
        for k, state in local.items():
            if state is None:
                d["issues"].append(c.get(k + "_activity") or c[k])
            d["external"][k] = (
                "away"
                if state == "away"
                else "unknown"
                if state is None
                else "on"
                if state
                else "off"
            )
        for k in EXT:
            if k in (
                "fan",
                "dryer",
                "fan_activity",
                "dryer_activity",
                "start_sensor",
            ) or (c.get("demand_id") and k in ("need", "stop_sensor")):
                continue
            if not c.get(k):
                continue
            try:
                st = live(self.hass, c[k])
                if st is None:
                    raise ValueError(k)
                if k == "priority_until":
                    label, value = priority(st)
                    d["external"][label] = value
                    continue
                value = self.read(c[k])
                if k == "co2":
                    self.check_time([c[k]], ts)
                    if self.hass.states.get(c[k]).attributes.get(
                        "unit_of_measurement"
                    ) not in ("ppm", None):
                        raise ValueError("co2")
                    co2 = number(value, 1, 100000)
                    d.update(co2=co2, co2_high=co2 >= c["ppm"])
                elif k == "stop_sensor":
                    if st.attributes.get("unit_of_measurement") not in (None, "%"):
                        raise ValueError(k)
                    d["need_stop"] = number(value, 1, 99)
                else:
                    if k in ("locked", "need", "automation"):
                        if value not in ("on", "off"):
                            raise ValueError(k)
                    elif k in ("wait_reason", "location"):
                        value = " ".join(
                            "".join(
                                ch if ch.isprintable() else " " for ch in value[:256]
                            ).split()
                        )[:80]
                    else:
                        continue
                    d["external"][k] = value
                    if k == "need":
                        d["demand"] = value == "on"
            except (ValueError, TypeError):
                d["issues"].append(c[k])
                if (
                    k in ("need", "stop_sensor")
                    and c.get("hysteresis")
                    and c["profile"] == "compare"
                ):
                    raise ValueError("missing")
        if c.get("windows"):
            d["opened"] = self.contacts(c["windows"])
            if d["opened"] is None:
                d["issues"].append("contact")
        if c.get("route") and c.get("use_route", True):
            switched = self.contacts(c["route"])
            if switched is None:
                raise ValueError("contact")
            if switched:
                index = next(
                    (
                        i
                        for i, s in enumerate(c["sources"])
                        if s["name"] == c.get("alternate")
                    ),
                    None,
                )
                if not index:
                    raise ValueError("route")
                return index
        return 0

    def interrupt_observation(self):
        history = self.advice.stats.get("ventilation", {})
        for key in ("points", "last_high", "event", "since", "persistent"):
            history.pop(key, None)

    def ventilation(self, d, ts, t, rh, ah):
        from .drying import observe
        from .settings import VENT

        c = self.cfg
        stats = self.advice.stats
        binding = [c.get(k) for k in ("temperature", "humidity", "absolute", *VENT)]
        if stats.get("vent_binding") != binding:
            stats.pop("ventilation", None)
            stats["vent_binding"] = binding

        def usable(keys):
            return all(
                not (
                    self.details.get(c[k], {}).get("issue")
                    or self.details.get(c[k], {}).get("skew")
                )
                for k in keys
            )

        def pair(tk, hk):
            if not c.get(tk) or not c.get(hk):
                return None
            try:
                value = self.climate({"temperature": c[tk], "humidity": c[hk]})[2]
                if usable([tk, hk]):
                    return value
            except (ValueError, TypeError):
                pass
            d["issues"].append(c[tk] + " / " + c[hk])
            return None

        supply = pair("vent_t", "vent_h")
        outside = pair("out_t", "out_h")
        outdoor_t = self.temperature(c["out_t"]) if outside is not None else None
        shared = self.hass.data[DOMAIN]
        rid = (
            shared.get("defaults", {}).get("_preferred")
            if not c.get("out_t") and c.get("vent_default", True)
            else None
        )
        if rid:
            ref = shared.get("references", {}).get(rid)
            values = (ref.data or {}) if ref else {}
            if values.get("quality") != "error" and not any(
                values["details"].get(eid, {}).get("issue")
                or values["details"].get(eid, {}).get("skew")
                for eid in values.get("readings", [])
            ):
                outside = values.get("absolute")
                outdoor_t = values.get("temperature")
            if outside is None:
                d["issues"].append("reference")

        extra = {}
        for key in ("vent_fan", "vent_door", "vent_power"):
            if not c.get(key):
                continue
            eid = c[key]
            st = self.hass.states.get(eid)
            try:
                if not st or st.attributes.get("restored"):
                    raise ValueError
                if key == "vent_power":
                    self.check_time([eid], ts)
                    if st.attributes.get("unit_of_measurement") not in (
                        "W",
                        None,
                    ) or not usable([key]):
                        raise ValueError
                    extra[key] = number(st.state, 0, 100000)
                elif st.state in ("on", "off"):
                    extra[key] = st.state == "on"
                else:
                    raise ValueError
            except (ValueError, TypeError):
                d["issues"].append(eid)
        keys = ["temperature", "humidity"]
        if c.get("absolute"):
            keys.append("absolute")
        if not usable(keys):
            self.interrupt_observation()
            d["vent"] = {"state": "uncertain"}
            return
        learn = c.get("vent_learn", True) and not (
            (c.get("vent_t") and supply is None)
            or ((c.get("out_t") or rid) and outside is None)
            or (c.get("vent_door") and "vent_door" not in extra)
        )
        d["vent"] = dict(
            observe(
                stats,
                ts,
                t,
                rh,
                ah,
                supply,
                outside,
                extra.get("vent_door"),
                learn,
                outdoor_t,
            ),
            **extra,
            inlet=supply,
            outdoor=outside,
            outdoor_temperature=outdoor_t,
        )

    def calculate(self, now):
        c = self.cfg
        ts = now.timestamp()
        d = {
            "lueften": True,
            "room": c["room"],
            "profile": c["profile"],
            "area_id": c.get("area_id"),
            "status": "error",
            "reason": "missing",
            "sources": [],
            "issues": [],
            "target_temperature": c["t_target"],
            "target_humidity": c["rh_target"],
            "temperature_limits": [c["t_min"], c["t_max"]],
            "humidity_limits": [c["rh_min"], c["rh_max"]],
            "history": [c["temperature"], c["humidity"]],
            "limits": {
                "age": c["age"],
                "skew": c["skew"],
                "ppm": c["ppm"],
                "cool_cap": c["cool_cap"],
            },
        }
        registry = er.async_get(self.hass)

        # Expose existing IDs for the native dialog, never create extra entities.
        def reading(key, suffix=""):
            eid = registry.async_get_entity_id(
                "sensor", DOMAIN, self.entry_id + "_" + key + suffix
            )
            return eid if eid and self.hass.states.get(eid) else None

        d["measures"] = {
            "temperature": c["temperature"],
            "relative": c["humidity"],
            "absolute": c.get("absolute") or reading("absolute"),
            "dew": reading("dew"),
            "surface80": reading("surface80"),
            "co2": c.get("co2"),
        }
        rooms = ar.async_get(self.hass)
        devices = dr.async_get(self.hass)
        area = rooms.async_get_area(
            c.get("area_id", "")
        ) or rooms.async_get_area_by_name(c["room"])
        d["area_icon"] = area.icon if area else None
        d["trend_limits"] = [c["trend_t"], c["trend_r"], c["trend_a"]]
        labels = set(area.labels if area else ())
        for eid in [
            *d["history"],
            registry.async_get_entity_id("sensor", DOMAIN, self.entry_id + "_status"),
        ]:
            item = registry.async_get(eid) if eid else None
            if item:
                labels.update(item.labels)
                device = devices.async_get(item.device_id) if item.device_id else None
                if device:
                    labels.update(device.labels)
                loc = item.area_id or (device.area_id if device else None)
                if loc and (assigned := rooms.async_get_area(loc)):
                    labels.update(assigned.labels)
        catalog = lr.async_get(self.hass)
        d["lueften_labels"] = {
            k: lab.name for k in sorted(labels) if (lab := catalog.async_get_label(k))
        }
        self.clock = ts
        self.details = d["details"] = {}
        d["limits"].update(
            cross_skew=c["cross_skew"], warn=c["warn"], strong=c["strong"]
        )
        # Keep valid individual readings visible even if a pair fails validation.
        try:
            if self.hass.states.get(c["humidity"]).attributes.get(
                "unit_of_measurement"
            ) in (None, "%"):
                d["relative"] = round(number(self.read(c["humidity"]), 0.001, 100), 2)
        except (ValueError, TypeError, AttributeError):
            pass
        try:
            d["temperature"] = round(self.temperature(c["temperature"]), 2)
        except (ValueError, TypeError):
            pass
        for eid in [c["temperature"], c["humidity"], c.get("absolute")]:
            if eid:
                try:
                    self.check_time([eid], ts)
                except ValueError:
                    pass
        if c.get("demand_id"):
            demand(self.hass, c, d, self.advice.stats)
        try:
            self.check_time([c["temperature"]], ts)
            t = self.temperature(c["temperature"])
            d["temperature"] = round(t, 2)
            try:
                active, slope = self.fireplace(ts, t)
            except (ValueError, TypeError):
                raise ValueError("signal") from None
            if c.get("fire_mode") in ("auto", "external"):
                d["fire"] = active
                if c["fire_mode"] == "auto":
                    ends = self.fire.deadlines
                    lock = (
                        "hard"
                        if ends.get("hard", 0) > ts
                        else "soft"
                        if ends.get("soft", 0) > ts
                        else "none"
                    )
                    d.update(
                        slope=slope,
                        blocked=lock != "none",
                        lock=lock,
                        deadlines=ends.copy(),
                        fire_settings=fire_options(c),
                    )
                    if (
                        not active
                        and slope is not None
                        and lock != "hard"
                        and slope > c["override" if lock == "soft" else "rise"]
                    ):
                        d["fire_pending"] = True
            inside = self.climate(c)
            t, r, a = inside
            if not 0 < a <= 100:
                raise ValueError("missing")
            d.update(
                relative=round(r, 2),
                absolute=round(a, 3),
                dew=dew(t, r),
                surface80=surface80(t, r),
                high=r >= c["rh_max"],
                low=r < c["rh_min"],
                hot=t >= c["t_max"],
                cold=t <= c["t_min"],
            )
            self.advice.trend(ts, d)
            day = dt_util.as_local(now).date().isoformat()
            stats = self.advice.stats
            if stats.get("day") != day:
                stats.update(day=day, today=[t, t], today_r=[r, r], today_a=[a, a])
            for k, value in (("today", t), ("today_r", r), ("today_a", a)):
                lo, hi = stats.get(k, [value, value])
                stats[k] = [min(lo, value), max(hi, value)]
                d[k] = list(stats[k])
            if c["profile"] in ("monitor", "vent"):
                d.update(status="monitor", reason="monitor")
                if c["profile"] == "vent":
                    self.ventilation(d, ts, t, r, a)
                if c.get("co2"):
                    try:
                        self.check_time([c["co2"]], ts)
                        if self.hass.states.get(c["co2"]).attributes.get(
                            "unit_of_measurement"
                        ) not in ("ppm", None):
                            raise ValueError
                        d["co2"] = number(self.read(c["co2"]), 1, 100000)
                        d["history"].append(c["co2"])
                    except (ValueError, TypeError):
                        d["issues"].append(c["co2"])
                absolute_id = registry.async_get_entity_id(
                    "sensor", DOMAIN, self.entry_id + "_absolute"
                )
                if absolute_id and self.hass.states.get(absolute_id):
                    d["history"].append(absolute_id)
                return self.finalize(d, ts)
            index = self.inputs(d, ts)
            d["active_idx"] = index
            d["active_source_id"] = source_key(c["sources"][index], index)
            for i, spec in enumerate(c["sources"]):
                pairs = []
                pair_ids = []
                bad = []
                if spec.get("ref"):
                    ref = self.hass.data[DOMAIN].get("references", {}).get(spec["ref"])
                    if i == index and ref:
                        d["reference_id"] = spec["ref"]
                        d["reference_details"] = ref.data["details"]
                        d["reference_quality"] = ref.data["quality"]
                    if (
                        ref
                        and ref.data["quality"] != "error"
                        and ref.data["absolute"] is not None
                    ):
                        rd = ref.data
                        try:
                            stamps = [
                                rd["details"][eid]["reported"] for eid in rd["readings"]
                            ]
                            stamps.extend(
                                self.details[eid]["reported"]
                                for eid in (
                                    c["temperature"],
                                    c["humidity"],
                                    c.get("absolute"),
                                )
                                if eid
                            )
                            gap = (max(stamps) - min(stamps)) / 60
                            if gap > c["cross_skew"]:
                                if i == index:
                                    d["reference_gap"] = round(gap, 1)
                                if c["strict"]:
                                    raise ValueError
                            pairs.append(air(rd["temperature"], ah=rd["absolute"]))
                        except (ValueError, KeyError):
                            bad.append("skew")
                        pair_ids.extend(rd["readings"])
                        if i == index:
                            d["reference_used"] = rd["readings"]
                            d["reference_backup"] = rd["backup"]
                    else:
                        bad.append("reference_error")
                for second in (
                    []
                    if spec.get("ref")
                    else [False, True]
                    if spec.get("second_t")
                    else [False]
                ):
                    try:
                        sample_pair = self.climate(spec, second)
                        self.check_time(
                            [
                                c["temperature"],
                                c["humidity"],
                                c.get("absolute"),
                                spec["second_t" if second else "temperature"],
                                spec.get("second_h" if second else "humidity"),
                                None if second else spec.get("absolute"),
                            ],
                            ts,
                            cross=True,
                        )
                        pairs.append(sample_pair)
                        pair_ids.append(spec["second_t" if second else "temperature"])
                    except (ValueError, TypeError) as err:
                        bad.append(issue(err))
                source = {
                    "source_id": source_key(spec, i),
                    "name": ref.cfg["room"]
                    if spec.get("ref") and ref and not spec.get("keep_name")
                    else spec["name"],
                    "count": len(pairs),
                    "partial": bool(spec.get("second_t") and len(pairs) == 1),
                    "active": i == index,
                }
                source["readings"] = pair_ids
                suffix = "_" + spec.get("uid", str(i)) if i else ""
                fields = {}
                for name, key in (
                    ("temperature", "source_temperature"),
                    ("relative", "source_relative"),
                    ("absolute", "source_absolute"),
                    ("dew", "source_dew"),
                    ("potential", "potential"),
                ):
                    if i == index or i:
                        fields[name] = (
                            reading(key, suffix)
                            if not i or key != "source_dew"
                            else None
                        )
                if spec.get("ref"):
                    source["ref_id"] = spec["ref"]
                elif len(pairs) == 1:
                    secondary = spec.get("second_t") in pair_ids
                    fields["temperature"] = spec.get(
                        "second_t" if secondary else "temperature"
                    )
                    fields["relative"] = spec.get(
                        "second_h" if secondary else "humidity"
                    )
                    if not secondary and spec.get("absolute"):
                        fields["absolute"] = spec["absolute"]
                source["supply_measures"] = fields
                if bad and (not spec.get("ref") or not (i == index and ref)):
                    d["issues"].append(spec["name"] + " · " + bad[0])
                if len(pairs) == 2:
                    try:
                        self.check_time(
                            [
                                spec.get(k)
                                for k in (
                                    "temperature",
                                    "humidity",
                                    "absolute",
                                    "second_t",
                                    "second_h",
                                )
                            ],
                            ts,
                        )
                    except ValueError as err:
                        pairs = []
                        source["count"] = 0
                        bad = [issue(err)]
                        d["issues"].append(spec["name"] + " · " + bad[0])
                if len(pairs) == 2 and (
                    abs(pairs[0][0] - pairs[1][0]) > c["spread_t"]
                    or abs(pairs[0][2] - pairs[1][2]) > c["spread_a"]
                ):
                    pairs = []
                    source["count"] = 0
                    bad = ["spread"]
                    d["issues"].append(spec["name"] + " · spread")
                if pairs:
                    sample = combine(pairs)
                    channel = (source["source_id"], tuple(sorted(pair_ids)))
                    if index == i:
                        d["decision_channel"] = channel
                        if self.advice.active != channel:
                            self.advice.cool = False
                    source.update(
                        self.advice.evaluate(
                            c,
                            d,
                            inside,
                            sample,
                            now.month,
                            self.advice.prior and self.advice.active == channel,
                        )
                    )
                else:
                    source.update(status="error", reason=bad[0] if bad else "missing")
                d["sources"].append(source)
            src = d["sources"][index]
            d.update(src)
            d["history"].extend(src["readings"])
            for key in ("absolute", "difference", "source_absolute"):
                eid = registry.async_get_entity_id(
                    "sensor", DOMAIN, self.entry_id + "_" + key
                )
                if eid and self.hass.states.get(eid):
                    d["history"].append(eid)
            if c.get("co2"):
                d["history"].append(c["co2"])
            d["backup"] = d.get("reference_backup", False) or (
                src["partial"]
                and c["sources"][index]["temperature"] not in src["readings"]
            )
            valid = [x for x in d["sources"] if x.get("count")]
            if valid:
                best = max(valid, key=lambda x: x["difference"])
                if best["difference"] > 0:
                    d["best"] = best["name"]
            if "fire" in d:
                d["fire_limit"] = d["reason"] == "fire"
            d["temp_limit"] = d["reason"] in ("cold", "warm", "cold_air")
            d["short_only"] = d["status"] == "short" if d["status"] != "error" else None
        except (ValueError, TypeError) as err:
            d["reason"] = issue(err)
            if "temperature" not in d or self.details.get(c["temperature"], {}).get(
                "issue"
            ) in ("lost", "stale", "uncertain"):
                self.fire.advance(ts, None)
            if "absolute" not in d:
                self.advice.samples.clear()
        return self.finalize(d, ts)

    def finalize(self, d, ts):
        from .quality import notes

        if d.get("reference_gap"):
            d["issues"].append("skew")
        d["issues"].extend(notes(self.details))
        d["issues"] = list(dict.fromkeys(d["issues"]))
        self.alerts(d)
        d["fault"] = bool(d["issues"] or d["status"] == "error")
        c = self.cfg
        if c["profile"] in ("monitor", "vent"):
            if c["profile"] == "vent" and d.get("status") == "error":
                self.interrupt_observation()
            return d
        self.advice.finish(c, d, ts)
        # Keep display duration independent of automation confirmation timers.
        key = (
            "close"
            if d.get("close")
            else "running"
            if d.get("opened")
            else d["status"],
            d.get("active_idx"),
            d.get("reason") if d["status"] == "compare" else None,
        )
        if getattr(self, "_display_key", None) != key:
            self._display_key = key
            self._display_start = ts
        d["display_since"] = self._display_start
        # Quality warnings from an independent comparison stay visible, but
        # only readings used for the current decision may block confirmation.
        inactive = set()
        if "active_idx" in d:
            active = d["active_idx"]
            relevant = ids({**c, "sources": [c["sources"][active]]})
            inactive = ids(c) - relevant
        d.setdefault("active_source_id", None)
        if (
            (c.get("windows") and d.get("opened") is None)
            or (c.get("co2") and c["co2"] in d["issues"] and c["profile"] in PROFILES)
            or any(
                x.get("issue") == "old"
                for x in [
                    *(row for eid, row in self.details.items() if eid not in inactive),
                    *(
                        d["reference_details"][eid]
                        for eid in d.get("reference_used", [])
                    ),
                ]
            )
        ):
            d["confirmation_blocked"] = True
            self.advice.confirmed = self.advice.candidate = None
            self.advice.prior = False
            d["stable"] = False if d["status"] != "error" else None
            if d.get("confirmed") in ("air", "short", "extract"):
                d["confirmed"] = None
        d.pop("decision_channel", None)
        d["decision_valid"] = bool(
            d["active_source_id"]
            and d["status"] != "error"
            and not d.get("confirmation_blocked")
        )
        d["air_confirmed"] = bool(
            d["decision_valid"]
            and d.get("stable")
            and d.get("confirmed") == d["status"] == "air"
            and self.advice.candidate == "air"
            and ts - self.advice.pending >= c["positive"] * 60
        )
        self.observe_airing(d, ts)
        if d.get("close"):
            d["short_only"] = False
        return d

    def observe_airing(self, d, ts):
        c = self.cfg
        if (
            self.testing
            or c["profile"] not in PROFILES
            or not c["record"]
            or not (c.get("windows") or c.get("infer"))
        ):
            return
        if not c.get("sources"):
            return
        spec = c["sources"][d.get("active_idx", 0)]
        room = [c["temperature"], c["humidity"]]
        if c.get("absolute"):
            room.append(c["absolute"])
        sources = [
            spec[k]
            for k in ("temperature", "humidity", "absolute", "second_t", "second_h")
            if spec.get(k)
        ]
        sources.extend(d.get("reference_used", []))
        meta = {**self.details, **d.get("reference_details", {})}
        binding = [
            *room,
            c["profile"],
            d.get("active_idx", 0),
            spec.get("ref"),
            spec.get("uid"),
            *sorted(sources),
            sorted(c.get("windows", [])),
            sorted(c.get("influences", [])),
            sorted(c.get("appliances", [])),
            c.get("fan"),
            c.get("dryer"),
        ]
        place, device_states = device_context(self.hass, c)
        if c.get("location_value") or c.get("fan_activity") or c.get("dryer_activity"):
            binding.extend(
                [
                    place,
                    *(
                        c.get(k)
                        for k in (
                            "location",
                            "location_value",
                            "fan_activity",
                            "dryer_activity",
                            "fan_watts",
                            "dryer_watts",
                        )
                    ),
                ]
            )
        stamps = [meta.get(k, {}).get("reported", 0) for k in room]
        windows = sorted(
            k
            for k in c.get("windows", [])
            if (st := self.hass.states.get(k)) and st.state == "on"
        )
        block = None
        if (
            d.get("status") == "error"
            or not sources
            or d.get("reference_gap")
            or d.get("partial")
            or d.get("reference_quality", "ok") != "ok"
            or d.get("confirmation_blocked")
            or any(
                meta.get(k, {}).get("issue")
                or meta.get(k, {}).get("skew")
                or ts - meta.get(k, {}).get("reported", 0) > 1800
                for k in room + sources
            )
        ):
            block = "quality"
        elif any(
            st is None or st.attributes.get("restored")
            for st in (self.hass.states.get(k) for k in c.get("windows", []))
        ):
            block = "contact"
        elif d.get("fire") or d.get("spike_now"):
            block = "disturbed"
        else:
            devices = set(c.get("influences", []))
            unresolved = set(c.get("appliances", []))
            for key, state in device_states.items():
                devices.difference_update((c.get(key), c.get(key + "_activity")))
                unresolved.discard(key)
                if state not in (False, "away"):
                    block = "device"
            if len(unresolved) > len(devices):
                block = "untracked"
            if any(signal(self.hass, key) is not False for key in devices):
                block = "device"
        store = self.advice.stats.setdefault("airing", {})
        d["learning"] = self.observer.update(
            store, c, d, ts, binding, windows, stamps, block
        )

    def preview(self, c):
        from copy import copy, deepcopy

        sim = copy(self)
        sim.cfg = c
        sim.advice = deepcopy(self.advice)
        sim.fire = deepcopy(self.fire)
        sim.fire.cfg = fire_options(c)
        sim.testing = True
        return sim.calculate(dt_util.now())

    @callback
    def refresh_room(self, *_):
        now = dt_util.now()
        latch_before = self.advice.stats.get("humidity_demand")
        prev = self.advice.stats.get("count")
        d = self.calculate(now)
        self.async_set_updated_data(d)
        if (
            (self.cfg["profile"] == "vent" and now.timestamp() - self.saved >= 60)
            or latch_before != self.advice.stats.get("humidity_demand")
            or self.observer.dirty
            or prev != self.advice.stats.get("count")
            or now.timestamp() - self.saved >= 900
        ):
            self.observer.dirty = False
            self.saved = now.timestamp()
            self.statistics.async_delay_save(lambda: self.advice.stats, 2)

    async def start(self, entry):
        c = self.cfg
        if c.get("fire_mode") == "auto":
            self.fire = Fire(await self.store.async_load(), c)
        self.advice = Advice(await self.statistics.async_load())
        if c["profile"] != "vent":
            self.advice.stats.pop("ventilation", None)
            self.advice.stats.pop("vent_binding", None)
        self.saved = dt_util.now().timestamp()
        from homeassistant.helpers.dispatcher import async_dispatcher_connect

        from .reference import SIGNAL

        for src in c["sources"]:
            if src.get("ref"):
                entry.async_on_unload(
                    async_dispatcher_connect(
                        self.hass, SIGNAL + src["ref"], self.refresh_room
                    )
                )
        self.refresh_room()
        entry.async_on_unload(
            async_track_state_change_event(self.hass, ids(c), self.refresh_room)
        )
        entry.async_on_unload(
            async_track_time_interval(
                self.hass, self.refresh_room, timedelta(minutes=1)
            )
        )


class BaseReading(CoordinatorEntity):
    _attr_has_entity_name = True

    def __init__(self, room, entry, key, index=None):
        super().__init__(room)
        from homeassistant.components.binary_sensor import BinarySensorEntity
        from homeassistant.util import slugify

        domain = "binary_sensor" if isinstance(self, BinarySensorEntity) else "sensor"
        suffix = f"_{index}" if index else ""
        self.entity_id = (
            f"{domain}.lueften_{slugify(room.cfg['room'])[:140]}_{key}{suffix}"
        )
        self.key = key
        self.index = index
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_translation_key = key
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=room.cfg["room"],
            manufacturer="Stoßlüften",
        )
        if index:
            spec = room.cfg["sources"][index]
            self._attr_unique_id += "_" + spec.get("uid", str(index))
            self._attr_translation_key = "extra_" + key
            self._attr_translation_placeholders = {"source": spec["name"]}
        if index is not None and room.cfg["profile"] != "compare" and not index:
            self._attr_entity_registry_enabled_default = False

    def reading_value(self):
        data = self.coordinator.data
        if self.index is not None and self.index != 0:
            if len(data["sources"]) <= self.index:
                return None
            data = data["sources"][self.index]
        return data.get(self.key)


class Reading(BaseReading, SensorEntity):
    _attr_has_entity_name = True

    def __init__(self, room, entry, key, unit, index=None):
        super().__init__(room, entry, key, index)
        self._attr_icon = (
            "mdi:thermometer"
            if unit in ("°C", "°C/h")
            else "mdi:window-open-variant"
            if key == "status"
            else "mdi:water-percent"
        )
        if key == "status":
            self._attr_device_class = SensorDeviceClass.ENUM
            self._attr_options = STATES
        else:
            self._attr_native_unit_of_measurement = unit
            self._attr_state_class = SensorStateClass.MEASUREMENT
            self._attr_suggested_display_precision = 1

    @property
    def native_value(self):
        if self.key == "status" and self.coordinator.cfg["profile"] in (
            "monitor",
            "vent",
        ):
            d = self.coordinator.data
            if d.get("reason") in ("lost", "stale"):
                return "outdated"
            if d["status"] == "error":
                return "error"
            if any(
                row.get("issue") in ("old", "aging") for row in d["details"].values()
            ):
                return "outdated"
            return "limited" if d["fault"] else "ok"
        return self.reading_value()

    @property
    def extra_state_attributes(self):
        return self.coordinator.data if self.key == "status" else None


async def async_setup_entry(hass, entry, async_add_entities):
    room = entry.runtime_data
    if room.cfg["profile"] == "reference":
        sensors = []
        for k, u in {
            "temperature": "°C",
            "relative": "%",
            "absolute": "g/m³",
            "dew": "°C",
            "count": None,
            "excluded": None,
            "spread_temperature": "°C",
            "spread_absolute": "g/m³",
            "quality": None,
        }.items():
            item = ReferenceSensor(room, entry, k, u)
            item._attr_entity_registry_enabled_default = k in (
                "temperature",
                "relative",
                "absolute",
            )
            sensors.append(item)
        for i, m in enumerate(room.cfg["members"]):
            if m.get("humidity"):
                sensors.append(StationHumidity(room, entry, m, i))
        async_add_entities(sensors)
        return
    inputs = [
        Reading(room, entry, "temperature", "°C"),
        Reading(room, entry, "relative", "%"),
    ]
    for item, label, dc in zip(
        inputs,
        ("room_temperature", "room_relative"),
        (SensorDeviceClass.TEMPERATURE, SensorDeviceClass.HUMIDITY),
        strict=True,
    ):
        item._attr_translation_key = label
        item._attr_device_class = dc
    if room.cfg["profile"] in ("monitor", "vent"):
        status = Reading(room, entry, "status", None)
        status._attr_translation_key = "climate"
        status._attr_options = ["ok", "limited", "outdated", "error"]
        status._attr_icon = "mdi:home-thermometer-outline"
        async_add_entities(
            inputs
            + [status, Reading(room, entry, "absolute", "g/m³")]
            + [
                Extra(room, entry, k, EXTRAS[k])
                for k in ("dew", "surface80", "temp_rate", "rh_rate", "ah_rate")
            ]
        )
        return
    values = [
        ("status", None),
        ("absolute", "g/m³"),
        ("difference", "g/m³"),
        ("potential", "%"),
    ]
    if room.cfg.get("fire_mode") == "auto":
        values.append(("slope", "°C/h"))
    sensors = inputs + [Reading(room, entry, k, u) for k, u in values]
    for i, _ in enumerate(room.cfg["sources"]):
        for k, u in [
            ("source_absolute", "g/m³"),
            ("source_relative", "%"),
            ("source_temperature", "°C"),
            ("delta_temperature", "°C"),
        ] + (values[2:4] if i else []):
            sensors.append(Reading(room, entry, k, u, i))
    for key, unit in EXTRAS.items():
        if key in ("minutes", "opened_at") and not room.cfg.get("windows"):
            continue
        if key == "co2" and not room.cfg.get("co2"):
            continue
        sensors.append(Extra(room, entry, key, unit))
    async_add_entities(sensors)


EXTRAS = {
    "confirmed": None,
    "reason": None,
    "name": None,
    "best": None,
    "dew": "°C",
    "surface80": "°C",
    "source_dew": "°C",
    "temp_rate": "°C/h",
    "rh_rate": "%/h",
    "ah_rate": "g/m³/h",
    "start": "g/m³",
    "stop": "g/m³",
    "since": "timestamp",
    "last_positive": "timestamp",
    "minutes": "min",
    "opened_at": "timestamp",
    "co2": "ppm",
}


class Extra(Reading):
    def __init__(self, room, entry, key, unit):
        super().__init__(room, entry, key, unit)
        self._attr_entity_registry_enabled_default = False
        if key == "surface80":
            self._attr_device_class = SensorDeviceClass.TEMPERATURE
        if not unit or unit == "timestamp":
            self._attr_native_unit_of_measurement = None
            self._attr_state_class = None
            self._attr_suggested_display_precision = None
            self._attr_icon = "mdi:information-outline"
            if unit == "timestamp":
                self._attr_device_class = SensorDeviceClass.TIMESTAMP
            if key == "confirmed":
                self._attr_device_class = SensorDeviceClass.ENUM
                self._attr_options = STATES

    @property
    def native_value(self):
        value = self.reading_value()
        if value is not None and EXTRAS[self.key] == "timestamp":
            return dt_util.utc_from_timestamp(value)
        return value


class ReferenceSensor(Extra):
    def __init__(self, room, entry, key, unit):
        super().__init__(room, entry, key, unit)
        if key == "quality":
            self._attr_device_class = SensorDeviceClass.ENUM
            self._attr_options = ["ok", "limited", "error"]
        if key == "temperature":
            self._attr_device_class = SensorDeviceClass.TEMPERATURE
        if key == "relative":
            self._attr_device_class = SensorDeviceClass.HUMIDITY

    @property
    def native_value(self):
        return self.reading_value()

    @property
    def extra_state_attributes(self):
        if self.key != "temperature":
            return (
                {"lueften_group_id": self.coordinator.rid, "lueften_metric": self.key}
                if self.key in ("relative", "absolute", "dew")
                else None
            )
        return {**self.coordinator.data, "lueften_reference": self.coordinator.rid}


class StationHumidity(Reading):
    def __init__(self, room, entry, m, i):
        from .reference import tag

        super().__init__(room, entry, "station_absolute", "g/m³")
        self.entity_id += f"_{i + 1}"
        self.slot = i
        self._attr_translation_placeholders = {"tag": tag(room.cfg["members"], i)}
        self._attr_unique_id += "_" + m["temperature"]

    @property
    def native_value(self):
        return self.coordinator.data["stations"][self.slot].get("absolute")

    @property
    def extra_state_attributes(self):
        return {
            "lueften_group_id": self.coordinator.rid,
            "lueften_station": self.coordinator.cfg["members"][self.slot][
                "temperature"
            ],
        }
