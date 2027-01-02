# Stoßlüften · 0.8.1

[Lüftungsdauer, Lernstatus und kritische Oberflächentemperatur](Lernen.md)

**Update von 0.7.0 oder 0.8.0** · HA sichern, nur den Ordner lueften ersetzen, neu starten und das Dashboard neu laden. Räume und Kontakte bleiben erhalten. Für dieses Update ist kein Umzug nötig.

![Stoßlüften icon](../custom_components/lueften/brand/icon.png)

**Vorabversion zum Testen · GPL-3.0-only**

Die Vorabversion wurde mit Home Assistant Core 2026.2.3 in isolierten Testinstanzen getestet. Mach vor der Installation eine Sicherung. Lass deine bisherige Geräte- und Schutzsteuerung weiterlaufen. Bei Fehlermeldungen bitte nur anonymisierte Beispiele verwenden.

Für die manuelle Installation brauchst du den Integrationsordner aus dem Installationspaket. Die Benachrichtigungsvorlagen gibt es separat. Über ein benutzerdefiniertes Repository kannst du nur installieren, wenn die gewünschte Version dort verfügbar ist.

## Einstellungen in 0.8.1

Öffne **Stoßlüften → Raumeintrag → Konfigurieren**. Die Beschreibung zeigt, welcher Raum gerade bearbeitet wird. Nur passende Menüs erscheinen. Bei reiner Anzeige bleiben **Raum und Sensoren** sowie **Diagnose und Verwaltung**. Für selbst geregelte Lüftungen gibt es zusätzlich die Überwachung.

| Was möchtest du tun? | Menü |
| --- | --- |
| Messwerte oder Fensterkontakte zuordnen | Raum und Sensoren |
| Hauptzuluft, Vergleich oder automatischen Wechsel einrichten | Zuluft |
| Grenzwerte, Kühlung, Kamin oder Hysterese anpassen | Raumklima |
| Erkennung, Fensterhinweise, Lerndaten oder Wartezeiten ändern | Lüftung |
| Lüfter, Entfeuchter, Bedarf oder externe Automationen einbinden | Geräte und Automationen |
| Messqualität prüfen, Raumwerte kopieren oder Vorgaben übernehmen | Diagnose und Verwaltung |

**← Zurück** führt aus dem Untermenü nach oben. In Formularen **Zurück zum Menü, ohne zu speichern** wählen und mit **OK** bestätigen. Das verwirft den aktuellen Entwurf. Nach dem Speichern endet der Dialog.

Unter **Allgemeine Einstellungen** findest du Räume, Außenluft, Raumklima, Lüftung, Messwerte und Verwaltung. Die Messstellen einer vorhandenen Außenreferenz bearbeitest du am Eintrag dieser Referenz.

### Geräte und Automationen

Alle Zuordnungen sind freiwillig. Für fest installierte Geräte bleiben beide Standortfelder leer. Wähle bei einem mobilen Entfeuchter in jedem betroffenen Raum denselben Standorthelfer und trage den dazugehörigen Raumwert exakt ein. Ein Standort ohne Raumwert dient nur der Anzeige.

Ein Betriebssensor hat Vorrang vor dem Schalter. Bei Leistung in Watt gilt das Gerät ab der eingestellten Leistung als aktiv. Bei einem Binärsensor zählt Ein. Außerhalb des Raums stört der Entfeuchter die Beobachtung nicht. Ein unbekannter Standort oder Betriebszustand vor Ort unterbricht das Lernen. Bei einem Standortwechsel wird die laufende Beobachtung verworfen. Ordne Lüfter und Entfeuchter jeweils nur einmal zu.

**Externe Automationen** zeigt, ob die Regelung aktiviert ist und warum sie laut der externen Steuerung wartet. Ein aktivierter Regler bedeutet nicht, dass der Lüfter läuft. Beim Lüftungsvorrang zeigt die Karte das Timerende oder bei Pause die Restzeit. Alle Schaltvorgänge, Sperren und Notbetrieb bleiben in deiner Automation.

[Entfeuchtungsbedarf, Schwellen und Status für Automationen](Entities-and-use-cases.de.md)

## Raumnavigation, Messqualität und Sicherung

**Raumnavigation** findest du im Karteneditor unter **Details und Verlauf**. Standardmäßig bleiben die Pfeile und das Schließen-Symbol oben. Mit **Unten** erreichst du sie von unten. In beiden Fällen beträgt der Abstand zum Bildschirmrand 10 % der Bildschirmhöhe. Die Position gilt für diese Karte und bleibt beim Raumwechsel, Scrollen und Öffnen des Verlaufs gleich. Der Inhalt passt sich dem Raum an. Bei nur einem angezeigten Raum entfallen die Pfeile.

Für die untere Position genügt in der vorhandenen Kartenkonfiguration die Zeile `navigation_position: bottom`. Entferne die Zeile für die Standardposition. Die Einstellung gilt für das Raumfenster in A und C. Eine eingebettete Detailkarte und die Außenansicht haben keine Raumnavigation.

- **Außenreferenz** prüft jeden Eingang einzeln. Eine unbrauchbare Messung beeinflusst die übrigen gültigen Messungen nicht. Fehlt die benötigte Feuchte, bleibt die Lüftungsfreigabe gesperrt.
- **Sicherung** prüft die Einstellungen vor der Übernahme. Änderungen seit der Vorschau erfordern eine neue Bestätigung. Stoßlüften sichert vorhandene Einträge und versucht bei Fehlern, den alten Zustand wiederherzustellen. Ein unvollständiger Rücklauf wird gemeldet. Eine vollständige HA-Sicherung vor dem Update bleibt sinnvoll.
- Stoßlüften übernimmt die Sprache von Home Assistant. Die Karte gibt es auf Deutsch und Englisch, bei anderen Sprachen verwendet sie Englisch. Eine eigene Sprachauswahl in Stoßlüften gibt es nicht. Externe Statusangaben werden auf die angezeigten Informationen begrenzt.

## Messwerte und Kartendarstellung

### Messwerte auswählen

Unter **Anzeige und Messwerte** legst du fest, welche Zusatzwerte in A und C erscheinen. Für jede Raumart stehen Temperatur und relative Feuchte mit getrennten Tageswerten und stündlichen Änderungen zur Wahl. Taupunkt und CO₂ lassen sich ebenfalls einblenden. Fehlende Zusatzwerte entfallen. Die Angaben zur Zuluft gelten nur für Räume mit Zuluft.

**Abweichende Anzeige für einzelne Räume** hat einen eigenen Abschnitt. Wähle **Raum hinzufügen** und ändere nur die gewünschten Werte. „Wie Karte“ folgt späteren Änderungen. „Anzeigen“ und „Ausblenden“ bleiben für diesen Raum fest. „Karteneinstellungen übernehmen“ entfernt alle Ausnahmen des Raums auf dieser Karte. Die Auswahl verändert weder die Berechnungen noch andere Karten.

Beispiel für Tageswerte der Temperatur in allen Räumen und der relativen Feuchte in einem Raum. Ersetze die Beispiel-ID durch die Stoßlüften-Raumentität der Karte.

```yaml
type: custom:lueften-card
view: overview
columns: 2
show_day: true
show_day_rh: false
room_overrides:
  sensor.lueften_example_status:
    show_day_rh: true
    show_dew: true
```

**Hinweis für bestehende Karten**
Explizit aktivierte Zusatzwerte (`show_day`, `show_co2`, `show_dew`, `show_trend`) erscheinen auch in Räumen mit Empfehlung. Ohne ausdrückliche Einstellung bleibt der Taupunkt bei Anzeige und Überwachung sichtbar. Ein Strich im Kontrollkästchen kennzeichnet diese gemischte Vorgabe.

### Darstellung und Details

- **Darstellung → Räume nebeneinander** gilt innerhalb der Karte. „Automatisch“ verwendet mindestens 330 Pixel je Spalte. Bei zwei oder drei als Obergrenze genügen 280 Pixel je Spalte. Unter 560 Pixeln bleibt es einspaltig. Die bisherige Einstellung `columns: true` entspricht „Automatisch“.
- **Details und Verlauf → Sollwerte und zulässige Bereiche anzeigen** ergänzt die Temperatur- und Feuchteskalen um die eingestellten Grenzen und den Zielwert. Die Option erscheint bei Räumen mit Skalen in B und bei aktivierten Detailfenstern in A und C.
- Neutrale Symbole sind eisblau. Grau kennzeichnet eine fehlende oder ungültige Bewertung. Die Farben der automatischen Lüftungsüberwachung und der Warnhinweise bleiben erhalten.

## Außenwerte, Farben und Verlauf

