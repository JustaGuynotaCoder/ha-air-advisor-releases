# Changelog

[English](../CHANGELOG.md)

## [0.8.1](https://github.com/JustaGuynotaCoder/ha-lueften-releases/releases/tag/v0.8.1) (02.01.2027) · Vorabversion

- Raumbezogene Menüs mit Rückweg. Geräte und externe Automationen haben getrennte Eingabemasken.
- Mobile Entfeuchter werden am jeweiligen Standort berücksichtigt. Betrieb kann über ein Binärsignal oder die Leistungsaufnahme erkannt werden.
- Optionaler, gespeicherter Entfeuchtungsbedarf pro Raum. Zwei deaktivierte Zahlenentitäten erlauben die Anpassung lokaler Schwellen.
- [Aktive Zuluft und Bestätigung für Automationen](Entities-and-use-cases.de.md). Unbekannte oder wiederhergestellte Kontakte gelten nicht als geschlossen.
- Alte Bezeichnungen und Dialogüberschriften korrigiert. Der gewählte Raum steht in der Beschreibung. Geräte werden weiterhin ausschließlich in Home Assistant gesteuert.

## [0.8.0](https://github.com/JustaGuynotaCoder/ha-lueften-releases/releases/tag/v0.8.0) (02.01.2027) · Vorabversion

- Zeitspanne und Abkühlung aus vergleichbaren Fensteröffnungen. Fortschritt und ausgeschlossene Beobachtungen in den Details.
- Optionale Hinweise ohne Kontakt, mit Ausschluss aktiver Geräte. Keine Änderung der Automationsfreigaben.
- Kritische Oberflächentemperatur bei 80 % relativer Feuchte, mit optionaler Entität.
- [Einrichtung, Hintergründe und Grenzen](Lernen.md). Aktualisierte Integrationsmetadaten.

## [0.7.0](https://github.com/JustaGuynotaCoder/ha-lueften-releases/releases/tag/v0.7.0) (02.01.2027) · Vorabversion

Bisher Air Advisor. Die neue Integration verwendet die Domain `lueften`. Für eine vorhandene Air-Advisor-Installation ist ein separater Umzug nötig. Das Umzugswerkzeug ist nicht enthalten. Home Assistant vollständig sichern und die bisherige Installation bis zur erfolgreichen Migration behalten. Messlogik und Empfehlungen bleiben gleich.

## [0.6.4](https://github.com/JustaGuynotaCoder/ha-lueften-releases/releases/tag/v0.6.4) (01.01.2027)

Änderungen gegenüber 0.6.0:

- Raumnavigation bleibt oben oder unten an derselben Stelle, mit 10 % Abstand zur Bildschirmkante. Messwerte öffnen den HA-Verlauf.
- Reine Außenkarte, Auswahl und Reihenfolge der Messstellen, eigene Messwertanzeige pro Raum, flexible Spalten, getrennte Temperatur- und Feuchtetrends und Tageswerte sowie ein optionales Farbschema.
- Verständlichere Messqualitäts- und Vergleichshinweise. Diagramme und Scrollposition bleiben bei normalen Aktualisierungen erhalten.
- Strengere Prüfung von Sicherungen, Wiederherstellung bei Fehlern, getrennte Behandlung ungültiger Messwerte, reduzierte Diagnoseattribute und effizientere Auswertung größerer Außengruppen.
- Benachrichtigungsbeispiel, überarbeitete Dokumentation und Regressionstests.

Entitäts-IDs und Raumeinstellungen bleiben erhalten. Prüfe nach dem Update, ob deine Automationen weiterhin wie vorgesehen arbeiten. HA vor dem Update sichern.

## [0.6.0](https://github.com/JustaGuynotaCoder/ha-lueften-releases/releases/tag/v0.6.0) (31.12.2026)

Erste öffentliche Testversion.

### Funktionsumfang

- Raumklima mit Taupunkt und absoluter Luftfeuchtigkeit sowie Empfehlungen, wann sich das Lüften lohnt.
- Gemeinsame Außenreferenz aus mehreren Sensoren. Die Temperatur lässt sich aus den zugeordneten Messpaaren mitteln. Ist keines davon brauchbar, kann ein weiterer Temperaturfühler einspringen. Für die absolute Feuchte kann der höchste gültige Wert verwendet werden.
- Lüftungsempfehlung anhand der Luft, die tatsächlich in den Raum nachströmt. Andere Quellen lassen sich getrennt vergleichen. Fenster- und Türkontakte können einen Wechsel der verwendeten Quelle auslösen.
- Einstellbare Temperatur- und Feuchtegrenzen pro Raum, wahlweise Hysterese, Bestätigungszeiten und Prüfung auf veraltete oder fehlende Messwerte.
- Optionale Kaminerkennung und Statistik zu Fensteröffnungen.
- Überwachung von Lüftern mit eigener Regelung: Stoßlüften erfasst, wie lange es dauert, bis die Raumfeuchte wieder sinkt, und kann vergleichbare Feuchteanstiege gegenüberstellen.
- Dashboard mit Raum- und Außenwerten, den Tageshöchst- und Tiefstwerten von Temperatur und Luftfeuchtigkeit sowie einzelnen Messstellen.
- Oberfläche, Dokumentation und optionale Benachrichtigungsvorlagen auf Englisch und Deutsch.

Getestet in isolierten Installationen mit Home Assistant Core 2026.2.3. Es handelt sich um eine Vorabversion. Stoßlüften schaltet selbst keine Geräte. Bestehende Geräte- und Schutzsteuerungen erst ersetzen, wenn die neue Lösung geprüft ist.

### Nach Veröffentlichung ergänzte Dokumentation

- Erklärung der einzelnen Entitäten, ihres Zwecks und Beispiele für weniger alltägliche Raumkonstellationen auf Englisch und Deutsch.
- Sprachlich überarbeitete Anleitungen in beiden Sprachen.
