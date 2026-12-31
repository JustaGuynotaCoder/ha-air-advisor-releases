# Air Advisor · 0.6.0

![Air Advisor icon](../custom_components/air_advisor/brand/icon.png)

**Vorabversion zum Testen · GPL-3.0-only**

Getestet mit Home Assistant Core 2026.2.3 in isolierten Testinstanzen. Sichere Home Assistant vor der Installation. Bestehende Geräte- und Schutzsteuerungen bleiben eigenständig. Melde Fehler nur mit anonymisierten Beispielen.

Für die manuelle Einrichtung den Integrationsordner aus dem Installationspaket verwenden. Benachrichtigungsvorlagen sind separat erhältlich. Die Installation über ein benutzerdefiniertes Repository setzt voraus, dass die gewünschte Fassung dort zugänglich ist.

## Neu in 0.6.0

### Automatische Lüftung überwachen

1. Unter **Konfigurieren → Raum und Sensoren** die Bewertungsmethode **Automatische Lüftung überwachen** wählen. Temperatur und relative Feuchte im Raum genügen. Beim bewussten Wechsel von einer Lüftungsempfehlung auf diese Methode werden die alten Zuluftquellen und die damit verbundenen Schaltzuordnungen dieses Raums entfernt. Vorher sichern.
2. Unter **Konfigurieren → Lüftungsüberwachung** bei Bedarf Lüfterzustand, Leistungsaufnahme in Watt, Türkontakt und die Temperatur und Feuchte der tatsächlich nachströmenden Luft ergänzen. Ein Türkontakt liefert Kontext. Ein eingeschalteter Lüfter garantiert keinen Luftstrom.
3. Die Standard-Außenreferenz wird verwendet, sofern sie eingerichtet und die Option aktiv ist. Ein ausdrücklich gewähltes Außenmesspaar hat Vorrang. Die Außenluft kann sich von der nachströmenden Luft deutlich unterscheiden.
4. In der Karte den Raum öffnen. Zwischen den Raumwerten und dem Verlauf stehen die aktuelle Beobachtung und die verfügbaren Zusatzwerte. Der Hauptsensor meldet weiterhin die Messqualität. Die Beobachtung steht in seinem Attribut `vent`. Es gibt keine Fensterempfehlung und keinen Schaltbefehl.

**Wie AA vergleicht**

- Ab einem Anstieg um 1,0 g/m³ gegenüber dem Tiefstwert der letzten 15 Minuten beginnt die Beobachtung. Sie endet nach zwei Minuten höchstens 0,3 g/m³ über dem Ausgangsniveau. Gemessen wird bis zur ersten Rückkehr in diesen Bereich. Feuchteanstiege können viele Ursachen haben.
- Erreicht die Zuluft bereits die obere Grenze dieses Bereichs, zeigt die Karte die begrenzte Trocknung an. Ohne Messung der Zuluft wird dies nicht unterstellt. Über 70 % Raumfeuchte über zwei Stunden sind ein eigener Hinweis auf anhaltende Feuchte. Daraus folgt keine Fehlerdiagnose für den Lüfter.
- Die Lernfunktion vergleicht den Ausgangswert und den Anstieg der absoluten Feuchte, Raumtemperatur und, soweit eingerichtet, Zuluftfeuchte, Türstellung, Außentemperatur und absolute Außenfeuchte. Der Median erscheint nach mindestens fünf vergleichbaren abgeschlossenen Vorgängen. „Trocknung wiederholt langsamer“ erfordert mehr als 30 Minuten, mehr als das 1,6-Fache der üblichen Dauer und mindestens eine entsprechend lange der beiden letzten vergleichbaren Beobachtungen. Die Lernfunktion ist abschaltbar.
- Eine Messlücke über 20 Minuten, fehlerhafte Raumdaten oder eine Laufzeit von sechs Stunden verwerfen den laufenden Vorgang. Die Statistik berücksichtigt bis zu 100 Abschlüsse aus 90 Tagen. Sie zeigt unter anderem die mittlere und längste Dauer und die Mediane der beiden letzten Siebentageszeiträume. Spitzenfeuchte und Zeit über 70 % beziehen sich auf die erfasste Zeit seit Einrichtung der Messkombination. Wechsel der zugeordneten Sensoren oder Verlassen der Methode setzt die Lüftungsstatistik zurück.

### Karte und Messstellen

Temperatur und relative Luftfeuchtigkeit zeigen unter **Raumklima** die Tageswerte mit ↓ und ↑. AA nutzt seit lokalem Tagesbeginn beobachtete gültige Werte. Nach erstmaliger Einrichtung kann der Zeitraum kürzer sein. Im Karteneditor steht **Außenwerte anzeigen · Außenreferenz** direkt unter der Darstellung.

Neue Räume bekommen keine Zuluft anhand eines Raumkürzels. Messstellen werden in der konfigurierten Reihenfolge mit selbst gewähltem Namen oder Nummer angezeigt. Vorhandene explizite Namen bleiben erhalten. Die Karte wird beim Laden des ersten Raum- oder Referenzeintrags registriert und beim Entladen des letzten entfernt.

**Anzeige in 0.6.0** · Karte, Detaildialog und Einrichtung zeigen Messwerte mit höchstens einer Nachkommastelle. Für numerische AA-Entitäten wird HA eine Nachkommastelle vorgeschlagen. Individuelle HA-Anzeigevorgaben, externe Sensoren und native Diagramme können abweichen. Die Rohwerte, Attribute, Grenzwerte und Berechnungen behalten ihre bisherige Genauigkeit.

## Update von 0.5.x

1. Sichere Home Assistant und den bisherigen Ordner `/config/custom_components/air_advisor`.
2. Ersetze den Ordner durch `custom_components/air_advisor` aus diesem ZIP. Die vorhandenen Karten, Räume und Automationen kannst du behalten.
3. Starte Home Assistant neu. Lade das Dashboard im Browser oder in der App vollständig neu, damit die neue Karte geladen wird.

### Neu in 0.5.2

