"""Local versioned JSON exports. No file path from a client."""

import json
import os
import re
from datetime import datetime
from pathlib import Path

from homeassistant.core import valid_entity_id

from . import DOMAIN, entries
from .engine import DEFAULTS
from .settings import BASE, LISTS, central, effective, ids, valid


def folder(hass):
    return Path(hass.config.path("air_advisor_backups"))


def save(path, data):
    path.mkdir(exist_ok=True)
    name = datetime.now().strftime("AA_%Y%m%d_%H%M%S_%f.json")
    with open(
        path / name, "x", encoding="utf-8", opener=lambda p, f: os.open(p, f, 0o600)
    ) as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return name


def files(path):
    if not path.is_dir():
        return []
    return sorted(
        [
            p.name
            for p in path.iterdir()
            if re.fullmatch(r"AA_[a-zA-Z0-9_-]+\.json", p.name)
            and not p.is_symlink()
            and p.is_file()
        ],
        reverse=True,
    )


def read(path, name):
    if name not in files(path) or (path / name).stat().st_size > 5000000:
        raise ValueError
    return json.loads((path / name).read_text(encoding="utf-8"))


def export(hass):
    return {
        "format": "air_advisor/1",
        "defaults": hass.data[DOMAIN]["defaults"],
        "rooms": [dict(e.options or e.data) for e in entries(hass)],
    }


def validate(hass, obj):
    if (
        obj["format"] != "air_advisor/1"
        or not isinstance(obj["rooms"], list)
        or not obj["rooms"]
    ):
        raise ValueError
    shared = obj["defaults"]
    for profile, settings in shared.items():
        if profile == "_preferred":
            if not isinstance(settings, str):
                raise ValueError
            continue
        if profile == "_global":
            from .settings import GROUPS, SHARED

            if not settings.keys() <= {
                key for group in SHARED for key in GROUPS[group]
            } or not valid(central(hass, "living", shared)):
                raise ValueError
            continue
        if (
            profile not in DEFAULTS
            or not settings.keys() <= BASE.keys()
            or not valid(dict(central(hass, profile, shared), profile=profile))
        ):
            raise ValueError
    from .reference import validate_reference

    refs = set()
    seen = set()
    for c in obj["rooms"]:
        if (
            not isinstance(c["room"], str)
            or not c["room"].strip()
            or c["room"].casefold() in seen
        ):
            raise ValueError
        seen.add(c["room"].casefold())
        if c.get("profile") == "reference":
            if c.get("inherit") and not isinstance(c["inherit"], list):
                raise ValueError
            validate_reference(hass, c)
            if c["rid"] in refs or not valid(effective(hass, c, shared)):
                raise ValueError
            refs.add(c["rid"])
            continue
        if c.get("profile") not in DEFAULTS or not valid(effective(hass, c, shared)):
            raise ValueError
        if (
            not set(c.get("inherit", [])) <= BASE.keys()
            or not isinstance(c["sources"], list)
            or (not c["sources"]) != (c["profile"] in ("monitor", "vent"))
        ):
            raise ValueError
        if (
            not c["temperature"]
            or not c["humidity"]
            or c["temperature"] == c["humidity"]
        ):
            raise ValueError
        if (
            c.get("fire_mode", "none") not in ("none", "external", "auto")
            or c.get("fire_mode") == "external"
            and not c.get("signal")
        ):
            raise ValueError
        if any(
            not isinstance(c.get(k, []), list) for k in (*LISTS, "ignore", "inherit")
        ):
            raise ValueError
        if c.get("area_id") and not isinstance(c["area_id"], str):
            raise ValueError
        names = set()
        for src in c["sources"]:
            if src.get("ref"):
                if (
                    not isinstance(src["ref"], str)
                    or not isinstance(src["name"], str)
                    or src["name"] in names
                ):
                    raise ValueError
                names.add(src["name"])
                continue
            if (
                not isinstance(src["name"], str)
                or not src["name"]
                or src["name"] in names
                or not src["temperature"]
                or not (src.get("humidity") or src.get("absolute"))
                or bool(src.get("second_h")) != bool(src.get("second_t"))
                or not isinstance(src.get("uid", ""), str)
            ):
                raise ValueError
            names.add(src["name"])
        if c.get("route") and c.get("alternate") not in names - {
            c["sources"][0]["name"]
        }:
            raise ValueError
        if not all(isinstance(eid, str) and valid_entity_id(eid) for eid in ids(c)):
            raise ValueError
        if not valid(
            c | {k: v for k, v in effective(hass, c, shared).items() if k not in c}
        ):
            for k in c.get("inherit", []):
                c[k] = central(hass, c["profile"], shared)[k]
            if not valid(effective(hass, c, shared)):
                raise ValueError

    if any(
        src.get("ref") and src["ref"] not in refs
        for room in obj["rooms"]
        for src in room["sources"]
    ):
        raise ValueError


async def set_defaults(hass, d, skip=None):
    if DOMAIN not in hass.data:
        from homeassistant.helpers.storage import Store

        store = Store(hass, 1, "air_advisor.defaults")
        hass.data[DOMAIN] = {"store": store, "defaults": await store.async_load() or {}}
    sub = hass.data[DOMAIN]
    await sub["store"].async_save(d)
    old = sub["defaults"]
    sub["defaults"] = d
    if old.get("_preferred") != d.get("_preferred"):
        for ref in list(sub.get("references", {}).values()):
            ref.refresh_room()
    for e in entries(hass):
        c = e.options or e.data
        if (
            e.entry_id != skip
            and effective(hass, c, old) != effective(hass, c, d)
            and e.state.value == "loaded"
        ):
            await hass.config_entries.async_reload(e.entry_id)