- **Außenwerte** bietet pro Karte die berechnete Referenz, einzelne Messstellen oder beides. Bestehende Karten behalten ihre bisherige Ansicht. Unter **Darstellung → Nur Außenwerte** erstellst du eine Karte ohne Innenräume.
- **Anzeige und Messwerte → Farbschema** ändert die Bedeutung von Grün und Rot pro Karte. „Lüftungsmöglichkeit“ zeigt Lüften und Kurzlüften grün. „Handlungsbedarf“ zeigt beides rot und eine ablehnende Empfehlung grün. Bei Abluft gilt dieselbe Logik. Gelb, Sensorwarnungen und die automatische Lüftungsüberwachung bleiben unverändert.
- Beim Aktualisieren der Raum- oder Außenwerte bleibt der geöffnete HA-Verlauf eingebunden, solange Messquellen und Zeitraum gleich bleiben. Der Dialog behält seine Scrollposition.

## Bedienung und Sensoreinstellungen

### Bedienung auf dem Dashboard

- **Raumname antippen** öffnet die Details. Mit den Pfeilen links und rechts vom Titel wechselst du zwischen den sichtbaren Räumen der Karte. Nach dem letzten Raum folgt der erste. Bei nur einem Raum entfallen die Pfeile. Während ein Fenster offen ist, bleibt der Hintergrund stehen.
- **Messwert antippen** öffnet die vorhandene HA-Entität mit ihrem Verlauf. Halte den Wert gedrückt, um zum Gerät zu wechseln. Ohne Gerätezuordnung öffnet sich die Entität. Für berechnete Werte ohne aktive Entität gibt es keinen eigenen Verlauf. Die Sensoren findest du unter **Messqualität, Geräte und Statistik**.
- **Raumklima** zeigt die heutigen Tiefst- und Höchstwerte. Die Raumliste zeigt diese Werte und die stündliche Änderung nur auf Wunsch. Die Trendpfeile bleiben erhalten. Ein Zeitstempel wie „seit gestern, 18:14 Uhr“ beschreibt die laufende Empfehlung seit dem letzten Wechsel, frühestens seit dem Laden des Raums. Für Automationen gelten die konfigurierten Wartezeiten.
- **Δ Außen** oder der Name der aktiven Zuluft kennzeichnet den Vergleich. In den Details steht der Unterschied in Klammern bei der absoluten Feuchte und bei der auf Raumtemperatur umgerechneten Zuluft. Tippe auf das Infosymbol, um die Berechnung nachzulesen.
- **Karteneditor → Details und Verlauf** bietet fünf Einstellungen. „Automatisch“ öffnet den Verlauf bei reiner Anzeige, Lüftungsüberwachung und Außenwerten. „Wie zuletzt“ speichert die Wahl pro Raum bzw. Außenwert im jeweiligen Browser. „Ausblenden“ betrifft nur den eingebetteten Verlauf. Die Messwerte lassen sich weiterhin antippen.

### Sensoren und Einstellungen

- Unter **Außenreferenz → Konfigurieren → Messstellen benennen** kannst du Namen mit bis zu 32 Zeichen vergeben. Ein leeres Feld stellt die Nummerierung wieder her. Die HA-Entitäts-IDs bleiben gleich. Die Außenansicht zeigt die verwendeten Messstellen je Messgröße. Ein reiner Temperaturfühler liefert keinen Feuchtewert.
- Ein gelbes Ausrufezeichen weist auf eine Einschränkung hin. Rot bedeutet, dass eine Bewertung fehlt. Antippen führt zur Messqualität. Gemeinsame Hinweise zur Außenreferenz sind gebündelt. Die Details zeigen Meldealter und betroffene Sensoren.
- Stoßlüften prüft den Meldeabstand innerhalb jeder Messstelle. Ein großer Abstand zwischen verschiedenen Stationen wird als Gruppeninformation angezeigt. Bei strenger Prüfung kann er die Referenz weiterhin sperren. Alter, Einheiten, Wertebereiche und der separate Vergleich zwischen Raum und Zuluft werden weiter geprüft.
- Unter **Raum → Konfigurieren → Raumklima → Temperatur und Luftfeuchtigkeit** erkennst du allgemeine und eigene Werte. Mit **Allgemeine Werte wieder übernehmen** setzt du einzelne Abweichungen zurück. Die Vorschau vor dem Speichern zeigt die Auswirkung auf die aktuelle Bewertung. Die Diagnose findest du unter **Diagnose und Verwaltung**.

## Automatische Lüftungsüberwachung und Messwerte

### Automatische Lüftung überwachen

1. Unter **Konfigurieren → Raum und Sensoren → Name, Methode und Messpaar** die Bewertungsmethode **Automatische Lüftung überwachen** wählen. Für die Überwachung reichen Temperatur und relative Feuchte im Raum. Achtung beim Wechsel von einer Lüftungsempfehlung auf diese Methode: Stoßlüften entfernt die bisherigen Zuluftquellen und die dazugehörigen Schaltzuordnungen dieses Raums. Also vorher sichern.
2. Unter **Konfigurieren → Automatische Lüftung überwachen** kannst du bei Bedarf Lüfterzustand, Leistungsaufnahme in Watt, Türkontakt sowie Temperatur und Feuchte der tatsächlich nachströmenden Luft ergänzen. Der Türkontakt hilft bei der Auswertung. Nur weil ein Lüfter eingeschaltet ist, muss noch lange keine Luft strömen.
3. Stoßlüften nutzt die Standard-Außenreferenz, wenn sie eingerichtet und die Option aktiv ist. Wählst du ausdrücklich ein Außenmesspaar, hat dieses Vorrang. Die Luft draußen muss nicht dieselbe Temperatur und Feuchte haben wie die Luft, die im Raum nachströmt.
4. Öffne den Raum in der Karte. Zwischen den Raumwerten und dem Verlauf findest du die aktuelle Beobachtung und die Zusatzwerte, soweit vorhanden. Der Hauptsensor meldet weiterhin die Messqualität. Die Beobachtung findest du auch im Attribut `vent`. Stoßlüften gibt hier weder eine Fensterempfehlung ab noch schaltet es etwas.

**Wie Stoßlüften vergleicht**

- Steigt die absolute Feuchte um 1,0 g/m³ gegenüber dem Tiefstwert der letzten 15 Minuten, beginnt Stoßlüften mit der Beobachtung. Sie endet, sobald die Feuchte zwei Minuten lang höchstens 0,3 g/m³ über dem Ausgangsniveau liegt. Für die Dauer zählt die erste Rückkehr in diesen Bereich. Warum die Feuchte gestiegen ist, steht damit noch nicht fest.
- Erreicht oder überschreitet die Zuluft die obere Feuchtegrenze dieses Bereichs, zeigt die Karte an, dass die Trocknung begrenzt ist. Ohne Zuluftmessung nimmt Stoßlüften das nicht einfach an. Liegt die relative Raumfeuchte zwei Stunden über 70 %, gibt es einen eigenen Hinweis auf anhaltende Feuchte. Ob der Lüfter einen Fehler hat, lässt sich daraus nicht ableiten.
- Die Lernfunktion vergleicht den Ausgangswert und den Anstieg der absoluten Feuchte, die Raumtemperatur und, sofern eingerichtet, die Zuluftfeuchte, Türstellung, Außentemperatur und absolute Außenfeuchte. Einen Median gibt es erst nach mindestens fünf vergleichbaren abgeschlossenen Vorgängen. „Trocknung wiederholt langsamer“ erscheint nur, wenn der Vorgang länger als 30 Minuten und mehr als das 1,6-Fache der üblichen Dauer benötigt und mindestens eine der beiden letzten vergleichbaren Beobachtungen ebenfalls entsprechend lange dauerte. Du kannst die Lernfunktion abschalten.
- Bei einer Messlücke von mehr als 20 Minuten, fehlerhaften Raumdaten oder einer Laufzeit von sechs Stunden verwirft Stoßlüften die laufende Beobachtung. Die Statistik umfasst bis zu 100 abgeschlossene Vorgänge aus 90 Tagen. Sie zeigt unter anderem die mittlere und längste Dauer sowie die Mediane der beiden letzten Siebentageszeiträume. Spitzenfeuchte und Zeit über 70 % zählen für den Zeitraum, seit dem diese Messkombination eingerichtet ist, sofern Messwerte erfasst wurden. Änderst du die Sensorzuordnung oder wechselst die Bewertungsmethode, wird die Lüftungsstatistik zurückgesetzt.

### Karte und Messstellen

