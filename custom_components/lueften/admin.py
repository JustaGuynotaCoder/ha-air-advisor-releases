"""Global options are owned by one system entry. Rooms opt into changes."""

import voluptuous as vol
from homeassistant.config_entries import SOURCE_USER
from homeassistant.data_entry_flow import FlowResultType

from . import DOMAIN, backup, entries
from .discovery import outdoor, scan
from .extras import apply_suggestions, proposals
from .onboarding import ApprovedRoom, markdown, options
from .reference import catalog
from .settings import BASE, SHARED, effective, ids, inherited, valid


def snapshot(hass):
    return {e.entry_id: dict(e.options or e.data) for e in entries(hass)}


class General:
    managing = True
    global_mode = True

    async def async_step_init(self, user_input=None):
        self.original_defaults = self.hass.data[DOMAIN]["defaults"]
        self.initial = snapshot(self.hass)
        self.raw = self.old = {
            "profile": "living",
            "room": self.config_entry.title,
            "sources": [],
        }
        self.global_mode = True
        return self.async_show_menu(
            step_id="init",
            menu_options=[
                "search",
                "outside_menu",
                "methods",
                "common_air",
                "readings_menu",
                "backup_menu",
            ],
        )

    async def async_step_outside_menu(self, user_input=None):
        items = ["reference"]
        if catalog(self.hass):
            items.append("default_source")
        return self.async_show_menu(step_id="outside_menu", menu_options=items)

    async def async_step_common_air(self, user_input=None):
        return self.async_show_menu(
            step_id="common_air", menu_options=["delay", "closing"]
        )

    async def async_step_readings_menu(self, user_input=None):
        return self.async_show_menu(
            step_id="readings_menu", menu_options=["quality", "spread", "trends"]
        )

    async def async_step_backup_menu(self, user_input=None):
        return self.async_show_menu(
            step_id="backup_menu", menu_options=["diagnostics", "export", "restore"]
        )

    async def create_room(self, c):
        result = await self.hass.config_entries.flow.async_init(
            DOMAIN, context={"source": SOURCE_USER}, data=ApprovedRoom(c)
        )
        return self.async_abort(
            reason="applied"
            if result["type"] == FlowResultType.CREATE_ENTRY
            else "partial"
        )

    async def async_step_methods(self, user_input=None):
        from .config_flow import choice

        if not user_input:
            return self.form(
                "methods",
                {
                    vol.Required("profile"): choice(
                        ["living", "pantry", "utility", "compare", "extract"], "profile"
                    )
                },
            )
        self.old = self.raw = {
            "profile": user_input["profile"],
            "room": "Defaults",
            "sources": [],
        }
        return await self.async_step_shared()

    async def async_step_search(self, user_input=None):
        return self.async_show_menu(
            step_id="search", menu_options=["discover", "manual", "suggest"]
        )

    async def async_step_discover(self, user_input=None):
        if not user_input:
            self.found, self.outside = scan(self.hass)
            if not self.found:
                return self.async_abort(reason="none_found")
            return self.form(
                "discover",
                {
                    vol.Required("rooms"): options(
                        [
                            (
                                key,
                                row.name
                                + " · "
                                + (
                                    self.room_reading(row.sensors)
                                    or self.tr("Sensoren prüfen", "Check sensors")
                                ),
                            )
                            for key, row in self.found.items()
                        ],
                        True,
                    )
                },
            )
        if not user_input["rooms"]:
            return self.async_abort(reason="cancel")
        return await self.async_step_user(user_input)

    async def async_step_suggest(self, user_input=None):
        if user_input is None:
            self.possible_updates = {}
            for eid, c in self.initial.items():
                if c["profile"] == "reference":
                    continue
                for sensor, key in proposals(self.hass, c).items():
                    if (
                        c.get(key)
                        or (c["profile"] in ("monitor", "vent") and key != "co2")
                        or (
                            key == "signal"
                            and (
                                c["profile"] != "living" or c.get("fire_mode") == "auto"
                            )
                        )
                    ):
                        continue
                    self.possible_updates[eid + "|" + sensor] = (sensor, key, eid)
            if not self.possible_updates:
                return self.async_abort(reason="none_found")
        else:
            changes = {}
            for eid, c in self.initial.items():
                sensors = {
                    self.possible_updates[x][0]: self.possible_updates[x][1]
                    for x in user_input["adopt"]
                    if self.possible_updates[x][2] == eid
                }
                if sensors:
                    value = apply_suggestions(c, sensors, list(sensors))
                    if value is None:
                        break
                    changes[eid] = value
            else:
                if not changes:
                    return self.async_abort(reason="cancel")
                return self.plan_changes(
                    changes,
                    self.original_defaults,
                    [
                        "**" + markdown(self.initial[k]["room"]) + "** · " + s
                        for s, _, k in [
                            self.possible_updates[x] for x in user_input["adopt"]
                        ]
                    ],
                )
        return self.form(
            "suggest",
            {
                vol.Required("adopt"): options(
                    [
                        (x, self.initial[eid]["room"] + " · " + s)
                        for x, (s, _, eid) in self.possible_updates.items()
                    ],
                    True,
                )
            },
            "conflict" if user_input else None,
        )

    async def async_step_default_source(self, user_input=None):
        refs = {item["ref"]: item for item in catalog(self.hass)}
        if not refs:
            return self.async_abort(reason="no_refs")
        if user_input is None:
            old = self.original_defaults.get("_preferred", "")
            self.slots = {}
            for eid, c in self.initial.items():
                for i, src in enumerate(c["sources"]):
                    self.slots[eid + "|" + str(i)] = (eid, i, src)
            schema = {
                vol.Required(
                    "ref", default=old if old in refs else next(iter(refs))
                ): options([(rid, item["name"]) for rid, item in refs.items()]),
                vol.Required("standard", default=True): bool,
                vol.Required("all_outdoor", default=False): bool,
            }
            if self.slots:
                schema[vol.Optional("slots", default=[])] = options(
                    [
                        (
                            k,
                            self.initial[eid]["room"]
                            + " · "
                            + str(i + 1)
                            + " · "
                            + src["name"],
                        )
                        for k, (eid, i, src) in self.slots.items()
                    ],
                    True,
                )
            return self.form("default_source", schema)
        ref = refs.get(user_input["ref"])
        if not ref:
            return self.async_abort(reason="areas_changed")
        proposed = dict(self.original_defaults)
        rows = []
        if user_input["standard"]:
            proposed["_preferred"] = ref["ref"]
            rows.append(
                self.tr("Vorauswahl für neue Räume · ", "New room default · ")
                + markdown(ref["name"])
            )
        selected = set(user_input.get("slots", []))
        if user_input["all_outdoor"]:
            selected.update(
                k
                for k, (eid, i, src) in self.slots.items()
                if not src.get("ref") and outdoor(src["name"])
            )
        changes = {}
        for slot in sorted(selected):
            eid, i, src = self.slots[slot]
            if src.get("ref") == ref["ref"]:
                continue
            if eid in changes or any(
                s.get("ref") == ref["ref"] for s in self.initial[eid]["sources"]
            ):
                return self.async_abort(reason="double")
            c = dict(self.initial[eid])
            seq = list(c["sources"])
            # Preserve the source's alias and UID, including the existing route binding.
            seq[i] = {
                **ref,
                "name": src["name"],
                "keep_name": True,
                **({"uid": src.get("uid", str(i))} if i else {}),
            }
            c["sources"] = seq
            changes[eid] = c
            rows.append(
                f"**{markdown(c['room'])}** · {i + 1}. {markdown(src['name'])} → {markdown(ref['name'])}"
            )
        if not rows:
            return self.async_abort(reason="cancel")
        return self.plan_changes(changes, proposed, rows)

    def plan_changes(self, changes, defaults, lines):
        self.admin_changes = changes
        self.new_defaults = defaults
        return self.form(
            "apply_all",
            {vol.Required("confirm", default=False): bool},
            count=str(len(changes)),
            summary="\n\n".join(lines),
        )

    def global_preview(self, shared, group):
        lines = []
        unchanged = []
        count = 0
        for c in self.initial.values():
            if group not in SHARED and c["profile"] != self.old["profile"]:
                continue
            if group == "trends" and c["profile"] == "reference":
                continue
            if group in ("closing", "delay") and c["profile"] in (
                "monitor",
                "vent",
                "reference",
            ):
                continue
            future = effective(self.hass, c, shared)
            if not valid(future):
                return self.async_abort(reason="conflict")
            if future != effective(self.hass, c):
                lines.append(markdown(c["room"]))
                count += 1
            else:
                unchanged.append(markdown(c["room"]))
        self.admin_changes = {}
        self.new_defaults = shared
        return self.form(
            "apply_all",
            {vol.Required("confirm", default=False): bool},
            count=str(count),
            summary=(
                self.tr("Geändert · ", "Changed · ")
                + (", ".join(lines) or "—")
                + "\n\n"
                + self.tr("Unverändert · ", "Unchanged · ")
                + (", ".join(unchanged) or "—")
            ),
        )

    async def async_step_apply_all(self, user_input=None):
        if self.hass.data.get("lueften.restoring") or self.hass.data.get(
            "lueften.saving_defaults"
        ):
            return self.async_abort(reason="areas_changed")
        if not user_input or not user_input["confirm"]:
            return self.async_abort(reason="cancel")
        if (
            self.initial != snapshot(self.hass)
            or self.original_defaults != self.hass.data[DOMAIN]["defaults"]
        ):
            return self.async_abort(reason="areas_changed")
        if self.new_defaults != self.original_defaults:
            await backup.set_defaults(self.hass, self.new_defaults)
        for eid, c in self.admin_changes.items():
            entry = self.hass.config_entries.async_get_entry(eid)
            if not entry or dict(entry.options or entry.data) != self.initial[eid]:
                return self.async_abort(reason="areas_changed")
            self.hass.config_entries.async_update_entry(entry, options=c)
        return self.async_abort(reason="applied")


