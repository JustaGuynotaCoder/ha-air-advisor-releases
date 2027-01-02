"""Indicators only. No actuation or ventilation authorisation."""

from homeassistant.components.binary_sensor import BinarySensorEntity

from .sensor import BaseReading


class Indicator(BaseReading, BinarySensorEntity):
    @property
    def is_on(self):
        return self.reading_value()

    @property
    def icon(self):
        return {
            "fire": "mdi:fire",
            "blocked": "mdi:timer-lock-outline",
            "drier": "mdi:water-minus",
            "dehumidification_demand": "mdi:water-percent-alert",
        }.get(self.key, "mdi:information-outline")


async def async_setup_entry(hass, entry, async_add_entities):
    room = entry.runtime_data
    if room.cfg["profile"] in ("monitor", "vent", "reference"):
        items = [
            Indicator(room, entry, k)
            for k in (
                ["fault", "backup"] if room.cfg["profile"] == "reference" else ["fault"]
            )
        ]
        for item in items:
            item._attr_entity_registry_enabled_default = False
        async_add_entities(items)
        return
    indicators = [
        Indicator(room, entry, "drier", i) for i in range(len(room.cfg["sources"]))
    ]
    if room.cfg.get("demand_id"):
        indicators.append(Indicator(room, entry, "dehumidification_demand"))
    if room.cfg.get("fire_mode") in ("auto", "external"):
        indicators.append(Indicator(room, entry, "fire"))
    if room.cfg.get("fire_mode") == "auto":
        indicators.append(Indicator(room, entry, "blocked"))
    for k in (
        "recommended",
        "stable",
        "short_only",
        "high",
        "low",
        "cold",
        "hot",
        "temp_limit",
        "fire_limit",
        "backup",
        "fault",
        "opened",
        "close",
        "co2_high",
    ):
        if k in ("opened", "close") and not room.cfg.get("windows"):
            continue
        if k == "co2_high" and not room.cfg.get("co2"):
            continue
        if k == "fire_limit" and room.cfg.get("fire_mode") not in ("auto", "external"):
            continue
        item = Indicator(room, entry, k)
        item._attr_entity_registry_enabled_default = False
        indicators.append(item)
    async_add_entities(indicators)