Unter **Raumklima** stehen bei Temperatur und relativer Luftfeuchtigkeit die Tageswerte mit ↓ und ↑. Dafür zählen nur gültige Messwerte, die Stoßlüften seit Beginn des lokalen Kalendertags tatsächlich gesehen hat. Nach der ersten Einrichtung kann der Zeitraum entsprechend kürzer sein. Im aktuellen Karteneditor stehen diese Einstellungen unter **Außenwerte**.

Wähle die Zuluftquelle bei der Einrichtung des Raums aus. Die Messstellen stehen in der eingestellten Reihenfolge und tragen den selbst gewählten Namen oder eine Nummer. Bereits vergebene Namen bleiben erhalten. Stoßlüften registriert die Karte beim Laden des ersten Raum- oder Referenzeintrags und entfernt sie beim Entladen des letzten.

**Anzeige** · Karte, Detaildialog und Einrichtung zeigen höchstens eine Nachkommastelle. Für numerische Stoßlüften-Entitäten schlägt Stoßlüften Home Assistant ebenfalls eine Nachkommastelle vor. Eigene HA-Anzeigevorgaben, externe Sensoren und native Diagramme können davon abweichen. Stoßlüften rundet nur die Anzeige. Rohwerte, Attribute, Grenzwerte und Berechnungen behalten ihre bisherige Genauigkeit.

## Umstieg von 0.6.4

Der Wechsel der Domain ändert Entitäts-IDs und den Kartentyp. Vorher HA vollständig sichern. Eine bestehende Einrichtung muss separat migriert werden. Alte Einträge bis zur Prüfung behalten.

## Update innerhalb der Domain lueften

1. Sichere Home Assistant und den bisherigen Ordner `/config/custom_components/lueften`.
2. Ersetze den Ordner durch `custom_components/lueften` aus diesem ZIP. Die vorhandenen Karten, Räume und Automationen kannst du behalten.
3. Starte Home Assistant neu. Lade das Dashboard im Browser oder in der App vollständig neu, damit die neue Karte geladen wird.

### Raumsymbole und Zuluftquellen

- Die Karte verwendet das Symbol des HA-Bereichs auf einem farbigen Kreis. Ohne Bereichssymbol wählt Stoßlüften ein Symbol anhand des Raumnamens oder ein Thermometer. Räume ohne Empfehlung bleiben neutral. Für die bisherigen Statuspunkte im Karteneditor „Raumsymbole mit farbigem Hintergrund“ abschalten oder `room_symbols: false` setzen.
- Hauptzuluft und Vergleich sind bei der Einrichtung und in der Detailansicht getrennt beschriftet. Die Vorschau zeigt die Zuordnung vor dem Speichern. Vorhandene Zuordnungen bleiben erhalten.
- Mit „Weitere Sensoren am selben Messort verwenden“ kannst du zwei Messpaare mitteln. Fällt eines aus, zeigt Stoßlüften an, welche Messung fehlt, und nutzt das gültige Paar weiter. Gibt es Hinweise auf unterschiedliche Messorte, fragt Stoßlüften nach.
- Meldet sich eine reine Vergleichsquelle zu lange nicht, blockiert diese Alterswarnung nicht die Bestätigung der aktiven Empfehlung für Automationen. Die dafür tatsächlich verwendeten Messwerte werden weiterhin überwacht.

### Beispiel für Zuluft aus einem anderen Raum und Vergleich mit Außenluft

1. Im betreffenden Raum **Konfigurieren → Zuluft → Hauptzuluft und Vergleichsquellen** öffnen.
2. Den Raum, aus dem die Luft tatsächlich kommt, als Hauptzuluft behalten. Waren Außensensoren als zweites Messpaar eingetragen, „Weitere Sensoren am selben Messort verwenden“ ausschalten.
3. „Weiteren Raum oder Außenluft zum Vergleich hinzufügen“ einschalten. Im nächsten Schritt die eingerichtete Außenreferenz wählen.
4. Die Vorschau prüfen und bestätigen. Die Außenluft erscheint separat im Detaildialog. Für diesen Vergleich wird kein Quellenwechsel benötigt.

### Raumdetails und Statistik

- In A und C stehen bei Räumen ohne Empfehlung das Symbol des HA-Bereichs, der Raumname, Taupunkt und heutige Temperaturspanne links. Die drei Raumwerte bleiben rechts. Auch der Raumname dient zur Symbolauswahl, wenn kein Bereichssymbol vorhanden ist. Gespeicherte Schalter für Taupunkt und Tageswerte bleiben wirksam.
- In den Raumdetails stehen die Taupunkte von Raum und Zuluft bei den Messwerten. Der Punkt auf der Skala zeigt den Istwert, der Strich das Ziel. Zahlenwerte zu den Grenzen findest du unter „Warum diese Empfehlung?“. Über den Karteneditor kannst du sie auch unter den Balken einblenden.
- Räume ohne Lüftungsempfehlung zeigen vier Werte nebeneinander, auf schmalen Bildschirmen jeweils zwei. Der HA-Verlauf folgt direkt unter den Messwerten und ist bei diesen Räumen standardmäßig geöffnet.
- „Messqualität, Statistiken und Zahlen, nach denen keiner gefragt hat“ bündelt Meldungen der Sensoren, Tageswerte, Trends und verfügbare Lüftungsdaten. Warnungen bleiben sofort sichtbar. Tageswerte beziehen sich auf die seit Mitternacht tatsächlich beobachteten Werte. Statistiken wie die längste Lüftung berücksichtigen die seit der Einrichtung erfassten Werte. Eine vollständige Lüftung setzt erfasste Fensterkontakte voraus.

### Kartenoptionen

| Im Karteneditor | YAML | Voreinstellung |
| --- | --- | --- |
| Trendpfeile | `trend_arrows` | `true` |
| Grenzen und Zielwerte unter den Balken | `show_targets` | `false` |
| Verlauf beim Öffnen | `history_mode` | `auto`: geöffnet bei reiner Raumklimaanzeige, Lüftungsüberwachung und Außenwerten. Weitere Werte: `open`, `closed`, `remember`, `hidden`. Der bisherige Schalter `history_open` bleibt gültig, wenn `history_mode` nicht gesetzt ist. |

Nach etwa zehn Minuten mit gültigen Messwerten erscheinen die Pfeile. Sie zeigen, ob die Werte steigen, stabil bleiben oder fallen. Stoßlüften rechnet die Änderung auf eine Stunde hoch. Die Voreinstellungen sind 1 °C/h, 3 Prozentpunkte/h und 0,6 g/m³ pro Stunde. Unter **Allgemeine Einstellungen → Konfigurieren → Messwerte → Trendpfeile** kannst du die Schwellen ändern. Das hat nur Einfluss auf die Anzeige.

### Kontrolle nach dem Update

Prüfe die Messqualität und Zuluftquellen in jedem Raum. Individuelle Grenzwerte bleiben erhalten. Prüfe bestehende Automationen, bevor du alte Helfer entfernst.

**Optional** kannst du vor dem Neustart den Ordner `blueprints/automation/lueften` aus dem separaten Vorlagenpaket nach `/config/blueprints/automation/` kopieren. Erst dadurch sind die Vorlagen verfügbar, Automationen musst du noch selbst daraus anlegen. Die README gehört nicht in den Integrationsordner.

**Allgemeine Einstellungen** erscheint automatisch als eigener Eintrag neben den Räumen und Außenreferenzen. Über **Konfigurieren** an diesem Eintrag legst du die Standard-Außenreferenz fest, passt die Bewertungsmethoden und die Sensorüberwachung an und bestätigst gemeinsame Änderungen. Dort findest du auch Raumsuche, Diagnose und Sicherung. Änderst du stattdessen die Optionen eines Raums, gilt das nur für dessen Einrichtung. Du brauchst weder einen eigenen Raum noch einen Helfer für die allgemeinen Einstellungen.

## Neuinstallation

1. ZIP entpacken. Den Ordner lueften aus custom_components nach /config/custom_components/ kopieren. Prüfen, dass /config/custom_components/lueften/manifest.json existiert. Vorhandene andere Integrationen im Verzeichnis behalten.
2. Home Assistant neu starten. Einstellungen → Geräte & Dienste → Integration hinzufügen → Stoßlüften.
3. Die gewünschten Räume markieren. Stoßlüften legt nach der Bestätigung pro Raum einen eigenen Eintrag an. Weitere Räume später über „Eintrag hinzufügen“ ergänzen.
4. Lade Browser bzw. App vollständig neu, sobald der erste Raum eingerichtet ist. Im Dashboard: Karte hinzufügen → Stoßlüften. Standardmäßig erscheinen alle Räume, im Karteneditor kannst du auch einen einzelnen Raum auswählen. Tippen öffnet die Details. Schließen kannst du sie mit ×, Escape oder einem Tipp außerhalb. Die gewählte Sortierung im Menü gilt bis zum Neuladen.
5. Stoßlüften lädt die Karte selbst. Du brauchst dafür weder HACS noch Browser Mod, Mushroom, Thermal Comfort oder einen externen Dienst. Fehlt die Karte nach dem Neuladen, prüfe zuerst im angemeldeten Browser /lueften/lueften.js?v=0.8.1. Lege keine zweite Ressource an.

