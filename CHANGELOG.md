# Changelog

[Deutsch](docs/CHANGELOG.de.md)

## [0.8.1](https://github.com/JustaGuynotaCoder/ha-lueften-releases/releases/tag/v0.8.1) (2027-01-02) · Preview

- Context-sensitive room settings with return navigation and separate device and automation forms.
- Mobile dehumidifier location, binary activity and power readings for learning filters.
- Optional persistent per-room dehumidification demand and two disabled local threshold numbers.
- [Active supply and confirmation for automations](docs/Entities-and-use-cases.md). Unknown or restored contacts no longer count as closed.
- Corrected dialog labels and headings; the selected room is identified in the description. Device control stays in Home Assistant.

## [0.8.0](https://github.com/JustaGuynotaCoder/ha-lueften-releases/releases/tag/v0.8.0) (2027-01-02) · Preview

- Estimated duration and cooling from comparable window openings. Details show learning progress and exclusions.
- Optional indications without contacts and filters for active appliances. Existing automation permissions are unchanged.
- Calculated surface temperature at 80% RH, with an optional sensor.
- [Setup, assumptions and limits](docs/Learning.md). Updated integration metadata.

## [0.7.0](https://github.com/JustaGuynotaCoder/ha-lueften-releases/releases/tag/v0.7.0) (2027-01-02) · Preview

Formerly Air Advisor. The new integration uses the `lueften` domain. Existing Air Advisor installations require a separate migration; this is not an in-place update. The migration tool is not included. Back up Home Assistant and keep the old installation until migration is verified. Measurements and advice follow the same rules.

## [0.6.4](https://github.com/JustaGuynotaCoder/ha-lueften-releases/releases/tag/v0.6.4) (2027-01-01)

Changes since 0.6.0:

- Room navigation stays in place, at the top or bottom, with a 10% screen margin. Native HA history opens from readings.
- Outdoor-only cards, selection and ordering of stations, per-room reading overrides, responsive columns, separate temperature and humidity trends and daily extremes, and optional color scheme.
- Better measurement quality hints and clearer comparison-source labels. History graphs and scroll position no longer reset on routine updates.
- Stronger configuration-backup validation and restore recovery, isolated invalid readings, more limited diagnostic attributes and improved handling of larger reference groups.
- Notification example, updated documentation, and regression tests.

Existing entity IDs and room settings are retained. Check that your own automations still behave as intended after updating. Back up HA before upgrading.

## [0.6.0](https://github.com/JustaGuynotaCoder/ha-lueften-releases/releases/tag/v0.6.0) (2026-12-31)

First public test release.

### Included in this version

- Room climate readings, including dew point and absolute humidity, and recommendations on when to air a room.
- Shared outdoor reference from several sensors. Temperature can be averaged from paired sensors, with a temperature-only fallback. Absolute humidity can use the highest valid reading.
- Ventilation advice based on the actual source of incoming air. Compare other sources separately or use window and door contacts to change the active source.
- Room-specific humidity and temperature limits, optional hysteresis, confirmation times and checks for old or missing readings.
- Optional fireplace detection and window-contact statistics.
- Monitoring of fans with their own controller: Stoßlüften observes how long the room takes to dry and can compare similar humidity rises.
- Dashboard with room and outdoor readings, daily temperature and humidity highs and lows, and a view of individual measurements.
- English and German interface, documentation and optional notification blueprints.

Tested in isolated Home Assistant Core 2026.2.3 installations. This is a pre-release. Stoßlüften does not switch devices; keep existing control and protection rules in place until their replacements have been tested.

### Documentation added after the release

- A guide to the individual entities, their intended uses and examples of less common room setups, in English and German.
- Rewritten setup and usage guides in both languages.