- Die Karte verwendet das Symbol des HA-Bereichs auf einem farbigen Kreis. Ohne Bereichssymbol wählt AA ein Symbol anhand des Raumnamens oder ein Thermometer. Räume ohne Empfehlung bleiben neutral. Für die bisherigen Statuspunkte im Karteneditor „Raumsymbole mit farbigem Hintergrund“ abschalten oder `room_symbols: false` setzen.
- Hauptzuluft und Vergleich sind bei der Einrichtung und in der Detailansicht getrennt beschriftet. Die Vorschau zeigt die Zuordnung vor dem Speichern. Vorhandene Zuordnungen bleiben erhalten.
- „Weitere Sensoren am selben Messort verwenden“ mittelt zwei Messpaare. Wenn eines ausfällt, zeigt AA an, welche Messung betroffen ist, und verwendet das gültige Paar weiter. Bei Hinweisen auf unterschiedliche Messorte fragt AA nach.
- Eine Alterswarnung für eine reine Vergleichsquelle blockiert die Bestätigung der aktiven Empfehlung für Automationen nicht mehr. Die Überwachung der verwendeten Messwerte bleibt bestehen.

### Beispiel für Zuluft aus einem anderen Raum und Vergleich mit Außenluft

1. Im betreffenden Raum **Konfigurieren → Zuluft und Vergleichsquellen** öffnen.
2. Den Raum, aus dem die Luft tatsächlich kommt, als Hauptzuluft behalten. Waren Außensensoren als zweites Messpaar eingetragen, „Weitere Sensoren am selben Messort verwenden“ ausschalten.
3. „Weiteren Raum oder Außenluft zum Vergleich hinzufügen“ einschalten. Im nächsten Schritt die eingerichtete Außenreferenz wählen.
4. Die Vorschau prüfen und bestätigen. Die Außenluft erscheint separat im Detaildialog. Für diesen Vergleich wird kein Quellenwechsel benötigt.

### Neuerungen aus 0.5.1

- In A und C stehen bei Räumen ohne Empfehlung das Symbol des HA-Bereichs, der Raumname, Taupunkt und heutige Temperaturspanne links. Die drei Raumwerte bleiben rechts. Seit 0.5.2 dient auch der Raumname zur Symbolauswahl. Gespeicherte Schalter für Taupunkt und Tageswerte bleiben wirksam.
- In den Raumdetails stehen die Taupunkte von Raum und Zuluft bei den Messwerten. Der Punkt auf der Skala zeigt den Istwert, der Strich das Ziel. Zahlenwerte zu den Grenzen findest du unter „Warum diese Empfehlung?“. Über den Karteneditor kannst du sie auch unter den Balken einblenden.
- Räume ohne Lüftungsempfehlung zeigen vier Werte nebeneinander, auf schmalen Bildschirmen jeweils zwei. Der HA-Verlauf folgt direkt unter den Messwerten und ist bei diesen Räumen standardmäßig geöffnet.
- „Messqualität, Statistiken und Zahlen, nach denen keiner gefragt hat“ bündelt Meldungen der Sensoren, Tageswerte, Trends und verfügbare Lüftungsdaten. Warnungen bleiben sofort sichtbar. Tageswerte beziehen sich auf die seit Mitternacht tatsächlich beobachteten Werte. Neue Statistiken wie die längste Lüftung zählen ab dem Update. Eine vollständige Lüftung setzt erfasste Fensterkontakte voraus.

### Die neuen Kartenoptionen

| Im Karteneditor | YAML | Voreinstellung |
| --- | --- | --- |
| Trendpfeile | `trend_arrows` | `true` |
| Grenzen und Zielwerte unter den Balken | `show_targets` | `false` |
| Verlauf beim Öffnen | `history_open` | Ohne Angabe nur bei reiner Raumklimaanzeige geöffnet. `true` öffnet ihn überall, `false` lässt ihn eingeklappt. |

Die Pfeile erscheinen nach etwa zehn Minuten mit gültigen Messwerten. Sie zeigen steigend, stabil oder fallend. AA rechnet die Änderung auf eine Stunde hoch. Die Voreinstellungen sind 1 °C/h, 3 Prozentpunkte/h und 0,6 g/m³ pro Stunde. Unter **Allgemeine Einstellungen → Konfigurieren → Erweitert → Trendpfeile** kannst du die Schwellen ändern. Das wirkt nur auf die Anzeige.

### Hinweise für ältere Versionen ab 0.3.0

Den bisherigen Ordner `/config/custom_components/air_advisor` sichern und durch den gleichnamigen Ordner aus dem ZIP ersetzen. Home Assistant neu starten und das Frontend vollständig neu laden. Vorhandene Räume und Karten bleiben eingerichtet. Die vorhandenen eindeutigen IDs bleiben erhalten. Beim Wechsel von einer Version vor 0.5.0 ändert sich für „Nur Raumklima anzeigen“ der Zustand des Hauptsensors. Automationen mit einem Vergleich auf `monitor` bitte prüfen. Die Kartenressource lädt automatisch.

**Beim ersten Start nach dem Update** zunächst die Messqualität und die Quellen je Raum prüfen. Bereits gespeicherte Grenzwerte bleiben individuell. Die neuen Funktionen können die bisherige Anzeige ändern, besonders die Zeitprüfung und die Erkennung von Feuchtespitzen. Für den direkten Vergleich mit der bisherigen Grundentscheidung die Feuchtespitze auf 0 setzen und Zusatzoptionen wie Kühlung ausgeschaltet lassen.

**Optional** vor dem Neustart auch den Ordner `blueprints/automation/air_advisor` aus dem separaten Vorlagenpaket nach `/config/blueprints/automation/` kopieren. Das Kopieren allein legt keine Automation an. Die README gehört nicht in den Integrationsordner.

**Allgemeine Einstellungen** erscheint automatisch als eigener Eintrag neben den Räumen und Außenreferenzen. Über **Konfigurieren** an diesem Eintrag legst du die Standard-Außenreferenz fest, passt die Bewertungsmethoden an, regelst die Sensorüberwachung und bestätigst gemeinsame Änderungen. Du findest dort auch die Raumsuche, Diagnose und Sicherung. Die Optionen eines Raums betreffen dessen eigene Einrichtung. Ein eigenes Zimmer oder ein Helfer für die allgemeinen Einstellungen ist überflüssig.

Beim Wechsel von 0.3.0 gilt für den Kamin das Verhalten aus 0.3.1. Bei „Automatisch erkennen“ wird ein früher ausgewählter Anstiegssensor ab diesem Update ignoriert. Der gespeicherte Wert der Aktivdauer bleibt erhalten. Der externe Signalmodus verwendet weiterhin den ausgewählten Timer oder Schalter. Alte Helfer erst entfernen, wenn auch keine andere Automation sie benötigt.

