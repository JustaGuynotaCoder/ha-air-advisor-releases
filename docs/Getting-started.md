# Air Advisor: setup and usage

[Detailed German guide](Anleitung-und-Entwicklung.md) · [Project overview](../README.md) · [Entities and use cases](Entities-and-use-cases.md)

## Installing 0.6.0

This is a test release, licensed under GPL-3.0-only. It was tested in isolated Home Assistant Core 2026.2.3 instances. Back up your HA setup first.

There are two ways to install it:

- **HACS / Marketplace:** Add `https://github.com/JustaGuynotaCoder/ha-air-advisor-releases` as a custom integration repository. Choose version 0.6.0 (enable pre-releases in the version picker if necessary), install it and restart HA. Check that the right version is installed. It isn't in the official catalog.
- **Manually:** Download the installation ZIP from the release page, extract it and copy the entire `custom_components/air_advisor` directory to `/config/custom_components/`. Restart HA.

## Setting up rooms

1. Go to **Settings → Devices & services → Add integration → Air Advisor**. If you have outdoor sensors, you can start by setting up a shared outdoor reference. Then add rooms and choose their temperature and humidity sensors.
2. Choose how you want the room assessed and where the air comes from. A second pair of sensors within the same source is meant to measure **the same place**. If you want to compare the air in the next room with outdoor air, add a separate source. The active source changes only if you've set up a contact to switch it.
3. Reload the browser/app and add the Air Advisor card in the dashboard editor. Choose the rooms or labels you want to see. You can also select the outdoor reference; `outdoor: auto` uses your preferred one.
4. If you have a fan that already has its own controller, select **Monitor automatic ventilation** in the room settings. Changing an existing room to this method removes its previous supply-source assignments. Under **Ventilation monitoring** you can add fan status, power, a door contact and a pair measuring incoming air if you have them. AA uses the preferred outdoor reference by default if there is one, unless you turn that off or assign an outdoor pair yourself.
5. You don't need to enable every additional entity. Pick the ones your automations actually use. The [entity guide](Entities-and-use-cases.md) explains why they exist. AA doesn't switch devices. Don't remove existing control and protection rules until you've checked the new values and timings against them.
6. If you want the notification blueprints, copy `blueprints/automation/air_advisor/` from the separate blueprint archive to `/config/blueprints/automation/air_advisor/` (copy the contents if the destination already exists). Choose one language per notification. English and the original German blueprint paths are provided; no automation is created just by copying them. Avoid adding a second notification or confirmation wait for something you already do.

The configuration and card use the Home Assistant language. Actual measurements matter, not the fact that a device has been told to switch on. If required readings are old or missing, AA may not be able to give advice.

## Updating

Keep your existing integration entries, room configuration and dashboard. Back up the old integration directory, replace the whole directory with the matching version, restart HA and refresh the browser/app. Check source assignments and measurement quality limits after updating. A recommendation appearing in a card is not reason enough to remove an automation that already works.

## What changed in 0.6.0?

### The dashboard

Room details now show the highest and lowest temperature and relative humidity actually observed today. In the card editor you'll find the outdoor display directly below the view selector.

New rooms don't guess the neighbouring supply room from an abbreviation. The station list follows your configured order and labels. Leave labels blank and AA will number the stations.

### Outdoor reference

You can choose paired temperature mean to average valid thermometers assigned to humidity pairs. If all those temperature readings are invalid, AA uses the first valid remaining temperature station. A temperature-only reading never provides humidity. Separately, you can choose the highest absolute humidity from the valid readings. This is useful if you want to err on the side of caution about drying. Existing aggregation methods work as before.

### Monitoring a fan that has its own controller

The point is to see how quickly the room dries, not to take over the fan. AA starts observing when absolute humidity rises by 1 g/m³ above the lowest reading in the previous 15 minutes. It finishes once humidity stays within 0.3 g/m³ of that starting level for two minutes; the first return to that range determines the observed duration.

Damp supply air can limit how far the room dries. If you haven't assigned an inlet measurement, AA doesn't assume its humidity. Relative humidity above 70% for two hours produces a separate persistent-humidity hint. Neither that nor slow drying on its own proves a fan fault.

Learning compares the baseline, size of the humidity rise and room temperature, and when available the inlet humidity, outdoor temperature/humidity and door state. It takes at least five comparable completed events to calculate the median. A repeated slow-drying warning requires more than 30 minutes, more than 1.6 times the median and one previous similarly slow event among the two most recent matches. Turn off learning if you don't want that comparison.

AA discards an ongoing observation if indoor readings become invalid, a gap exceeds 20 minutes or the room hasn't recovered within six hours. Duration statistics cover up to 100 events within 90 days. Peak humidity and time above 70% cover observed time since the measurement combination was set up. Change the assigned sensors or leave this monitoring method and the monitoring statistics reset. You'll find the observation in the Room climate entity's `vent` attribute.

### Blueprints and reports

Optional notification blueprints remain available in English and German. Install them manually as described above. Before sharing an error report, remove personal room names, addresses and entity IDs. Don't attach a complete backup to a public issue.

## Release 0.5.2

- Coloured room icons and more readable room details.
- Clearer distinction between the actual supply air and a separate comparison source.
- An age warning on a comparison-only source no longer blocks confirmation of a valid active source.
- Improved identification of additional sensors that measure different locations.
- Further outside reference and control-equivalence work remained under review.
