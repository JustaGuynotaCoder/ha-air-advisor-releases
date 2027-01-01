"""One approval for multiple rooms, each keeps a standard HA config entry."""

from dataclasses import dataclass

import voluptuous as vol
from homeassistant.config_entries import SOURCE_USER
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import selector as sel

from . import DOMAIN
from .discovery import norm, outdoor, scan, usable
from .display import reading as display_reading
from .engine import DEFAULTS, LIMITS, fire_options
from .extras import apply_suggestions, proposals
from .settings import BASE, central


@dataclass(frozen=True)
class ApprovedRoom:
    data: dict
    restoring: bool = False


def options(items, multi=False):
    return sel.SelectSelector(
        sel.SelectSelectorConfig(
            options=[{"value": key, "label": label} for key, label in items],
            multiple=multi,
            mode=sel.SelectSelectorMode.LIST
            if multi
            else sel.SelectSelectorMode.DROPDOWN,
        )
    )


def source_text(spec):
    if spec.get("ref"):
        return spec["name"]
    return " · ".join(
        spec[k]
        for k in ("temperature", "humidity", "absolute", "second_t", "second_h")
        if spec.get(k)
    )


def same_room(c, d):
    if "reference" in (c.get("profile"), d.get("profile")):
        return c.get("rid") == d.get("rid") or norm(c["room"]) == norm(d["room"])
    return (
        (c.get("area_id") and c.get("area_id") == d.get("area_id"))
        or norm(c["room"]) == norm(d["room"])
        or (
            c.get("temperature") == d.get("temperature")
            and c.get("humidity") == d.get("humidity")
        )
    )


def method(name):
    name = norm(name)
    if name == "garage":
        return "monitor"
    if name in ("speisekammer", "pantry"):
        return "pantry"
    if name in ("hauswirtschaftsraum", "utility room"):
        return "extract"
    return "living"


def markdown(txt):
    return "".join(
        ("\\" + c if c in r"\[]()*_`<>#" else c) for c in txt.replace("\n", " ")
    )