## Neuinstallation

1. ZIP entpacken. Den Ordner air_advisor aus custom_components nach /config/custom_components/ kopieren. Prüfen, dass /config/custom_components/air_advisor/manifest.json existiert. Vorhandene andere Integrationen im Verzeichnis behalten.
2. Home Assistant neu starten. Einstellungen → Geräte & Dienste → Integration hinzufügen → Air Advisor.
3. Die gewünschten Räume markieren. Air Advisor legt nach der Bestätigung pro Raum einen eigenen Eintrag an. Weitere Räume später über „Eintrag hinzufügen“ ergänzen.
4. Nach Anlegen des ersten Raums Browser bzw. App vollständig neu laden. Im Dashboard Karte hinzufügen → Air Advisor. Standardmäßig erscheinen alle Räume. Im Karteneditor lässt sich ein einzelner Raum wählen. Tippen öffnet Details, Schließen mit ×, Escape oder außerhalb. Der Sortierwähler gilt bis zum Neuladen.
5. Die Integration lädt die Karte selbst. Kein HACS, Browser Mod, Mushroom, Thermal Comfort oder externer Dienst erforderlich. Bei fehlender Karte nach dem Neuladen zuerst im angemeldeten Browser /air_advisor/air-advisor.js?v=0.6.0 prüfen. Keine doppelte Ressource anlegen.

## Außenreferenz

1. **Einstellungen → Geräte & Dienste → Air Advisor → Eintrag hinzufügen** öffnen und zunächst nur „Außenreferenz einrichten“ wählen. Jede Referenz ist ein eigener Eintrag mit einem HA-Gerät. Für mehrere Gruppen diesen Schritt wiederholen und verschiedene Namen vergeben.
2. Erkannte Messstellen auswählen oder ohne Auswahl mit der manuellen Eingabe fortfahren. Vorschläge verwenden unter anderem die Gerätezuordnung und den Namensstamm. Prüfen, ob Temperatur und Feuchte tatsächlich am selben Ort gemessen werden. Möglichst die Rohsensoren wählen. Eine berechnete Referenz und deren Rohsensoren zusammen würden einzelne Messwerte mehrfach gewichten.
3. Pro Messstelle Temperatur und bei Bedarf entweder relative oder absolute Feuchte eintragen. Weitere Messstellen in der Vorschau ergänzen oder bearbeiten. Reine Temperaturfühler fließen nur in die Temperaturreferenz ein. Nur Gruppen mit mindestens einem Feuchtefühler sind als Zuluft auswählbar.
4. Werte prüfen und speichern. Temperatur, relative und absolute Feuchte sind regulär aktiv. Taupunkt, Anzahl verwendeter und ungenutzter Messstellen, Temperatur- und Feuchtespanne, Messqualität, Ersatzbetrieb und Prüfhinweis lassen sich bei Bedarf in der Entitätenliste aktivieren. Bei einer Gruppe ohne Feuchte bleiben die Feuchtewerte unbekannt.
5. Unter **Allgemeine Einstellungen → Konfigurieren → Standard-Außenreferenz** die Gruppe als Vorauswahl für neue Räume wählen. Bei vorhandenen Räumen direkte Außenquellen gesammelt anhand des Namens oder einzelne Quellen ausdrücklich auswählen. Namen wie „Garten“ oder „Wetterstation“ können ebenfalls erkannt werden. Die Vorschau vor der Bestätigung prüfen. Pro Raum nur eine Quelle ersetzen. Bestehende Referenzen werden ausschließlich bei ausdrücklicher Auswahl ersetzt. Reihenfolge, Namen und Umschaltkontakte bleiben bei dieser Sammeländerung erhalten. Zum Bearbeiten einer einzelnen Zuluft **Raum → Konfigurieren → Zuluft und Vergleichsquellen** öffnen.
6. Temperatur und absolute Feuchte können verschiedene Verfahren verwenden. „Wie Temperatur“ übernimmt das Verfahren. Ein Fühler ohne Feuchte erhält nur einen Temperaturwert. Bei gewichteter Berechnung gilt das Gewicht der Messstelle für beide Messgrößen, sofern beide gewichtet werden.

**Berechnung** · Jede Messstelle liefert ihre absolute Feuchte direkt oder über ihre eigene Temperatur und relative Feuchte. Aus der zusammengeführten Temperatur und absoluten Feuchte berechnet AA die relative Referenzfeuchte. Temperatur und Feuchte werden getrennt bewertet.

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

Bei zwei widersprüchlichen Werten liefert die automatische Methode für die strittige Größe keinen Wert. Bei nur einem verbleibenden gültigen Sensor wird dieser verwendet. Ausgeschlossene Sensoren werden bei neuen Meldungen erneut geprüft. Bei nur teilweise verfügbarer Referenz erscheint der Hinweis einmal je Karte. Die Einzelheiten stehen im Raumdialog unter **Messqualität** und in den Attributen der Referenztemperatur.

## Nur Raumklima anzeigen

Für Räume wie beispielsweise eine Garage genügen Temperatur und relative Feuchte. Unter **Raum → Konfigurieren → Raum und Sensoren** kannst du die Methode wechseln. Der Wechsel zu „Nur Raumklima anzeigen“ entfernt die Zuluftzuordnung und Lüftungsoptionen dieses Raums. Der Hauptsensor behält seine ID und zeigt die Messqualität (`ok`, `limited`, `outdated`, `error`). Das Statusattribut für die Karte bleibt bei gültigen Werten `monitor`.

Die Karte zeigt Temperatur, relative und absolute Feuchte ohne Ampel. Die Räume fehlen in der Empfehlungssumme und bei „Nur Handlungsbedarf“. Taupunkt, CO₂, Trends und Tagesminimum und -maximum der beobachteten Temperatur sind im Karteneditor für Kompaktansicht und Übersicht zuschaltbar. Der Tagesbereich beginnt mit der ersten Beobachtung des lokalen Kalendertags. Die Detailansicht zeigt die vorhandenen Zusatzwerte direkt.

## Räume gemeinsam einrichten

