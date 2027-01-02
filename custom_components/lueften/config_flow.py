"""Room setup and editing share the same forms."""

from uuid import uuid4

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import selector as sel

from . import DOMAIN
from . import entries as lueften_entries
from .admin import Diagnosis, General
from .discovery import outdoor
from .display import reading as display_reading
from .engine import DEFAULTS, FIRE, LIMITS
from .learning import PROFILES
from .menus import Restore, Settings, airing_data, airing_form
from .onboarding import Onboarding
from .settings import BASE, central, effective, inherited

SENSOR = sel.EntitySelector(sel.EntitySelectorConfig(domain="sensor"))
SIGNAL = sel.EntitySelector(
    sel.EntitySelectorConfig(
        domain=["timer", "binary_sensor", "switch", "input_boolean", "sensor"]
    )
)


def choice(values, key):
    return sel.SelectSelector(
        sel.SelectSelectorConfig(
            options=list(values),
            translation_key=key,
            mode=sel.SelectSelectorMode.DROPDOWN,
        )
    )


def field(key, old, default=None, optional=False):
    if optional:
        hint = {"suggested_value": old[key]} if old.get(key) else {}
        return vol.Optional(key, description=hint)
    value = old.get(key, default)
    return vol.Required(key, default=value) if value is not None else vol.Required(key)


def box(low, high, step, unit):
    return sel.NumberSelector(
        sel.NumberSelectorConfig(
            min=low,
            max=high,
            mode=sel.NumberSelectorMode.BOX,
            step=step,
            unit_of_measurement=unit,
        )
    )


def source_data(spec):
    return {k: v for k, v in spec.items() if k != "uid"}


def current(hass, c):
    def reading(k, unit):
        state = hass.states.get(c[k])
        try:
            v = float(state.state)
            if unit == "°C" and state.attributes.get("unit_of_measurement") == "°F":
                v = (v - 32) / 1.8
            return f"{display_reading(hass, v)} {unit}"
        except (ValueError, TypeError, AttributeError):
            return "—"

    return {"actual": reading("temperature", "°C") + " · " + reading("humidity", "%")}


from .ref_flow import ReferenceForms
from .reference import catalog


