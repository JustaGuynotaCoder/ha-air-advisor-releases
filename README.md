# Air Advisor

[Deutsch](docs/README.de.md)

![Air Advisor](custom_components/air_advisor/brand/icon.png)

Opening a window isn't always a good idea. Sometimes you make the room more humid or merely cool it down. I wanted Home Assistant to work out when it actually makes sense to air a room. Air Advisor does that with the climate sensors you already have. It runs locally.

## What it does

- Shows temperature, relative and absolute humidity, dew point and the day's highs and lows.
- Combines several outdoor sensors into one reference, which can be used in several rooms.
- Tells you when the outdoor air, or air coming from the next room, is suitable for airing. You can set different temperature and humidity limits for different rooms.
- Can change which supply-air source it uses based on a window or door contact you assign.
- Lets you see how long windows have been open, whether airing has helped and whether any measured values are too old to trust.
- Can take a fireplace into account.
- If a fan has its own controller, AA can observe how long it takes the room to dry after a rise in humidity. Outside and supply-air conditions can be included if you have the sensors.
- Shows individual rooms or the whole house on the same dashboard.

- Choose only the calculated outdoor reference, selected stations or both, including an outdoor-only card.
- Choose readings per card or room and place the navigation at the top or bottom of the room dialog.

## In progress

I'd like to get rid of as many unnecessary template sensors and helpers as possible. HA ought to have these values available without everyone having to write the same templates.

Air Advisor tells you when ventilation makes sense. What you do with that information is up to you or your automations. It does not switch devices itself.

## Why I made this

My username **JustaGuynotaCoder** isn't a joke. I hate programming. Unfortunately, I couldn't find a solution that did what I needed, so here I am, doing this shit anyway. I decide what the integration should do and test whether it actually works. LLMs write the code.

Anyone who has a problem with that can go to hell. Programmers are responsible for all the evil in the world anyway.

## Example · Get a push notification when it’s time to ventilate

Enable **Ventilation confirmed** for the bedroom. Create an automation from the **Air Advisor · Ventilation recommended** blueprint, select that sensor and enter the room name. Leave the additional wait at **0 minutes**. Air Advisor already waits three minutes by default.

Under **Additional actions**, choose your phone’s notification action. Enter `Air Advisor · {{ aa_room }}` as the title and `{{ aa_message }}` as the message. Disable **Show in Home Assistant** if you only want the push notification.

The phone can now show **Air Advisor · Bedroom** followed by “Ventilation is recommended now.” Optional ventilation advice won't trigger a notification.

For a custom automation, trigger when **Ventilation confirmed** changes from `off` to `on`. Choose one approach to avoid duplicate messages.

## Documentation

- Public test preview: `0.6.4` (not a Marketplace catalog listing).
- [English setup and usage guide](docs/Getting-started.md)
- [Entities and use cases](docs/Entities-and-use-cases.md) · [Deutsch](docs/Entities-and-use-cases.de.md)
- [German detailed guide](docs/Anleitung-und-Entwicklung.md)
- [Changelog](CHANGELOG.md)
- [GPL-3.0-only license](LICENSE)

## Installation

Back up Home Assistant first. For manual installation, extract the installation archive, copy `custom_components/air_advisor` into `/config/custom_components/` and restart Home Assistant. Reload the dashboard.

For HACS or Marketplace, open the custom repositories menu, add `https://github.com/JustaGuynotaCoder/ha-air-advisor-releases` as an integration. Select the 0.6.4 pre-release (enable pre-releases in the version picker if needed) and install Air Advisor. Restart Home Assistant. Check the installed version before continuing. This preview is not a catalog listing.

In **Settings → Devices & services → Add integration**, select **Air Advisor**. Start with a shared outdoor reference or add a room. Optional notification blueprints are supplied separately.

Test preview for Home Assistant Core 2026.2.3. Report issues with anonymized examples only.

For security concerns, see [SECURITY.md](SECURITY.md).