1. **Räume auswählen.** Die Liste zeigt HA-Bereiche mit aktuellen Werten oder „Sensoren prüfen“. Ein Namensvorschlag ist ein eindeutiges Messpaar ohne erkannten HA-Bereich. Nichts ist vorab ausgewählt. Wer einen einzelnen Raum vollständig selbst einrichten möchte, wählt nur die manuelle Einrichtung.
2. **Gemeinsame Zuluft auswählen.** Die verfügbaren Quellen aus vorhandenen Einträgen und erkannte Außenwerte stehen zur Wahl. Gibt es keine geeignete Quelle, einmal die Sensoren auswählen. Ein zweites Messpaar ist optional.
3. **Offene Zuordnungen klären.** Wenn mehrere Sensoren passen, zeigt die Auswahl Messwerte und Entitäts-IDs. „Andere Sensoren durchsuchen …“ öffnet nach dem Weitergehen die freie Auswahl. Bei mehreren Räumen kann ein Raum auch ausgelassen werden.
4. **Übersicht prüfen.** Vorgeschlagene Fensterkontakte und CO₂-Sensoren nur bei passender Zuordnung markieren. Für eine Korrektur im letzten Auswahlfeld „Bearbeiten · Raumname“ wählen und weitergehen. Dort lassen sich Sensoren, Bewertungsmethode, Zuluft und die automatische Kaminerkennung ändern. Die gemeinsame Quelle kann ebenfalls gewechselt werden. Der Kamin ist zunächst aus.
5. **Alle ausgewählten Räume einrichten.** Erst diese Bestätigung legt Einträge an. Die Suche startet beim nächsten Hinzufügen erneut. Falls der Vorgang beim Speichern unterbrochen wird, die bereits angelegten Einträge prüfen und nur die fehlenden nachholen.

### Was die Suche berücksichtigt

- Bevorzugte Temperatur- und Feuchteentitäten des HA-Bereichs, danach direkte Bereichszuordnung der Entität und anschließend die des Geräts. Unzugeordnete Sensoren können über Bereichsnamen, Aliasse, Geräte- und Entitätsnamen erkannt werden.
- Ein eindeutiges Messpaar am gleichen Gerät oder mit gleichem Namensstamm hilft, mehrere Treffer auseinanderzuhalten. Die Erkennung verwendet verfügbare Sensoren mit plausiblen Werten. Diagnosewerte, errechnete Größen wie Taupunkt und eigene Air-Advisor-Entitäten werden nach Möglichkeit ausgeschlossen.
- Die Anzeige ist eine Momentaufnahme. Auch ein eindeutiger Name ist keine Garantie für den Messort. Beim Prüfen die tatsächlichen Sensoren und den Weg der Zuluft beachten. Die Suche verändert keine bestehenden HA-Bereiche und legt keine HA-Helfer an.
- Schon eingerichtete Bereiche, gleichnamige Räume und bereits verwendete eindeutige Messpaare werden übersprungen. Vorhandene Einstellungen lassen sich am jeweiligen Eintrag unter „Konfigurieren“ ändern. Bei der Übernahme werden die Sensor-IDs gespeichert. Spätere Änderungen an HA-Bereichssensoren ersetzen sie nicht automatisch.

### Vorgaben und Sonderfälle

Die Suche schlägt für eine Garage die Raumklimaanzeige, für eine Speisekammer die Sommerkühlung und für einen Hauswirtschaftsraum die Abluftbewertung vor. Die übrigen Räume starten mit der Komfortmethode. Prüfe jede Auswahl und die tatsächliche Zuluft vor dem Speichern.

Die Sammelauswahl berechnet die absolute Raumfeuchte aus Temperatur und relativer Feuchte. Weitere Zuluftquellen, eine eigene absolute Raumfeuchte, individuelle Grenzwerte und ein externes Kaminsignal lassen sich anschließend über „Konfigurieren“ ergänzen. Die Räume bleiben voneinander unabhängig. Eine Übernahme von Messwerten eines anderen Raums speichert dessen Sensor-IDs.

## Messwerte

Für den Raum Temperatur und relative Feuchte angeben. AA berechnet die absolute Raumfeuchte selbst. Unter **Erweitert → Externe absolute Feuchte** lässt sich bei Bedarf ein direkter Messwert in g/m³ zuordnen. Ein bei einem Update vorhandener Sensor bleibt zugeordnet und hat Vorrang, bis das Feld geleert wird. Für jede Zuluftquelle Temperatur und mindestens eine Feuchte wählen. Temperatur in °C oder °F, relative Feuchte in %, absolute in g/m³. Ohne Einheiten werden °C, % bzw. g/m³ vorausgesetzt. Nur passende Sensoren kombinieren. Die Berechnung verwendet die Magnus-Näherung über Wasser, der Taupunkt wird nicht benötigt.

Ohne eingerichteten Quellenwechsel bestimmt der erste Eintrag die Empfehlung. Jede weitere Quelle erscheint separat im Detaildialog. Eine offene Verbindung oder ein Luftstrom wird dadurch nicht unterstellt. Ein zweites Messpaar innerhalb EINER Quelle ist für zwei Sensoren am gleichen Ort. Temperatur und absolute Feuchte der gültigen Paare werden gemittelt. Bei Ausfall eines Paars ist das verbleibende mit * markiert. Ist die aktive Quelle vollständig ausgefallen, erscheint ein Fehler. Eine andere Quelle übernimmt nicht stillschweigend. Der Assistent bearbeitet Quellen nacheinander. Wenn du „Weiteren Raum oder Außenluft zum Vergleich hinzufügen“ ausschaltest, entfernt AA nach der Bestätigung alle folgenden Quellen.

### Zuluft wiederverwenden

Beim nächsten Raum eine vorhandene Quelle auswählen und die vorgeschlagenen Sensoren prüfen. „Neue Quelle“ öffnet leere Felder. Bei neuen Räumen wird eine gesetzte Standardreferenz bevorzugt.

- Unter **Raum → Konfigurieren → Zuluft und Vergleichsquellen** änderst du nur diesen Raum. Eine weitere Quelle dient zunächst zum Vergleich. Der Wechsel der aktiven Quelle erfordert eine eigene Zuordnung unter **Zusatzfunktionen → Zuluft wechseln und Hysterese**.
- Bei der manuellen Neueinrichtung kannst du Änderungen einer direkt zugeordneten Quelle ausdrücklich auf angezeigte Räume mit gleichen Sensoren und Namen übertragen.

### Entitäten für Automationen

