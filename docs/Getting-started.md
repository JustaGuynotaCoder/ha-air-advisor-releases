# Air Advisor — setup and usage

[German detailed guide](Anleitung-und-Entwicklung.md) · [Project overview](../README.md) · [Entities and use cases](Entities-and-use-cases.md)

## Installation · 0.6.0 preview · GPL-3.0-only

Back up Home Assistant first. For manual installation, extract the installation archive, copy `custom_components/air_advisor` into `/config/custom_components/` and restart Home Assistant. Reload the dashboard.

For HACS or Marketplace, open the custom repositories menu, add `https://github.com/JustaGuynotaCoder/ha-air-advisor-releases` as an integration. Select the 0.6.0 pre-release (enable pre-releases in the version picker if needed) and install Air Advisor. Restart Home Assistant. Check the installed version before continuing. This preview is not a catalog listing.

In **Settings → Devices & services → Add integration**, select **Air Advisor**. Start with a shared outdoor reference or add a room. Optional notification blueprints are supplied separately.

Tested in isolated Home Assistant Core 2026.2.3 instances. Keep independent safety and control systems in place.

## Getting started

1. Back up Home Assistant. For manual installation, copy the complete `custom_components/air_advisor` directory from the matching release archive to `/config/custom_components/`, restart Home Assistant and reload the frontend.
2. Go to Settings → Devices & services → Add integration → Air Advisor. Configure a shared outdoor reference if you have outdoor sensors, then add rooms with their actual temperature and humidity sensors.
3. Select the room's assessment method and primary supply-air source. A second sensor pair is for measurements **at the same location**; add a separate comparison source for outdoor air or another room. An alternative source changes the active recommendation only when you configure a contact-driven switch.
4. Add the Air Advisor card in the dashboard editor. Select rooms or labels and choose the desired outdoor reference under the card's outdoor settings. Use `outdoor: auto` to show the preferred reference.
5. For an independently controlled fan, choose **Monitor automatic ventilation** under the room settings. Switching to a monitoring mode removes previous supply routes for that room. Under **Ventilation monitoring**, optionally add fan status, power, a door contact and a pair measuring incoming air. The default outdoor reference is used when available unless disabled or replaced by an explicit outdoor pair.
6. Existing Home Assistant actions and safety interlocks should remain active until sensor equivalence and timing have been verified in the particular installation. Additional automation indicators are disabled by default; enable only those needed.
7. Optional English notification blueprints are supplied in `blueprints/automation/air_advisor/`. The original German blueprints retain their paths for compatibility. Avoid duplicating an existing notification or confirmation delay.

Use Home Assistant's language preference for the card and translated configuration labels. The calculation uses physical readings, not commands. Missing or stale measurements may prevent an actionable recommendation.

## Updating

Keep the existing integration entries, configuration and dashboards. Replace the whole integration directory, restart Home Assistant and refresh the browser/app. Review the configured sensor quality limits and source selection after updates. Do not remove existing control logic merely because a recommendation appears on screen.

## Changes in 0.6.0

- Room details show today's observed low and high for temperature and relative humidity. The card editor now places outdoor display directly below the view selector.
- Choose paired temperature mean to average valid thermometers configured with humidity sensors. A temperature-only sensor is a backup when all paired thermometers are unavailable. Choose highest absolute humidity separately to use the dampest valid location. Existing methods retain their behavior.
- New rooms no longer infer a neighboring supply room from an abbreviation. The station list uses configured order and labels. Labels left blank receive numbers.
- A rise of 1 g/m³ within 15 minutes starts an observation. Returning to within 0.3 g/m³ of the pre-event minimum for two minutes ends it. A similarly humid inlet can limit drying. Persistent humidity above 70% for two hours warrants checking the room. Humidity alone cannot establish a fan fault.
- Learning compares room temperature, baseline and spike size plus available inlet humidity, outdoor temperature and humidity, and door state. At least five comparable completed events are needed for a median. A slow warning requires more than 30 minutes and 1.6 times the median plus a prior slow event among the two most recent matches. Turn off learning to skip this comparison.
- Invalid indoor data, gaps over 20 minutes or six hours without recovery discard the event. Duration statistics cover up to 100 events within 90 days. Peak humidity and time above 70% cover observed time since setup. Changing sensors or leaving this mode resets the monitoring statistics. The room status sensor exposes monitoring details in its `vent` attribute.
- Install optional blueprints manually under `/config/blueprints/automation/air_advisor/`. Choose one language per notification. Review all backup contents locally and never attach them to public issues.

## Release 0.5.2

- Colored room icons, simplified detailed values and clearer configuration of supply versus comparison sources.
- Optional independent source comparison; its age warning no longer suppresses active-source confirmation.
- Improved identification of additional sensors that measure different locations.
- Further outside reference and control-equivalence work remains under review.
