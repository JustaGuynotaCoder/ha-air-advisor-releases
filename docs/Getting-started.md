# Stoßlüften: setup and usage

[How timing, learning and the 80% surface temperature work](Learning.md)

**Updating from 0.7.0 or 0.8.0** · Back up HA and replace only the lueften directory. Restart and reload the dashboard. Existing rooms and contacts are kept. No migration tool is needed for this update.

[Detailed German guide](Anleitung-und-Entwicklung.md) · [Project overview](../README.md) · [Entities and use cases](Entities-and-use-cases.md)

## Settings in 0.8.1

Choose **Stoßlüften → room entry → Configure**. The description identifies the selected room. Display-only rooms offer **Room and sensors** and **Diagnostics and management**. Automatic ventilation monitoring adds its own settings.

Assign window and routing contacts under **Room and sensors**. Choose the active source and switching under **Supply air**. **Room climate** covers thresholds, cooling, fireplace and hysteresis. **Ventilation** covers detection, closing advice, learning and delays. Use **Devices and automations** for optional fan, dehumidifier, demand and external control inputs.

Use **← Back** in submenus. In a form, select **Return to menu without saving** and press **OK** to discard the draft. Saving ends the flow. Shared settings cover rooms, outdoor air, room climate, ventilation, measurements and management. Edit existing outdoor stations on their reference entry.

### Devices and automations

For a fixed unit leave both location fields empty. For a mobile dehumidifier assign the same location entity in each room and supply the exact matching value for that room. A location without a match value is display only. Activity takes precedence over a switch. On means active for a binary sensor. Power must reach the configured threshold in W. A remote device does not affect learning. Unknown location or local activity pauses learning and a location change invalidates a session. Assign each appliance only once.

**External automations** reports whether the controller is enabled and its own waiting reason. The actual fan state is separate. Priority timers show an end time or paused remaining duration. Control, interlocks and emergency operation stay in HA.

[Demand, thresholds and automation attributes](Entities-and-use-cases.md)

## Installing 0.8.1

This is a test release, licensed under GPL-3.0-only. It was tested in isolated Home Assistant Core 2026.2.3 instances. Back up your HA setup first.

Upgrading from Air Advisor 0.6.x requires a separate migration because the domain and entity IDs change. The migration tool is not included in this release. Do not update an existing HACS installation in place; keep the old integration until you have a verified migration plan. For a fresh install, use the ZIP directly.

- **HACS / Marketplace:** For a fresh install, add `https://github.com/JustaGuynotaCoder/ha-lueften-releases` as a custom integration repository. Choose version 0.8.1 (enable pre-releases in the version picker if necessary), install it and restart HA. Check that the right version is installed. It isn't in the official catalog.
- **Manually:** Download the installation ZIP from the release page, extract it and copy the entire `custom_components/lueften` directory to `/config/custom_components/`. Restart HA.

## Setting up rooms

1. Go to **Settings → Devices & services → Add integration → Stoßlüften**. If you have outdoor sensors, you can start by setting up a shared outdoor reference. Then add rooms and choose their temperature and humidity sensors.
2. Choose how you want the room assessed and where the air comes from. A second pair of sensors within the same source is meant to measure **the same place**. If you want to compare the air in the next room with outdoor air, add a separate source. The active source changes only if you've set up a contact to switch it.
3. Reload the browser/app and add the Stoßlüften card in the dashboard editor. Choose the rooms or labels you want to see. You can also select the outdoor reference; `outdoor: auto` uses your preferred one.
4. If you have a fan that already has its own controller, select **Monitor automatic ventilation** in the room settings. Changing an existing room to this method removes its previous supply-source assignments. Under **Ventilation monitoring** you can add fan status, power, a door contact and a pair measuring incoming air if you have them. Stoßlüften uses the preferred outdoor reference by default if there is one, unless you turn that off or assign an outdoor pair yourself.
5. You don't need to enable every additional entity. Pick the ones your automations actually use. The [entity guide](Entities-and-use-cases.md) explains why they exist. Stoßlüften doesn't switch devices. Don't remove existing control and protection rules until you've checked the new values and timings against them.
6. If you want the notification blueprints, copy `blueprints/automation/lueften/` from the separate blueprint archive to `/config/blueprints/automation/lueften/` (copy the contents if the destination already exists). Choose one language per notification. Both languages use the new blueprint directory; no automation is created just by copying them. Avoid adding a second notification or confirmation wait for something you already do.