Die [Entitäten- und Anwendungsfallübersicht](Entities-and-use-cases.de.md) erklärt alle optionalen und regulären Entitäten, ihre Voraussetzungen und den konkreten Einsatzzweck.

Jeder Raum erhält eigene Entitäten für Temperatur, relative und absolute Luftfeuchtigkeit. Bei bewerteten Räumen kommen die Empfehlung, die absolute Feuchtedifferenz und die Zuluftfeuchte bei Raumtemperatur hinzu. Das Attribut `relative_difference` der Empfehlung liefert den Abstand in Prozentpunkten. Für einzelne Quellen steht es unter `sources`. Es ist keine weitere Entität dafür nötig. Werte der Zuluft über 100 % bei Raumtemperatur bedeuten rechnerische Übersättigung.

Für jede Quelle gibt es Zulufttemperatur, absolute und relative Zuluftfeuchte, Temperaturdifferenz und „Zuluft trockener“. Bei der ersten Quelle sind diese fünf Entitäten nur im Vergleichsmodus ab Werk aktiviert. In den übrigen Methoden lassen sie sich in der Entitätenliste des Geräts freischalten. Weitere Quellen erhalten zusätzlich ihre eigene absolute Feuchtedifferenz und ihre eigene Zuluftfeuchte bei Raumtemperatur.

Differenzen werden als Raum minus Zuluft berechnet. „Zuluft trockener“ ist bei positiver absoluter Feuchtedifferenz aktiv. Das ist ein reiner Vergleich ohne Hysterese oder Freigabe. Bei Ausfall der Quelle wird der Vergleich unbekannt. Eine fehlende erste Quelle wird niemals automatisch durch die zweite ersetzt.

Bei eingerichteter Umschaltung folgen die Hauptwerte der **aktiven** Quelle. Der zweite Quellensatz bleibt fest zugeordnet. Vor dem Umstellen einer bestehenden Automation prüfen, ob sie eine feste oder die jeweils aktive Quelle erwartet. Das Attribut `sources` des Empfehlungssensors enthält die einzelnen Quellen in der Reihenfolge der Konfiguration.

Die sprachunabhängigen Zustände der Empfehlung lauten `air`, `short`, `optional`, `no`, `extract`, `avoid`, `unneeded`, `compare` und `error`. Bei ungültigen Werten können die betroffenen Zahlen unbekannt sein.

## Raumoptionen

Unter **Einstellungen → Geräte & Dienste → Air Advisor → Raumeintrag → Konfigurieren** sind die wichtigsten Wege zusammengefasst.

- **Zusatzfunktionen → Geräte suchen** schlägt weitere Zuordnungen vor. Prüfe die Vorschläge und übernimm die passenden Geräte.
- **Temperatur und Luftfeuchtigkeit** ändert die Grenzen dieses Raums. Unter **Erweitert → Allgemeine Vorgaben übernehmen** kannst du einzelne oder alle aufgeführten Einstellungen wieder mit den allgemeinen Vorgaben verknüpfen. Der Menüpunkt erscheint nur bei eigenen Werten. „Wie Vorgabe“ bedeutet, dass der eigene Wert heute identisch ist. Erst nach dem Übernehmen folgt er künftigen Änderungen. Die Vorschau zeigt die Auswirkung mit den aktuellen Messwerten. **Erweitert** enthält die für diesen Raum passenden Sonderfälle.
- **Erweitert → Einstellungen eines Raums kopieren** übernimmt die Grenzen und erweiterten Werte eines Raums mit derselben Methode. Die Sensoren des Zielraums bleiben erhalten.
- **Zusatzfunktionen** trennt die Fenster eines Raums von den Kontakten, die seine Zuluft umschalten. Lüfter, Automatik, Wartegrund, Entfeuchter, Sperre, Standort und Vorrang können im Detailfenster angezeigt werden. AA schaltet keine Geräte.

### Messqualität

AA prüft die letzte Meldung an HA (`last_reported`). Ein unveränderter Wert kann frisch gemeldet sein. Bei berechneten Sensoren kennt AA nur den Meldezeitpunkt der ausgewählten Entität. Eine vorgeschaltete Überwachung der Rohsensoren bleibt sinnvoll. Im Raumdialog zeigt **Messqualität** die Zeitstempel und das Alter der Werte.

| Vorgabe | Wirkung |
| --- | --- |
| Über 3 Stunden Versatz | Hinweis. Innerhalb einer Quelle und zwischen Raum und Zuluft separat einstellbar. Auf Wunsch strikte Sperre. |
| Ab 4 Stunden ohne Meldung | Hinweis auf einen älteren Messwert. Die Lernfunktion kann diesen Zeitpunkt verschieben. |
| Ab 8 Stunden | Deutliche Warnung. Keine positive Bestätigung für Automationen. Die unmittelbare Einschätzung kann noch angezeigt werden. |
| Ab 12 Stunden | Wert für Berechnungen gesperrt. Ist kein Ersatz verfügbar, entfällt die davon abhängige Empfehlung. |
| Ab 24 Stunden | Hinweis auf eine möglicherweise ausgefallene Messstelle. |

Ungültige, fehlende oder nur aus der Speicherung wiederhergestellte Pflichtmesswerte ohne neue Meldung sind sofort ausgeschlossen. Bei einer fehlgeschlagenen Paarprüfung bleiben plausible einzelne Raumwerte mit Diagnose sichtbar. Eine alte Anzeige ist keine neue Messung.

**Bestehende Einstellungen prüfen** · Bereits gespeicherte lokale oder gemeinsame Grenzen wie 120 und 45 Minuten bleiben erhalten. Unter **Allgemeine Einstellungen → Konfigurieren → Sensorüberwachung** oder **Raum → Konfigurieren → Erweitert → Sensorüberwachung** Stunden und Minuten einstellen. Lass die Sekunden auf 0. Die bisherigen Werte bleiben minutengenau erhalten. Die zulässigen Abweichungen zwischen mehreren Messstellen findest du unter **Allgemeine Einstellungen → Konfigurieren → Erweitert → Mehrere Sensoren vergleichen**. Außenreferenzen haben eigene Grenzen. Bei kürzerem Höchstalter als der eingestellten deutlichen Warnung zieht AA die Warnung auf zwei Drittel des Höchstalters vor und passt nötigenfalls auch den ersten Hinweis an.