## Außenreferenz

1. **Einstellungen → Geräte & Dienste → Stoßlüften → Eintrag hinzufügen** öffnen und zunächst nur „Außenreferenz einrichten“ wählen. Jede Referenz ist ein eigener Eintrag mit einem HA-Gerät. Für mehrere Gruppen diesen Schritt wiederholen und verschiedene Namen vergeben.
2. Wähle die erkannten Messstellen aus oder fahre ohne Auswahl mit der manuellen Eingabe fort. Stoßlüften macht die Vorschläge unter anderem anhand der Gerätezuordnung und ähnlicher Namen. Prüfe selbst, ob Temperatur und Feuchte tatsächlich am selben Ort gemessen werden. Nimm möglichst die Rohsensoren. Wenn du sowohl eine berechnete Referenz als auch deren Rohsensoren einträgst, zählen manche Messwerte mehrfach.
3. Pro Messstelle Temperatur und bei Bedarf entweder relative oder absolute Feuchte eintragen. Weitere Messstellen in der Vorschau ergänzen oder bearbeiten. Reine Temperaturfühler fließen nur in die Temperaturreferenz ein. Nur Gruppen mit mindestens einem Feuchtefühler sind als Zuluft auswählbar.
4. Prüfe die Werte und speichere. Temperatur, relative und absolute Feuchte sind standardmäßig aktiviert. Taupunkt, Anzahl verwendeter und ungenutzter Messstellen, Temperatur- und Feuchtespanne, Messqualität, Ersatzbetrieb und Prüfhinweis kannst du bei Bedarf in der Entitätenliste aktivieren. Wenn die Gruppe keine Feuchtemessung enthält, bleiben die Feuchtewerte unbekannt.
5. Unter **Allgemeine Einstellungen → Konfigurieren → Außenluft → Standard-Außenreferenz** die Gruppe als Vorauswahl für neue Räume wählen. Bei vorhandenen Räumen direkte Außenquellen gesammelt anhand des Namens oder einzelne Quellen ausdrücklich auswählen. Namen wie „Garten“ oder „Wetterstation“ können ebenfalls erkannt werden. Die Vorschau vor der Bestätigung prüfen. Pro Raum nur eine Quelle ersetzen. Bestehende Referenzen werden ausschließlich bei ausdrücklicher Auswahl ersetzt. Reihenfolge, Namen und Umschaltkontakte bleiben bei dieser Sammeländerung erhalten. Zum Bearbeiten einer einzelnen Zuluft **Raum → Konfigurieren → Zuluft → Hauptzuluft und Vergleichsquellen** öffnen.
6. Für Temperatur und absolute Feuchte kannst du unterschiedliche Verfahren wählen. Bei „Wie Temperatur“ verwendet Stoßlüften dasselbe Verfahren. Ein Fühler ohne Feuchtemessung liefert nur einen Temperaturwert. Wenn du beide Messgrößen gewichtest, gilt das Gewicht der Messstelle für beide.

**Berechnung** · Stoßlüften übernimmt die absolute Feuchte jeder Messstelle direkt oder berechnet sie aus deren Temperatur und relativer Feuchte. Es wertet Temperatur und Feuchte getrennt aus. Die relative Referenzfeuchte berechnet Stoßlüften aus den zusammengeführten Werten für Temperatur und absolute Feuchte.

| Verfahren | Auswahl der Werte |
| --- | --- |
| Automatisch | Mittelwert der größten eindeutig zusammenpassenden Gruppe mit mehr als der Hälfte der gültigen Werte. Maximal zulässige Spanne ab Werk 3 °C bzw. 1,5 g/m³. |
| Mittelwert | Alle gültigen Werte gleich gewichtet. |
| Median | Mittlerer Wert der sortierten Reihe, bei gerader Anzahl Mittel der beiden mittleren Werte. |
| Gewichtet | Je Messstelle Gewicht 1 bis 100. Für jede Größe zählen nur die zugehörigen Gewichte. |
| Hauptsensor | Erster gültiger Wert in Listenfolge je Messgröße. Die Reihenfolge über die Vorschau ändern. |
| Temperaturmittel mit Ersatz | Mittel aller gültigen Temperaturen der Messstellen mit konfigurierter Feuchte. Sind sämtliche dieser Temperaturen ausgefallen, zählt der erste verfügbare reine Temperaturfühler. |
| Höchste absolute Feuchte | Verwendet die höchste gültige absolute Feuchte. Bei 8 und 10 g/m³ ergibt sich 10 g/m³. Bei 9,7 g/m³ im Raum ergibt das −0,3 g/m³ Unterschied. |

Bei „Wie Temperatur“ und Temperaturmittel mit Ersatz wird für die Feuchte der Mittelwert der gültigen Paare gebildet. Ohne gültige Feuchte liefert ein Ersatzthermometer allein keine Lüftungsfreigabe.

Wenn zwei Werte einander widersprechen, liefert die automatische Methode für die betreffende Messgröße keinen Wert. Bleibt nur ein einziger gültiger Sensor übrig, nutzt Stoßlüften diesen. Ausgeschlossene Sensoren werden bei neuen Meldungen erneut geprüft. Bei nur teilweise verfügbarer Referenz erscheint der Hinweis einmal je Karte. Die Einzelheiten stehen im Raumdialog unter **Messqualität** und in den Attributen der Referenztemperatur.

## Nur Raumklima anzeigen

Willst du zum Beispiel in der Garage nur wissen, wie das Raumklima ist, reichen Temperatur und relative Feuchte. Unter **Raum → Konfigurieren → Raum und Sensoren → Name, Methode und Messpaar** kannst du die Methode wechseln. Der Wechsel zu „Nur Raumklima anzeigen“ entfernt die Zuluftzuordnung und Lüftungsoptionen dieses Raums. Der Hauptsensor behält seine ID und zeigt die Messqualität (`ok`, `limited`, `outdated`, `error`). Das Statusattribut für die Karte bleibt bei gültigen Werten `monitor`.

Die Karte zeigt Temperatur, relative und absolute Feuchte ohne Ampel. Solche Räume zählen bei den Empfehlungen nicht mit und erscheinen auch nicht bei „Nur Handlungsbedarf“. Taupunkt, CO₂, Trends und Tagesminimum und -maximum der beobachteten Temperatur kannst du im Karteneditor für Kompaktansicht und Übersicht zuschalten. Für den Tagesbereich zählt die erste Beobachtung des lokalen Kalendertags. In den Raumdetails stehen die vorhandenen Zusatzwerte direkt.

## Räume gemeinsam einrichten

1. **Räume auswählen.** Die Liste zeigt HA-Bereiche mit aktuellen Werten oder „Sensoren prüfen“. Ein Namensvorschlag bedeutet, dass Stoßlüften ein eindeutiges Messpaar gefunden hat, aber keinen HA-Bereich zuordnen konnte. Nichts ist vorab ausgewählt. Möchtest du einen Raum ganz von Hand einrichten, wähle nur die manuelle Einrichtung.
2. **Gemeinsame Zuluft auswählen.** Du kannst Quellen aus bestehenden Einträgen oder erkannte Außenwerte verwenden. Ist nichts Passendes dabei, wähle die Sensoren einmal aus. Ein zweites Messpaar ist optional.
3. **Offene Zuordnungen klären.** Wenn mehrere Sensoren infrage kommen, zeigt Stoßlüften die Messwerte und Entitäts-IDs zur Auswahl an. Mit „Andere Sensoren durchsuchen …“ kommst du im nächsten Schritt zur freien Auswahl. Wenn du mehrere Räume einrichtest, kannst du auch einen Raum auslassen.
4. **Übersicht prüfen.** Vorgeschlagene Fensterkontakte und CO₂-Sensoren nur bei passender Zuordnung markieren. Für eine Korrektur im letzten Auswahlfeld „Bearbeiten · Raumname“ wählen und weitergehen. Dort lassen sich Sensoren, Bewertungsmethode, Zuluft und die automatische Kaminerkennung ändern. Die gemeinsame Quelle kann ebenfalls gewechselt werden. Der Kamin ist zunächst aus.
5. **Alle ausgewählten Räume einrichten.** Erst diese Bestätigung legt Einträge an. Die Suche startet beim nächsten Hinzufügen erneut. Falls der Vorgang beim Speichern unterbrochen wird, die bereits angelegten Einträge prüfen und nur die fehlenden nachholen.

