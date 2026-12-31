# Air Advisor

[Deutsch](docs/README.de.md)

![Air Advisor](custom_components/air_advisor/brand/icon.png)

I wanted to know when opening a window actually helps and when it just makes things worse. Air Advisor is a local Home Assistant integration that answers that question using the climate sensors you already have.

## What it does

- View temperature, relative and absolute humidity, and dew point.
- Combine several sensors into a shared outdoor reference.
- Compare indoor air with outdoor air or air supplied from another room.
- Recommend when to air a room, based on temperature, humidity and the comfort limits you set.
- Select an alternative air source using configured window or door contacts.
- Monitor sensor freshness, open windows and ventilation effectiveness; optionally account for a fireplace.
- Show individual rooms or the whole house in one dashboard.
- Monitor moisture recovery after a humidity spike, including seasonal and inlet conditions when available.
- Show daily highs and lows in the room details.

## In progress

- Get rid of unnecessary Home Assistant helpers and templates by providing the same information directly.

Air Advisor tells you when ventilation makes sense. What you do with that information is up to you or your automations. It does not switch devices itself.

## Why I made this

My username **JustaGuynotaCoder** isn't a joke. I hate programming. Unfortunately, I couldn't find a solution that did what I needed, so here I am, doing this shit anyway. I decide what the integration should do and test whether it actually works. LLMs write the code.

Anyone who has a problem with that can go to hell. Programmers are responsible for all the evil in the world anyway.

## Documentation

- Public test preview: `0.6.0` (not a Marketplace catalog listing).
- [English setup and usage guide](docs/Getting-started.md)
- [Entities and use cases](docs/Entities-and-use-cases.md) · [Deutsch](docs/Entities-and-use-cases.de.md)
- [German detailed guide and changelog](docs/Anleitung-und-Entwicklung.md)
- [GPL-3.0-only license](LICENSE)

## Installation

Back up Home Assistant first. For manual installation, extract the installation archive, copy `custom_components/air_advisor` into `/config/custom_components/` and restart Home Assistant. Reload the dashboard.

For HACS or Marketplace, open the custom repositories menu, add `https://github.com/JustaGuynotaCoder/ha-air-advisor-releases` as an integration. Select the 0.6.0 pre-release (enable pre-releases in the version picker if needed) and install Air Advisor. Restart Home Assistant. Check the installed version before continuing. This preview is not a catalog listing.

In **Settings → Devices & services → Add integration**, select **Air Advisor**. Start with a shared outdoor reference or add a room. Optional notification blueprints are supplied separately.

Test preview for Home Assistant Core 2026.2.3. Report issues with anonymized examples only.
