"""Short steps for local overrides, shared settings and read-only integrations."""

import voluptuous as vol
from homeassistant.helpers import selector as sel

from . import DOMAIN, backup, entries
from .extras import apply_suggestions, proposals
from .onboarding import markdown, options, same_room
from .settings import (
    BASE,
    GROUPS,
    LISTS,
    RANGES,
    SHARED,
    central,
    effective,
    ids,
    inherited,
    valid,
)

TIMES = {"warn", "strong", "age", "skew", "cross_skew"}


def entity(key, o):
    from .validation import DOMAINS

    domains = DOMAINS
    domain = domains.get(key)
    field = vol.Optional(
        key, description={"suggested_value": o[key]} if o.get(key) else {}
    )
    return {
        field: sel.EntitySelector(
            sel.EntitySelectorConfig(
                **({"domain": domain} if domain else {}), multiple=key in LISTS
            )
        )
    }


def knob(k):
    if k == "priority":
        return sel.SelectSelector(
            sel.SelectSelectorConfig(
                options=["balanced", "dry", "cool"],
                translation_key="priority",
                mode=sel.SelectSelectorMode.DROPDOWN,
            )
        )
    if k not in RANGES:
        return bool
    lo, hi, step = RANGES[k]
    return sel.NumberSelector(
        sel.NumberSelectorConfig(
            min=lo, max=hi, step=step, mode=sel.NumberSelectorMode.BOX
        )
    )


def airing_form(flow, c, step):
    schema = {} if step == "detection" else entity("windows", c)
    if not c.get("windows"):
        schema[vol.Optional("infer", default=c.get("infer", False))] = bool
    schema[vol.Optional("appliances", default=list(c.get("appliances", [])))] = options(
        [
            ("fan", flow.tr("Mechanische Lüftung", "Mechanical ventilation")),
            ("dryer", flow.tr("Luftentfeuchter", "Dehumidifier")),
            ("ac", flow.tr("Klimaanlage", "Air conditioning")),
        ],
        True,
    )
    schema.update(entity("influences", c))
    if step != "detection":
        schema.update(entity("co2", c))
    return flow.form(step, schema)


def airing_data(values):
    data = dict(values)
    if data.get("windows"):
        data.pop("infer", None)
    return {k: v for k, v in data.items() if v}


class Restore:
    async def async_step_restore(self, user_input=None):
        if self.hass.data.get("lueften.restoring") or self.hass.data.get(
            "lueften.saving_defaults"
        ):
            return self.async_abort(reason="areas_changed")
        if DOMAIN not in self.hass.data:
            from homeassistant.setup import async_setup_component

            if not await async_setup_component(self.hass, DOMAIN, {}):
                return self.async_abort(reason="bad_backup")
        if not user_input:
            try:
                names = await self.hass.async_add_executor_job(
                    backup.files, backup.folder(self.hass)
                )
            except OSError:
                return self.async_abort(reason="bad_backup")
            if not names:
                return self.async_abort(reason="no_backup")
            return self.form(
                "restore", {vol.Required("file"): options([(n, n) for n in names])}
            )
        try:
            self.payload = await self.hass.async_add_executor_job(
                backup.read, backup.folder(self.hass), user_input["file"]
            )
            backup.validate(self.hass, self.payload)
        except (
            OSError,
            ValueError,
            TypeError,
            KeyError,
            AttributeError,
            RecursionError,
        ):
            return self.async_abort(reason="bad_backup")
        from .restore import snapshot

        self.snapshot = snapshot(self.hass)
        self.before = [(i, o or d) for i, (_, d, o, _, _) in self.snapshot[0].items()]
        self.plan = []
        known = []
        missing = set()
        for c in self.payload["rooms"]:
            match = [eid for eid, d in self.before if same_room(c, d)]
            if (
                len(match) > 1
                or any(same_room(c, d) for d in known)
                or match
                and match[0] in [x for x, _ in self.plan]
            ):
                return self.async_abort(reason="bad_backup")
            if any(
                (d.get("profile") == "reference") != (c["profile"] == "reference")
                or c["profile"] == "reference"
                and c["rid"] != d["rid"]
                for eid, d in self.before
                if eid in match
            ):
                return self.async_abort(reason="bad_backup")
            known.append(c)
            self.plan.append((match[0] if match else None, c))
            missing.update(x for x in ids(c) if self.hass.states.get(x) is None)
        from .validation import MAX_ROOMS

        touched = {i for i, c in self.plan if i}
        if len(self.before) + len(self.plan) - len(touched) > MAX_ROOMS:
            return self.async_abort(reason="limit_reached")
        if any(
            not valid(effective(self.hass, c, self.payload["defaults"]))
            for i, c in self.before
            if i not in touched
        ):
            return self.async_abort(reason="bad_backup")
        added = [markdown(c["room"]) for eid, c in self.plan if not eid]
        updated = [markdown(c["room"]) for eid, c in self.plan if eid]
        return self.form(
            "restore_confirm",
            {vol.Required("confirm", default=False): bool},
            added=", ".join(added) or "—",
            updated=", ".join(updated) or "—",
            missing=", ".join(sorted(missing)) or "—",
        )

    async def async_step_restore_confirm(self, user_input=None):
        if not user_input or not user_input["confirm"]:
            return self.async_abort(reason="cancel")
        from .restore import restore

        return self.async_abort(reason=await restore(self))