### Was die Suche berücksichtigt

- Stoßlüften prüft zuerst die bevorzugten Temperatur- und Feuchteentitäten des HA-Bereichs, danach die direkte Bereichszuordnung der Entität und anschließend die des Geräts. Unzugeordnete Sensoren lassen sich anhand von Bereichsnamen, Aliasen, Geräte- und Entitätsnamen finden.
- Ein eindeutiges Messpaar am gleichen Gerät oder mit gleichem Namensstamm hilft Stoßlüften, mehrere Treffer auseinanderzuhalten. Die Erkennung verwendet verfügbare Sensoren mit plausiblen Werten. Diagnosewerte, berechnete Größen wie Taupunkt und eigene Stoßlüften-Entitäten werden nach Möglichkeit aussortiert.
- Die Suche zeigt, was beim Aufrufen gerade vorhanden ist. Selbst ein eindeutiger Name sagt noch nicht sicher, wo der Sensor hängt. Prüfe deshalb, welche Sensoren tatsächlich im Raum messen und wo die Zuluft herkommt. Die Suche ändert keine bestehenden HA-Bereiche und legt keine HA-Helfer an.
- Stoßlüften überspringt schon eingerichtete Bereiche, gleichnamige Räume und bereits verwendete eindeutige Messpaare. Vorhandene Einstellungen kannst du am jeweiligen Eintrag unter „Konfigurieren“ ändern. Bei der Übernahme speichert Stoßlüften die Sensor-IDs. Änderst du später die Bereichssensoren in HA, ersetzt Stoßlüften seine Zuordnungen nicht automatisch.

### Vorgaben und Sonderfälle

Die Suche schlägt für eine Garage die Raumklimaanzeige, für eine Speisekammer die Sommerkühlung und für einen Hauswirtschaftsraum die Abluftbewertung vor. Die übrigen Räume starten mit der Komfortmethode. Prüfe jede Auswahl und die tatsächliche Zuluft vor dem Speichern.

Bei der Sammelauswahl berechnet Stoßlüften die absolute Raumfeuchte aus Temperatur und relativer Feuchte. Weitere Zuluftquellen, eine eigene absolute Raumfeuchte, individuelle Grenzwerte und ein externes Kaminsignal kannst du später unter „Konfigurieren“ ergänzen. Die Räume bleiben voneinander unabhängig. Übernimmst du Messwerte aus einem anderen Raum, speichert Stoßlüften dessen Sensor-IDs.

## Messwerte

Gib für den Raum Temperatur und relative Feuchte an. Die absolute Raumfeuchte berechnet Stoßlüften selbst. Hast du dafür schon einen direkten Messwert in g/m³, kannst du ihn unter **Raum und Sensoren → Externe absolute Feuchte** zuordnen. Ein bereits vor dem Update zugeordneter Sensor hat weiterhin Vorrang, bis du das Feld leerst. Für jede Zuluftquelle brauchst du Temperatur und mindestens einen Feuchtewert. Temperatur in °C oder °F, relative Feuchte in %, absolute in g/m³. Fehlen die Einheiten, geht Stoßlüften von °C, % bzw. g/m³ aus. Kombiniere nur zusammenpassende Sensoren. Stoßlüften rechnet mit der Magnus-Näherung über Wasser, der Taupunkt ist für diese Berechnung nicht nötig.

Ohne eingerichteten Quellenwechsel bestimmt der erste Eintrag die Empfehlung. Jede weitere Quelle siehst du separat im Detaildialog. Das heißt nicht, dass eine Tür offen ist oder Luft zwischen den Messorten strömt. Ein zweites Messpaar innerhalb EINER Quelle ist für zwei Sensoren am gleichen Ort gedacht. Stoßlüften mittelt Temperatur und absolute Feuchte der gültigen Paare. Fällt eines aus, kennzeichnet Stoßlüften das verbleibende mit *. Fällt die aktive Quelle ganz aus, erscheint ein Fehler. Eine andere Quelle übernimmt nicht von allein. Der Assistent geht die Quellen nacheinander durch. Wenn du „Weiteren Raum oder Außenluft zum Vergleich hinzufügen“ ausschaltest, entfernt Stoßlüften nach der Bestätigung alle folgenden Quellen.

### Zuluft wiederverwenden

Wähle beim nächsten Raum eine vorhandene Quelle und prüfe die vorgeschlagenen Sensoren. „Neue Quelle“ öffnet leere Felder. Bei neuen Räumen schlägt Stoßlüften die eingestellte Standardreferenz bevorzugt vor.

- Unter **Raum → Konfigurieren → Zuluft → Hauptzuluft und Vergleichsquellen** änderst du nur diesen Raum. Eine weitere Quelle dient zunächst zum Vergleich. Der Wechsel der aktiven Quelle erfordert eine eigene Zuordnung unter **Zuluft → Zuluft automatisch wechseln**.
- Bei der manuellen Neueinrichtung kannst du Änderungen einer direkt zugeordneten Quelle ausdrücklich auf angezeigte Räume mit gleichen Sensoren und Namen übertragen.

### Entitäten für Automationen

Die [Entitäten- und Anwendungsfallübersicht](Entities-and-use-cases.de.md) erklärt alle optionalen und regulären Entitäten, ihre Voraussetzungen und den konkreten Einsatzzweck.

Jeder Raum bekommt eigene Entitäten für Temperatur, relative und absolute Luftfeuchtigkeit. Wenn Stoßlüften den Raum auch bewertet, kommen Empfehlung, absolute Feuchtedifferenz und Zuluftfeuchte bei Raumtemperatur dazu. Den Abstand in Prozentpunkten findest du im Attribut `relative_difference` der Empfehlung, für einzelne Quellen unter `sources`. Einen zusätzlichen Helfer bzw. eine weitere Entität dafür brauchst du nicht. Werte der Zuluft über 100 % bei Raumtemperatur bedeuten rechnerische Übersättigung.

Für jede Quelle gibt es Zulufttemperatur, absolute und relative Zuluftfeuchte, Temperaturdifferenz und „Zuluft trockener“. Bei der ersten Quelle sind diese fünf Entitäten nur im Vergleichsmodus ab Werk aktiviert. In den übrigen Methoden lassen sie sich in der Entitätenliste des Geräts freischalten. Weitere Quellen erhalten zusätzlich ihre eigene absolute Feuchtedifferenz und ihre eigene Zuluftfeuchte bei Raumtemperatur.

Stoßlüften rechnet die Differenzen als Raum minus Zuluft. „Zuluft trockener“ ist aktiv, sobald die absolute Feuchtedifferenz positiv ist. Das ist nur ein Vergleich, keine Freigabe und keine Bewertung mit Hysterese. Fällt die Quelle aus, ist der Vergleich unbekannt. Fehlt die erste Quelle, springt Stoßlüften nicht automatisch auf die zweite um.

Wenn du eine Umschaltung eingerichtet hast, folgen die Hauptwerte der **aktiven** Quelle. Der zweite Quellensatz bleibt fest zugeordnet. Prüfe vor dem Umstellen einer bestehenden Automation, ob sie eine feste oder die jeweils aktive Quelle braucht. Im Attribut `sources` des Empfehlungssensors stehen die einzelnen Quellen in der Reihenfolge, in der du sie eingerichtet hast.

Die sprachunabhängigen Zustände der Empfehlung lauten `air`, `short`, `optional`, `no`, `extract`, `avoid`, `unneeded`, `compare` und `error`. Bei ungültigen Werten können die betroffenen Zahlen unbekannt sein.

## Raumoptionen

Die folgenden Einstellungen findest du unter **Einstellungen → Geräte & Dienste → Stoßlüften → Raumeintrag → Konfigurieren**.