**Lernfunktion** · AA führt lokal eine Häufigkeitsverteilung der beobachteten Meldeabstände je Entität über bis zu 14 Tage. Nach mindestens 24 Intervallen an mindestens drei Tagen wird der Abstand angezeigt, der 95 % der erfassten Intervalle abdeckt. Die erste Hinweisschwelle kann bis zum Vierfachen dieses Abstands steigen, höchstens bis zur deutlichen Warnung. Intervalle über sechs Stunden zählen nicht mit. Die Lernfunktion verlängert weder die Sperrgrenze noch die erlaubten Zeitversätze. Das sind Beobachtungen aus HA, keine Messung des Funkverkehrs.

Für zeitkritische Steuerungen eigene strengere Vorgaben prüfen und den Binärsensor „Lüften bestätigt“ verwenden. Die Anzeige allein dient zur Orientierung. Bisherige Automationen beim Test unverändert lassen.

### Zusatzgründe und Fenster

- Die Feuchtespitze reagiert ab einem Anstieg um 1 g/m³ in etwa zehn Minuten bei ausreichendem Feuchtegefälle. 0 deaktiviert die Erkennung. Nach einem Neustart braucht sie zunächst Messwerte.
- Ein optionaler CO₂-Sensor ergänzt die Empfehlung ab 1.200 ppm. Bei einem Konflikt mit der normalen Feuchtebewertung kann AA kurzes Lüften vorschlagen. Ein aktives Kaminsignal hat Vorrang vor dieser Zusatzregel. Fällt CO₂ aus, bleibt die normale Klimabewertung möglich.
- Die zusätzliche Kühlung ist ab Werk aus und unabhängig vom Monat. Vorgaben sind 24 °C Start, 21 °C Ziel, mindestens 2 °C kühlere Zuluft und maximal 65 % rechnerische Zuluftfeuchte bei Raumtemperatur. Die Priorität regelt den Umgang mit feuchterer Luft. Die bisherige Sommerregel der Speisekammer bleibt separat bestehen.
- **Fenster und CO₂** ordnet die tatsächlichen Fenster des Raums zu. Das erste Öffnen startet eine Beobachtung, das letzte Schließen beendet sie. Ein unbekannter Kontakt gilt nicht als geschlossen. AA kann zum Schließen raten, etwa an der Temperaturuntergrenze, nach 3 °C Abkühlung, nach 20 Minuten oder bei fünf Minuten ohne nennenswerte weitere Trocknung. Kühlung und CO₂ können feuchtebedingte Schließhinweise zurückstellen.
- Unter **Fenster und Lüftungserfolg** lassen sich Hinweise und Aufzeichnung anpassen. Nur vollständig beobachtete Vorgänge zählen. Geöffnete Fenster beim Start und unterbrochene Messungen ergeben keinen vollständigen Vorgang. Die Nachmessung erfolgt standardmäßig nach 30 Minuten, sofern keine neue Öffnung oder Unterbrechung dazwischenkommt. Der Anteil günstiger Lüftungszeit bezieht sich auf gültig beobachtete Zeit. Die lokale Statistik speichert Summen und den letzten Vorgang.

### Beispiel mit fiktiven Messstellen in Lagerraum und Vorraum

1. Für den Lagerraum „Messwerte vergleichen“ wählen. Vorraum als Hauptzuluft und die Außenreferenz als getrennte Vergleichsquelle wählen.
2. Falls tatsächlich umgeschaltet werden soll, unter **Zusatzfunktionen → Zuluft wechseln und Hysterese** die Außenluft als Alternative auswählen und bestätigen. Ein geöffneter zugeordneter Kontakt aktiviert den Wechsel. Als Signal kann beispielsweise ein extern entprellter Fensterkontakt dienen. Er muss Ausfälle zuverlässig anzeigen. Für die Fensterstatistik den tatsächlichen Kontakt im Vorraum zuordnen.
3. **Lüftung mit Hysterese bewerten** einschalten. Unter **Zusatzfunktionen → Lüfter und Entfeuchter** den Bedarf `input_boolean.example_dehumidification_demand` und die Stoppschwelle `input_number.example_dehumidification_stop` zuordnen. Falls gewünscht, den Lüfter `switch.example_ventilation` zur Anzeige auswählen.
4. Ab 55 / 60 / 65 % relativer Feuchte liegen die Startschwellen bei 1,0 / 0,5 / 0,3 g/m³. Fortsetzung nur oberhalb von 0,8 / 0,3 / 0,1 g/m³. Bei aktivem Bedarf oberhalb der Stoppschwelle greift mindestens die mittlere Stufe, sofern die Trockenheitsgrenze eingehalten ist. Beim Quellenwechsel beginnt AA die Bewertung mit der Startschwelle der neuen Quelle und setzt die Bestätigungszeit zurück.
5. Die bestehende Steuerung für Türzeiten, Lüfter, Entfeuchter, Vorrang und Sperren weiterlaufen lassen. Eine dort bereits enthaltene Wartezeit nicht versehentlich ein zweites Mal in AA oder in der Vorlage einstellen.

### Optionale Entitäten und Benachrichtigungen

Die zusätzlichen Automationsentitäten sind standardmäßig deaktiviert. Am HA-Gerät des Raums die deaktivierten Entitäten einblenden und nur die benötigten aktivieren. Je nach Zuordnung gibt es unter anderem Taupunkte, Trends, aktive Quelle, Begründung, Schwellen, Öffnungsdauer und Zustände für CO₂, Feuchte, Temperatur und Sensorfehler.

Unter **Allgemeine Einstellungen → Konfigurieren → Erweitert → Wartezeiten für Automationen** legst du fest, wie lange AA eine Empfehlung beobachten soll. Die Karte und „Lüften empfohlen“ reagieren sofort. „Lüften bestätigt“ wird erst nach anhaltend positiver Empfehlung aktiv. Vorgaben für die bestätigte Empfehlung sind 3 Minuten für Lüften, 2 für „Lüften nach Bedarf“ und 1 für „Lüften nicht mehr empfohlen“. 0 wirkt sofort. Bei einer ungünstigen Änderung erlischt das positive Binärsignal sofort, bei Messfehlern ist es unbekannt. Für Benachrichtigungen nur auf den Zustand `on` reagieren.

Nach Kopieren der optionalen Vorlagen unter **Einstellungen → Automationen & Szenen → Blaupausen** eine Automation aus der passenden Vorlage anlegen. Den gleichnamigen Binärsensor zum jeweiligen Zweck auswählen.

