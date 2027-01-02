# Stoßlüften | When to Air Out

<!-- ha-marketplace:exclude-start -->
[![Release](https://img.shields.io/github/v/release/JustaGuynotaCoder/ha-lueften-releases?include_prereleases&label=release)](https://github.com/JustaGuynotaCoder/ha-lueften-releases/releases)
[![Validate](https://github.com/JustaGuynotaCoder/ha-lueften-releases/actions/workflows/validate.yaml/badge.svg?branch=main)](https://github.com/JustaGuynotaCoder/ha-lueften-releases/actions/workflows/validate.yaml)
[![License](https://img.shields.io/badge/license-GPL--3.0--only-blue)](LICENSE)
<!-- ha-marketplace:exclude-end -->

[English](README.md) · [Deutsch](docs/README.de.md)

<img src="custom_components/lueften/brand/icon.png" alt="Stoßlüften icon" width="128">

Opening a window isn't always a good idea. Sometimes you make the room more humid or merely cool it down. I wanted Home Assistant to work out when it actually makes sense to air a room. Stoßlüften does that with the climate sensors you already have.

It runs locally and leaves control of windows, fans, dehumidifiers and heating to you or your Home Assistant automations.

**Public preview · 0.8.1 · Home Assistant Core 2026.2.3 or newer.** Not yet listed in the Marketplace catalog.

[Installation](#installation) · [Setup and usage](docs/Getting-started.md) · [Releases](https://github.com/JustaGuynotaCoder/ha-lueften-releases/releases)

## Screenshots

<p align="center">
  <a href="docs/images/en/01_desktop_room_overview.png"><img src="docs/images/en/01_desktop_room_overview.png" alt="Room overview" width="235"></a>
  <a href="docs/images/en/03_desktop_room_detail.png"><img src="docs/images/en/03_desktop_room_detail.png" alt="Room detail" width="380"></a>
  <a href="docs/images/en/07_mobile_room_detail.png"><img src="docs/images/en/07_mobile_room_detail.png" alt="Mobile room detail" width="146"></a>
</p>

Actual Home Assistant screenshots. English labels were translated with the help of an LLM; the readings, indicators and layout have not been changed. Images were cropped and exact report timestamps redacted where shown. [All screenshots, including mobile and diagnostic views](docs/Screenshots.md).

## What it does

- **Room climate:** temperature, relative and absolute humidity, dew point, daily highs and lows and measurement quality.
- **Ventilation advice:** compares the room with outdoor air or incoming air from another room. Each room can have its own temperature and humidity limits. Door or window contacts can select the active source.
- **Outdoor reference:** combines several outdoor sensors and makes the result available to multiple rooms.
- **Learning:** records suitable window openings, assesses whether airing helped, learns approximate airing time and cooling, and explains discarded observations. Without a contact it can detect possible airings, but does not learn a duration from them.
- **Humidity and drying:** monitors drying after a rise in humidity, calculates the surface temperature at which 80% relative humidity would be reached, and can remember room-specific dehumidification demand. It does not measure wall temperature.
- **Special cases:** takes fireplaces, separately controlled fans, and the location or activity of a mobile dehumidifier into account. External device activity can come from status or measured power.
- **Dashboard and automations:** shows single rooms or the whole house, with selectable measurements, outdoor reference or individual stations, and adjustable room navigation. Optional entities provide active supply-air source, demand and confirmed advice; notification blueprints are available.

I'd like to get rid of as many unnecessary template sensors and helpers as possible. HA ought to have these values available without everyone having to write the same templates.

## What you need

- Home Assistant Core 2026.2.3 or newer.
- Temperature and humidity sensors for each room you want to assess.
- Temperature and humidity readings for the incoming air if you want to compare whether airing would help. A shared outdoor reference can serve several rooms.

Window contacts, CO₂ sensors and device activity inputs are optional. Start with one room; you can add the other features later.

## Installation

Back up Home Assistant before installation.

<!-- ha-marketplace:exclude-start -->
### Marketplace or HACS

[![Open the custom repository in your Home Assistant Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=JustaGuynotaCoder&repository=ha-lueften-releases&category=integration)

This is a custom repository, not a catalog listing. If the link doesn't work, add `https://github.com/JustaGuynotaCoder/ha-lueften-releases` as a custom repository of type Integration. For older HA versions use HACS. Select the current pre-release (enable pre-releases in the version picker if needed), install and restart HA. Check the installed version.

### Manual installation

1. Download the installation ZIP under [Releases](https://github.com/JustaGuynotaCoder/ha-lueften-releases/releases).
2. Extract it and copy the entire `custom_components/lueften` directory to `/config/custom_components/`.
3. Restart Home Assistant and reload the dashboard.
<!-- ha-marketplace:exclude-end -->

### First room

1. Open Settings → Devices & services → Add integration and select Stoßlüften.
2. Set up a shared outdoor reference if you have outdoor sensors, then add a room with its climate sensors and select an assessment method and supply-air source.
3. Add the Stoßlüften card in the dashboard editor.

The [setup guide](docs/Getting-started.md) describes the configuration and the optional notification blueprints.

## Example: get a push notification when it is time to ventilate

Enable **Ventilation confirmed** for the bedroom. Create an automation from the **Stoßlüften · Ventilation recommended** blueprint, select that sensor and enter the room name. Leave the additional wait at **0 minutes**. Stoßlüften already waits three minutes by default.

Under **Additional actions**, choose your phone’s notification action. Enter `Stoßlüften · {{ lueften_room }}` as the title and `{{ lueften_message }}` as the message. Disable **Show in Home Assistant** if you only want the push notification.

The phone can now show **Stoßlüften · Bedroom** followed by “Ventilation is recommended now.” Optional ventilation advice won't trigger a notification.

For a custom automation, trigger when **Ventilation confirmed** changes from `off` to `on`. Choose one approach to avoid duplicate messages.

## Documentation

| Guide | Contents |
| --- | --- |
| [Setup and usage](docs/Getting-started.md) | Installation, first room, dashboard and options |
| [Learning and surface temperature](docs/Learning.md) | Airing duration, observations, cooling and the 80% threshold |
| [Entities and use cases](docs/Entities-and-use-cases.md) | What each entity does and how to use it in automations |
| [Sources](docs/Sources.md) | Background and references |
| [Changelog](CHANGELOG.md) | Changes between releases |
| [Deutsche Anleitung](docs/Anleitung-und-Entwicklung.md) | Full German guide |

## Feedback

This is a test release. If a recommendation seems wrong, check the selected air source and the measurement quality first. Missing or stale measurements can prevent advice. Report reproducible problems using [GitHub Issues](https://github.com/JustaGuynotaCoder/ha-lueften-releases/issues), with the installed version, relevant settings and anonymized examples only. Do not post private configuration exports.

For security concerns, see [SECURITY.md](SECURITY.md). [Contribution notes](CONTRIBUTING.md) and [GPL-3.0-only license](LICENSE).

## Why I made this

My username **JustaGuynotaCoder** isn't a joke. I hate programming. Unfortunately, I couldn't find a solution that did what I needed, so here I am, doing this shit anyway. I decide what the integration should do and test whether it actually works. LLMs write the code.

Anyone who has a problem with that can go to hell. Programmers are responsible for all the evil in the world anyway.