- **Raum und Sensoren → Sensoren und Geräte suchen** schlägt weitere Zuordnungen vor. Prüfe die Vorschläge und übernimm die passenden Geräte.
- Unter **Temperatur und Luftfeuchtigkeit** stellst du die Grenzen für diesen Raum ein. Mit **Diagnose und Verwaltung → Allgemeine Vorgaben übernehmen** kannst du einzelne oder alle aufgeführten Einstellungen wieder den allgemeinen Vorgaben folgen lassen. Der Menüpunkt erscheint nur bei eigenen Werten. „Wie Vorgabe“ heißt nur, dass dein eigener Wert momentan mit der Vorgabe übereinstimmt. Erst wenn du ihn übernimmst, folgt er auch künftigen Änderungen. In der Vorschau siehst du die Auswirkung mit den aktuellen Messwerten. Unter **Diagnose und Verwaltung** stehen die Sonderfälle für diesen Raum.
- **Diagnose und Verwaltung → Raumwerte kopieren** übernimmt die Grenzen und erweiterten Werte eines Raums mit derselben Methode. Die Sensoren des Zielraums bleiben erhalten.
- **Raum und Sensoren** trennt die Fenster eines Raums von den Kontakten, die seine Zuluft umschalten. Lüfter, Automatik, Wartegrund, Entfeuchter, Sperre, Standort und Vorrang können im Detailfenster angezeigt werden. Stoßlüften schaltet keine Geräte.

### Messqualität

Stoßlüften prüft, wann die Entität sich zuletzt bei HA gemeldet hat (`last_reported`). Auch derselbe Messwert kann frisch gemeldet worden sein. Bei berechneten Sensoren kennt Stoßlüften allerdings nur den Meldezeitpunkt der ausgewählten Entität. Eine eigene Überwachung der Rohsensoren bleibt sinnvoll. Im Raumdialog unter **Messqualität** findest du die Zeitstempel und das Alter der Werte.

| Vorgabe | Wirkung |
| --- | --- |
| Über 3 Stunden Versatz | Hinweis. Innerhalb einer Quelle und zwischen Raum und Zuluft separat einstellbar. Auf Wunsch strikte Sperre. |
| Ab 4 Stunden ohne Meldung | Hinweis auf einen älteren Messwert. Die Lernfunktion kann diesen Zeitpunkt verschieben. |
| Ab 8 Stunden | Deutliche Warnung. Keine positive Bestätigung für Automationen. Die unmittelbare Einschätzung kann noch angezeigt werden. |
| Ab 12 Stunden | Wert für Berechnungen gesperrt. Ist kein Ersatz verfügbar, entfällt die davon abhängige Empfehlung. |
| Ab 24 Stunden | Hinweis auf eine möglicherweise ausgefallene Messstelle. |

Ungültige, fehlende oder aus der Speicherung wiederhergestellte Pflichtmesswerte ohne neue Meldung schließt Stoßlüften sofort aus. Schlägt die Prüfung des Messpaars fehl, zeigt Stoßlüften plausible einzelne Raumwerte weiterhin mit Diagnose an. Ein angezeigter alter Wert ist schließlich keine neue Messung.

**Bestehende Einstellungen prüfen** · Bereits gespeicherte lokale oder gemeinsame Grenzen wie 120 und 45 Minuten bleiben erhalten. Unter **Allgemeine Einstellungen → Konfigurieren → Messwerte → Sensorüberwachung** oder **Raum → Konfigurieren → Diagnose und Verwaltung → Sensorüberwachung** Stunden und Minuten einstellen. Lass die Sekunden auf 0. Die bisherigen Werte bleiben minutengenau erhalten. Die zulässigen Abweichungen zwischen mehreren Messstellen findest du unter **Allgemeine Einstellungen → Konfigurieren → Diagnose und Verwaltung → Mehrere Sensoren vergleichen**. Außenreferenzen haben eigene Grenzen. Bei kürzerem Höchstalter als der eingestellten deutlichen Warnung zieht Stoßlüften die Warnung auf zwei Drittel des Höchstalters vor und passt nötigenfalls auch den ersten Hinweis an.

**Lernfunktion** · Stoßlüften führt lokal je Entität eine Statistik darüber, wie oft welche Meldeabstände vorkommen, und berücksichtigt dabei bis zu 14 Tage. Nach mindestens 24 Intervallen an mindestens drei Tagen zeigt Stoßlüften den Abstand an, innerhalb dessen 95 % der erfassten Intervalle liegen. Die erste Hinweisschwelle kann bis zum Vierfachen dieses Abstands steigen, aber nie über die deutliche Warnung hinaus. Intervalle über sechs Stunden zählen nicht mit. Die Sperrgrenze und die erlaubten Zeitversätze verlängert die Lernfunktion nicht. Stoßlüften beobachtet hier lediglich die Meldungen, die in HA ankommen. Den Funkverkehr misst es nicht.

Wenn eine Steuerung zeitkritisch ist, prüfe, ob du strengere Vorgaben brauchst. Verwende dafür den Binärsensor „Lüften bestätigt“, nicht einfach die Anzeige. Lass deine bisherigen Automationen beim Test unverändert.

### Zusatzgründe und Fenster

- Die Feuchtespitzenerkennung reagiert ab einem Anstieg um 1 g/m³ in etwa zehn Minuten, wenn das Feuchtegefälle ausreicht. Mit 0 schaltest du sie ab. Nach einem Neustart braucht Stoßlüften dafür erst wieder Messwerte.
- Ein optionaler CO₂-Sensor ergänzt die Empfehlung ab 1.200 ppm. Bei einem Konflikt mit der normalen Feuchtebewertung kann Stoßlüften kurzes Lüften vorschlagen. Ein aktives Kaminsignal hat Vorrang vor dieser Zusatzregel. Fällt CO₂ aus, bleibt die normale Klimabewertung möglich.
- Die zusätzliche Kühlung ist ab Werk aus und unabhängig vom Monat. Vorgaben sind 24 °C Start, 21 °C Ziel, mindestens 2 °C kühlere Zuluft und maximal 65 % rechnerische Zuluftfeuchte bei Raumtemperatur. Die Priorität regelt den Umgang mit feuchterer Luft. Die bisherige Sommerregel der Speisekammer bleibt separat bestehen.
- Unter **Raum und Sensoren → CO₂ und Fensterkontakte** ordnest du die tatsächlichen Fenster des Raums zu. Das erste Öffnen startet die Beobachtung, das letzte Schließen beendet sie. Ein unbekannter Kontakt gilt nicht als geschlossen. Stoßlüften kann zum Schließen raten, etwa an der Temperaturuntergrenze, nach 3 °C Abkühlung, nach 20 Minuten oder wenn die Luft seit fünf Minuten nicht mehr nennenswert trockener wird. Kühlung und CO₂ können feuchtebedingte Schließhinweise zurückstellen.
- Unter **Lüftung → Fenster und Lüftungserfolg** kannst du die Hinweise und die Aufzeichnung anpassen. Stoßlüften zählt nur Vorgänge, die es vollständig beobachten konnte. Ist das Fenster beim Start bereits geöffnet oder fallen Messungen aus, zählt der Vorgang nicht als vollständig. Die Nachmessung erfolgt standardmäßig nach 30 Minuten, sofern niemand erneut öffnet und es keine Unterbrechung gibt. Für den Anteil günstiger Lüftungszeit zählt nur die Zeit, in der gültige Messwerte beobachtet wurden. Stoßlüften speichert lokal die Summen und den letzten Vorgang.

### Beispiel mit fiktiven Messstellen in Lagerraum und Vorraum

1. Für den Lagerraum „Messwerte vergleichen“ wählen. Vorraum als Hauptzuluft und die Außenreferenz als getrennte Vergleichsquelle wählen.
2. Unter **Raum und Sensoren → Kontakte für den Zuluftwechsel** die Kontakte zuordnen. Danach unter **Zuluft → Zuluft automatisch wechseln** die Außenluft als Alternative auswählen und bestätigen. Ein geöffneter zugeordneter Kontakt aktiviert den Wechsel. Als Signal kann beispielsweise ein extern entprellter Fensterkontakt dienen. Er muss Ausfälle zuverlässig anzeigen. Für die Fensterstatistik den tatsächlichen Kontakt im Vorraum zuordnen.
3. **Raumklima → Lüftung mit Hysterese bewerten** einschalten. Unter **Geräte und Automationen → Entfeuchtungsbedarf** den Bedarf `input_boolean.example_dehumidification_demand` und die Stoppschwelle `input_number.example_dehumidification_stop` zuordnen. Falls gewünscht, den Lüfter `switch.example_ventilation` zur Anzeige auswählen.
4. Ab 55 / 60 / 65 % relativer Feuchte liegen die Startschwellen bei 1,0 / 0,5 / 0,3 g/m³. Fortsetzung nur oberhalb von 0,8 / 0,3 / 0,1 g/m³. Bei aktivem Bedarf oberhalb der Stoppschwelle greift mindestens die mittlere Stufe, sofern die Trockenheitsgrenze eingehalten ist. Beim Quellenwechsel beginnt Stoßlüften die Bewertung mit der Startschwelle der neuen Quelle und setzt die Bestätigungszeit zurück.
5. Lass deine bestehende Steuerung für Türzeiten, Lüfter, Entfeuchter, Vorrang und Sperren weiterlaufen. Wenn dort bereits eine Wartezeit eingestellt ist, solltest du nicht versehentlich dieselbe Wartezeit ein zweites Mal in Stoßlüften oder in der Vorlage einstellen.