| Vorlage | Benötigter Binärsensor |
| --- | --- |
| lueften.yaml | Lüften bestätigt |
| schliessen.yaml | Fenster schließen |
| feuchte.yaml | Feuchte hoch |
| diagnose.yaml | Messwerte prüfen |

Jede Vorlage kann eine Meldung in Home Assistant anzeigen. Weitere Aktionen wie eine Push-Nachricht lassen sich ergänzen.

### Sichern und Wiederherstellen

**Allgemeine Einstellungen → Konfigurieren → Sichern und Wiederherstellen → Alle Einstellungen als JSON sichern** schreibt eine Datei `AA_*.json` nach `/config/air_advisor_backups/`. Sie enthält Außenreferenzen, Raumzuordnungen und gemeinsame AA-Vorgaben. Karten, HA-Automationen, Entitätsaktivierungen, laufende Zeitfenster und Statistiken bleiben außerhalb der Sicherung.

Für die Wiederherstellung im selben Menü oder unter **Eintrag hinzufügen** den Import auswählen. Bei einer anderen HA-Installation die Datei zuvor in denselben Ordner kopieren. In der Vorschau neue Räume, Ersetzungen und fehlende Entitäten prüfen. Der Import ersetzt die gemeinsamen Vorgaben und kann dadurch auch andere Räume mit vererbten Werten beeinflussen. Vorhandene Einstellungen werden vor der Übernahme gesichert. Weitere Räume bleiben bestehen.

## Bewertungsmethoden und Grenzwerte

Die angezeigten Raumwerte sind eine Momentaufnahme beim Öffnen des Schritts. Die drei Feuchtewerte sind je nach Methode Entscheidungsschwellen. Temperaturen sind Orientierungswerte, soweit unten keine Regel beschrieben ist. Die Integration steuert keine Heizung.

- Komfortlüftung 50 / 55 / 60 %. Unter 50 % keine Trocknung. Ab 55 % zählen 2,5 g/m³, ab 60 % 1,5 g/m³ Vorteil. Bei starker Trocknung oder höchstens 5 °C Zuluft nur kurz lüften. Wärmeeintrag ab 1,5 °C Temperaturdifferenz begrenzen. Ausnahmen bei hoher Feuchte richten sich nach der oberen Schwelle plus 5 bzw. 10 Prozentpunkten. Zusätzlicher Temperaturschutz standardmäßig aus. Aktiv begrenzt er weitere Abkühlung am Minimum und Erwärmung am Maximum. Unter Zieltemperatur wird bei kälterer Zuluft eine positive Empfehlung auf kurze Lüftung begrenzt.
- Feuchteschutz mit Sommerkühlung 60 / 65 / 70 %. Kalte Luft und die Temperaturuntergrenze von 15 °C begrenzen Lüftung. Im Juni bis August ist ab der Obergrenze von 20 °C Sommerkühlung möglich. Mindestens 15 °C Zuluft, 2 °C kühler und 0,8 g/m³ trockener.
- Feuchtigkeit reduzieren 40 / 50 / 60 %. Ab diesen Schwellen gelten 3 / 2,5 / 1,5 g/m³. Ab 25 °C keine wärmere Luft zuführen.
- Abluft bewerten nutzt die mittlere und obere Feuchteschwelle von 55 und 65 %. Als primäre Quelle den tatsächlichen Nachströmraum wählen, zum Beispiel das Badezimmer.
- Der reine Vergleich liefert zunächst nur Messwerte. Für eine Bewertung mit getrennten Start- und Stoppschwellen die Hysterese einschalten.

## Kamin im Wohnraum

„Vorhandenes Signal“ akzeptiert active/on als aktiv, idle/off/paused als inaktiv. Bei fehlendem Signal erscheint ein Fehler. Das eignet sich für den direkten Vergleich mit einem vorhandenen Timer.

„Automatisch erkennen“ braucht nur den Temperaturfühler des Raums. Unter **Raum → Konfigurieren → Zusatzfunktionen → Kamin** die Erkennung auswählen. Die Zeiten und Grenzwerte lassen sich nach der Einrichtung über **Erweitert → Kaminerkennung** ändern.

| Einstellung | Vorgabe | Bedeutung |
| --- | --- | --- |
| Zeitfenster | 20 min | Temperaturänderung über diesen Zeitraum, hochgerechnet auf °C/h |
| Start | über +0,8 °C/h für 5 min | Durchgehend über der Schwelle |
| Aktivdauer | 180 min | Ab Erkennung oder letzter Verlängerung |
| Verlängerung | alle 15 min bei über +0,2 °C/h | Volle Aktivdauer neu starten |
| Normale Abkühlung | unter −0,8 °C/h für 5 min | Für 45 min gilt eine erhöhte Startschwelle von +1,6 °C/h |
| Starke Abkühlung | unter −3,0 °C/h für 5 min | 90 min kein neuer Start, auch bei rascher Erwärmung |

Alle Werte sind pro Raum einstellbar. Beide Abkühlungsstufen teilen sich eine Bestätigungszeit. Negative Werte mit Minuszeichen, Minuten ganzzahlig eingeben. Beispiel bei letzter Verlängerung um 19:15 Uhr und 180 Minuten Aktivdauer bleibt der Kamin bis 22:15 Uhr aktiv. Eine Erkennungssperre betrifft nur neue Starts.

Die automatische Erkennung liefert die Entitäten „Temperaturanstieg“, „Kaminbetrieb“ und „Kaminerkennung eingeschränkt“. Im externen Modus gibt es nur „Kaminbetrieb“. Im Detailfenster sind aktive Einschränkungen und Endzeiten sichtbar. Unter `lock` stehen `none`, `soft` oder `hard`. Ein weiterhin aktiver Timer kann Nachwärme einschließen. Die Berechnung dient ausschließlich der Lüftungsempfehlung.

Nach Neustart, neu geladenem Raumeintrag oder Temperaturausfall braucht der Trend ein volles Zeitfenster. Mit den Vorgaben ist der früheste neue Start nach etwa 25 Minuten möglich. Vorhandene Endzeiten werden lokal gespeichert. Das interne Zeitfenster und die Abtastung können vom bisherigen Ableitungshelfer abweichen. Zum Abgleich den Verlauf von Temperaturanstieg und Kaminbetrieb beim Anheizen sowie nach dem Lüften prüfen.

