"""Local versioned JSON exports. No file path from a client."""

import json
import os
import re
import stat
from contextlib import contextmanager, suppress
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from . import DOMAIN, entries
from .engine import DEFAULTS
from .settings import BASE, central, effective, valid


def folder(hass):
    return Path(hass.config.path("air_advisor_backups"))


LIMIT = 5_000_000


@contextmanager
def directory(path, create=False):
    if create:
        path.mkdir(mode=0o700, exist_ok=True)
    fd = os.open(path, os.O_DIRECTORY | os.O_NOFOLLOW | os.O_RDONLY)
    try:
        os.fchmod(fd, 0o700)
        yield fd
    finally:
        os.close(fd)


def save(path, data):
    payload = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False).encode()
    if len(payload) > LIMIT:
        raise ValueError
    with directory(path, True) as fd:
        token = uuid4().hex
        name = datetime.now().strftime("AA_%Y%m%d_%H%M%S_%f_") + token + ".json"
        tmp = "." + token
        handle = os.open(
            tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=fd
        )
        try:
            with os.fdopen(handle, "wb") as stream:
                stream.write(payload)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(tmp, name, src_dir_fd=fd, dst_dir_fd=fd)
            os.fsync(fd)
        finally:
            with suppress(FileNotFoundError):
                os.unlink(tmp, dir_fd=fd)
    return name


def allowed(name):
    return isinstance(name, str) and re.fullmatch(
        r"AA_[a-zA-Z0-9_-]{1,240}\.json", name
    )


def files(path):
    try:
        with directory(path) as fd, os.scandir(fd) as items:
            return sorted(
                (
                    p.name
                    for p in items
                    if allowed(p.name) and p.is_file(follow_symlinks=False)
                ),
                reverse=True,
            )
    except FileNotFoundError:
        return []


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError
    return result


def read(path, name):
    if not allowed(name):
        raise ValueError
    with directory(path) as fd:
        handle = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
        with os.fdopen(handle, "rb") as stream:
            meta = os.fstat(handle)
            if not stat.S_ISREG(meta.st_mode) or meta.st_size > LIMIT:
                raise ValueError
            raw = stream.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise ValueError
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique)


def export(hass):
    return {
        "format": "air_advisor/1",
        "defaults": hass.data[DOMAIN]["defaults"],
        "rooms": [dict(e.options or e.data) for e in entries(hass)],
    }


def validate(hass, obj):
    from .validation import check

    try:
        check(hass, obj)
        _validate(hass, obj)
    except (
        TypeError,
        KeyError,
        AttributeError,
        OverflowError,
        RecursionError,
        IndexError,
    ) as err:
        raise ValueError from err


def _validate(hass, obj):
    if not obj["rooms"]:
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
        name = c["room"].casefold()
        if name in seen:
            raise ValueError
        seen.add(name)
        profile = c["profile"]
        if profile == "reference":
            validate_reference(hass, c)
            if c["rid"] in refs or not valid(effective(hass, c, shared)):
                raise ValueError
            refs.add(c["rid"])
            continue
        if profile not in DEFAULTS or not valid(effective(hass, c, shared)):
            raise ValueError
        if (not c["sources"]) != (profile in ("monitor", "vent")):
            raise ValueError
        if len({c["temperature"], c["humidity"], c.get("absolute")}) != 3:
            raise ValueError
        mode = c.get("fire_mode", "none")
        if mode not in ("none", "external", "auto") or (
            mode == "external" and not c.get("signal")
        ):
            raise ValueError
        seen_refs = set()
        for src in c["sources"]:
            if "ref" in src:
                if src["ref"] in seen_refs:
                    raise ValueError
                seen_refs.add(src["ref"])
            elif (
                not src["temperature"]
                or not (src.get("humidity") or src.get("absolute"))
                or ("second_h" in src) != ("second_t" in src)
            ):
                raise ValueError
        if c.get("route") and c.get("alternate") not in {
            s["name"] for s in c["sources"][1:]
        }:
            raise ValueError
    if "_preferred" in shared and shared["_preferred"] not in refs:
        raise ValueError


async def set_defaults(hass, d, skip=None):
    hass.data["air_advisor.saving_defaults"] = True
    try:
        await _set_defaults(hass, d, skip)
    finally:
        hass.data.pop("air_advisor.saving_defaults", None)


async def _set_defaults(hass, d, skip=None):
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
