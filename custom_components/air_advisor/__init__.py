"""Air Advisor, one configuration entry per room."""

from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url, remove_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.const import Platform
from homeassistant.helpers import config_validation as cv

DOMAIN = "air_advisor"
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
CARD = "/air_advisor/air-advisor.js?v=0.6.4"
PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR]


async def async_setup(hass, config):
    from homeassistant.helpers.storage import Store

    store = Store(hass, 1, "air_advisor.defaults")
    hass.data[DOMAIN] = {"store": store, "defaults": await store.async_load() or {}}
    from .quality import Cadence

    cadence = Cadence(hass)
    await cadence.load()
    hass.data[DOMAIN]["cadence"] = cadence
    await hass.http.async_register_static_paths(
        [StaticPathConfig("/air_advisor", str(Path(__file__).parent / "www"), False)]
    )
    hass.data[DOMAIN]["cards"] = set()
    return True


def entries(hass):
    return [
        e
        for e in hass.config_entries.async_entries(DOMAIN)
        if e.data.get("profile") != "admin"
    ]


async def ensure_admin(hass):
    from homeassistant.config_entries import SOURCE_SYSTEM

    if not any(
        e.data.get("profile") == "admin"
        for e in hass.config_entries.async_entries(DOMAIN)
    ):
        await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": SOURCE_SYSTEM}, data={}
        )


async def async_setup_entry(hass, entry):
    if entry.data.get("profile") == "admin":
        return True
    state = hass.data[DOMAIN]
    if not state.get("creating_admin") and not hass.data.get("air_advisor.restoring"):
        state["creating_admin"] = True

        async def create():
            try:
                await ensure_admin(hass)
            finally:
                state["creating_admin"] = False

        hass.async_create_task(create())
    from .reference import Reference
    from .sensor import Room

    kind = (
        Reference if (entry.options or entry.data)["profile"] == "reference" else Room
    )
    entry.runtime_data = kind(hass, entry)
    await entry.runtime_data.start(entry)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    cards = state["cards"]
    if not cards:
        add_extra_js_url(hass, CARD)
    cards.add(entry.entry_id)
    entry.async_on_unload(entry.add_update_listener(_reload))
    return True


async def _reload(hass, entry):
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass, entry):
    if entry.data.get("profile") == "admin":
        return True
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False
    cards = hass.data[DOMAIN]["cards"]
    cards.discard(entry.entry_id)
    if not cards:
        remove_extra_js_url(hass, CARD)
    if entry.runtime_data.cfg["profile"] == "reference":
        from homeassistant.helpers.dispatcher import async_dispatcher_send

        from .reference import SIGNAL

        rid = entry.runtime_data.rid
        hass.data[DOMAIN]["references"].pop(rid, None)
        async_dispatcher_send(hass, SIGNAL + rid)
        return True
    await entry.runtime_data.statistics.async_save(entry.runtime_data.advice.stats)
    if entry.runtime_data.cfg.get("fire_mode") == "auto":
        await entry.runtime_data.store.async_save(entry.runtime_data.fire.deadlines)
    return True


async def async_remove_entry(hass, entry):
    from homeassistant.helpers.storage import Store

    await Store(hass, 1, f"{DOMAIN}.{entry.entry_id}").async_remove()
    await Store(hass, 1, f"{DOMAIN}.stats.{entry.entry_id}").async_remove()