class Forms(ReferenceForms):
    editing = False

    def form(self, step, schema, error=None, **info):
        if step in ("source", "pick"):
            info["guide"] = self.tr(
                *{
                    "living": (
                        "Stoßlüften berücksichtigt trockene Raumluft, Temperatur und auf Wunsch einen Kamin.",
                        "Accounts for dry air, temperature and an optional fireplace.",
                    ),
                    "pantry": (
                        "Für kühle Räume wie beispielsweise eine Speisekammer prüft Stoßlüften auch, ob die Zuluft den Raum kühlen kann.",
                        "For cool rooms such as a pantry, Stoßlüften checks whether incoming air can cool the room.",
                    ),
                    "utility": (
                        "Hier steht der Feuchteabbau im Vordergrund. Wähle die tatsächlich einströmende Luft.",
                        "Drying takes priority. Select the actual incoming air.",
                    ),
                    "compare": (
                        "Stoßlüften vergleicht die Messwerte ohne Lüftungsempfehlung. Wähle den Vergleichsort.",
                        "Compare readings without a ventilation recommendation. Select the other location.",
                    ),
                    "extract": (
                        "Wähle den Raum, aus dem beim Absaugen Luft nachströmt.",
                        "Choose the room that supplies air during extraction.",
                    ),
                }[self.cfg["profile"]]
            )
        if step == "contacts":
            p = self.raw["profile"]
            if p in PROFILES:
                info["guide"] = self.tr(
                    "Kontakte haben Vorrang. Nur mit Kontakt lässt sich die Dauer lernen. Aktiviere dafür „Lüftungserfolg erfassen“.",
                    "Contacts take priority. Learning duration requires a contact and session recording.",
                )
            elif p in ("monitor", "vent"):
                info["guide"] = self.tr(
                    "Optional für die Anzeige im Raum.",
                    "Optional for display in this room.",
                )
            else:
                info["guide"] = self.tr(
                    "Optionale Messwerte und Fensterkontakte. Für diese Methode wird keine Dauer geschätzt.",
                    "Optional readings and window contacts. This method has no duration estimate.",
                )
        if step in ("pick", "source", "use_ref"):
            info["role"] = (
                self.tr("Hauptzuluft", "Main supply")
                if not self.index
                else self.tr("Vergleichsquelle", "Comparison source")
            )
            if self.index and step != "use_ref":
                info["guide"] = self.tr(
                    "Diese Quelle wird getrennt mit dem Raum verglichen. Sie bestimmt die Empfehlung nur bei einem eingerichteten Quellenwechsel.",
                    "This source is compared separately. It only controls advice if switching is configured.",
                )
        return self.async_show_form(
            step_id=step,
            description_placeholders=info,
            data_schema=vol.Schema(schema),
            errors={"base": error} if error else {},
        )

    async def room(self, data, step):
        self.old = (
            (self.config_entry.options or self.config_entry.data)
            if self.editing
            else {}
        )
        if self.editing:
            self.old = effective(self.hass, self.old)
        error = None
        if data is not None:
            data["room"] = data["room"].strip()
            if not data["room"] or data["temperature"] == data["humidity"]:
                error = "invalid"
            elif any(
                (e.options or e.data)["room"].casefold() == data["room"].casefold()
                for e in lueften_entries(self.hass)
                if not self.editing or e.entry_id != self.config_entry.entry_id
            ):
                error = "duplicate"
            else:
                if self.old.get("absolute"):
                    data["absolute"] = self.old["absolute"]
                if self.editing and self.old["profile"] == data["profile"]:
                    return self.preview({**self.raw, **data})
                setup = data.pop("setup_airing", False)
                self.cfg = dict(data, sources=[])
                if self.old.get("area_id"):
                    self.cfg["area_id"] = self.old["area_id"]
                self.changes = []
                self.index = 0
                if self.cfg["profile"] in ("monitor", "vent"):
                    self.cfg.update(
                        {
                            k: v
                            for k, v in central(self.hass, self.cfg["profile"]).items()
                            if k in LIMITS
                        }
                    )
                    return self.finish()
                if setup and self.cfg["profile"] in PROFILES:
                    return await self.async_step_airing()
                return await self.async_step_pick()
        o = self.old
        return self.form(
            step,
            {
                field("room", o): str,
                field("profile", o, "living"): choice(DEFAULTS, "profile"),
                field("temperature", o): SENSOR,
                field("humidity", o): SENSOR,
                **(
                    {vol.Optional("setup_airing", default=False): bool}
                    if not self.editing
                    else {}
                ),
            },
            error,
        )

    def others(self):
        return [
            e
            for e in lueften_entries(self.hass)
            if not self.editing or e.entry_id != self.config_entry.entry_id
        ]

    async def async_step_pick(self, user_input=None):
        from .validation import MAX_SOURCES

        if len(self.cfg["sources"]) >= MAX_SOURCES:
            return self.async_abort(reason="limit_reached")
        sources = self.old.get("sources", [])
        if user_input is None:
            self.previous = sources[self.index] if self.index < len(sources) else {}
            self.catalog = {}
            options = []
            if self.previous:
                self.catalog["keep"] = source_data(self.previous)
                options.append({"value": "keep", "label": "✓ " + self.previous["name"]})
            for src in catalog(self.hass):
                if src not in self.catalog.values() and not any(
                    x.get("ref") == src["ref"] for x in self.cfg["sources"]
                ):
                    key = "ref:" + src["ref"]
                    self.catalog[key] = src
                    options.append({"value": key, "label": "☁ " + src["name"]})
            for entry in self.others():
                cfg = entry.options or entry.data
                for src in cfg["sources"]:
                    if src.get("ref"):
                        continue
                    item = source_data(src)
                    if item in self.catalog.values() or any(
                        x["name"].casefold() == item["name"].casefold()
                        for x in self.cfg["sources"]
                    ):
                        continue
                    key = str(len(self.catalog))
                    self.catalog[key] = item
                    options.append(
                        {"value": key, "label": item["name"] + " · " + cfg["room"]}
                    )
            if self.index:
                for entry in self.others():
                    c = entry.options or entry.data
                    if c.get("profile") == "reference" or c.get(
                        "temperature"
                    ) == self.cfg.get("temperature"):
                        continue
                    item = {
                        k: c[k]
                        for k in ("temperature", "humidity", "absolute")
                        if c.get(k)
                    }
                    item["name"] = c["room"]
                    if item in self.catalog.values() or any(
                        x["name"].casefold() == item["name"].casefold()
                        for x in self.cfg["sources"]
                    ):
                        continue
                    key = "room:" + entry.entry_id
                    self.catalog[key] = item
                    options.append(
                        {
                            "value": key,
                            "label": self.tr("Raum · ", "Room · ") + c["room"],
                        }
                    )
            if options:
                de = self.hass.config.language.startswith("de")
                options.append(
                    {"value": "new", "label": "Neue Quelle" if de else "New source"}
                )
                default = (
                    next(
                        (
                            x["value"]
                            for x in options
                            if x["value"].startswith("ref:")
                            or x["label"]
                            .lower()
                            .startswith(("außen", "aussen", "outdoor", "outside"))
                        ),
                        options[0]["value"],
                    )
                    if not self.previous and not self.index
                    else options[0]["value"]
                )
                selected_ref = "ref:" + self.hass.data.get(DOMAIN, {}).get(
                    "defaults", {}
                ).get("_preferred", "")
                if (
                    not self.previous
                    and not self.index
                    and selected_ref in self.catalog
                ):
                    default = selected_ref
                return self.form(
                    "pick",
                    {
                        vol.Required("choice", default=default): sel.SelectSelector(
                            sel.SelectSelectorConfig(
                                options=options, mode=sel.SelectSelectorMode.DROPDOWN
                            )
                        )
                    },
                    position=str(self.index + 1),
                )
        self.selected = self.catalog.get((user_input or {}).get("choice"), {})
        if self.selected.get("ref"):
            return await self.async_step_use_ref()
        self.matches = (
            []
            if self.editing
            else [
                e
                for e in self.others()
                if any(
                    source_data(x) == self.selected
                    for x in (e.options or e.data)["sources"]
                )
            ]
        )
        return await self.async_step_source()

    async def async_step_use_ref(self, user_input=None):
        if user_input:
            item = dict(self.selected)
            if any(
                x["name"] == item["name"] or x.get("ref") == item["ref"]
                for x in self.cfg["sources"]
            ):
                return self.async_abort(reason="routing")
            if self.index:
                item["uid"] = (
                    self.previous.get("uid", str(self.index))
                    if self.previous
                    else uuid4().hex
                )
            self.cfg["sources"].append(item)
            self.index += 1
            if user_input["more"]:
                return await self.async_step_pick()
            return await self.async_step_limits()
        return self.form(
            "use_ref",
            {
                vol.Required(
                    "more", default=self.index + 1 < len(self.old.get("sources", []))
                ): bool
            },
            name=self.selected["name"],
        )

    async def async_step_source(self, user_input=None):
        sources = self.old.get("sources", [])
        o = self.selected
        error = None
        if user_input is not None:
            item = dict(user_input)
            if item.pop("same_site", False):
                self.pair_base = item
                self.batch_pair = False
                return await self.async_step_extra_pair()
            more = item.pop("more")
            broadcast = item.pop("broadcast", False)
            item["name"] = item["name"].strip()
            if (
                not item["name"]
                or not (item.get("humidity") or item.get("absolute"))
                or item["temperature"] == item.get("humidity")
                or (item.get("second_t") is None) != (item.get("second_h") is None)
                or item.get("second_t") == item["temperature"]
                or any(
                    s["name"].casefold() == item["name"].casefold()
                    for s in self.cfg["sources"]
                )
            ):
                error = "source"
            else:
                if broadcast and item != o:
                    for e in self.matches:
                        existing = (e.options or e.data)["sources"]
                        if any(
                            source_data(x) != o
                            and x["name"].casefold() == item["name"].casefold()
                            for x in existing
                        ):
                            return self.form(
                                "source",
                                self.source_schema(sources),
                                "source",
                                rooms=self.room_list(),
                            )
                    self.changes.append((o, item.copy(), self.matches))
                if self.index:
                    item["uid"] = (
                        self.previous.get("uid", str(self.index))
                        if self.previous and self.previous["name"] == item["name"]
                        else uuid4().hex
                    )
                self.cfg["sources"].append(item)
                self.index += 1
                if more:
                    return await self.async_step_pick()
                return await self.async_step_limits()
        return self.form(
            "source", self.source_schema(sources), error, rooms=self.room_list()
        )

    async def async_step_extra_pair(self, user_input=None):
        base = self.pair_base
        old = self.outside.sensors if self.batch_pair else self.selected
        error = None
        if user_input:
            extra = {
                k: user_input[k] for k in ("second_t", "second_h") if user_input.get(k)
            }
            if user_input.get("remove"):
                extra = {}
            elif (
                len(extra) != 2
                or len(set(extra.values())) != 2
                or set(extra.values())
                & {base.get(k) for k in ("temperature", "humidity", "absolute")}
            ):
                error = "pair"
            else:

                def outside(eid):
                    st = self.hass.states.get(eid)
                    return outdoor(eid) or bool(
                        st
                        and (
                            st.attributes.get("lueften_reference")
                            or st.attributes.get("lueften_group_id")
                            or outdoor(st.attributes.get("friendly_name"))
                        )
                    )

                if not user_input.get("confirm_site") and (
                    any(outside(e) for e in extra.values())
                    != (outside(base["temperature"]) or outdoor(base["name"]))
                ):
                    error = "different_site"
            if not error:
                item = {**base, **extra}
                if not self.batch_pair:
                    return await self.async_step_source(item)
                if self.ok(item):
                    self.shared = item
                    return await self.next_room()
                error = "pair"
        o = user_input or old
        schema = {
            field("second_t", o, optional=True): SENSOR,
            field("second_h", o, optional=True): SENSOR,
            vol.Required("remove", default=False): bool,
        }
        if error == "different_site":
            schema[vol.Required("confirm_site", default=False)] = bool
        return self.form("extra_pair", schema, error, name=base["name"])

    def room_list(self):
        return ", ".join((e.options or e.data)["room"] for e in self.matches) or "—"

    def source_schema(self, sources):
        o = self.selected
        return {
            **(
                {vol.Required("broadcast", default=False): bool} if self.matches else {}
            ),
            field("name", o): str,
            field("temperature", o): SENSOR,
            field("humidity", o, optional=True): SENSOR,
            field("absolute", o, optional=True): SENSOR,
            vol.Required("same_site", default=bool(o.get("second_t"))): bool,
            vol.Required("more", default=self.index + 1 < len(sources)): bool,
        }

    async def async_step_limits(self, user_input=None):
        if getattr(self, "supply_only", False):
            if self.cfg.get("route"):
                idx = next(
                    (
                        i
                        for i, x in enumerate(self.raw["sources"])
                        if x["name"] == self.raw["alternate"]
                    ),
                    None,
                )
                if idx is None or idx >= len(self.cfg["sources"]):
                    return self.async_abort(reason="routing")
                self.cfg["alternate"] = self.cfg["sources"][idx]["name"]
            result = self.preview(self.cfg)
            from .onboarding import markdown

            for i, src in enumerate(self.cfg["sources"]):
                role = (
                    self.tr("Hauptzuluft", "Main supply")
                    if i == 0
                    else self.tr("Alternative Zuluft", "Alternate supply")
                    if self.cfg.get("route")
                    and self.cfg.get("alternate") == src["name"]
                    else self.tr("Vergleich", "Comparison")
                )
                label = markdown(src["name"])
                if src.get("second_t"):
                    label += self.tr(
                        " (zwei Messpaare gemittelt)", " (two pairs averaged)"
                    )
                result["description_placeholders"]["summary"] += f"\n\n{role} · {label}"
            for src in self.raw["sources"][len(self.cfg["sources"]) :]:
                result["description_placeholders"]["summary"] += (
                    "\n\n"
                    + self.tr("Entfällt · ", "Removed · ")
                    + markdown(src["name"])
                )
            return result
        profile = self.cfg["profile"]
        o = (
            self.old
            if self.old.get("profile") == profile
            else central(self.hass, profile)
        )
        if user_input is not None:
            a, b, c, x, y, z = (user_input[k] for k in LIMITS)
            if a < b < c and x < y < z and (profile != "living" or z <= 90):
                self.cfg.update(user_input)
                if self.cfg.get("fire_mode") in ("auto", "external"):
                    return await self.async_step_fire()
                return self.finish()
        schema = {
            field(key, o, default): box(1, 45, 0.1, "°C")
            if key.startswith("t_")
            else box(10, 95, 0.5, "%")
            for key, default in zip(LIMITS, DEFAULTS[profile])
        }
        if profile == "living":
            schema[field("protect", o, False)] = bool
            schema[field("fire_mode", o, "none")] = choice(
                ["none", "external", "auto"], "fire_mode"
            )
        return self.form(
            "limits",
            schema,
            "limits" if user_input is not None else None,
            **current(self.hass, self.cfg),
        )

    def fire_fields(self, start, end):
        return {
            field(k, self.old, central(self.hass, self.cfg["profile"])[k]): box(
                lo, hi, step, "min" if step == 1 else "°C/h"
            )
            for k, (default, lo, hi, step) in list(FIRE.items())[start:end]
        }

    async def async_step_fire(self, user_input=None):
        if self.cfg["fire_mode"] == "external":
            return await self.async_step_external()
        if user_input is not None and (
            all(
                user_input[k] % 1 == 0
                for k in ("window", "duration", "confirmation", "interval")
            )
            and user_input["extend"] <= user_input["rise"]
            and user_input["interval"] < user_input["duration"]
        ):
            self.cfg.update(user_input)
            self.cfg.pop("slope", None)
            return await self.async_step_cooling()
        return self.form(
            "fire",
            self.fire_fields(0, 6),
            "fire" if user_input else None,
            **current(self.hass, self.cfg),
        )

    async def async_step_cooling(self, user_input=None):
        if (
            user_input is not None
            and all(
                user_input[k] % 1 == 0
                for k in ("soft_time", "hard_time", "cool_confirmation")
            )
            and user_input["freeze"] < user_input["cool"]
            and user_input["override"] > self.cfg["rise"]
            and user_input["hard_time"] >= user_input["soft_time"]
        ):
            self.cfg.update(user_input)
            return self.finish()
        return self.form(
            "cooling",
            self.fire_fields(6, None),
            "cooling" if user_input else None,
            rise=str(self.cfg["rise"]),
        )

    async def async_step_external(self, user_input=None):
        if user_input is not None:
            self.cfg.update(user_input)
            return self.finish()
        return self.form("external", {field("signal", self.old): SIGNAL})

    async def async_step_airing(self, user_input=None):
        if user_input is None:
            return airing_form(self, {}, "airing")
        self.cfg.update(airing_data(user_input))
        return await self.async_step_pick()

    def finish(self):
        if self.hass.data.get("lueften.restoring") or self.hass.data.get(
            "lueften.saving_defaults"
        ):
            return self.async_abort(reason="areas_changed")
        if self.editing:
            own = self.cfg
            omit = {"signal", "slope", "fire_mode", "absolute", "protect"}
            self.cfg = {**{k: v for k, v in self.raw.items() if k not in omit}, **own}
            inherit = inherited(self.raw)
            inherit -= {k for k in BASE if k in own and own[k] != self.old.get(k)}
            if self.cfg["profile"] != self.raw["profile"]:
                base = central(self.hass, self.cfg["profile"])
                for key in LIMITS:
                    if own[key] == base[key]:
                        inherit.add(key)
                    else:
                        inherit.discard(key)
            self.cfg["inherit"] = sorted(inherit)
            if self.cfg["profile"] not in PROFILES:
                for k in ("appliances", "influences", "infer"):
                    self.cfg.pop(k, None)
            if self.cfg["profile"] != "vent":
                from .settings import VENT

                for key in (*VENT, "vent_learn", "vent_default"):
                    self.cfg.pop(key, None)
            if self.cfg["profile"] in ("monitor", "vent"):
                for k in (
                    "route",
                    "alternate",
                    "hysteresis",
                    "windows",
                    "need",
                    "stop_sensor",
                    "fan",
                    "dryer",
                    "automation",
                    "locked",
                    "location",
                    "priority_until",
                    "wait_reason",
                ):
                    self.cfg.pop(k, None)
            if self.cfg.get("route") and self.cfg.get("alternate") not in [
                s["name"] for s in self.cfg["sources"][1:]
            ]:
                return self.async_abort(reason="routing")
        else:
            base = central(self.hass, self.cfg["profile"])
            self.cfg["inherit"] = [
                k for k in BASE if self.cfg.get(k, base[k]) == base[k]
            ]
        for old, new, entries in self.changes:
            for e in entries:
                cfg = e.options or e.data
                if any(source_data(x) == old for x in cfg["sources"]):
                    sources = list(cfg["sources"])
                    for i, x in enumerate(cfg["sources"]):
                        if source_data(x) == old:
                            sources[i] = {
                                **new,
                                **({"uid": x["uid"]} if "uid" in x else {}),
                            }
                    self.hass.config_entries.async_update_entry(
                        e,
                        options=dict(
                            cfg,
                            sources=sources,
                            **(
                                {"alternate": new["name"]}
                                if cfg.get("alternate") == old["name"]
                                else {}
                            ),
                        ),
                    )
        return self.async_create_entry(title=self.cfg["room"], data=self.cfg)


class AirFlow(Restore, Onboarding, Forms, config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_system(self, user_input=None):
        await self.async_set_unique_id("lueften_settings")
        self._abort_if_unique_id_configured()
        title = self.tr("Allgemeine Einstellungen", "General settings")
        return self.async_create_entry(
            title=title, data={"profile": "admin", "room": title, "sources": []}
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return (
            AdminOptions() if config_entry.data.get("profile") == "admin" else Options()
        )


class AdminOptions(
    General, Diagnosis, Settings, Restore, Onboarding, Forms, config_entries.OptionsFlow
):
    pass


class Options(Diagnosis, Settings, Forms, config_entries.OptionsFlow):
    editing = True

    async def async_step_room_edit(self, user_input=None):
        return await self.room(user_input, "room_edit")

    async def async_step_fire_only(self, user_input=None):
        self.changes = []
        self.cfg = dict(self.old)
        return await self.async_step_fire()