class Settings:
    def tr(self, de, en):
        return de if self.hass.config.language.startswith("de") else en

    async def async_step_init(self, user_input=None):
        self.original_defaults = self.hass.data[DOMAIN]["defaults"]
        self.raw = dict(self.config_entry.options or self.config_entry.data)
        self.old = effective(self.hass, self.raw)
        self.global_mode = False
        profile = self.raw["profile"]
        if profile == "reference":
            opts = ["station_names", "reference", "quality", "spread", "diagnostics"]
            if self.overrides():
                opts.insert(-1, "defaults")
        else:
            opts = ["sensors_menu"]
            if profile == "vent":
                opts.append("ventilation")
            elif profile != "monitor":
                opts.extend(["supply_menu", "climate_menu", "air_menu", "devices"])
            opts.append("local")
        self.supply_only = False
        return self.async_show_menu(step_id="init", menu_options=opts)

    async def async_step_sensors_menu(self, user_input=None):
        opts = [
            "room_edit",
            "co2_only" if self.raw["profile"] in ("monitor", "vent") else "contacts",
            "external_value",
        ]
        if len(self.raw["sources"]) > 1 or self.raw.get("route"):
            opts.append("route_contacts")
        if self.raw["profile"] not in ("monitor", "vent"):
            opts.append("inspect")
        return self.async_show_menu(step_id="sensors_menu", menu_options=opts)

    async def async_step_supply_menu(self, user_input=None):
        self.supply_only = False
        opts = ["supply_edit"]
        if len(self.raw["sources"]) > 1:
            opts.append("routing")
        return self.async_show_menu(step_id="supply_menu", menu_options=opts)

    async def async_step_climate_menu(self, user_input=None):
        c = self.raw
        opts = ["comfort"]
        if c["profile"] not in ("compare", "extract"):
            opts.append("summer")
        if c["profile"] == "living":
            opts.append("fire_mode")
            if c.get("fire_mode") == "auto":
                opts.append("hearth")
        if c["profile"] == "compare":
            opts.append("band_mode")
            if c.get("hysteresis"):
                opts.append("bands")
        return self.async_show_menu(step_id="climate_menu", menu_options=opts)

    async def async_step_air_menu(self, user_input=None):
        from .learning import PROFILES

        opts = ["delay"]
        if self.raw["profile"] in PROFILES:
            opts.insert(0, "detection")
            if self.raw.get("windows") or self.raw.get("infer"):
                opts.append("closing")
            if (
                self.raw.get("windows")
                or self.raw.get("infer")
                or (
                    self.config_entry.state.value == "loaded"
                    and self.config_entry.runtime_data.advice.stats.get("airing")
                )
            ):
                opts.append("reset_airing")
        elif self.raw.get("windows"):
            opts.append("closing")
        return self.async_show_menu(step_id="air_menu", menu_options=opts)

    async def async_step_ventilation(self, user_input=None):
        from .settings import VENT

        error = None
        if user_input is not None:
            c = {k: v for k, v in self.raw.items() if k not in VENT}
            c.update(
                {
                    k: v
                    for k, v in user_input.items()
                    if v or k in ("vent_learn", "vent_default")
                }
            )
            if any(
                bool(c.get(t)) != bool(c.get(h)) or c.get(t) and c[t] == c[h]
                for t, h in (("vent_t", "vent_h"), ("out_t", "out_h"))
            ):
                error = "vent_pair"
            else:
                return self.preview(c)
        schema = {
            vol.Required(
                "vent_default", default=self.raw.get("vent_default", True)
            ): bool,
            vol.Required("vent_learn", default=self.raw.get("vent_learn", True)): bool,
        }
        for key in VENT:
            schema.update(entity(key, self.raw if user_input is None else user_input))
        return self.form("ventilation", schema, error)

    async def async_step_external_value(self, user_input=None):
        if user_input is not None:
            c = dict(self.raw)
            c.pop("absolute", None)
            if user_input.get("absolute"):
                c.update(user_input)
            return self.preview(c)
        return self.form("external_value", entity("absolute", self.raw))

    async def async_step_supply_edit(self, user_input=None):
        self.changes = []
        self.index = 0
        self.cfg = {**self.raw, "sources": []}
        self.supply_only = True
        return await self.async_step_pick()

    async def async_step_fire_mode(self, user_input=None):
        from .config_flow import choice

        if not user_input:
            return self.form(
                "fire_mode",
                {
                    vol.Required(
                        "fire_mode", default=self.old.get("fire_mode", "none")
                    ): choice(["none", "auto", "external"], "fire_mode")
                },
            )
        self.changes = []
        self.cfg = dict(self.raw, **user_input)
        if self.cfg["fire_mode"] != "external":
            self.cfg.pop("signal", None)
        if self.cfg["fire_mode"] == "none":
            return self.preview(self.cfg)
        return await self.async_step_fire()

    async def async_step_export(self, user_input=None):
        if self.hass.data.get("lueften.restoring"):
            return self.async_abort(reason="areas_changed")
        try:
            name = await self.hass.async_add_executor_job(
                backup.save, backup.folder(self.hass), backup.export(self.hass)
            )
        except (OSError, ValueError, TypeError):
            return self.async_abort(reason="write_error")
        return self.async_abort(reason="saved", description_placeholders={"file": name})

    async def async_step_copy_room(self, user_input=None):
        others = {
            e.entry_id: e.options or e.data
            for e in self.others()
            if (e.options or e.data)["profile"] == self.old["profile"]
        }
        if not others:
            return self.async_abort(reason="no_copy")
        if user_input:
            source = effective(self.hass, others[user_input["copy"]])
            return self.preview(
                {
                    **self.raw,
                    **{k: source[k] for k in BASE},
                    "inherit": sorted(inherited(source)),
                }
            )
        return self.form(
            "copy_room",
            {
                vol.Required("copy"): options(
                    [(k, v["room"]) for k, v in others.items()]
                )
            },
        )

    async def async_step_local(self, user_input=None):
        self.global_mode = False
        opts = ["quality"]
        if any(src.get("second_t") for src in self.raw["sources"]):
            opts.append("spread")
        if self.overrides():
            opts.append("defaults")
        if self.raw["profile"] not in ("monitor", "vent") and any(
            (e.options or e.data)["profile"] == self.raw["profile"]
            for e in self.others()
        ):
            opts.append("copy_room")
        opts.append("diagnostics")
        return self.async_show_menu(step_id="local", menu_options=opts)

    def topics(self):
        if self.raw["profile"] in ("monitor", "vent"):
            return ["quality"]
        return [
            k
            for k in GROUPS
            if (k != "bands" or self.raw["profile"] == "compare")
            and (k != "hearth" or self.raw.get("fire_mode") == "auto")
            and (k != "summer" or self.raw["profile"] not in ("compare", "extract"))
        ]

    async def async_step_shared(self, user_input=None):
        self.global_mode = True
        return self.async_show_menu(
            step_id="shared",
            menu_options=[
                x
                for x in ("comfort", "summer", "bands", "hearth")
                if x in self.topics()
                or x == "hearth"
                and self.raw["profile"] == "living"
            ],
            description_placeholders={
                "profile": self.tr(
                    {
                        "monitor": "Nur Raumklima",
                        "vent": "Lüftungsüberwachung",
                        "living": "Komfortlüftung",
                        "pantry": "Sommerkühlung",
                        "utility": "Trocknung",
                        "compare": "Vergleich",
                        "extract": "Abluft",
                    }[self.old["profile"]],
                    self.old["profile"],
                )
            },
        )

    def overrides(self):
        profile = self.raw["profile"]
        groups = ["quality"]
        if profile == "reference" or any(
            src.get("second_t") for src in self.raw["sources"]
        ):
            groups.append("spread")
        if profile not in ("monitor", "vent", "reference"):
            groups += ["comfort", "delay"]
            if self.raw.get("windows") or self.raw.get("infer"):
                groups.append("closing")
            if self.raw.get("fire_mode") == "auto":
                groups.append("hearth")
            if profile == "compare" and self.raw.get("hysteresis"):
                groups.append("bands")
            if profile not in ("compare", "extract"):
                groups.append("summer")
        return {
            key: g
            for g in groups
            for key in self.fields(g)
            if key not in inherited(self.raw)
        }

    def fields(self, group):
        keys = GROUPS[group]
        if (
            not self.global_mode
            and group == "bands"
            and (self.raw.get("demand_id") or self.raw.get("stop_sensor"))
        ):
            keys = {k: v for k, v in keys.items() if k != "need_stop"}
        if not self.global_mode and group == "summer" and not self.raw.get("co2"):
            keys = {k: v for k, v in keys.items() if k != "ppm"}
        if group == "comfort" and self.old["profile"] != "living":
            keys = {k: v for k, v in keys.items() if k != "protect"}
        if group == "quality" and self.raw["profile"] in (
            "monitor",
            "vent",
            "reference",
        ):
            keys = {k: v for k, v in keys.items() if k != "cross_skew"}
        return keys

    async def async_step_defaults(self, user_input=None):
        from .field_names import field_name

        keys = self.overrides()
        base = central(self.hass, self.old["profile"])

        def label(k):
            name = field_name(keys[k], k, self.hass.config.language)

            def fmt(v):
                if type(v) == bool:
                    return self.tr("Ja", "Yes") if v else self.tr("Nein", "No")
                if k in TIMES:
                    return f"{int(v) // 60} h {int(v) % 60} min"
                if type(v) == str:
                    return {
                        "balanced": self.tr("Ausgewogen", "Balanced"),
                        "cool": self.tr("Kühlen", "Cooling"),
                        "dry": self.tr("Trocknen", "Drying"),
                    }.get(v, v)
                return self.tr(f"{v:g}".replace(".", ","), f"{v:g}")

            if self.old[k] == base[k]:
                return f"{name} · {fmt(base[k])} " + self.tr(
                    "(wie Vorgabe)", "(same as default)"
                )
            return f"{name} · {fmt(self.old[k])} → {fmt(base[k])}"

        err = None
        if user_input is not None:
            selected = list(keys) if user_input["all"] else user_input.get("values", [])
            if not selected:
                return self.async_abort(reason="cancel")
            cfg = {
                **self.raw,
                **{k: base[k] for k in selected},
                "inherit": sorted(inherited(self.raw) | set(selected)),
            }
            if valid(effective(self.hass, cfg)):
                result = self.preview(cfg)
                result["description_placeholders"]["summary"] += "\n\n" + "\n\n".join(
                    markdown(label(k)) for k in selected
                )
                return result
            err = "conflict"
        return self.form(
            "defaults",
            {
                vol.Required("all", default=False): bool,
                vol.Optional("values", default=[]): options(
                    [(k, label(k)) for k in keys], True
                ),
            },
            err,
            room=markdown(self.raw["room"]),
        )

    async def async_step_spread(self, user_input=None):
        return await self.tune("spread", user_input)

    async def async_step_trends(self, user_input=None):
        return await self.tune("trends", user_input)

    async def tune(self, group, data):
        keys = self.fields(group)
        base = central(self.hass, self.old["profile"])
        uniform = self.global_mode and group in SHARED
        if uniform:
            base = {**BASE, **self.original_defaults.get("_global", {})}
        values = base if self.global_mode else self.old
        err = None
        local_limits = group == "comfort" and not self.global_mode
        own = set(keys) - inherited(self.raw) if local_limits else set()
        if data:
            data = dict(data)
            reset = set(data.pop("reset_fields", [])) & own
            if local_limits:
                data = {k.removeprefix("own_"): v for k, v in data.items()}
                data.update({k: base[k] for k in reset})
            for key in TIMES.intersection(data):
                value = data[key]
                minutes = (
                    value.get("hours", 0) * 60
                    + value.get("minutes", 0)
                    + value.get("days", 0) * 1440
                )
                if (
                    value.get("seconds")
                    or value.get("milliseconds")
                    or minutes % 1
                    or not 1 <= minutes <= 1440
                ):
                    err = "duration"
                    break
                data[key] = int(minutes)
            if not err:
                if self.global_mode:
                    p = "_global" if uniform else self.old["profile"]
                    shared = {
                        **self.original_defaults,
                        p: {**self.original_defaults.get(p, {}), **data},
                    }
                    if valid(dict(base, **data, profile=self.old["profile"])):
                        return self.global_preview(shared, group)
                else:
                    changed = {k for k in keys if data[k] != values[k]}
                    result = {
                        **self.raw,
                        **data,
                        "inherit": sorted((inherited(self.raw) - changed) | reset),
                    }
                    if valid(effective(self.hass, result)):
                        return self.preview(result)
                err = "timing" if group == "quality" else "conflict"
        schema = {}
        for k in keys:
            v = values[k]
            if k in TIMES:
                schema[
                    vol.Required(
                        k,
                        default={
                            "hours": int(v) // 60,
                            "minutes": int(v) % 60,
                            "seconds": 0,
                        },
                    )
                ] = sel.DurationSelector(
                    sel.DurationSelectorConfig(allow_negative=False, enable_day=False)
                )
            else:
                field = "own_" + k if k in own else k
                schema[vol.Required(field, default=v)] = knob(k)
        if own:
            from .field_names import field_name

            def describe(key):
                val = base[key]
                text = (
                    (self.tr("Ja", "Yes") if val else self.tr("Nein", "No"))
                    if isinstance(val, bool)
                    else self.tr(f"{val:g}".replace(".", ","), f"{val:g}")
                )
                return field_name(group, key, self.hass.config.language) + " · " + text

            schema[vol.Optional("reset_fields", default=[])] = options(
                [(k, describe(k)) for k in keys if k in own], True
            )
        if self.global_mode:
            scope = (
                self.tr("Allgemeine Vorgaben", "Shared defaults")
                if uniform
                else self.tr(
                    "Vorgaben für diese Bewertungsmethode", "Defaults for this method"
                )
            )
        else:
            scope = markdown(self.raw["room"])
        return self.form(group, schema, err, scope=scope)

    async def async_step_reset_airing(self, user_input=None):
        if user_input is None:
            return self.form(
                "reset_airing", {vol.Required("confirm", default=False): bool}
            )
        if not user_input["confirm"]:
            return self.async_abort(reason="cancel")
        entry = self.config_entry
        if (
            entry.state.value != "loaded"
            or self.raw != dict(entry.options or entry.data)
            or self.hass.data.get("lueften.restoring")
        ):
            return self.async_abort(reason="areas_changed")
        from .learning import Observer

        room = entry.runtime_data
        room.advice.stats.pop("airing", None)
        room.observer = Observer()
        room.refresh_room()
        await room.statistics.async_save(room.advice.stats)
        return self.async_abort(reason="airing_reset")

    async def async_step_co2_only(self, user_input=None):
        return self.connect_form("co2_only", ["co2"], user_input)

    async def async_step_contacts(self, user_input=None):
        keys = ["co2"]
        if self.raw["profile"] not in ("monitor", "vent"):
            keys.append("windows")
        return self.connect_form("contacts", keys, user_input)

    async def async_step_route_contacts(self, user_input=None):
        return self.connect_form("route_contacts", ["route"], user_input)

    async def async_step_routing(self, user_input=None):
        c = self.raw
        names = [s["name"] for s in c["sources"][1:]]
        schema = {
            vol.Required("alternate", default=c.get("alternate", names[0])): options(
                [(n, n) for n in names]
            ),
            vol.Required(
                "use_route", default=c.get("use_route", bool(c.get("route")))
            ): bool,
        }
        if user_input is not None:
            result = {**c, **user_input}
            if result["use_route"] and not c.get("route"):
                return self.form("routing", schema, "route")
            return self.preview(result)
        return self.form("routing", schema)

    async def async_step_band_mode(self, user_input=None):
        if user_input is not None:
            return self.preview({**self.raw, **user_input})
        return self.form(
            "band_mode",
            {
                vol.Required(
                    "hysteresis", default=self.raw.get("hysteresis", False)
                ): bool
            },
        )

    async def async_step_detection(self, user_input=None):
        if user_input is not None:
            result = {
                k: v
                for k, v in self.raw.items()
                if k not in ("infer", "appliances", "influences")
            }
            return self.preview(result | airing_data(user_input))
        return airing_form(self, self.raw, "detection")

    async def async_step_devices(self, user_input=None):
        return self.async_show_menu(
            step_id="devices",
            menu_options=[
                "fan_setup",
                "dryer_setup",
                "demand_menu",
                "automation_setup",
            ],
        )

    async def async_step_fan_setup(self, user_input=None):
        return self.appliance("fan", user_input)

    async def async_step_dryer_setup(self, user_input=None):
        return self.appliance("dryer", user_input)

    def appliance(self, key, data):
        from .validation import sensor

        activity = key + "_activity"
        watts = key + "_watts"
        fields = [key, activity, watts]
        current = self.raw
        schema = entity(key, current) | entity(activity, current)
        error = None
        if key == "dryer":
            fields += ["location", "location_value"]
            schema.update(entity("location", current))
            schema[
                vol.Optional(
                    "location_value",
                    description={"suggested_value": current.get("location_value", "")},
                )
            ] = str
        if data is not None:
            data = {
                k: v.strip() if isinstance(v, str) else v for k, v in data.items() if v
            }
            if not data.get(activity, "").startswith("sensor."):
                data.pop(watts, None)
            if data.get("location_value") and not (data.get(key) or data.get(activity)):
                error = "position"
            if data.get("location_value"):
                from .equipment import live

                st = live(self.hass, data.get("location"))
                if (
                    not data.get("location")
                    or len(data["location_value"]) > 255
                    or (
                        st
                        and st.attributes.get("options")
                        and data["location_value"] not in st.attributes["options"]
                    )
                ):
                    error = "position"
            try:
                for k in (key, activity, "location"):
                    if data.get(k):
                        sensor(self.hass, k, data[k])
            except ValueError:
                error = "device_input"
            if not error:
                return self.preview(
                    {k: v for k, v in current.items() if k not in fields} | data
                )
        schema[vol.Optional(watts, default=current.get(watts, 5))] = sel.NumberSelector(
            sel.NumberSelectorConfig(
                min=0.1, max=10000, step=0.1, mode=sel.NumberSelectorMode.BOX
            )
        )
        return self.form(key + "_setup", schema, error)

    async def async_step_automation_setup(self, user_input=None):
        return self.connect_form(
            "automation_setup",
            ["automation", "wait_reason", "locked", "priority_until"],
            user_input,
        )

    async def async_step_demand_menu(self, user_input=None):
        c = self.raw
        mode = (
            "native"
            if c.get("demand_id")
            else "external"
            if c.get("need") or c.get("stop_sensor")
            else "off"
        )
        if user_input is None:
            return self.form(
                "demand_menu",
                {
                    vol.Required("mode", default=mode): options(
                        [
                            ("off", self.tr("Aus", "Off")),
                            (
                                "native",
                                self.tr(
                                    "Von Stoßlüften berechnen lassen",
                                    "Calculate in Stoßlüften",
                                ),
                            ),
                            (
                                "external",
                                self.tr(
                                    "Vorhandenen Bedarf übernehmen",
                                    "Use existing demand",
                                ),
                            ),
                        ]
                    )
                },
            )
        if user_input["mode"] == "native":
            return await self.async_step_demand_native()
        if user_input["mode"] == "external":
            return await self.async_step_demand_external()
        return self.preview(self.without_demand())

    def without_demand(self):
        from .equipment import DEMAND

        return {k: v for k, v in self.raw.items() if k not in DEMAND}

    async def async_step_demand_external(self, user_input=None):
        from .validation import sensor

        error = None
        if user_input is not None:
            try:
                if not user_input.get("need"):
                    raise ValueError
                for k, v in user_input.items():
                    sensor(self.hass, k, v)
                return self.preview(self.without_demand() | user_input)
            except ValueError:
                error = "device_input"
        return self.form(
            "demand_external",
            entity("need", self.raw) | entity("stop_sensor", self.raw),
            error,
        )

    async def async_step_demand_native(self, user_input=None):
        from uuid import uuid4

        from .equipment import signal, validate_device
        from .validation import sensor

        c = self.raw
        error = None
        if user_input is not None:
            proposal = self.without_demand() | dict(
                user_input, demand_id=c.get("demand_id") or uuid4().hex
            )
            self.seed_entity = proposal.pop("need", None)
            try:
                validate_device(proposal)
                for k in ("need", "stop_sensor", "start_sensor"):
                    if user_input.get(k):
                        sensor(self.hass, k, user_input[k])
                if self.seed_entity and signal(self.hass, self.seed_entity) is None:
                    error = "seed_missing"
                else:
                    return self.preview(proposal)
            except ValueError as exc:
                error = "pair" if str(exc) == "pair" else "device_input"
        values = c if user_input is None else user_input
        schema = {}
        for k in ("demand_start", "demand_stop"):
            schema[
                vol.Required(k, **({"default": values[k]} if k in values else {}))
            ] = sel.NumberSelector(
                sel.NumberSelectorConfig(
                    min=40, max=70, step=1, mode=sel.NumberSelectorMode.BOX
                )
            )
        if not c.get("demand_id"):
            schema.update(entity("need", values))
        for k in ("start_sensor", "stop_sensor"):
            schema.update(
                entity(
                    k, values if user_input is not None or c.get("start_sensor") else {}
                )
            )
        return self.form("demand_native", schema, error)

    def connect_form(self, step, keys, user_input):
        c = self.raw
        err = None
        if user_input is not None:
            result = {k: v for k, v in c.items() if k not in keys}
            result.update(user_input)
            if step == "contacts" and result.get("windows"):
                result.pop("infer", None)
            if step == "route_contacts":
                if result.get("route"):
                    result.setdefault("alternate", c["sources"][1]["name"])
                    result.setdefault("use_route", bool(c.get("route")))
                else:
                    result.pop("alternate", None)
                    result.pop("use_route", None)
            return self.preview(result)
        schema = {}
        for k in keys:
            schema.update(entity(k, c))
        return self.form(step, schema, err)

    async def async_step_inspect(self, user_input=None):
        from .discovery import scan

        c = self.raw
        if user_input is None:
            self.suggestions = proposals(self.hass, c)
        if user_input:
            result = apply_suggestions(c, self.suggestions, user_input.get("adopt", []))
            if result is not None:
                if user_input.get("forget"):
                    result["ignore"] = []
                elif user_input.get("ignore"):
                    result["ignore"] = sorted(
                        set(c.get("ignore", []))
                        | (self.suggestions.keys() - set(user_input.get("adopt", [])))
                    )
                if user_input.get("forget"):
                    result["hidden_rooms"] = []
                elif user_input.get("hide_rooms"):
                    result["hidden_rooms"] = sorted(
                        set(c.get("hidden_rooms", [])) | set(user_input["hide_rooms"])
                    )
                return self.preview(result)
        found, _ = scan(self.hass)
        missing = [
            x
            for x in ids(c)
            if (s := self.hass.states.get(x)) is None
            or s.state in ("unavailable", "unknown")
        ]
        schema = {}
        if self.suggestions:
            schema[vol.Optional("adopt", default=[])] = options(
                [(k, f"{v} · {k}") for k, v in self.suggestions.items()], True
            )
        if found:
            schema[vol.Optional("hide_rooms", default=[])] = options(
                [(k, v.name) for k, v in found.items()], True
            )
        schema[vol.Required("ignore", default=False)] = bool
        schema[vol.Required("forget", default=False)] = bool
        return self.form(
            "inspect",
            schema,
            "conflict" if user_input else None,
            missing=", ".join(missing) or "—",
            rooms=", ".join(markdown(r.name) for r in found.values()) or "—",
        )

    def preview(self, c, shared=None):
        if c.get("influences"):
            owned = {
                c.get(key) for key in ("fan", "dryer", "fan_activity", "dryer_activity")
            }
            c = dict(c, influences=[v for v in c["influences"] if v not in owned])
        self.proposed = c
        self.shared_edit = shared
        results = []
        for e in entries(self.hass):
            if e.entry_id != self.config_entry.entry_id and (
                shared is None or (e.options or e.data)["profile"] != c["profile"]
            ):
                continue
            if e.state.value != "loaded":
                continue
            cfg = effective(
                self.hass,
                c if e == self.config_entry else (e.options or e.data),
                shared,
            )
            room = e.runtime_data
            projected = room.preview(cfg)
            if cfg["profile"] == "reference":
                from .reference import tag

                labels = {
                    "ok": self.tr("verfügbar", "available"),
                    "limited": self.tr("eingeschränkt", "limited"),
                    "error": self.tr("nicht verfügbar", "unavailable"),
                }
                results.append(
                    markdown(cfg["room"])
                    + " · "
                    + labels[room.data["quality"]]
                    + " → "
                    + labels[projected["quality"]]
                )
                before = room.cfg["members"]
                after = cfg["members"]
                if [m["temperature"] for m in before] == [
                    m["temperature"] for m in after
                ]:
                    for i in range(len(after)):
                        if tag(before, i) != tag(after, i):
                            results.append(
                                markdown(tag(before, i))
                                + " → "
                                + markdown(tag(after, i))
                            )
                continue
            names = {
                "monitor": "Nur Raumklima",
                "short": "Kurz lüften",
                "air": "Lüften",
                "no": "Nicht lüften",
                "error": "Messwerte prüfen",
                "compare": "Vergleich",
                "optional": "Optional",
                "extract": "Abluft",
                "avoid": "Keine Abluft",
                "unneeded": "Kein Bedarf",
            }

            if cfg["profile"] == "vent":
                results.append(
                    markdown(cfg["room"])
                    + " · "
                    + self.tr("Lüftung überwachen", "Monitor ventilation")
                    + " · "
                    + self.tr("Lernen", "Learning")
                    + " "
                    + self.tr("an", "on")
                    if cfg.get("vent_learn", True)
                    else markdown(cfg["room"])
                    + " · "
                    + self.tr("Lernen aus", "Learning off")
                )
                continue

            def label(x, names=names):
                return self.tr(names.get(x, x), x)

            results.append(
                f"**{markdown(cfg['room'])}** · {label(room.data['status'])} → {label(projected['status'])}"
            )
        return self.form(
            "confirm",
            {vol.Required("confirm", default=False): bool},
            summary="\n\n".join(results),
        )

    async def async_step_confirm(self, user_input=None):
        if self.hass.data.get("lueften.restoring") or self.hass.data.get(
            "lueften.saving_defaults"
        ):
            return self.async_abort(reason="areas_changed")
        if not user_input or not user_input["confirm"]:
            return self.async_abort(reason="cancel")
        if self.original_defaults != self.hass.data[DOMAIN][
            "defaults"
        ] or self.raw != dict(self.config_entry.options or self.config_entry.data):
            return self.async_abort(reason="areas_changed")
        if self.shared_edit is not None:
            if self.hass.data[DOMAIN]["defaults"] != self.original_defaults:
                return self.async_abort(reason="areas_changed")
            if not all(
                valid(effective(self.hass, e.options or e.data, self.shared_edit))
                for e in entries(self.hass)
            ):
                return self.async_abort(reason="areas_changed")
            await backup.set_defaults(self.hass, self.shared_edit)
            return self.async_abort(reason="applied")
        if (
            self.proposed.get("demand_id")
            and not self.raw.get("demand_id")
            and getattr(self, "seed_entity", None)
        ):
            from .equipment import signal

            seed = signal(self.hass, self.seed_entity)
            if seed is None or self.config_entry.state.value != "loaded":
                return self.async_abort(reason="seed_missing")
            runtime = self.config_entry.runtime_data
            runtime.advice.stats["humidity_demand"] = {
                "id": self.proposed["demand_id"],
                "on": seed,
            }
        if self.proposed["room"] != self.raw["room"]:
            self.hass.config_entries.async_update_entry(
                self.config_entry, title=self.proposed["room"]
            )
        return self.async_create_entry(title="", data=self.proposed)

    async def async_step_comfort(self, user_input=None):
        return await self.tune("comfort", user_input)

    async def async_step_summer(self, user_input=None):
        return await self.tune("summer", user_input)

    async def async_step_delay(self, user_input=None):
        return await self.tune("delay", user_input)

    async def async_step_quality(self, user_input=None):
        return await self.tune("quality", user_input)

    async def async_step_closing(self, user_input=None):
        return await self.tune("closing", user_input)

    async def async_step_bands(self, user_input=None):
        return await self.tune("bands", user_input)

    async def async_step_hearth(self, user_input=None):
        return await self.tune("hearth", user_input)