## Dashboard

### Raumwerte und Feuchteunterschied

A und C zeigen rechts die Temperatur, relative Luftfeuchtigkeit und absolute Luftfeuchtigkeit in g/m³. Fehlt ein Wert, erscheint ein Strich. Räume ohne Empfehlung haben keinen Ampelpunkt.

**Feuchteunterschied · Raum minus Zuluft** ersetzt in der Karte die Bezeichnung „Trocknungsvorteil“. Das bisherige Feld `difference` bleibt gültig. In A ist es standardmäßig aktiv, in C kann es im Editor eingeschaltet werden. Mit `difference: true` funktioniert es in beiden Ansichten.

- Die erste Zahl nach Δ ist die Differenz der absoluten Feuchte an den beiden Messorten in g/m³.
- Die zweite Zahl vergleicht die relative Raumfeuchte mit der auf Raumtemperatur umgerechneten Zuluft. Bei 60 % im Raum und 45 % Zuluft auf Raumtemperatur ergibt sich +15,0 %-Pkt. Ein Plus steht für trockenere Zuluft, ein Minus für feuchtere. Durch die Temperaturumrechnung können die Vorzeichen bei kleinen Unterschieden voneinander abweichen. Die Werte beschreiben den Vergleich und sagen nicht vorher, um wie viel die Raumfeuchte tatsächlich sinkt.
- Im Detailfenster sind beide Angaben für jede verfügbare Quelle zu sehen. Die Entscheidungsgrenzen für die Lüftung bleiben unverändert.

### Draußen

Die Außenanzeige verwendet die Messstellen einer AA-Außenreferenz. Die Kürzel sind je Messstelle änderbar. Für diese beispielhafte Konfiguration eigene Rohsensoren in einer Gruppe verwenden und die Zuordnung in der Vorschau prüfen.

| Kürzel | Temperatur | Relative Luftfeuchtigkeit |
| --- | --- | --- |
| Nord | `sensor.example_outdoor_temperature` | `sensor.example_outdoor_humidity` |
| Ost | `sensor.example_outdoor_backup_temperature` | `sensor.example_outdoor_backup_humidity` |
| Reserve | `sensor.example_fallback_outdoor_temperature` | leer lassen |

AA berechnet die absolute Feuchte pro Messpaar. Beim Antippen einer der drei Spalten erscheinen die Einzelwerte, die Referenz und der HA-Verlauf für standardmäßig zwölf Stunden. Neue berechnete Entitäten sammeln erst ab Einrichtung Verlauf. Die Anzeige hängt von der HA-Aufzeichnung ab.

In C erscheint die Standardreferenz automatisch bei „Alle automatisch“ und „Alle außer …“ ohne Labelfilter. Ohne Standard wird die erste verfügbare Gruppe verwendet. In **Außenwerte anzeigen · Außenreferenz** lässt sich die Anzeige je Karte ausblenden oder eine bestimmte Gruppe wählen. Bei einer Einzelkarte, einer Positivliste wie Vorraum und Lagerraum oder einem Labelfilter wird Draußen nur auf ausdrückliche Auswahl eingeblendet. Das gilt auch für A und B. YAML unterstützt `outdoor: auto` für die Standardreferenz und `outdoor: "off"` zum Ausblenden.

### Darstellung und Reihenfolge
**Eigene Reihenfolge** · Im Karteneditor „Eigene Reihenfolge als Standard“ aktivieren, mit den Pfeiltasten sortieren und die Karte speichern. Das funktioniert auch mit „Alle automatisch“ und „Alle außer …“. Neue Räume folgen am Ende. Den Schalter „Sortiermenü anzeigen“ bei Bedarf ausschalten. Die Einstellung gilt je Karte. Ein Wechsel im Dropdown ändert die gespeicherte Reihenfolge nicht. Bei erneuter Einbindung der Karte oder Navigation wird der Standard wiederhergestellt. Es gibt keinen Rücksetztimer.


Im visuellen Editor der Karte **Air Advisor** die Darstellung und die Raumauswahl unabhängig festlegen.

- **A · Kompakt** zeigt die Raumwerte und gegebenenfalls die Empfehlung. Zuluftfeuchte bei Raumtemperatur und Feuchteunterschied lassen sich einzeln einblenden.
- **B · Raumdetails** zeigt Messwerte und Begründung direkt. Bei den Skalen steht der Punkt für den aktuellen Messwert und der Strich für das Ziel. Werte außerhalb der Grenzen erscheinen am Rand.
- **C · Übersicht** ist die Standardkarte mit der bisherigen Sortierung nach Empfehlung, Raum oder Feuchte. Für eine feste Vorgabe die eigene Reihenfolge aktivieren.

Für getrennte Karten in der Gesamtansicht „Alle außer …“ und in der zweiten Karte „Nur ausgewählte Räume“ verwenden. In beiden dieselben Räume markieren. Neue Räume erscheinen dann nur auf der ersten Karte.

Ein HA-Label lässt sich optional als zusätzlicher Filter verwenden. Im Detailfenster stehen Begründung, Gerätestatus und Statistik je nach Konfiguration zur Verfügung. Für die Verlaufskarte in HA sind 6, 12, 24 oder 48 Stunden wählbar. Die Daten stammen aus dem vorhandenen HA-Verlauf. Ohne aufgezeichnete Messwerte bleibt der Verlauf leer.

Beispiel für eine manuelle Konfiguration mit Platzhaltern für die Empfehlungssensoren

```yaml
type: custom:air-advisor-card
view: overview
title: Nebenräume
sort: priority
entities:
  - sensor.example_storage_advice
  - sensor.example_lobby_advice
```

Alternativ `view` auf `compact` oder `detail` setzen. `exclude` schließt Räume aus, `entity` wählt einen einzelnen. Nur eine der drei Auswahlarten verwenden. `sort` akzeptiert auch `name` und `humidity`.

## Migration und Rückweg

Vor der Umstellung alle von Automationen genutzten Zustände, Kontakte, Grenzwerte und Bestätigungszeiten im eigenen System prüfen. Vergleichstests ersetzen keinen Test mit echten Geräten.

Für den Rückweg die vollständige Sicherung samt bisherigem Integrationsordner wiederherstellen. Das Löschen einzelner Räume entfernt deren lokale Statistik.
