# Stoßlüften | When to Air Out

[How timing, learning and the 80% surface temperature work](docs/Learning.md)

**Updating from 0.7.0 or 0.8.0** · Back up HA and replace only the lueften directory. Restart and reload the dashboard. Existing rooms and contacts are kept. No migration tool is needed for this update.

Local indoor climate, humidity and ventilation advice for Home Assistant.

[Deutsch](docs/README.de.md)

![Stoßlüften](custom_components/lueften/brand/icon.png)

Opening a window isn't always a good idea. Sometimes you make the room more humid or merely cool it down. I wanted Home Assistant to work out when it actually makes sense to air a room. Stoßlüften does that with the climate sensors you already have. It runs locally.

## What it does

- Shows temperature, relative and absolute humidity, dew point and the day's highs and lows.
- Combines several outdoor sensors into one reference, which can be used in several rooms.
- Tells you when the outdoor air, or air coming from the next room, is suitable for airing. You can set different temperature and humidity limits for different rooms.
- Can change which supply-air source it uses based on a window or door contact you assign.
- Lets you see how long windows have been open, whether airing has helped and whether any measured values are too old to trust.
- Can take a fireplace into account.
- If a fan has its own controller, Stoßlüften can observe how long it takes the room to dry after a rise in humidity. Outside and supply-air conditions can be included if you have the sensors.
- Shows individual rooms or the whole house on the same dashboard.
- Learns approximate airing duration and expected cooling from suitable window openings and explains discarded observations. Optionally detects possible airings without contacts (without learning a duration).
- Calculates the temperature at which a surface would reach 80% relative humidity. It does not measure wall temperature.
- Accounts for a mobile dehumidifier at its configured location and can use actual device activity or measured power.
- Optionally calculates and remembers room-specific dehumidification demand; exposes active supply and confirmation for use in automations.

- Choose only the calculated outdoor reference, selected stations or both, including an outdoor-only card.
- Choose readings per card or room and place the navigation at the top or bottom of the room dialog.

## In progress

I'd like to get rid of as many unnecessary template sensors and helpers as possible. HA ought to have these values available without everyone having to write the same templates.

Stoßlüften tells you when ventilation makes sense. What you do with that information is up to you or your automations. It does not switch devices itself.

## Why I made this

My username **JustaGuynotaCoder** isn't a joke. I hate programming. Unfortunately, I couldn't find a solution that did what I needed, so here I am, doing this shit anyway. I decide what the integration should do and test whether it actually works. LLMs write the code.

Anyone who has a problem with that can go to hell. Programmers are responsible for all the evil in the world anyway.

## Example · Get a push notification when it’s time to ventilate

Enable **Ventilation confirmed** for the bedroom. Create an automation from the **Stoßlüften · Ventilation recommended** blueprint, select that sensor and enter the room name. Leave the additional wait at **0 minutes**. Stoßlüften already waits three minutes by default.

Under **Additional actions**, choose your phone’s notification action. Enter `Stoßlüften · {{ lueften_room }}` as the title and `{{ lueften_message }}` as the message. Disable **Show in Home Assistant** if you only want the push notification.

The phone can now show **Stoßlüften · Bedroom** followed by “Ventilation is recommended now.” Optional ventilation advice won't trigger a notification.

For a custom automation, trigger when **Ventilation confirmed** changes from `off` to `on`. Choose one approach to avoid duplicate messages.

## Documentation

- Current release: `0.8.1`. [Download published releases](https://github.com/JustaGuynotaCoder/ha-lueften-releases/releases).
- [English setup and usage guide](docs/Getting-started.md)
- [Entities and use cases](docs/Entities-and-use-cases.md) · [Deutsch](docs/Entities-and-use-cases.de.md)
- [German detailed guide](docs/Anleitung-und-Entwicklung.md)
- [Changelog](CHANGELOG.md)
- [GPL-3.0-only license](LICENSE)

## Installation

**Already using Air Advisor (0.6.x)?** The domain and entity IDs have changed. This is not an in-place update. Back up Home Assistant and keep your working installation until you have a separate migration plan for your settings, dashboards, automations and history. The migration tool is not included in this release. For now, keep 0.6.x if you need to preserve that setup.

Back up Home Assistant first. For manual installation, extract the installation archive, copy `custom_components/lueften` into `/config/custom_components/` and restart Home Assistant. Reload the dashboard.

For a new installation, open the custom repositories menu, add `https://github.com/JustaGuynotaCoder/ha-lueften-releases` as an integration. Select the 0.8.1 pre-release (enable pre-releases in the version picker if needed) and install Stoßlüften. Restart Home Assistant. Check the installed version before continuing. This preview is not a catalog listing.

In **Settings → Devices & services → Add integration**, select **Stoßlüften**. Start with a shared outdoor reference or add a room. Optional notification blueprints are supplied separately.

Test preview for Home Assistant Core 2026.2.3. Report issues with anonymized examples only.

For security concerns, see [SECURITY.md](SECURITY.md).