### Optionale Entitäten und Benachrichtigungen

Die zusätzlichen Automationsentitäten sind standardmäßig deaktiviert. Blende am HA-Gerät des Raums die deaktivierten Entitäten ein und aktiviere nur die, die du auch brauchst. Je nach Zuordnung gibt es unter anderem Taupunkte, Trends, aktive Quelle, Begründung, Schwellen, Öffnungsdauer und Zustände für CO₂, Feuchte, Temperatur und Sensorfehler.

Unter **Allgemeine Einstellungen → Konfigurieren → Lüftung → Wartezeiten für Automationen** legst du fest, wie lange Stoßlüften eine Empfehlung beobachten soll. Die Karte und „Lüften empfohlen“ reagieren sofort. „Lüften bestätigt“ wird erst aktiv, wenn die positive Empfehlung entsprechend lange anhält. Ab Werk sind es 3 Minuten für Lüften, 2 für „Lüften nach Bedarf“ und 1 für „Lüften nicht mehr empfohlen“. Mit 0 reagiert die Bestätigung sofort. Wird die Empfehlung ungünstig, erlischt das positive Binärsignal sofort. Bei Messfehlern ist es unbekannt. Lass Benachrichtigungen deshalb nur auf `on` reagieren.

Nach Kopieren der optionalen Vorlagen unter **Einstellungen → Automationen & Szenen → Blaupausen** eine Automation aus der passenden Vorlage anlegen. Den gleichnamigen Binärsensor zum jeweiligen Zweck auswählen.

| Vorlage | Benötigter Binärsensor |
| --- | --- |
| lueften.yaml | Lüften bestätigt |
| schliessen.yaml | Fenster schließen |
| feuchte.yaml | Feuchte hoch |
| diagnose.yaml | Messwerte prüfen |

Jede Vorlage kann eine Meldung in Home Assistant anzeigen. Weitere Aktionen wie eine Push-Nachricht lassen sich ergänzen.

### Sichern und Wiederherstellen

**Allgemeine Einstellungen → Konfigurieren → Verwaltung → Alle Einstellungen sichern** schreibt eine Datei `LUEFTEN_*.json` nach `/config/lueften_backups/`. Darin stehen deine Außenreferenzen, Raumzuordnungen und gemeinsamen Stoßlüften-Vorgaben. Karten, HA-Automationen, Entitätsaktivierungen, laufende Zeitfenster und Statistiken sind nicht Teil dieser Sicherung.

Für die Wiederherstellung wähle den Import im selben Menü oder unter **Eintrag hinzufügen**. Willst du auf einer anderen HA-Installation importieren, kopiere die Datei zuvor in denselben Ordner. Prüfe in der Vorschau, welche Räume neu angelegt oder ersetzt werden und welche Entitäten fehlen. Der Import ersetzt die gemeinsamen Vorgaben. Das kann auch andere Räume betreffen, wenn sie den Vorgaben folgen. Stoßlüften sichert die vorhandenen Einstellungen vor der Übernahme. Weitere Räume bleiben bestehen. Änderungen seit der Vorschau erfordern eine erneute Bestätigung. Bei Fehlern versucht Stoßlüften, den vorherigen Zustand wiederherzustellen.

## Bewertungsmethoden und Grenzwerte

Die angezeigten Raumwerte stammen vom Zeitpunkt, an dem du den Schritt geöffnet hast. Die drei Feuchtewerte sind je nach Methode die Entscheidungsschwellen. Die Temperaturen dienen der Orientierung, sofern im Folgenden keine konkrete Regel dafür beschrieben ist. Stoßlüften steuert keine Heizung.

- Komfortlüftung 50 / 55 / 60 %. Unter 50 % keine Trocknung. Ab 55 % zählen 2,5 g/m³, ab 60 % 1,5 g/m³ Vorteil. Bei starker Trocknung oder höchstens 5 °C Zuluft nur kurz lüften. Wärmeeintrag ab 1,5 °C Temperaturdifferenz begrenzen. Ausnahmen bei hoher Feuchte richten sich nach der oberen Schwelle plus 5 bzw. 10 Prozentpunkten. Zusätzlicher Temperaturschutz standardmäßig aus. Aktiv begrenzt er weitere Abkühlung am Minimum und Erwärmung am Maximum. Unter Zieltemperatur wird bei kälterer Zuluft eine positive Empfehlung auf kurze Lüftung begrenzt.
- Feuchteschutz mit Sommerkühlung 60 / 65 / 70 %. Kalte Luft und die Temperaturuntergrenze von 15 °C begrenzen Lüftung. Im Juni bis August ist ab der Obergrenze von 20 °C Sommerkühlung möglich. Mindestens 15 °C Zuluft, 2 °C kühler und 0,8 g/m³ trockener.
- Feuchtigkeit reduzieren 40 / 50 / 60 %. Ab diesen Schwellen gelten 3 / 2,5 / 1,5 g/m³. Ab 25 °C keine wärmere Luft zuführen.
- Abluft bewerten nutzt die mittlere und obere Feuchteschwelle von 55 und 65 %. Als primäre Quelle den tatsächlichen Nachströmraum wählen, zum Beispiel das Badezimmer.
- Der reine Vergleich liefert zunächst nur Messwerte. Für eine Bewertung mit getrennten Start- und Stoppschwellen die Hysterese einschalten.

## Kamin im Wohnraum

„Vorhandenes Signal“ akzeptiert active/on als aktiv, idle/off/paused als inaktiv. Bei fehlendem Signal erscheint ein Fehler. Das eignet sich für den direkten Vergleich mit einem vorhandenen Timer.

„Automatisch erkennen“ braucht nur den Temperaturfühler des Raums. Unter **Raum → Konfigurieren → Raumklima → Kamin** die Erkennung auswählen. Die Zeiten und Grenzwerte lassen sich nach der Einrichtung über **Raumklima → Kaminerkennung** ändern.

| Einstellung | Vorgabe | Bedeutung |
| --- | --- | --- |
| Zeitfenster | 20 min | Temperaturänderung über diesen Zeitraum, hochgerechnet auf °C/h |
| Start | über +0,8 °C/h für 5 min | Durchgehend über der Schwelle |
| Aktivdauer | 180 min | Ab Erkennung oder letzter Verlängerung |
| Verlängerung | alle 15 min bei über +0,2 °C/h | Volle Aktivdauer neu starten |
| Normale Abkühlung | unter −0,8 °C/h für 5 min | Für 45 min gilt eine erhöhte Startschwelle von +1,6 °C/h |
| Starke Abkühlung | unter −3,0 °C/h für 5 min | 90 min kein neuer Start, auch bei rascher Erwärmung |

Du kannst alle Werte pro Raum einstellen. Für beide Abkühlungsstufen gilt dieselbe Bestätigungszeit. Negative Werte mit Minuszeichen, Minuten als ganze Zahlen eingeben. Beispiel: Wird um 19:15 Uhr zum letzten Mal verlängert, bleibt der Kamin bei 180 Minuten Aktivdauer bis 22:15 Uhr aktiv. Eine Erkennungssperre betrifft nur neue Starts.

Die automatische Erkennung liefert die Entitäten „Temperaturanstieg“, „Kaminbetrieb“ und „Kaminerkennung eingeschränkt“. Im externen Modus gibt es nur „Kaminbetrieb“. Im Detailfenster siehst du aktive Einschränkungen und die Endzeiten. Im Attribut `lock` stehen `none`, `soft` oder `hard`. Ist der Timer noch aktiv, kann das auch die Nachwärme einschließen. Stoßlüften benutzt die Berechnung ausschließlich für die Lüftungsempfehlung.

Nach einem Neustart, neu geladenen Raumeintrag oder Temperaturausfall braucht Stoßlüften erst wieder Messwerte über das ganze Zeitfenster. Mit den Vorgaben kann Stoßlüften den nächsten Start frühestens nach etwa 25 Minuten erkennen. Stoßlüften speichert vorhandene Endzeiten lokal. Das interne Zeitfenster und die Abtastung können von deinem bisherigen Ableitungshelfer abweichen. Vergleiche deshalb beim Anheizen und nach dem Lüften den Verlauf von Temperaturanstieg und Kaminbetrieb.

## Dashboard

### Raumwerte und Feuchteunterschied

A und C zeigen rechts die Temperatur, relative Luftfeuchtigkeit und absolute Luftfeuchtigkeit in g/m³. Fehlt ein Wert, erscheint ein Strich. Räume ohne Empfehlung haben keinen Ampelpunkt.

