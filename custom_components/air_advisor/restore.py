"""Apply a confirmed configuration with a rollback journal."""

import asyncio
import logging
from copy import deepcopy

from homeassistant.config_entries import SOURCE_USER
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers.storage import Store

from . import DOMAIN, backup, ensure_admin, entries
from .onboarding import ApprovedRoom
from .settings import effective, valid
from .validation import MAX_ROOMS

_LOGGER = logging.getLogger(__name__)


def snapshot(hass):
    return deepcopy(
        (
            {
                e.entry_id: (
                    e.title,
                    dict(e.data),
                    dict(e.options),
                    e.disabled_by,
                    e.unique_id,
                )
                for e in entries(hass)
            },
            hass.data.get(DOMAIN, {}).get("defaults", {}),
        )
    )


async def restore(flow):
    hass = flow.hass
    if (
        hass.data.get("air_advisor.restoring")
        or hass.data.get("air_advisor.saving_defaults")
        or snapshot(hass) != flow.snapshot
    ):
        return "areas_changed"
    old, defaults = flow.snapshot
    shared = flow.payload["defaults"]
    updates = {i: c for i, c in flow.plan if i}
    if len(old) + len(flow.plan) - len(updates) > MAX_ROOMS or any(
        not valid(effective(hass, c, shared))
        for i, c in flow.before
        if i not in updates
    ):
        return "bad_backup"
    try:
        backup.validate(hass, flow.payload)
    except ValueError:
        return "bad_backup"
    hass.data["air_advisor.restoring"] = True
    try:
        if old:
            try:
                await hass.async_add_executor_job(
                    backup.save, backup.folder(hass), deepcopy(backup.export(hass))
                )
            except (OSError, ValueError, TypeError):
                return "write_error"
        if snapshot(hass) != flow.snapshot:
            return "areas_changed"
        return await apply(hass, flow, updates, shared, defaults)
    finally:
        hass.data.pop("air_advisor.restoring", None)


async def apply(hass, flow, updates, shared, defaults):
    manager = hass.config_entries
    state = hass.data.get(DOMAIN, {})
    store = state.get("store") or Store(hass, 1, "air_advisor.defaults")
    affected = [e for e in entries(hass) if e.entry_id in updates or defaults != shared]
    affected.sort(key=lambda e: (e.options or e.data)["profile"] != "reference")
    if any(e.state.value not in ("loaded", "not_loaded") for e in affected):
        return "areas_changed"
    previous = {e.entry_id: (e.title, dict(e.options)) for e in affected}
    stopped = []
    added = []
    written = []
    saving = False
    try:
        for e in reversed(affected):
            if e.state.value == "loaded":
                if not await manager.async_unload(e.entry_id):
                    raise RuntimeError
                stopped.append(e)
        if snapshot(hass) != flow.snapshot:
            raise RuntimeError
        if shared != defaults:
            saving = True
            await store.async_save(shared)
            if snapshot(hass) != flow.snapshot:
                raise RuntimeError
            state["defaults"] = shared
        for e in affected:
            if c := updates.get(e.entry_id):
                written.append(e)
                manager.async_update_entry(e, options=c, title=c["room"])
        for eid, c in sorted(
            flow.plan, key=lambda pair: pair[1]["profile"] != "reference"
        ):
            if eid:
                continue
            before = {e.entry_id for e in entries(hass)}
            try:
                result = await manager.flow.async_init(
                    DOMAIN,
                    context={"source": SOURCE_USER},
                    data=ApprovedRoom(c, restoring=True),
                )
            finally:
                added.extend(
                    e
                    for e in entries(hass)
                    if e.entry_id not in before and dict(e.data) == c
                )
            if (
                result["type"] != FlowResultType.CREATE_ENTRY
                or result["result"] not in added
                or result["result"].state.value != "loaded"
            ):
                raise RuntimeError
        for e in reversed(stopped):
            if not await manager.async_setup(e.entry_id):
                raise RuntimeError
        if added:
            await ensure_admin(hass)
        return "restored"
    except (Exception, asyncio.CancelledError) as err:
        _LOGGER.warning(
            "Restore interrupted (%s). Reverting configuration", type(err).__name__
        )
        complete = True
        for e in reversed(added):
            try:
                result = await manager.async_remove(e.entry_id)
                if result.get("require_restart"):
                    complete = False
            except Exception as failure:  # noqa: BLE001 - attempt every independent recovery step
                _LOGGER.error(
                    "Restore recovery step failed (%s)", type(failure).__name__
                )
                complete = False
        for e in stopped:
            try:
                if e.state.value != "not_loaded" and not await manager.async_unload(
                    e.entry_id
                ):
                    complete = False
            except Exception as failure:  # noqa: BLE001 - attempt every independent recovery step
                _LOGGER.error(
                    "Restore recovery step failed (%s)", type(failure).__name__
                )
                complete = False
        for e in written:
            try:
                title, options = previous[e.entry_id]
                manager.async_update_entry(e, options=options, title=title)
            except Exception as failure:  # noqa: BLE001 - attempt every independent recovery step
                _LOGGER.error(
                    "Restore recovery step failed (%s)", type(failure).__name__
                )
                complete = False
        if saving:
            try:
                hass.data.get(DOMAIN, state)["defaults"] = defaults
                await store.async_save(defaults)
            except Exception as failure:  # noqa: BLE001 - attempt every independent recovery step
                _LOGGER.error(
                    "Restore recovery step failed (%s)", type(failure).__name__
                )
                complete = False
        for e in reversed(stopped):
            try:
                if not await manager.async_setup(e.entry_id):
                    complete = False
            except Exception as failure:  # noqa: BLE001 - attempt every independent recovery step
                _LOGGER.error(
                    "Restore recovery step failed (%s)", type(failure).__name__
                )
                complete = False
        if isinstance(err, asyncio.CancelledError):
            raise
        return (
            "restore_failed"
            if complete and snapshot(hass) == flow.snapshot
            else "rollback_failed"
        )
