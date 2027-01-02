# Stoßlüften | When to Air Out

<!-- ha-marketplace:exclude-start -->
[![Release](https://img.shields.io/github/v/release/JustaGuynotaCoder/ha-lueften-releases?include_prereleases&label=release)](https://github.com/JustaGuynotaCoder/ha-lueften-releases/releases)
[![Validate](https://github.com/JustaGuynotaCoder/ha-lueften-releases/actions/workflows/validate.yaml/badge.svg?branch=main)](https://github.com/JustaGuynotaCoder/ha-lueften-releases/actions/workflows/validate.yaml)
[![License](https://img.shields.io/badge/license-GPL--3.0--only-blue)](../LICENSE)
<!-- ha-marketplace:exclude-end -->

[English](../README.md) · [Deutsch](README.de.md)

<img src="../custom_components/lueften/brand/icon.png" alt="Stoßlüften-Icon" width="128">

Ein Fenster zu öffnen ist nicht immer sinnvoll. Unter Umständen steigt danach die Luftfeuchte im Raum oder man kühlt ihn einfach nur aus. Ich wollte, dass Home Assistant mir sagen kann, wann sich das Lüften tatsächlich lohnt. Dazu verwendet Stoßlüften die Klimasensoren, die ohnehin vorhanden sind.

Die Integration läuft lokal. Ob Fenster, Lüfter, Entfeuchter oder Heizung geschaltet werden, bleibt dir oder deinen HA-Automationen überlassen.

**Öffentliche Testversion · 0.8.1 · Home Assistant Core ab 2026.2.3.** Noch nicht im Marketplace-Katalog gelistet.

[Installation](#installation) · [Einrichtung und Nutzung](Anleitung-und-Entwicklung.md) · [Releases](https://github.com/JustaGuynotaCoder/ha-lueften-releases/releases)

## Bildschirmfotos

<p align="center">
  <a href="images/de/01_desktop_raumuebersicht.png"><img src="images/de/01_desktop_raumuebersicht.png" alt="Raumübersicht" width="235"></a>
  <a href="images/de/03_desktop_raumdetail.png"><img src="images/de/03_desktop_raumdetail.png" alt="Raumdetail" width="380"></a>
  <a href="images/de/07_mobil_raumdetail.png"><img src="images/de/07_mobil_raumdetail.png" alt="Mobiles Raumdetail" width="146"></a>
</p>

Echte Home-Assistant-Bildschirmfotos. Die deutschen Aufnahmen wurden lediglich zugeschnitten; genaue Meldezeitpunkte sind bei Bedarf geschwärzt. In der englischen Fassung wurden die Beschriftungen mit Hilfe eines LLM übersetzt. Messwerte, Anzeigen und Anordnung sind unverändert. [Alle Bildschirmfotos, einschließlich Mobil- und Diagnoseansichten](Screenshots.de.md).

## Was Stoßlüften kann

- **Raumklima:** Temperatur, relative und absolute Feuchte, Taupunkt, Tageshöchst- und Tiefstwerte sowie Messwertqualität.
- **Lüftungsempfehlung:** vergleicht den Raum mit Außenluft oder Zuluft aus einem anderen Raum. Temperatur- und Feuchtegrenzen sind pro Raum einstellbar. Fenster- oder Türkontakte können die aktive Zuluftquelle wechseln.
- **Außenreferenz:** fasst mehrere Außenfühler zusammen und stellt die Werte mehreren Räumen zur Verfügung.
- **Lernen:** erfasst geeignete Fensteröffnungen, bewertet den Erfolg, lernt die ungefähre Lüftungsdauer und Abkühlung und erklärt verworfene Beobachtungen. Ohne Kontakt kann die Integration mögliche Lüftungsvorgänge erkennen, lernt daraus aber keine Dauer.
- **Feuchte und Trocknung:** beobachtet den Feuchterückgang nach einem Anstieg, berechnet die Oberflächentemperatur, bei der 80 % relative Feuchte erreicht würden, und merkt sich auf Wunsch den Entfeuchtungsbedarf pro Raum. Die tatsächliche Wandtemperatur wird nicht gemessen.
- **Sonderfälle:** berücksichtigt Kaminbetrieb, separat geregelte Lüfter sowie Standort oder Betrieb eines mobilen Entfeuchters. Der Gerätebetrieb lässt sich über einen Status oder die gemessene Leistung erkennen.
- **Dashboard und Automationen:** zeigt einzelne Räume oder das ganze Haus mit frei wählbaren Messwerten, Außenreferenz oder einzelnen Messstellen und einstellbarer Raumnavigation. Optionale Entitäten liefern aktive Zuluftquelle, Bedarf und bestätigte Empfehlungen. Benachrichtigungsvorlagen sind ebenfalls vorhanden.

Ich möchte möglichst viele unnötige Helfer und Templates loswerden. Diese Werte sollen in HA verfügbar sein, ohne dass sich jeder wieder dieselben Templates zusammenbauen muss.

## Voraussetzungen

- Home Assistant Core ab 2026.2.3.
- Temperatur- und Feuchtesensoren für jeden Raum, den du bewerten willst.
- Temperatur- und Feuchtemesswerte der Zuluft, wenn du wissen möchtest, ob Lüften sinnvoll ist. Eine gemeinsame Außenreferenz kann mehrere Räume versorgen.

Fensterkontakte, CO₂-Sensoren und Angaben zum Gerätebetrieb sind optional. Fang mit einem Raum an und ergänze die anderen Möglichkeiten bei Bedarf.

## Installation

Sichere Home Assistant vor der Installation.

<!-- ha-marketplace:exclude-start -->
### Marketplace oder HACS

[![Benutzerdefiniertes Repository im Home Assistant Marketplace öffnen](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=JustaGuynotaCoder&repository=ha-lueften-releases&category=integration)

Dies ist ein benutzerdefiniertes Repository, kein Katalogeintrag. Falls der Link nicht funktioniert, füge `https://github.com/JustaGuynotaCoder/ha-lueften-releases` als benutzerdefiniertes Repository vom Typ Integration hinzu. Bei älteren HA-Versionen verwende HACS. Wähle die aktuelle Vorabversion aus (ggf. Vorabversionen in der Versionsauswahl aktivieren), installiere sie und starte HA neu. Prüfe danach die installierte Version.

### Manuelle Installation

1. Lade das Installations-ZIP unter [Releases](https://github.com/JustaGuynotaCoder/ha-lueften-releases/releases) herunter.
2. Entpacke es und kopiere den gesamten Ordner `custom_components/lueften` nach `/config/custom_components/`.
3. Starte Home Assistant neu und lade das Dashboard neu.
<!-- ha-marketplace:exclude-end -->

### Erster Raum

1. Öffne Einstellungen → Geräte & Dienste → Integration hinzufügen und wähle Stoßlüften.
2. Richte eine Außenreferenz ein, sofern du Außenfühler hast. Füge dann einen Raum hinzu, weise seine Klimasensoren zu und wähle Bewertungsmethode und Zuluftquelle.
3. Füge die Stoßlüften-Karte im Dashboard-Editor hinzu.

Die [ausführliche Anleitung](Anleitung-und-Entwicklung.md) beschreibt die Einrichtung und die optionalen Benachrichtigungsvorlagen.

## Beispiel: Push-Nachricht zum Lüften

Aktiviere im Schlafzimmer den Binärsensor **Lüften bestätigt**. Erstelle mit der Blaupause **Stoßlüften · Lüften empfohlen** eine Automation, wähle den Sensor aus und gib den Raumnamen ein. Lass die zusätzliche Wartezeit bei **0 Minuten**. Stoßlüften wartet standardmäßig bereits drei Minuten.

Wähle unter **Weitere Aktionen** die Benachrichtigungsaktion deines Smartphones. Trage als Titel `Stoßlüften · {{ lueften_room }}` und als Nachricht `{{ lueften_message }}` ein. Wenn du nur die Push-Nachricht möchtest, schalte **In Home Assistant anzeigen** aus.

Auf dem Handy erscheint dann beispielsweise **Stoßlüften · Schlafzimmer** mit dem Text „Lüften ist jetzt sinnvoll.“ Bei „Lüften nach Bedarf“ bleibt das Handy still.

Für eine eigene Automation genügt als Auslöser der Wechsel von **Lüften bestätigt** von `off` auf `on`. Wähle nur eine der beiden Varianten, damit du keine doppelten Nachrichten bekommst.

## Dokumentation

| Anleitung | Inhalt |
| --- | --- |
| [Einrichtung und Nutzung](Anleitung-und-Entwicklung.md) | Installation, erster Raum, Dashboard und Optionen |
| [Lüftungsdauer und Oberflächentemperatur](Lernen.md) | Beobachtungen, Lernstatus, Abkühlung und 80-%-Grenze |
| [Entitäten und Anwendungsfälle](Entities-and-use-cases.de.md) | Was die Entitäten liefern und wie sie in Automationen genutzt werden |
| [Quellen (Englisch)](Sources.md) | Hintergrund und Literatur |
| [Changelog](CHANGELOG.de.md) | Änderungen zwischen veröffentlichten Versionen |
| [English guide](Getting-started.md) | Englische Anleitung |

## Rückmeldungen

Dies ist eine Testversion. Wenn dir eine Empfehlung unsinnig vorkommt, prüfe zuerst die Zuluftquelle und die Messwertqualität. Bei fehlenden oder veralteten Messwerten kann eine Empfehlung ausbleiben. Melde nachvollziehbare Fehler unter [GitHub Issues](https://github.com/JustaGuynotaCoder/ha-lueften-releases/issues), mit installierter Version, relevanten Einstellungen und anonymisierten Beispielen. Keine privaten Konfigurationsdateien veröffentlichen.

Für Sicherheitsprobleme siehe [SECURITY.md](../SECURITY.md). [Hinweise zur Mitarbeit](../CONTRIBUTING.md) und [GPL-3.0-only-Lizenz](../LICENSE).

## Warum ich das hier mache

Mein Benutzername **JustaGuynotaCoder** ist ernst gemeint. Ich hasse Programmieren. Dummerweise gab es keine Lösung, die das tat, was ich brauchte. Also mache ich den Scheiß halt selbst. Ich entscheide, was die Integration können soll, und teste, ob es im Alltag funktioniert. Den Code lasse ich von LLMs schreiben.

Wer sich daran stört, soll sich zum Teufel scheren. Programmierer sind ohnehin für alles Übel auf der Welt verantwortlich.

