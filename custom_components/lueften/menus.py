"""Short steps for local overrides, shared settings and read-only integrations."""

import voluptuous as vol
from homeassistant.helpers import selector as sel

from . import DOMAIN, backup, entries
from .extras import apply_suggestions, proposals
from .onboarding import markdown, options, same_room
from .settings import (
    BASE,
    EXT,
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
    schema = entity("windows", c)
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
        elif profile in ("monitor", "vent"):
            opts = ["room_edit", "contacts", "local"]
            if profile == "vent":
                opts.insert(1, "ventilation")
        else:
            opts = [
                "room_edit",
                "supply_edit",
                "comfort",
                "connect",
                "local",
            ]
        return self.async_show_menu(step_id="init", menu_options=opts)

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
        opts = ["quality", "external_value"]
        from .learning import PROFILES

        if self.raw["profile"] in PROFILES:
            opts.append("reset_airing")
        if self.overrides():
            opts.insert(0, "defaults")
        if self.raw["profile"] not in ("monitor", "vent"):
            opts += ["delay"]
            if any(src.get("second_t") for src in self.raw["sources"]):
                opts.append("spread")
            if self.raw.get("windows") or self.raw.get("infer"):
                opts += ["closing"]
            if self.raw.get("hysteresis") and self.raw["profile"] == "compare":
                opts += ["bands"]
            if self.raw.get("fire_mode") == "auto":
                opts += ["hearth"]
            if any(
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

    async def async_step_connect(self, user_input=None):
        p = self.raw["profile"]
        opts = ["contacts", "devices", "inspect"]
        if len(self.raw["sources"]) > 1 or p == "compare":
            opts.insert(1, "routing")
        if p == "living":
            opts.insert(1, "fire_mode")
        if p not in ("compare", "extract"):
            opts.insert(1, "summer")
        return self.async_show_menu(step_id="connect", menu_options=opts)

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

    async def async_step_contacts(self, user_input=None):
        from .learning import PROFILES

        if self.raw["profile"] in PROFILES:
            if user_input is None:
                return airing_form(self, self.raw, "contacts")
            data = {
                k: v
                for k, v in self.raw.items()
                if k not in ("windows", "infer", "appliances", "influences", "co2")
            }
            return self.preview(data | airing_data(user_input))
        return self.connect_form(
            "contacts",
            ("co2",)
            if self.raw["profile"] in ("monitor", "vent")
            else ("windows", "co2"),
            user_input,
        )

    async def async_step_routing(self, user_input=None):
        return self.connect_form(
            "routing", ("route", "alternate", "hysteresis"), user_input
        )

    async def async_step_devices(self, user_input=None):
        return self.connect_form(
            "devices", tuple(k for k in EXT if k != "co2"), user_input
        )

    def connect_form(self, step, keys, user_input):
        c = self.raw
        err = None
        if user_input is not None:
            result = {k: v for k, v in c.items() if k not in keys}
            result.update(user_input)
            if result.get("route") and not result.get("alternate"):
                err = "route"
            else:
                return self.preview(result)
        schema = {}
        for k in keys:
            if k not in ("hysteresis", "alternate"):
                schema.update(entity(k, c))
        if step == "routing":
            if len(c["sources"]) > 1:
                names = [s["name"] for s in c["sources"][1:]]
                schema[
                    vol.Required(
                        "alternate",
                        default=c.get("alternate")
                        if c.get("alternate") in names
                        else names[0],
                    )
                ] = options([(n, n) for n in names])
            if c["profile"] == "compare":
                schema[
                    vol.Required("hysteresis", default=c.get("hysteresis", False))
                ] = bool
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
