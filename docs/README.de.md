# Air Advisor

![Air Advisor](../custom_components/air_advisor/brand/icon.png)

Ich wollte wissen, wann es sinnvoll ist, ein Fenster zu öffnen, und wann ich es besser bleiben lasse. Air Advisor ist eine lokale Home-Assistant-Integration, die diese Frage anhand vorhandener Klimasensoren beantwortet.

## Was Air Advisor kann

- Temperatur, relative und absolute Luftfeuchtigkeit sowie Taupunkt anzeigen und vergleichen.
- Mehrere Messstellen zu einer gemeinsamen Außenreferenz zusammenfassen.
- Raumklima mit Außenluft oder der Zuluft aus anderen Räumen vergleichen.
- Empfehlungen zum Lüften anhand von Feuchte, Temperaturen und einstellbaren Komfortgrenzen geben.
- Zuluft automatisch anhand von Fenster- und Türkontakten wechseln, wenn entsprechend konfiguriert.
- Fensteröffnungen, Lüftungserfolg und Messqualität beobachten; bei Bedarf den Kaminbetrieb berücksichtigen.
- Alle Räume in einer gemeinsamen Übersicht oder in einzelnen Karten darstellen.
- Trocknung nach einem Feuchteanstieg beobachten und verfügbare Außen- und Zuluftwerte berücksichtigen.
- Tageshöchst- und Tiefstwerte in den Raumdetails anzeigen.

## In Arbeit

- Überflüssige Home-Assistant-Helfer und Templates loswerden, indem die Integration deren Berechnungen übernimmt.

Air Advisor sagt dir, wann Lüften sinnvoll ist. Was du oder deine Automationen daraus machen, bleibt dir überlassen. Die Integration schaltet selbst keine Geräte.

## Warum ich das hier mache

Mein Benutzername **JustaGuynotaCoder** ist ernst gemeint. Ich hasse Programmieren. Dummerweise gab es keine Lösung, die das tat, was ich brauchte. Also mache ich den Scheiß halt selbst. Ich entscheide, was die Integration können soll, und teste, ob es im Alltag funktioniert. Den Code lasse ich von LLMs schreiben.

Wer sich daran stört, soll sich zum Teufel scheren. Programmierer sind ohnehin für alles Übel auf der Welt verantwortlich.

## Stand und Dokumentation

- Aktueller Entwicklungsstand: `0.6.0` (noch kein Marktplatz-Katalogeintrag).
- [Ausführliche Anleitung, Konfiguration und Changelog](Anleitung-und-Entwicklung.md)
- [Entitäten und Anwendungsfälle](Entities-and-use-cases.de.md) · [English](Entities-and-use-cases.md)
- Lizenz: [GPL-3.0-only](../LICENSE).

## Installation

Vorher Home Assistant sichern. Manuell den Ordner `custom_components/air_advisor` aus dem Installationspaket nach `/config/custom_components/` kopieren. HA neu starten und das Dashboard neu laden.

In HACS oder Marketplace unter den benutzerdefinierten Repositories `https://github.com/JustaGuynotaCoder/ha-air-advisor-releases` als Integration hinzufügen. Vorabversion 0.6.0 auswählen (gegebenenfalls Vorabversionen in der Versionsauswahl aktivieren), Air Advisor installieren und HA neu starten. Die installierte Version prüfen. Die Vorabversion ist noch kein Katalogeintrag.

Unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** Air Advisor auswählen. Mit einer Außenreferenz oder einem Raum beginnen. Optionale Benachrichtigungsvorlagen liegen separat bei.

Testversion für Home Assistant Core 2026.2.3. Fehler nur anonymisiert melden.
