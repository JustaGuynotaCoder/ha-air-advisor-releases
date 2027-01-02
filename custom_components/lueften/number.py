"""Optional editing of the two room thresholds, never a device setpoint."""

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.const import EntityCategory
from homeassistant.exceptions import HomeAssistantError

from .equipment import valid_pair
from .sensor import BaseReading


class Threshold(BaseReading, NumberEntity):
    _attr_native_unit_of_measurement = "%"
    _attr_native_step = 1
    _attr_native_min_value = 40
    _attr_native_max_value = 70
    _attr_mode = NumberMode.BOX
    _attr_entity_category = EntityCategory.CONFIG
    _attr_entity_registry_enabled_default = False

    def __init__(self, room, entry, key):
        super().__init__(room, entry, key)
        self.entry = entry
        self.entity_id = self.entity_id.replace("sensor.", "number.", 1)

    @property
    def native_value(self):
        return self.coordinator.cfg[self.key]

    async def async_set_native_value(self, value):
        cfg = dict(self.entry.options or self.entry.data)
        cfg[self.key] = value
        if (
            not cfg.get("demand_id")
            or cfg.get("start_sensor")
            or not valid_pair(cfg.get("demand_start"), cfg.get("demand_stop"))
            or self.hass.data.get("lueften.restoring")
        ):
            raise HomeAssistantError(
                translation_domain="lueften", translation_key="invalid_pair"
            )
        self.hass.config_entries.async_update_entry(self.entry, options=cfg)


async def async_setup_entry(hass, entry, async_add_entities):
    room = entry.runtime_data
    if room.cfg.get("demand_id") and not room.cfg.get("start_sensor"):
        async_add_entities(
            Threshold(room, entry, key) for key in ("demand_start", "demand_stop")
        )