**Feuchteunterschied · Raum minus Zuluft** ersetzt in der Karte die Bezeichnung „Trocknungsvorteil“. Das bisherige Feld `difference` bleibt gültig. In A ist es standardmäßig aktiv, in C kann es im Editor eingeschaltet werden. Mit `difference: true` funktioniert es in beiden Ansichten.

- Die erste Zahl nach Δ ist die Differenz der absoluten Feuchte an den beiden Messorten in g/m³.
- Die zweite Zahl vergleicht die relative Raumfeuchte mit der Zuluft, umgerechnet auf Raumtemperatur. Bei 60 % im Raum und 45 % Zuluft auf Raumtemperatur ergibt sich +15,0 %-Pkt. Ein Plus steht für trockenere Zuluft, ein Minus für feuchtere. Bei kleinen Unterschieden können durch die Temperaturumrechnung verschiedene Vorzeichen auftreten. Die Zahlen sind ein Vergleich. Sie sagen nicht voraus, wie stark die Raumfeuchte nach dem Lüften tatsächlich sinkt.
- Im Detailfenster sind beide Angaben für jede verfügbare Quelle zu sehen. Die Entscheidungsgrenzen für die Lüftung bleiben unverändert.

### Draußen

Die Außenanzeige verwendet die Messstellen einer Stoßlüften-Außenreferenz. Die Kürzel sind je Messstelle änderbar. Für diese beispielhafte Konfiguration eigene Rohsensoren in einer Gruppe verwenden und die Zuordnung in der Vorschau prüfen.

| Kürzel | Temperatur | Relative Luftfeuchtigkeit |
| --- | --- | --- |
| Nord | `sensor.example_outdoor_temperature` | `sensor.example_outdoor_humidity` |
| Ost | `sensor.example_outdoor_backup_temperature` | `sensor.example_outdoor_backup_humidity` |
| Reserve | `sensor.example_fallback_outdoor_temperature` | leer lassen |

### Außenwerte je Karte auswählen

Öffne **Karte bearbeiten → Außenwerte → Was soll die Karte anzeigen?** Die Auswahl ändert nur die Anzeige. Eine ausgeblendete Messstelle kann weiter in die Referenz und die Lüftungsempfehlung einfließen.

| Auswahl | Anzeige |
| --- | --- |
| Keine Außenwerte | Nur die gewählten Innenräume |
| Nur Außenreferenz | Die berechneten Werte der Gruppe |
| Alle Messstellen | Eine Zeile pro Messstelle, ohne berechnete Referenz |
| Außenreferenz und alle Messstellen | Referenz oben und aufklappbare Messstellen darunter |
| Eigene Auswahl | Du wählst die Messstellen und die berechnete Referenz einzeln aus |
| Bisherige Spaltenansicht | Drei Messgrößen nebeneinander |

Bei mehreren Gruppen wählst du zusätzlich die **Referenzgruppe**. „Standard“ folgt der bevorzugten Gruppe, ersatzweise der ersten verfügbaren. Eine namentlich gewählte Gruppe bleibt fest zugeordnet. Beim Wechsel zu einer anderen Gruppe wählst du die Sensoren neu aus. Die Pfeile ändern die Reihenfolge auf dieser Karte. Neue Stationen erscheinen automatisch bei „Alle Messstellen“, bei „Eigene Auswahl“ erst nach Auswahl.

**Beispiel**
Wähle „Eigene Auswahl“, aktiviere die berechnete Referenz sowie Nord und Reserve. Deaktiviere „Messstellen unter der Referenz aufklappen“, um alle drei Zeilen direkt zu sehen. Ost bleibt für die Berechnung verfügbar. Bei Reserve erscheint nur die Temperatur. Unter „Messgrößen“ kannst du den Taupunkt ergänzen oder die Anzeige auf die Temperatur beschränken.

**Bedienung**
Tippe auf einen verknüpften Wert für den HA-Verlauf oder halte ihn gedrückt, um das zugehörige Gerät zu öffnen. Ohne Gerätezuordnung öffnet sich die Entität. „Details“ zeigt die gesamte Referenzgruppe mit Messqualität und Berechnung. Dort lässt sich die Messgröße wechseln. Berechnete Werte ohne aktive Entität haben keinen eigenen Verlauf. Die Einzeltaupunkte brauchen keine neuen Entitäten.

**Nur die berechnete Außenreferenz auf einer eigenen Karte**

```yaml
type: custom:lueften-card
view: outdoor
title: Außenklima
outdoor: auto
outdoor_display: reference
```

**Referenz mit zwei ausgewählten Messstellen**

```yaml
type: custom:lueften-card
view: overview
outdoor: auto
outdoor_title: Garten
outdoor_display: custom
outdoor_reference: true
outdoor_stations:
  - sensor.example_outdoor_temperature
  - sensor.example_fallback_outdoor_temperature
outdoor_metrics: [temperature, relative, absolute, dew]
outdoor_expand: true
color_scheme: action
```

Die Temperatur-Entitäts-ID identifiziert die jeweilige Messstelle. Ein geänderter Anzeigename hat damit keinen Einfluss auf die Auswahl. Für das Standardschema gilt `color_scheme: opportunity`. Neue Karten im visuellen Editor nutzen in der Übersicht ohne Positivliste oder Labelfilter die aufklappbare Anzeige. Vorhandene Karten ohne `outdoor_display` behalten das bisherige Verhalten. Für die neueren Karten blendet `outdoor_display: "off"` die Außenwerte aus.

### Darstellung und Reihenfolge
**Eigene Reihenfolge** · Im Karteneditor „Eigene Reihenfolge als Standard“ aktivieren, mit den Pfeiltasten sortieren und die Karte speichern. Das funktioniert auch mit „Alle automatisch“ und „Alle außer …“. Neue Räume folgen am Ende. Den Schalter „Sortiermenü anzeigen“ bei Bedarf ausschalten. Die Einstellung gilt je Karte. Ein Wechsel im Dropdown ändert die gespeicherte Reihenfolge nicht. Bei erneuter Einbindung der Karte oder Navigation wird der Standard wiederhergestellt. Es gibt keinen Rücksetztimer.

Im visuellen Editor der Karte **Stoßlüften** die Darstellung und die Raumauswahl unabhängig festlegen.

- **A · Kompakt** zeigt die Raumwerte und gegebenenfalls die Empfehlung. Zuluftfeuchte bei Raumtemperatur und Feuchteunterschied lassen sich einzeln einblenden.
- **B · Raumdetails** zeigt Messwerte und Begründung direkt. Bei den Skalen steht der Punkt für den aktuellen Messwert und der Strich für das Ziel. Werte außerhalb der Grenzen erscheinen am Rand.
- **C · Übersicht** ist die Standardkarte mit der bisherigen Sortierung nach Empfehlung, Raum oder Feuchte. Für eine feste Vorgabe die eigene Reihenfolge aktivieren.

Für getrennte Karten in der Gesamtansicht „Alle außer …“ und in der zweiten Karte „Nur ausgewählte Räume“ verwenden. In beiden dieselben Räume markieren. Neue Räume erscheinen dann nur auf der ersten Karte.

Ein HA-Label lässt sich optional als zusätzlicher Filter verwenden. Im Detailfenster stehen Begründung, Gerätestatus und Statistik je nach Konfiguration zur Verfügung. Für die Verlaufskarte in HA sind 6, 12, 24 oder 48 Stunden wählbar. Die Daten stammen aus dem vorhandenen HA-Verlauf. Ohne aufgezeichnete Messwerte bleibt der Verlauf leer.

Beispiel für eine manuelle Konfiguration mit Platzhaltern für die Empfehlungssensoren

```yaml
type: custom:lueften-card
view: overview
title: Nebenräume
sort: priority
entities:
  - sensor.lueften_storage_status
  - sensor.lueften_lobby_status
```

Alternativ `view` auf `compact` oder `detail` setzen. `exclude` schließt Räume aus, `entity` wählt einen einzelnen. Nur eine der drei Auswahlarten verwenden. `sort` akzeptiert auch `name` und `humidity`.

## Migration und Rückweg

Prüfe vor der Umstellung im eigenen System alle Zustände, Kontakte, Grenzwerte und Bestätigungszeiten, die deine Automationen verwenden. Vergleichstests sind hilfreich, ersetzen aber keinen Test mit echten Geräten.

Willst du zurück zur alten Version, stelle die vollständige Sicherung samt bisherigem Integrationsordner wieder her. Löschst du einzelne Räume, geht deren lokale Statistik verloren.