Stoßlüften uses the Home Assistant language. The card supports English and German; for other languages it uses English. There is no separate language selector in Stoßlüften. Actual measurements matter, not the fact that a device has been told to switch on. If required readings are old or missing, Stoßlüften may not be able to give advice.

## Updating within the lueften domain

Keep your existing integration entries, room configuration and dashboard. Back up the old integration directory, replace the whole directory with the matching version, restart HA and refresh the browser/app. Check source assignments and measurement quality limits after updating. A recommendation appearing in a card is not reason enough to remove an automation that already works.

## Room navigation, measurement quality and backups

**Details and history → Room navigation** places the arrows and close button at the top (default) or bottom of the room dialog, with a 10% viewport margin. The controls stay in place as you switch rooms, scroll or expand history. A single room only needs the close button. The setting is per card and applies to popups in compact and overview layouts. In YAML, add `navigation_position: bottom` to an existing card or remove the line to return to the default.

- The outdoor reference checks measurements independently. Valid inputs remain usable. A decision requiring humidity stays blocked if all humidity readings are unusable.
- Restore validates settings before applying them and checks for changes since preview. Existing entries are backed up before the import. Stoßlüften attempts to roll back on failure and reports incomplete recovery. Keep a full HA backup before updating.
- External device states are read only. They can suspend learning. Demand and the stop threshold can affect comparison with hysteresis. The card follows your Home Assistant language preference.

## Choosing room readings and layout

- **Display and readings** combines filters, symbols and optional room readings. Compact and overview cards can display daily low and high values for temperature and relative humidity separately, together with individual hourly trends, dew point and CO₂. Missing optional readings are skipped.
- Under **Individual room overrides**, select **Add room**. Each reading can inherit its card setting or be shown or hidden. **Restore card defaults** clears that room’s overrides on this card. Other cards, advice and automations remain unchanged.
- Under **Layout → Room columns**, choose one column, automatic layout or a limit of two or three columns. Automatic uses at least 330 pixels per column. Manual limits use at least 280 pixels. A narrow card falls back to one column.
- **Details and history → Show targets and allowed ranges** adds numbers to the temperature and humidity scales in room details. Neutral room icons use ice blue. Invalid readings use gray.
- Enabled extra readings also appear in rooms with ventilation advice. The default dew point setting still depends on room type. Existing `columns: true` maps to automatic. The legacy `show_trend` remains the fallback for both `show_temp_rate` and `show_rh_rate`.

Example using a placeholder Stoßlüften room entity ID.

```yaml
type: custom:lueften-card
view: overview
columns: 2
show_day: true
show_day_rh: false
room_overrides:
  sensor.lueften_example_status:
    show_day_rh: true
    show_dew: true
```

## Outdoor display and history

### Outdoor readings

In **Edit card → Outdoor readings**, choose the calculated reference, all stations, both, a custom selection or no outdoor readings. The original columns remain available on existing cards. A display change leaves the reference calculation and advice untouched.

- Choose **View → Outdoor readings only** for a standalone outdoor card. If several groups exist, select a fixed group or follow the default.
- In **Custom selection**, select the individual stations and optionally the calculated reference. Use the arrows to reorder stations. Switching to a different group clears the previous station selection.
- Show temperature, relative humidity, absolute humidity and optionally dew point. Temperature-only stations show their temperature when selected. Turn off **Expand stations below reference** to see a single table. New overview cards in the visual editor start with expandable stations when outdoor readings appear automatically.
- Tap a linked value for its HA history or hold it to open the corresponding device. **Details** shows all sources for the group and lets you switch metrics. Calculated values without an active entity have no separate history.

For a standalone reference card, use the following configuration.

```yaml
type: custom:lueften-card
view: outdoor
title: Outside
outdoor: auto
outdoor_display: reference
```

For a custom selection, use `outdoor_display: custom` and list the temperature entity IDs under `outdoor_stations`. Set `outdoor_reference: true` to include the reference. Use `outdoor_expand: false` for the table. The other display modes are `stations`, `both`, `legacy` and `"off"`. Cards without this setting use the original outdoor display with columns for the three readings.

### Colors and history

