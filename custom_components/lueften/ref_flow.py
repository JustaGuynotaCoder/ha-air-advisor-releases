"""One independent configuration entry per reference group."""

from uuid import uuid4

import voluptuous as vol
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import selector as sel
from homeassistant.util import dt

from .discovery import scan, shape
from .display import reading as display_reading
from .onboarding import markdown, options
from .reference import METHODS, calculate, validate_reference
from .settings import effective


class ReferenceForms:
    async def async_step_station_names(self, user_input=None):
        from .reference import tag

        members = self.raw["members"]
        if user_input is not None:
            self.rename_index = int(user_input["station"])
            return await self.async_step_rename_station()
        return self.form(
            "station_names",
            {
                vol.Required("station"): options(
                    [
                        (str(i), tag(members, i) + " · " + member["temperature"])
                        for i, member in enumerate(members)
                    ]
                )
            },
        )

    async def async_step_rename_station(self, user_input=None):
        members = list(self.raw["members"])
        i = self.rename_index
        member = members[i]
        err = None
        if user_input is not None:
            name = user_input.get("tag", "").strip()
            if len(name) > 32 or (
                name
                and any(
                    j != i and x.get("tag", "").casefold() == name.casefold()
                    for j, x in enumerate(members)
                )
            ):
                err = "bad_label"
            else:
                members[i] = {**member, "tag": name}
                return self.preview({**self.raw, "members": members})
        return self.form(
            "rename_station",
            {
                vol.Optional(
                    "tag", description={"suggested_value": member.get("tag", "")}
                ): str
            },
            err,
            station=markdown(member["temperature"]),
        )

    async def async_step_reference(self, user_input=None):
        old = self.raw if self.editing else {}
        err = None
        if user_input is None:
            self.suggested = scan(self.hass)[1].candidates
            self.stations = {}
            registry = er.async_get(self.hass)
            used = {v for m in old.get("members", []) for v in m.values()}

            def device(eid):
                item = registry.async_get(eid)
                return item.device_id if item else None

            for eid in self.suggested.get("temperature", []):
                if eid in used:
                    continue
                station = {"temperature": eid, "weight": 1}
                for key in ["humidity", "absolute"]:
                    candidates = [
                        h
                        for h in self.suggested.get(key, [])
                        if h not in used
                        and (
                            (device(eid) and device(eid) == device(h))
                            or (shape(eid) and shape(eid) == shape(h))
                        )
                    ]
                    if len(candidates) == 1:
                        station[key] = candidates[0]
                        used.add(candidates[0])
                        break
                self.stations[eid] = station
        if user_input:
            name = user_input["room"].strip()
            if name and not any(
                (e.options or e.data)["room"].casefold() == name.casefold()
                for e in self.others()
            ):
                self.ref = {
                    **old,
                    "profile": "reference",
                    "room": name,
                    "rid": old.get("rid") or uuid4().hex,
                    "method": user_input["method"],
                    "humidity_method": user_input.get("humidity_method", "same"),
                    "members": list(old.get("members", [])),
                    "sources": [],
                }
                for eid in user_input.get("adopt", []):
                    self.ref["members"].append(self.stations[eid])
                if self.ref["members"]:
                    return await self.async_step_ref_review()
                self.cursor = 0
                return await self.async_step_member()
            err = "duplicate"
        o = user_input or old
        names = self.tr(
            [
                "Automatisch · Ausreißer prüfen",
                "Mittelwert",
                "Median",
                "Gewichteter Mittelwert",
                "Hauptsensor und Ersatz in Listenfolge",
            ],
            [
                "Automatic · check outliers",
                "Mean",
                "Median",
                "Weighted mean",
                "Primary then backups in list order",
            ],
        )
        return self.form(
            "reference",
            {
                **(
                    {
                        vol.Optional("adopt", default=[]): options(
                            [
                                (
                                    eid,
                                    eid
                                    + " · "
                                    + (
                                        m.get("humidity")
                                        or m.get("absolute")
                                        or self.tr("nur Temperatur", "temperature only")
                                    ),
                                )
                                for eid, m in self.stations.items()
                            ],
                            True,
                        )
                    }
                    if self.stations
                    else {}
                ),
                vol.Required(
                    "room",
                    default=o.get(
                        "room", self.tr("Außenreferenz", "Outdoor reference")
                    ),
                ): str,
                vol.Required("method", default=o.get("method", "auto")): options(
                    [
                        *zip(METHODS, names),
                        (
                            "paired_mean",
                            self.tr(
                                "Mittel der Temperaturfühler mit Feuchtesensor · reine Temperatur als Ersatz",
                                "Mean of paired thermometers · temperature-only backup",
                            ),
                        ),
                    ]
                ),
                vol.Required(
                    "humidity_method", default=o.get("humidity_method", "same")
                ): options(
                    [
                        ("same", self.tr("Wie Temperatur", "Same as temperature")),
                        *zip(METHODS, names),
                        (
                            "maximum",
                            self.tr(
                                "Höchste absolute Feuchte", "Highest absolute humidity"
                            ),
                        ),
                    ]
                ),
            },
            err,
        )

    async def async_step_member(self, user_input=None):
        members = self.ref["members"]
        i = self.cursor
        err = None
        if user_input:
            trial = list(members)
            if user_input.pop("remove", False):
                trial.pop(i)
            else:
                user_input["tag"] = user_input.get("tag", "").strip()
                user_input.setdefault(
                    "weight", members[i]["weight"] if i < len(members) else 1
                )
                trial[i : i + 1] = [dict(user_input)]
            try:
                validate_reference(self.hass, dict(self.ref, members=trial))
            except (TypeError, KeyError, ValueError):
                err = "bad_member"
            else:
                self.ref["members"] = trial
                return await self.async_step_ref_review()
        old = members[i] if i < len(members) else {}
        o = user_input or old
        schema = {
            vol.Optional("tag", description={"suggested_value": o.get("tag", "")}): str
        }
        used = {v for m in members for v in m.values()}
        suggestions = []
        for k in ("temperature", "humidity", "absolute"):
            for eid in self.suggested.get(k, []):
                if eid not in used:
                    suggestions.append(" `" + eid + "`")
            field = vol.Required if k == "temperature" else vol.Optional
            schema[field(k, **({"default": o[k]} if o.get(k) else {}))] = (
                sel.EntitySelector(sel.EntitySelectorConfig(domain="sensor"))
            )
        if "weighted" in (self.ref["method"], self.ref["humidity_method"]):
            schema[vol.Required("weight", default=o.get("weight", 1))] = (
                sel.NumberSelector(
                    sel.NumberSelectorConfig(
                        min=1, max=100, step=1, mode=sel.NumberSelectorMode.BOX
                    )
                )
            )
        if old:
            schema[vol.Required("remove", default=False)] = bool
        return self.form(
            "member",
            schema,
            err,
            num=str(i + 1),
            suggestions=" · ".join(suggestions) or "—",
        )

    async def async_step_ref_review(self, user_input=None):
        c = self.ref
        if user_input:
            act = user_input["action"]
            if act == "save":
                from .validation import MAX_MEMBERS

                if self.hass.data.get("lueften.restoring") or self.hass.data.get(
                    "lueften.saving_defaults"
                ):
                    return self.async_abort(reason="areas_changed")
                if len(c["members"]) > MAX_MEMBERS:
                    return self.async_abort(reason="limit_reached")
                if any(
                    (e.options or e.data)["room"].casefold() == c["room"].casefold()
                    for e in self.others()
                ):
                    return self.async_abort(reason="already_added")
                if self.editing:
                    self.hass.config_entries.async_update_entry(
                        self.config_entry, title=c["room"]
                    )
                if getattr(self, "managing", False):
                    return await self.create_room(c)
                return self.async_create_entry(title=c["room"], data=c)
            if act.startswith("first"):
                c["members"].insert(0, c["members"].pop(int(act[5:])))
                return await self.async_step_ref_review()
            self.cursor = len(c["members"]) if act == "add" else int(act)
            return await self.async_step_member()
        preview = calculate(
            self.hass, effective(self.hass, c), dt.now().timestamp(), False
        )
        choices = [
            ("save", self.tr("Speichern", "Save")),
            ("add", self.tr("Weiteren Sensor hinzufügen", "Add another sensor")),
        ]
        lines = []
        for i, m in enumerate(c["members"]):
            from .reference import tag

            line = (
                tag(c["members"], i)
                + " · "
                + (
                    str(i + 1)
                    + ". "
                    + m["temperature"]
                    + " · "
                    + (m.get("humidity") or m.get("absolute") or "—")
                )
            )
            if "weighted" in (c["method"], c["humidity_method"]):
                line += " × " + str(m["weight"])
            choices.append((str(i), self.tr("Bearbeiten · ", "Edit · ") + line))
            if i and "primary" in (c["method"], c["humidity_method"]):
                choices.append(
                    (
                        "first" + str(i),
                        self.tr("An erste Stelle · ", "Move to first · ")
                        + m["temperature"],
                    )
                )
            lines.append(markdown(line))
        values = " · ".join(
            display_reading(self.hass, preview[k]) + unit
            for k, unit in [
                ("temperature", " °C"),
                ("relative", " %"),
                ("absolute", " g/m³"),
            ]
        )
        if preview["fault"]:
            values += " ⚠ " + (
                ", ".join(preview["issues"])
                or self.tr("Messwerte prüfen", "Check readings")
            )
        return self.form(
            "ref_review",
            {vol.Required("action", default="save"): options(choices)},
            summary="\n\n".join(lines),
            values=values,
        )