class Onboarding:
    def tr(self, de, en):
        return de if self.hass.config.language.startswith("de") else en

    def room_reading(self, ids):
        result = []
        for k, eid in ids.items():
            state = self.hass.states.get(eid)
            if state is not None:
                unit = state.attributes.get("unit_of_measurement") or (
                    "°C" if k == "temperature" else "%"
                )
                result.append(f"{display_reading(self.hass, state.state)} {unit}")
        return " · ".join(result)

    def inputs(self, o, source=False):
        result = {}
        for key in (
            ("temperature", "humidity", "absolute")
            if source
            else ("temperature", "humidity")
        ):
            if key == "temperature" or not source:
                field = (
                    vol.Required(key, default=o[key])
                    if o.get(key)
                    else vol.Required(key)
                )
            else:
                field = vol.Optional(
                    key, description={"suggested_value": o[key]} if o.get(key) else {}
                )
            result[field] = sel.EntitySelector(
                sel.EntitySelectorConfig(domain="sensor")
            )
        return result

    def ok(self, obj):
        if obj.get("ref"):
            from .reference import catalog

            return any(x["ref"] == obj["ref"] for x in catalog(self.hass))
        if not obj.get("temperature") or not (
            obj.get("humidity") or obj.get("absolute")
        ):
            return False
        if bool(obj.get("second_t")) != bool(obj.get("second_h")):
            return False
        seen = set()
        for k, kind in [
            ("temperature", "temperature"),
            ("humidity", "humidity"),
            ("absolute", "absolute"),
            ("second_t", "temperature"),
            ("second_h", "humidity"),
        ]:
            eid = obj.get(k)
            if not eid:
                continue
            state = self.hass.states.get(eid)
            reg = er.async_get(self.hass).async_get(eid)
            if (
                eid in seen
                or (reg and reg.platform == DOMAIN)
                or not usable(state, kind)
                or state.attributes.get("air_advisor")
            ):
                return False
            seen.add(eid)
        return True

    async def async_step_user(self, user_input=None):
        if self.hass.data.get("air_advisor.restoring") and not (
            isinstance(user_input, ApprovedRoom) and user_input.restoring
        ):
            return self.async_abort(reason="areas_changed")
        if isinstance(user_input, ApprovedRoom):
            return await self.create_room(user_input.data)
        if user_input is None:
            self.found, self.outside = scan(self.hass)
            if not self.found:
                return self.async_show_menu(
                    step_id="empty",
                    menu_options=["reference", "manual", "rescan", "restore"],
                )
        elif user_input.get("reference"):
            return await self.async_step_reference()
        elif user_input.get("restore"):
            return await self.async_step_restore()
        elif user_input.get("manual") and not user_input.get("rooms"):
            return await self.async_step_manual()
        elif user_input.get("rooms") and not user_input.get("manual"):
            self.selected_rooms = list(dict.fromkeys(user_input["rooms"]))
            self.drafts = {}
            self.todo = []
            for key in self.selected_rooms:
                row = self.found[key]
                profile = method(row.name)
                self.drafts[key] = dict(room=row.name, profile=profile, **row.sensors)
                if row.area:
                    self.drafts[key]["area_id"] = row.area
                if (
                    not row.ready
                    or profile in ("compare", "extract")
                    or outdoor(row.name)
                ):
                    self.todo.append(key)
            self.todo.sort(
                key=lambda k: self.drafts[k]["profile"] in ("compare", "extract")
            )
            from .reference import catalog

            self.pool = {"ref:" + src["ref"]: src for src in catalog(self.hass)}
            if all(c["profile"] in ("monitor", "vent") for c in self.drafts.values()):
                self.shared = {"name": "—", "monitor": True}
                return await self.next_room()
            for e in self.others():
                for spec in (e.options or e.data)["sources"]:
                    if spec.get("ref"):
                        continue
                    src = {k: v for k, v in spec.items() if k != "uid"}
                    if src not in self.pool.values() and self.ok(src):
                        self.pool[str(len(self.pool))] = src
            if self.outside.ready or (
                "temperature" in self.outside.sensors
                and "absolute" in self.outside.sensors
            ):
                auto = dict(name=self.outside.name, **self.outside.sensors)
                if auto not in self.pool.values():
                    self.pool["auto"] = auto
            return await self.async_step_supply()
        choices = []
        for key, row in self.found.items():
            desc = (
                self.room_reading(row.sensors)
                if row.ready
                else self.tr("Sensoren prüfen", "Check sensors")
            )
            if row.origin == "name":
                desc += " · " + self.tr("Namensvorschlag", "Name match")
            choices.append((key, row.name + " · " + desc))
        return self.form(
            "user",
            {
                vol.Required("reference", default=False): bool,
                vol.Optional("rooms", default=[]): options(choices, True),
                vol.Required("manual", default=False): bool,
                vol.Required("restore", default=False): bool,
            },
            "select" if user_input is not None else None,
        )

    async def async_step_empty(self, user_input=None):
        return await self.async_step_user()

    async def async_step_rescan(self, user_input=None):
        return await self.async_step_user()

    async def async_step_manual(self, user_input=None):
        return await self.room(user_input, "manual")

    async def async_step_supply(self, user_input=None):
        if not self.pool:
            return await self.async_step_supply_new()
        if user_input:
            if user_input["source"] == "new":
                return await self.async_step_supply_new()
            self.shared = self.pool[user_input["source"]]
            return await self.next_room()
        choices = [
            (k, v["name"] + " · " + source_text(v)) for k, v in self.pool.items()
        ]
        default = next(
            (
                k
                for k, s in self.pool.items()
                if s.get("ref") or outdoor(s["name"]) or outdoor(s["temperature"])
            ),
            None,
        )
        preferred = "ref:" + self.hass.data.get(DOMAIN, {}).get("defaults", {}).get(
            "_preferred", ""
        )
        if preferred in self.pool:
            default = preferred
        choices.append(
            ("new", self.tr("Andere Sensoren wählen", "Choose other sensors"))
        )
        field = (
            vol.Required("source", default=default)
            if default
            else vol.Required("source")
        )
        return self.form(
            "supply", {field: options(choices)}, count=str(len(self.drafts))
        )

    async def async_step_supply_new(self, user_input=None):
        if user_input:
            user_input["name"] = user_input["name"].strip()
            same = user_input.pop("same_site", False)
            if user_input["name"] and self.ok(user_input):
                if same:
                    self.batch_pair = True
                    self.pair_base = dict(user_input)
                    return await self.async_step_extra_pair()
                self.shared = dict(user_input)
                return await self.next_room()
        o = user_input or ({} if self.pool else self.outside.sensors)
        return self.form(
            "supply_new",
            {
                vol.Required("name", default=o.get("name", self.outside.name)): str,
                **self.inputs(o, True),
                vol.Required("same_site", default=bool(o.get("second_t"))): bool,
            },
            "pair" if user_input else None,
        )

    def sources_for(self, key):
        choices = {"shared": self.shared}
        for e in self.others():
            c = e.options or e.data
            if self.ok(c):
                choices["old:" + e.entry_id] = {
                    k: c[k] for k in ("temperature", "humidity", "absolute") if c.get(k)
                }
                choices["old:" + e.entry_id]["name"] = c["room"]
        for other, c in self.drafts.items():
            if other != key and self.ok(c):
                choices["room:" + other] = {
                    "name": c["room"],
                    "temperature": c["temperature"],
                    "humidity": c["humidity"],
                }
        for srcid, spec in self.pool.items():
            if spec not in choices.values():
                choices["src:" + srcid] = spec
        return choices

    async def next_room(self):
        if self.todo:
            self.current = self.todo.pop(0)
            self.possible = self.sources_for(self.current)
            self.all_sensors = False
            return await self.async_step_adjust()
        return await self.async_step_review()

    def short_list(self, row, o):
        fields = {
            vol.Optional(str(k), default=o[str(k)])
            if o.get(str(k))
            else vol.Optional(str(k)): v
            for k, v in self.inputs(o).items()
        }
        if self.all_sensors:
            return fields
        for field in fields:
            kind = str(field)
            ids = row.candidates[kind]
            if not ids or (o.get(kind) and o[kind] not in ids):
                continue
            entries = [
                (eid, self.room_reading({kind: eid}) + " · " + eid) for eid in ids
            ]
            entries.append(
                (
                    "other",
                    self.tr("Andere Sensoren durchsuchen …", "Search all sensors …"),
                )
            )
            fields[field] = options(entries)
        return fields

    async def async_step_adjust(self, user_input=None):
        key = self.current
        c = self.drafts[key]
        row = self.found[key]
        error = None
        if user_input and user_input.get("skip"):
            self.drafts.pop(key)
            return await self.next_room()
        if user_input and "other" in (
            user_input.get("temperature"),
            user_input.get("humidity"),
        ):
            self.all_sensors = True
            c = {**c, **{k: v for k, v in user_input.items() if v != "other"}}
            user_input = None
        if user_input:
            draft = {**c, **user_input}
            draft.pop("skip", None)
            if (
                not draft.get("temperature")
                or not draft.get("humidity")
                or not self.ok(draft)
            ):
                error = "pair"
            elif draft["fire"] and draft["profile"] != "living":
                error = "comfort"
            elif any(
                same_room(draft, d) for other, d in self.drafts.items() if other != key
            ) or any(same_room(draft, e.options or e.data) for e in self.others()):
                error = "repeat_pair"
            elif draft["profile"] not in ("monitor", "vent") and not self.ok(
                self.possible[draft["use"]]
            ):
                error = "pair"
            elif draft["profile"] not in ("monitor", "vent") and draft[
                "temperature"
            ] == self.possible[draft["use"]].get("temperature"):
                error = "same_source"
            else:
                self.drafts[key] = draft
                return await self.next_room()
        choices = [
            (srcid, src["name"] + " · " + source_text(src))
            for srcid, src in self.possible.items()
        ]

        default = c.get("use", "shared")
        if default not in self.possible:
            default = "shared"
        o = {**c, **(user_input or {})}
        if self.all_sensors or not row.ready:
            hint = self.tr(
                "Wähle die beiden Raumsensoren. Mehrere Treffer bitte anhand des Gerätenamens prüfen.",
                "Choose both room sensors. For multiple matches check the device name.",
            )
        else:
            hint = self.tr(
                "Messwerte prüfen oder die vorgeschlagene Auswahl ändern.",
                "Check the readings or change the suggested sensors.",
            )
        return self.form(
            "adjust",
            {
                **self.short_list(row, o),
                vol.Required("profile", default=o["profile"]): sel.SelectSelector(
                    sel.SelectSelectorConfig(
                        options=list(DEFAULTS),
                        translation_key="profile",
                        mode=sel.SelectSelectorMode.DROPDOWN,
                    )
                ),
                vol.Required(
                    "use",
                    default=o["use"] if o.get("use") in self.possible else default,
                ): options(choices),
                vol.Required("fire", default=o.get("fire", False)): bool,
                **(
                    {vol.Required("skip", default=False): bool}
                    if len(self.drafts) > 1
                    else {}
                ),
            },
            error,
            room=markdown(c["room"]),
            hint=hint,
        )

    def prepare(self):
        batch = {}
        for key, draft in self.drafts.items():
            c = draft.copy()
            use = c.pop("use", "shared")
            src = self.sources_for(key).get(use)
            if (
                not self.ok(c)
                or c["profile"] not in ("monitor", "vent")
                and (
                    not src
                    or not self.ok(src)
                    or not self.ok(c)
                    or c["temperature"] == src.get("temperature")
                )
            ):
                return key, None
            c["sources"] = [] if c["profile"] in ("monitor", "vent") else [dict(src)]
            c.update(zip(LIMITS, DEFAULTS[c["profile"]], strict=True))
            if c.pop("fire", False):
                c.update(fire_options({}), fire_mode="auto")
            elif c["profile"] == "living":
                c["fire_mode"] = "none"
            if c["profile"] == "living":
                c["protect"] = False
            c["inherit"] = list(BASE)
            for k, v in central(self.hass, c["profile"]).items():
                if k in c:
                    c[k] = v
            batch[key] = c
        return None, batch

    async def async_step_review(self, user_input=None):
        if user_input:
            self.opted = user_input.get("adopt", [])
        if user_input and user_input["action"] != "save":
            if user_input["action"] == "supply":
                return await self.async_step_supply()
            self.todo = [user_input["action"][5:]]
            return await self.next_room()
        if not self.shared.get("monitor") and not self.ok(self.shared):
            return await self.async_step_supply_new()
        issue, batch = self.prepare()
        if issue:
            self.todo = [issue]
            return await self.next_room()
        if user_input:
            for key, room in batch.items():
                extras = self.detected[key]
                c = apply_suggestions(
                    room,
                    extras,
                    [eid for eid in extras if key + "|" + eid in self.opted],
                )
                if c is None:
                    return self.review_form(batch, "conflict")
                batch[key] = c
            known = [e.options or e.data for e in self.others()]
            for c in batch.values():
                if any(same_room(c, d) for d in known):
                    return self.async_abort(reason="already_added")
                if c.get("area_id") and not ar.async_get(self.hass).async_get_area(
                    c["area_id"]
                ):
                    return self.async_abort(reason="areas_changed")
                known.append(c)
            first, *rest = batch.values()
            for c in rest:
                result = await self.hass.config_entries.flow.async_init(
                    DOMAIN, context={"source": SOURCE_USER}, data=ApprovedRoom(c)
                )
                if result["type"] != FlowResultType.CREATE_ENTRY:
                    return self.async_abort(reason="partial")
            return await self.create_room(first)
        return self.review_form(batch)

    def review_form(self, batch, error=None):
        methods = dict(
            zip(
                DEFAULTS,
                self.tr(
                    [
                        "Komfort",
                        "Sommerkühlung",
                        "Trocknung",
                        "Abluft",
                        "Vergleich",
                        "Nur Raumklima",
                        "Lüftung überwachen",
                    ],
                    [
                        "Comfort",
                        "Summer cooling",
                        "Drying",
                        "Extraction",
                        "Compare",
                        "Climate only",
                        "Monitor ventilation",
                    ],
                ),
                strict=True,
            )
        )
        lines = []
        choices = [
            (
                "save",
                self.tr("Alle ausgewählten Räume einrichten", "Set up selected rooms"),
            ),
            ("supply", self.tr("Gemeinsame Zuluft ändern", "Change common supply")),
        ]
        for key, c in batch.items():
            src = c["sources"][0] if c["sources"] else self.shared
            choices.append(
                ("edit:" + key, self.tr("Bearbeiten · ", "Edit · ") + c["room"])
            )
            title = markdown(c["room"]) + " · " + methods[c["profile"]]
            if c.get("fire_mode") == "auto":
                title += " · " + self.tr("Kamin", "Fireplace")
            lines.append(
                "**"
                + title
                + "**  \n`"
                + c["temperature"]
                + "`  \n`"
                + c["humidity"]
                + (
                    "`  \n← "
                    + markdown(src["name"])
                    + (" · `" + source_text(src) + "`" if src != self.shared else "")
                    if c["sources"]
                    else "`"
                )
            )
        self.detected = {key: proposals(self.hass, c) for key, c in batch.items()}
        add = [
            (key + "|" + eid, batch[key]["room"] + " · " + eid)
            for key, found in self.detected.items()
            for eid, k in found.items()
            if k in ("windows", "co2")
            and (k == "co2" or batch[key]["profile"] not in ("monitor", "vent"))
        ]
        schema = {vol.Required("action", default="save"): options(choices)}
        if add:
            schema[
                vol.Optional(
                    "adopt",
                    default=[i for i, _ in add if i in getattr(self, "opted", [])],
                )
            ] = options(add, True)
        return self.form(
            "review",
            schema,
            error,
            count=str(len(batch)),
            source=markdown(self.shared["name"])
            + " · `"
            + source_text(self.shared)
            + "`",
            summary="\n\n".join(lines),
        )

    async def create_room(self, c):
        if any(same_room(c, e.options or e.data) for e in self.others()):
            return self.async_abort(reason="already_added")
        if c.get("area_id"):
            await self.async_set_unique_id("area:" + c["area_id"])
            self._abort_if_unique_id_configured()
        return self.async_create_entry(title=c["room"], data=c)