Choose **Display and readings → Color scheme**. The default `opportunity` shows ventilation advice in green. Choose `color_scheme: action` for red when ventilation is recommended and green when advised against. Optional advice, sensor warnings and automatic ventilation monitoring keep their colors.

The open room and outdoor dialogs preserve the history graph and scroll position across reading updates.

## Using the card and adjusting room settings

- Tap the room name for details. Header arrows cycle through visible rooms in the current card order. A single room has no arrows. The dashboard stays in place while the dialog scrolls.
- Tap a linked reading for Home Assistant history. Hold it for the device page. An entity without a device opens its own dialog. Calculated values without an enabled entity have no separate history. The quality section links to individual sensors.
- The editor separates room filters, order, readings and history. Set `history_mode` to `auto`, `open`, `closed`, `remember` or `hidden`. Automatic opens charts for monitoring and outdoor views. Remember stores the last choice per room or outdoor metric in this browser. The legacy `history_open` boolean still applies when the new option is absent.
- Daily extremes and hourly trends are in room details by default. Existing explicit `show_day` and `show_trend` settings still work. The displayed start time tracks the current advice since room loading or the last change. Automation delays are independent.
- Differences name the supply source. Open its section to see room minus supply in brackets next to absolute humidity and supply humidity at room temperature. Positive means drier supply.
- Choose **Name stations** in an outdoor reference to set display names up to 32 characters. Clear a name to restore automatic numbering. The outdoor view explains which measurements are used for each metric.
- Tap a quality indicator to review affected sensors. Yellow indicates a warning, red an unavailable assessment. Timing differences between stations are reported separately from gaps within a pair. Strict mode still rejects excessive gaps. Existing age limits apply.
- Room limits show whether they follow shared defaults. Select individual overrides to reset them. Diagnostics are under **Diagnostics and management**. You do not need additional entities or notification blueprints to change these settings.

## Outdoor reference and ventilation monitoring

### The dashboard

Room details now show the highest and lowest temperature and relative humidity actually observed today. In the current card editor, outdoor display options are under **Outdoor readings**.

Choose the source of incoming air when setting up a room. The station list follows your configured order and labels. Leave labels blank and Stoßlüften will number the stations.

### Outdoor reference

You can choose paired temperature mean to average valid thermometers assigned to humidity pairs. If all those temperature readings are invalid, Stoßlüften uses the first valid remaining temperature station. A temperature-only reading never provides humidity. Separately, you can choose the highest absolute humidity from the valid readings. This is useful if you want to err on the side of caution about drying. Other aggregation methods are still available.

### Monitoring a fan that has its own controller

The point is to see how quickly the room dries, not to take over the fan. Stoßlüften starts observing when absolute humidity rises by 1 g/m³ above the lowest reading in the previous 15 minutes. It finishes once humidity stays within 0.3 g/m³ of that starting level for two minutes; the first return to that range determines the observed duration.

Damp supply air can limit how far the room dries. If you haven't assigned an inlet measurement, Stoßlüften doesn't assume its humidity. Relative humidity above 70% for two hours produces a separate persistent-humidity hint. Neither that nor slow drying on its own proves a fan fault.

Learning compares the baseline, size of the humidity rise and room temperature, and when available the inlet humidity, outdoor temperature/humidity and door state. It takes at least five comparable completed events to calculate the median. A repeated slow-drying warning requires more than 30 minutes, more than 1.6 times the median and one previous similarly slow event among the two most recent matches. Turn off learning if you don't want that comparison.

Stoßlüften discards an ongoing observation if indoor readings become invalid, a gap exceeds 20 minutes or the room hasn't recovered within six hours. Duration statistics cover up to 100 events within 90 days. Peak humidity and time above 70% cover observed time since the measurement combination was set up. Change the assigned sensors or leave this monitoring method and the monitoring statistics reset. You'll find the observation in the Room climate entity's `vent` attribute.

### Blueprints and reports

Optional notification blueprints are available in English and German. Install them manually as described above. Before sharing an error report, remove personal room names, addresses and entity IDs. Don't attach a complete backup to a public issue.

## Supply air and comparison sources

Use the source of the incoming air for the actual recommendation. A separate comparison source helps you assess other options without changing the recommendation. An age warning on a comparison-only source does not block confirmation of a valid active source. A second sensor pair must measure the same location.
