# Stoßlüften | When to Air Out

[Lüftungsdauer, Lernstatus und kritische Oberflächentemperatur](Lernen.md)

**Update von 0.7.0 oder 0.8.0** · HA sichern, nur den Ordner lueften ersetzen, neu starten und das Dashboard neu laden. Räume und Kontakte bleiben erhalten. Für dieses Update ist kein Umzug nötig.

![Stoßlüften](../custom_components/lueften/brand/icon.png)

Ein Fenster zu öffnen ist nicht immer sinnvoll. Unter Umständen steigt danach die Luftfeuchte im Raum oder man kühlt ihn einfach nur aus. Ich wollte, dass Home Assistant mir sagen kann, wann sich das Lüften tatsächlich lohnt. Dazu verwendet Stoßlüften die Klimasensoren, die ohnehin vorhanden sind. Die Integration läuft lokal.

## Was Stoßlüften kann

- Zeigt Temperatur, relative und absolute Feuchte, Taupunkt sowie die Höchst- und Tiefstwerte des Tages.
- Fasst mehrere Außenfühler zu einer Referenz zusammen, die sich für mehrere Räume verwenden lässt.
- Empfiehlt, ob und wie gelüftet werden sollte. Dabei kann die Zuluft direkt von draußen oder aus einem anderen Raum kommen. Temperatur- und Feuchtegrenzen sind für jeden Raum einstellbar.
- Je nach zugeordneten Fenster- und Türkontakten kann sich die für die Bewertung verwendete Zuluftquelle ändern.
- Zeigt, wie lange ein Fenster offen ist, ob das Lüften etwas gebracht hat und ob noch brauchbare Messwerte vorhanden sind.
- Kann den Kaminbetrieb berücksichtigen.
- Hat ein Lüfter seine eigene Regelung, lässt sich dennoch beobachten, wie lange es dauert, bis die Feuchte wieder sinkt. Außen- und Zuluftmesswerte können in diese Betrachtung eingehen.
- Zeigt einzelne Räume oder das ganze Haus auf einem Dashboard.
- Lernt aus geeigneten Fensteröffnungen die ungefähre Lüftungsdauer und Abkühlung und zeigt, warum Beobachtungen verworfen wurden. Ohne Fensterkontakt kann SL mögliche Lüftungsvorgänge erkennen, lernt daraus aber keine Dauer.
- Berechnet die Oberflächentemperatur, bei der 80 % relative Feuchte erreicht würden. Die tatsächliche Wandtemperatur ist unbekannt.
- Berücksichtigt den Standort eines mobilen Entfeuchters sowie den tatsächlichen Gerätebetrieb oder die Leistungsaufnahme.
- Ermittelt auf Wunsch den Entfeuchtungsbedarf pro Raum mit Hysterese; stellt aktive Zuluft und Bestätigung für Automationen bereit.

- Zeigt je nach Karte nur die Außenreferenz, gewählte Messstellen oder beides; auch als reine Außenkarte.
- Messwerte pro Karte und Raum frei auswählen und die Raumnavigation oben oder unten im Detailfenster anordnen.

## In Arbeit

Ich möchte möglichst viele unnötige Helfer und Templates loswerden. Diese Werte sollen in HA verfügbar sein, ohne dass sich jeder wieder dieselben Templates zusammenbauen muss.

Stoßlüften sagt dir, wann Lüften sinnvoll ist. Was du oder deine Automationen daraus machen, bleibt dir überlassen. Die Integration schaltet selbst keine Geräte.

## Warum ich das hier mache

Mein Benutzername **JustaGuynotaCoder** ist ernst gemeint. Ich hasse Programmieren. Dummerweise gab es keine Lösung, die das tat, was ich brauchte. Also mache ich den Scheiß halt selbst. Ich entscheide, was die Integration können soll, und teste, ob es im Alltag funktioniert. Den Code lasse ich von LLMs schreiben.

Wer sich daran stört, soll sich zum Teufel scheren. Programmierer sind ohnehin für alles Übel auf der Welt verantwortlich.

## Beispiel · Push-Nachricht zum Lüften

Aktiviere im Schlafzimmer den Binärsensor **Lüften bestätigt**. Erstelle mit der Blaupause **Stoßlüften · Lüften empfohlen** eine Automation, wähle den Sensor aus und gib den Raumnamen ein. Lass die zusätzliche Wartezeit bei **0 Minuten**. Stoßlüften wartet standardmäßig bereits drei Minuten.

Wähle unter **Weitere Aktionen** die Benachrichtigungsaktion deines Smartphones. Trage als Titel `Stoßlüften · {{ lueften_room }}` und als Nachricht `{{ lueften_message }}` ein. Wenn du nur die Push-Nachricht möchtest, schalte **In Home Assistant anzeigen** aus.

Auf dem Handy erscheint dann beispielsweise **Stoßlüften · Schlafzimmer** mit dem Text „Lüften ist jetzt sinnvoll.“ Bei „Lüften nach Bedarf“ bleibt das Handy still.

Für eine eigene Automation genügt als Auslöser der Wechsel von **Lüften bestätigt** von `off` auf `on`. Wähle nur eine der beiden Varianten, damit du keine doppelten Nachrichten bekommst.

## Stand und Dokumentation

- Aktuelle Version: `0.8.1`. [Veröffentlichte Versionen herunterladen](https://github.com/JustaGuynotaCoder/ha-lueften-releases/releases).
- [Ausführliche Anleitung und Konfiguration](Anleitung-und-Entwicklung.md)
- [Changelog](CHANGELOG.de.md)
- [Entitäten und Anwendungsfälle](Entities-and-use-cases.de.md) · [English](Entities-and-use-cases.md)
- Lizenz: [GPL-3.0-only](../LICENSE).

## Installation

**Air Advisor (0.6.x) bereits installiert?** Domain und Entitäts-IDs ändern sich. Ein normales Update reicht nicht aus. Sichere Home Assistant vollständig und behalte die funktionierende Installation, bis Einstellungen, Dashboards, Automationen und Verlauf separat migriert wurden. Das Umzugswerkzeug ist nicht Bestandteil dieser Version. Bleibe vorerst bei 0.6.x, wenn du diese Einrichtung erhalten möchtest.

Vorher Home Assistant sichern. Manuell den Ordner `custom_components/lueften` aus dem Installationspaket nach `/config/custom_components/` kopieren. HA neu starten und das Dashboard neu laden.

Für eine Neuinstallation in HACS oder Marketplace unter den benutzerdefinierten Repositories `https://github.com/JustaGuynotaCoder/ha-lueften-releases` als Integration hinzufügen. Vorabversion 0.8.1 auswählen (gegebenenfalls Vorabversionen in der Versionsauswahl aktivieren), Stoßlüften installieren und HA neu starten. Die installierte Version prüfen. Die Vorabversion ist noch kein Katalogeintrag.

Unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** Stoßlüften auswählen. Mit einer Außenreferenz oder einem Raum beginnen. Optionale Benachrichtigungsvorlagen liegen separat bei.

Testversion für Home Assistant Core 2026.2.3. Fehler nur anonymisiert melden.

Für Sicherheitsprobleme siehe [SECURITY.md](../SECURITY.md).
