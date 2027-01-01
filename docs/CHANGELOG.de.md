# Changelog

[English](../CHANGELOG.md)

Die Liste beginnt mit der ersten öffentlichen Version. Ältere Versionen dienten der Entwicklung und wurden hier nicht veröffentlicht.

## [0.6.4](https://github.com/JustaGuynotaCoder/ha-air-advisor-releases/releases/tag/v0.6.4) (01.01.2027)

Änderungen gegenüber 0.6.0 (die Zwischenstände blieben intern).

- Raumnavigation bleibt oben oder unten an derselben Stelle, mit 10 % Abstand zur Bildschirmkante. Messwerte öffnen den HA-Verlauf.
- Reine Außenkarte, Auswahl und Reihenfolge der Messstellen, eigene Messwertanzeige pro Raum, flexible Spalten, getrennte Temperatur- und Feuchtetrends und Tageswerte sowie ein optionales Farbschema.
- Verständlichere Messqualitäts- und Vergleichshinweise. Diagramme und Scrollposition bleiben bei normalen Aktualisierungen erhalten.
- Strengere Prüfung von Sicherungen, Wiederherstellung bei Fehlern, getrennte Behandlung ungültiger Messwerte, reduzierte Diagnoseattribute und effizientere Auswertung größerer Außengruppen.
- Benachrichtigungsbeispiel, überarbeitete Dokumentation und Regressionstests.

Entitäts-IDs und Raumeinstellungen bleiben erhalten. Die isolierten HA-Tests und der lokale Praxistest ersetzen nicht die Prüfung deiner eigenen Automationen. HA vor dem Update sichern.

## [0.6.0](https://github.com/JustaGuynotaCoder/ha-air-advisor-releases/releases/tag/v0.6.0) (31.12.2026)

Erste öffentliche Testversion.

### Funktionsumfang

- Raumklima mit Taupunkt und absoluter Luftfeuchtigkeit sowie Empfehlungen, wann sich das Lüften lohnt.
- Gemeinsame Außenreferenz aus mehreren Sensoren. Die Temperatur lässt sich aus den zugeordneten Messpaaren mitteln. Ist keines davon brauchbar, kann ein weiterer Temperaturfühler einspringen. Für die absolute Feuchte kann der höchste gültige Wert verwendet werden.
- Lüftungsempfehlung anhand der Luft, die tatsächlich in den Raum nachströmt. Andere Quellen lassen sich getrennt vergleichen. Fenster- und Türkontakte können einen Wechsel der verwendeten Quelle auslösen.
- Einstellbare Temperatur- und Feuchtegrenzen pro Raum, wahlweise Hysterese, Bestätigungszeiten und Prüfung auf veraltete oder fehlende Messwerte.
- Optionale Kaminerkennung und Statistik zu Fensteröffnungen.
- Überwachung von Lüftern mit eigener Regelung: AA erfasst, wie lange es dauert, bis die Raumfeuchte wieder sinkt, und kann vergleichbare Feuchteanstiege gegenüberstellen.
- Dashboard mit Raum- und Außenwerten, den Tageshöchst- und Tiefstwerten von Temperatur und Luftfeuchtigkeit sowie einzelnen Messstellen.
- Oberfläche, Dokumentation und optionale Benachrichtigungsvorlagen auf Englisch und Deutsch.

Getestet in isolierten Installationen mit Home Assistant Core 2026.2.3. Es handelt sich um eine Vorabversion. AA schaltet selbst keine Geräte. Bestehende Geräte- und Schutzsteuerungen erst ersetzen, wenn die neue Lösung geprüft ist.

### Nach Veröffentlichung ergänzte Dokumentation

- Erklärung der einzelnen Entitäten, ihres Zwecks und Beispiele für weniger alltägliche Raumkonstellationen auf Englisch und Deutsch.
- Sprachlich überarbeitete Anleitungen in beiden Sprachen.

An den Installationsdateien der Version 0.6.0 ändert sich dadurch nichts.