class Diagnosis:
    async def async_step_diagnostics(self, user_input=None):
        if user_input is not None:
            return self.async_abort(reason="done")
        global_view = getattr(self, "managing", False)
        checks = entries(self.hass) if global_view else [self.config_entry]
        lines = []
        all_ids = set()
        missing = set()
        learn = set()
        refs = 0
        custom = 0
        for e in checks:
            c = e.options or e.data
            refs += int(c["profile"] == "reference")
            custom += int(bool(set(BASE) - inherited(c)))
            all_ids.update(ids(c))
            d = e.runtime_data.data if e.state.value == "loaded" else {}
            problems = list(d.get("issues", []))
            if not d:
                problems.append(self.tr("Eintrag nicht geladen", "Entry not loaded"))
            elif d.get("status") == "error" or d.get("quality") == "error":
                problems.append(
                    d.get("reason") or self.tr("Referenz ungültig", "Invalid reference")
                )
            for eid in ids(c):
                st = self.hass.states.get(eid)
                if not st or st.state in ("unavailable", "unknown"):
                    missing.add(eid)
            if effective(self.hass, c)["learn"]:
                learn.update(
                    eid
                    for eid, row in d.get("details", {}).items()
                    if row.get("reported") and not row.get("interval")
                )
            if problems or not global_view:
                lines.append(
                    "**"
                    + markdown(c["room"])
                    + "** · "
                    + (", ".join(map(markdown, dict.fromkeys(problems))) or "OK")
                )
            if not global_view:
                for eid, row in {
                    **d.get("details", {}),
                    **d.get("reference_details", {}),
                }.items():
                    lines.append("`" + eid + "` · " + str(row.get("age", "—")) + " min")
                for src in d.get("sources", []):
                    lines.append(
                        ("✓ " if src.get("active") else "")
                        + markdown(src["name"])
                        + " · "
                        + str(src.get("difference", "—"))
                        + " g/m³"
                    )
        if missing:
            lines.append(
                self.tr("Fehlende Werte · ", "Missing · ") + ", ".join(sorted(missing))
            )
        return self.form(
            "diagnostics",
            {},
            rooms=str(len(checks) - refs),
            refs=str(refs),
            total=str(len(all_ids)),
            learn=str(len(learn)),
            overrides=str(custom),
            summary="\n\n".join(lines) or self.tr("Keine Auffälligkeiten", "All clear"),
        )
