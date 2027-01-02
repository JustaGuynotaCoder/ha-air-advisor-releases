# Entitäten: Welche brauche ich wofür?

[English](Entities-and-use-cases.md) · [Anleitung](Anleitung-und-Entwicklung.md) · [Übersicht](README.de.md)

Stand 0.8.1. Neue Entitäts-IDs beginnen nach dem Punkt mit `lueften_`. Prüfe die tatsächlichen IDs in Home Assistant.

Für die meisten Räume braucht man nur einen Bruchteil der Entitäten. Die übrigen sind für Fälle da, in denen eine reine Lüftungsempfehlung nicht ausreicht. Etwa wenn ein Lüfter über eine Automation angesteuert werden soll oder sich ändert, von wo die Zuluft kommt.

Wer lediglich wissen will, ob Lüften sinnvoll ist, kann sich an der Karte orientieren. Wer mehr damit machen will, findet in Home Assistant die zusätzlichen Entitäten. Die meisten davon sind zunächst deaktiviert, damit nicht jeder Raum mit Sensoren vollgestopft wird. Unter **Einstellungen → Geräte & Dienste → Stoßlüften → Gerät des Raums** lassen sich die deaktivierten Entitäten einblenden und freischalten.

Stoßlüften bewertet, es schaltet nichts. Wie lange etwa ein Lüfter laufen darf, wann er pausieren muss und was bei einem Fehler geschieht, gehört in die jeweilige Gerätesteuerung.

Die Namen in den Tabellen entsprechen der deutschen HA-Anzeige. Die Kennungen in Klammern stammen aus dem Code; die tatsächlichen Entity-IDs vergibt HA für deine Räume. Je nach Methode und zugeordneten Sensoren stehen nicht alle Entitäten zur Verfügung. Ein unbekannter Wert ist nicht null und kein Signal zum Einschalten.

## Entfeuchtungsbedarf und Zuluft

Unter **Geräte und Automationen → Entfeuchtungsbedarf** kannst du ein vorhandenes Signal verwenden oder den Bedarf berechnen lassen. Die Berechnung erzeugt einen Binärsensor mit dem Namensende `_dehumidification_demand`. Wähle Start und Stopp je Raum. Ab Start meldet er Ein, bei oder unter Stopp Aus. Zwischen beiden Grenzen bleibt der letzte Zustand auch über einen Neustart erhalten. Ohne gültigen Feuchtewert meldet er unbekannt. Für die Umstellung kannst du den bisherigen Bedarf einmalig übernehmen. Ohne vorherigen Zustand bleibt der Zwischenbereich unbekannt, bis eine Grenze erreicht wird.

Es gilt 40 % ≤ Stopp < Start ≤ 70 %. Externe Schwellen müssen beide gültig sein und die Einheit % haben. Andernfalls gelten beide lokalen Werte. Bei rein lokalen Schwellen kannst du am Raumgerät die deaktivierten Zahlenentitäten `demand_start` und `demand_stop` freischalten. Nur der Vergleich mit Hysterese verwendet den Bedarf und die Stoppschwelle für die Empfehlung. Der Sensor schaltet nichts.

Der Hauptsensor des Raums liefert folgende Attribute für die Auswertung mit Zuluft.

| Attribut | Bedeutung |
| --- | --- |
| `active_source_id` | Kennung aus `sources[].source_id`. Eine Umbenennung ändert sie nicht. Bei unbekannter Umschaltung ist sie leer. |
| `decision_valid` | Die aktive Bewertung ist verwendbar. Fehler einer separaten Vergleichsquelle können trotzdem `fault` auslösen. |
| `status`, `confirmed`, `stable` | Aktuelle Bewertung, zuletzt bestätigter Zustand und positive Bestätigung. Dabei zählen auch Kurzlüften und Abluft als positiv. |
| `air_confirmed` | Nur bei durchgehend bestätigtem `air` und gültigen Eingängen wahr. Beginnt beim Quellenwechsel neu. |
| `difference` | Absolute Feuchte im Raum minus aktive Zuluft in g/m³. Positive Werte bedeuten trockenere Zuluft. |

Für acht Minuten Bestätigung stelle **Lüftung → Wartezeiten für Automationen → Lüften empfohlen** auf 8. Prüfe dann `air_confirmed` ohne zweite Wartezeit. Prüfe bei Bedarf auch die erwartete Quellenkennung, echte Kontakte und Gerätesperren. Eine Bestätigung allein ist keine Schaltfreigabe. Ein eigener Schließhinweis kann bei offenem Fenster die Differenz fünf Minuten lang auf höchstens 0,3 g/m³ prüfen. Unterbrich die Zeit, sobald das Fenster schließt, Daten ungültig werden, die Quelle wechselt oder der Vorteil zurückkehrt.

## Raumwerte

Temperatur, relative und absolute Feuchte gibt es für jeden Raum. Für Räume mit Lüftungsbewertung kommen die letzten drei Einträge hinzu.

| Entität (Kennung) | Wozu? |
| --- | --- |
| **Temperatur** (`room_temperature`) | Gemessene Raumtemperatur in °C. Damit kannst du z. B. prüfen, ob der Raum beim Lüften zu stark abkühlt. Mit dem Sollwert des Heizkörpers hat sie nichts zu tun. |
| **Relative Luftfeuchtigkeit** (`room_relative`) | Relative Feuchte im Raum in %. Gut für obere und untere Feuchtegrenzen. Vorsicht beim Vergleich zweier Räume: Allein durch Erwärmung sinkt die relative Feuchte, ohne dass Wasser aus der Luft verschwindet. |
| **Absolute Luftfeuchtigkeit** (`absolute`) | Wasserdampf in g/m³. Den Wert braucht man, wenn man wissen will, ob Lüften oder Entfeuchten etwas gebracht hat. Stoßlüften berechnet ihn aus Temperatur und relativer Feuchte, sofern kein eigener Sensor für die absolute Feuchte zugeordnet ist. Gibt es auch für die Außenreferenz. |
| **Lüftungsempfehlung** (`status`) | Was Stoßlüften im Moment rät. Die tatsächlichen Zustände stehen weiter unten. In den Attributen stehen u. a. die Gründe, Quellen und Messwerte. Für eine Automation, die zwischen Lüften und Kurzlüften unterscheiden muss, ist das der richtige Sensor. |
| **Absolute Feuchtedifferenz** (`difference`) | Absolute Feuchte im Raum minus die der aktiven Zuluft, in g/m³. Positiv: Die Zuluft enthält weniger Wasser pro m³. Negativ: Sie bringt mehr Feuchte mit. Damit lässt sich entscheiden, ob ein Lüfter genug ausrichten kann. |
| **Zuluft bei Raumtemperatur** (`potential`) | Wie hoch wäre die relative Feuchte der Zuluft, wenn sie Raumtemperatur hätte? So erklärt sich, warum kalte Außenluft mit 90 % relativer Feuchte einen Raum trocknen kann. Es ist keine Vorhersage des Raumklimas nach dem Lüften. Über 100 % bedeutet rechnerische Übersättigung. |

## Zuluft

Für bewertete Räume gibt es diese Werte je zugeordneter Zuluftquelle. Bei der Hauptquelle sind sie im Vergleichsmodus von Haus aus aktiv, sonst bei Bedarf aktivieren. Zusätzliche Quellen haben eigene, standardmäßig aktive Werte.

| Entität (Kennung) | Wozu? |
| --- | --- |
| **Zulufttemperatur** (`source_temperature`) | Temperatur der Zuluft in °C. Interessant, wenn es zwar Feuchtigkeit aus dem Raum zu bekommen gilt, der Raum aber nicht auskühlen soll. Bei umschaltbarer Zuluft folgt der unbenannte Sensor der aktiven Quelle. |
| **Absolute Zuluftfeuchte** (`source_absolute`) | Absolute Feuchte der Zuluft in g/m³. Damit sieht man, welcher Messwert hinter der Trocknungsbewertung steckt. |
| **Relative Zuluftfeuchte** (`source_relative`) | Relative Feuchte der Zuluft bei ihrer eigenen Temperatur. Für die Kontrolle der Messung gut, für die Entscheidung, ob die Zuluft trockener ist, allein ungeeignet. |
| **Temperaturdifferenz** (`delta_temperature`) | Raumtemperatur minus Zulufttemperatur in °C. Positiv heißt, dass die Zuluft kälter ist. Damit lässt sich der Wärmeverlust bzw. die mögliche Abkühlung gesondert beurteilen. |
| **Zuluft trockener** (`drier`) | An, sobald die auf vier Nachkommastellen gerundete absolute Feuchtedifferenz positiv ist. Mehr sagt der Sensor nicht. Ob sich Lüften bei so wenig Unterschied tatsächlich lohnt, entscheidet die Bewertung mit ihren Schwellen und Schutzgrenzen. |

## Empfehlung und der Grund dafür

Zusätzliche, normalerweise deaktivierte Entitäten für bewertete Räume. Den Taupunkt gibt es auch für reine Raumüberwachung und Außenreferenz.

| Entität (Kennung) | Wozu? |
| --- | --- |
| **Bestätigte Empfehlung** (`confirmed`) | Die bestätigte Empfehlung als konkreter Zustand. Nützlich, wenn eine Automation auf eine bestimmte Empfehlung wartet. Während der Wartezeit kann hier noch die vorige Kategorie stehen; deshalb auch die aktuelle Empfehlung prüfen. |
| **Lüften empfohlen** (`recommended`) | An bei Lüften, Kurzlüften oder sinnvoller Abluft. Ohne zusätzliche Wartezeit. Für die Anzeige oder einen Hinweis reicht das oft aus. |
| **Lüften bestätigt** (`stable`) | An, wenn die aktuelle UND die bestätigte Empfehlung positiv sind. So kann man kurze Schwankungen aussitzen. Ein Quellenwechsel startet die Bestätigung neu; ungünstige Empfehlungen und alte verwendete Messwerte können das Signal beenden. Auch Kurzlüften und Abluft zählen als positiv. |
| **Kurzlüften empfohlen** (`short_only`) | An bei Kurzlüften. Die Automation kann damit einen kürzeren Lüftungsvorgang vorsehen. Bei einer Schließempfehlung ist es aus. |
| **Entscheidungsgrund** (`reason`) | Warum Stoßlüften gerade zu dieser Empfehlung kommt, etwa zu trocken, zu kalt, zu wenig Feuchtegefälle oder Kaminbetrieb. Gut für eine Meldung, die mehr sagt als die Farbe einer Ampel. Der Rohwert ist eine Kennung. |
| **Aktive Zuluftquelle** (`name`) | Welche Zuluftquelle gerade für die Bewertung verwendet wird. Wichtig, wenn eine Automation je nach tatsächlicher Luftführung anders arbeiten soll. Die Quelle wird über die Zuordnung und gegebenenfalls Kontakte bestimmt. |
| **Beste Trocknungsquelle** (`best`) | Name der verfügbaren Quelle mit dem größten positiven Feuchtegefälle. Hilft bei der Wahl einer Lüftungsmöglichkeit, schaltet aber keine Quelle um. Gibt es keine trockenere Quelle, bleibt der Wert aus. |
| **Taupunkt** (`dew`) | Taupunkt in °C. Vergleiche ihn mit der Temperatur einer bekannten kalten Oberfläche, wenn du Kondensation beurteilen willst. Ohne deren Temperatur kann Stoßlüften über die Oberfläche nichts aussagen. Auch bei einer Außenreferenz verfügbar. |
| **Taupunkt Zuluft** (`source_dew`) | Taupunkt der aktiven Zuluft. Dient zum Vergleich mit dem Raum, kalten Oberflächen oder anderen Feuchtemessungen. |

## Trends und Zeitpunkte

Optional. Raumtrends gibt es auch ohne Lüftungsempfehlung. Für Öffnungsdauer und -zeitpunkt müssen Fensterkontakte eingerichtet sein. Ein Trend braucht zunächst ausreichend gültige Messwerte.

| Entität (Kennung) | Wozu? |
| --- | --- |
| **Temperaturänderung** (`temp_rate`) | Wie stark sich die Raumtemperatur in etwa zehn Minuten geändert hat, auf °C/h hochgerechnet. Zeigt schnell, ob der Raum abkühlt oder sich erwärmt. Nicht mit dem einstellbaren Kamintrend verwechseln. |
| **Relative Feuchteänderung** (`rh_rate`) | Änderung der relativen Feuchte, auf Prozentpunkte pro Stunde hochgerechnet. Zusammen mit der Temperatur betrachten. Nicht als Maß für entzogene Wassermenge verwenden. |
| **Absolute Feuchteänderung** (`ah_rate`) | Änderung der absoluten Feuchte, in g/m³ pro Stunde. Damit sieht man beispielsweise, ob die Feuchte beim Betrieb des Entfeuchters tatsächlich abnimmt. Das sind keine Liter Wasser im Tank. |
| **Startschwelle** (`start`) | Wie groß der Trocknungsvorteil gerade sein muss, damit die gewählte Bewertung zu Lüften rät. Gibt es nur als sinnvollen Wert, wenn die Methode eine solche Startschwelle berechnet. Einheit g/m³. |
| **Stoppschwelle** (`stop`) | Feuchtegefälle in g/m³, oberhalb dessen die bisher positive Hystereseentscheidung fortgesetzt werden kann. Eine eigene, niedrigere Fortsetzungsschwelle verhindert unnötiges Ein- und Ausschalten nahe der Startgrenze. Kein Schaltbefehl. |
| **Empfehlung seit** (`since`) | Zeitpunkt, seit dem die aktuelle Empfehlung gilt. Damit kann man nachsehen, wie lange Stoßlüften schon Lüften empfiehlt. Nicht der tatsächliche Einschaltzeitpunkt des Lüfters. |
| **Zuletzt Lüften empfohlen** (`last_positive`) | Wann Stoßlüften zuletzt Lüften, Kurzlüften oder Abluft empfohlen hat. Interessant bei langen Zeiträumen ohne Lüftungsmöglichkeit. Keine Aussage darüber, ob tatsächlich gelüftet wurde. |
| **Lüftungsdauer** (`minutes`) | Wie lange ein zugeordnetes Fenster bereits als offen beobachtet wird, in Minuten. Nützlich für Erinnerungen. War es beim Neustart schon offen, kennt Stoßlüften die vorherige Öffnungszeit nicht. |
| **Öffnung beobachtet seit** (`opened_at`) | Zeitpunkt, zu dem eine Öffnung beobachtet wurde. Für Meldungen und Verlauf; nach einem Neustart nicht unbedingt der Zeitpunkt, zu dem das Fenster tatsächlich geöffnet wurde. |

## CO₂, Raumgrenzen und Fensterkontakte

Optionale Entitäten für bewertete Räume. CO₂ setzt einen zugeordneten Sensor voraus, die Fensterwerte tatsächliche Raumfensterkontakte und die Kamin-Einschränkung einen aktiven Kaminmodus.

| Entität (Kennung) | Wozu? |
| --- | --- |
| **CO₂** (`co2`) | CO₂-Wert in ppm, sofern ein Sensor für den bewerteten Raum zugeordnet ist. Er kann die Empfehlung beeinflussen, wenn die Luftqualität ungünstig ist, obwohl Temperatur oder Feuchte gegen Lüften sprechen. |
| **CO₂ erhöht** (`co2_high`) | An ab der eingestellten CO₂-Schwelle. Für eine eigene Luftqualitätsmeldung. Was man anschließend tun sollte, steht in der Lüftungsempfehlung. |
| **Feuchte hoch** (`high`) | An, wenn die relative Raumfeuchte die Obergrenze erreicht oder überschreitet. Eine Feuchtewarnung ist auch dann sinnvoll, wenn die Zuluft gerade noch feuchter ist. |
| **Feuchte niedrig** (`low`) | An unter der eingestellten unteren Feuchtegrenze. Nützlich, um unnötige weitere Trocknung zu erkennen, selbst wenn die Zuluft trocken ist. |
| **Zu kalt** (`cold`) | An, wenn die Raumtemperatur den Mindestwert erreicht oder unterschreitet. Für eine separate Temperaturmeldung oder eine eigene Schutzregel; schaltet keine Heizung. |
| **Zu warm** (`hot`) | An ab Höchsttemperatur. Damit weiß man, dass der Raum zu warm ist, aber noch nicht, ob die Zuluft zur Abkühlung taugt. |
| **Temperatur begrenzt Lüftung** (`temp_limit`) | An, wenn Temperatur der konkret ausgewiesene Grund für die eingeschränkte Lüftung ist (cold, warm oder cold_air). Nicht dasselbe wie die unabhängigen Zu-kalt/-warm-Sensoren. |
| **Kamin begrenzt Lüftung** (`fire_limit`) | An, wenn Kaminbetrieb der konkret ausgewiesene Grund ist, nicht zu lüften (fire). Getrennt vom eigentlichen Kaminsignal. |
| **Fenster offen** (`opened`) | An, wenn mindestens ein zugeordnetes Raumfenster geöffnet ist. Das ist der Zustand der Kontakte, keine Empfehlung. Unbekannte Kontakte gelten nicht als geschlossen. Umschaltkontakte für die Zuluft werden getrennt zugeordnet. |
| **Fenster schließen** (`close`) | Stoßlüften rät, ein geöffnetes Fenster zu schließen, beispielsweise wegen Abkühlung, zu langer Öffnung oder fehlender weiterer Trocknung. Für Erinnerungen, nicht zum Schalten eines Fensterantriebs. Benötigt zugeordnete Fensterkontakte. |

## Messwerte und Ersatzbetrieb

Optional. Ersatzmessung gibt es bei bewerteten Räumen und Außenreferenzen; Messwerte prüfen auch bei reiner Raumüberwachung.

| Entität (Kennung) | Wozu? |
| --- | --- |
| **Ersatzmesspaar aktiv** (`backup`) | Zeigt an, wenn Stoßlüften auf ein Ersatzmesspaar bzw. einen für die gewählte Referenzmethode vorgesehenen Ersatzfühler zurückgegriffen hat. Nicht jede unbenutzte Messstelle bedeutet Ersatzbetrieb. |
| **Messwerte prüfen** (`fault`) | Ein Hinweis, dass etwas mit den Messwerten oder der Bewertung nicht stimmt. Kann sich auch auf eine nicht aktive Vergleichsquelle beziehen. Zum Nachsehen sind die Messdetails da. Nicht als alleinige Freigabe der aktiven Quelle verwenden, unbekannt ist weder 0 noch aus. |

## Kamin

Bei automatischer Kaminerkennung sind diese drei Entitäten standardmäßig aktiv. Wer ein vorhandenes externes Kaminsignal zuordnet, erhält aus dieser Gruppe nur Kaminbetrieb.

| Entität (Kennung) | Wozu? |
| --- | --- |
| **Temperaturanstieg** (`slope`) | Temperaturanstieg in °C/h über das eingestellte Kamin-Erkennungsfenster. Hilft, den Beginn oder die Verlängerung des geschätzten Kaminbetriebs nachzuvollziehen. Nur bei automatischer Kaminerkennung. |
| **Kaminbetrieb** (`fire`) | An, wenn Stoßlüften Kaminbetrieb annimmt oder das externe Signal aktiv ist. Nachwärme kann dazugehören. Stoßlüften berücksichtigt das bei seiner Empfehlung, misst aber weder Feuer noch Rauchgas. |
| **Kaminerkennung eingeschränkt** (`blocked`) | Zeigt, ob die automatische Erkennung momentan eingeschränkt ist, z. B. nach raschem Temperaturabfall durch Lüften. So wird das erneute Erwärmen nicht sofort als frisch angefeuerter Kamin gewertet. Keine Sicherheitssperre. |

## Außenreferenz und Überwachung

Eine Außenreferenz hat ihr eigenes Gerät. Temperatur, relative/absolute Feuchte und berechnete Stationsfeuchte sind von Haus aus aktiv; Taupunkt und Diagnosen optional. Raumklima ist die Hauptentität für reine Raumüberwachung.

| Entität (Kennung) | Wozu? |
| --- | --- |
| **Referenztemperatur** (`temperature`) | Zusammengefasste Temperatur der Außenreferenz. Lässt sich in mehreren Räumen wiederverwenden. Messstellen und tatsächlich verwendete Werte stehen in den Attributen. Reine Temperaturfühler sind möglich. |
| **Relative Referenzluftfeuchtigkeit** (`relative`) | Relative Referenzfeuchte, aus der zusammengefassten Temperatur und absoluten Feuchte berechnet. Nicht unbedingt dasselbe wie der Mittelwert der einzelnen relativen Feuchten. Ohne Feuchtemesswert wird keine Feuchte erfunden. |
| **Verwendete Messstellen** (`count`) | Wie viele unterschiedliche Stationen bei Temperatur oder absoluter Feuchte verwendet werden. Auch eine Station, die nur Temperatur liefert, zählt mit. |
| **Nicht verwendete Messstellen** (`excluded`) | Anzahl der Messstellen, die bei keiner der beiden Berechnungen verwendet werden. Das kann je nach gewähltem Verfahren auch völlig normal sein. |
| **Temperaturspanne** (`spread_temperature`) | Abstand zwischen niedrigster und höchster gültiger Temperatur. Bei zwei Außenfühlern erkennt man so zum Beispiel, ob einer deutlich wärmer misst. Bei weniger als zwei fehlt der Wert. |
| **Spanne absolute Feuchte** (`spread_absolute`) | Abstand zwischen niedrigster und höchster gültiger absoluter Feuchte, in g/m³. Hilft, Abweichungen zwischen Außenstationen zu erkennen. Dafür nicht die relativen Feuchtewerte miteinander verwechseln. |
| **Messqualität** (`quality`) | Messqualität der Außenreferenz (ok, limited, error). Zeigt, ob die Gruppe einwandfrei oder nur eingeschränkt nutzbar ist, oder ob die Referenz ungültig ist. Details stehen bei den Messstellen. |
| **Absolute Luftfeuchtigkeit {tag}** (`station_absolute`) | Absolute Feuchte einer bestimmten Außenmessstelle, aus Temperatur und relativer Feuchte berechnet. Damit kann man Einzelwerte und Referenz vergleichen. Bei direkt zugeordneter absoluter Feuchte braucht man keinen weiteren berechneten Sensor. |
| **Raumklima** (`climate`) | Hauptentität für „Nur Raumklima anzeigen“ und „Automatische Lüftung überwachen“. Der Zustand zeigt die Messqualität (ok, limited, outdated, error). Im Attribut vent stehen beim Überwachungsmodus die Beobachtungen zur Trocknung. Das ist keine Diagnose der Lüftertechnik. |

## Weshalb so viele Entitäten für die Lüftung?

Ich wollte nicht, dass man für jede kleine Abweichung wieder einen Helfer in Home Assistant anlegen muss. Andererseits ist die Frage, ob Zuluft trockener ist, nicht gleichbedeutend mit der Frage, ob man lüften sollte.

- **Zuluft trockener:** Der rein physikalische Vergleich.
- **Lüftungsempfehlung:** Bewertung des Vergleichs unter Berücksichtigung der eingestellten Grenzen und der gewählten Bewertungsmethode.
- **Lüften empfohlen:** Die Bewertung fällt jetzt positiv aus.
- **Lüften bestätigt:** Die positive Bewertung wurde für die eingestellte Wartezeit bestätigt und ist weiterhin positiv. Bei einem Quellenwechsel wird die Bestätigung neu aufgebaut. Alte verwendete Messwerte können eine Bestätigung verhindern.

Es gibt drei positive Kategorien: Lüften, Kurzlüften und sinnvolle Abluft. Wer nur bei einer davon etwas schalten will, muss zusätzlich den konkreten Empfehlungszustand abfragen. Beim Wechsel zwischen zwei positiven Kategorien ist es möglich, dass der bestätigte Zustand kurz hinter der aktuellen Empfehlung zurückbleibt.

Für Automationen sind die sprachunabhängigen Zustände entscheidend:

| Zustand | Anzeige |
| --- | --- |
| `air` | Lüften |
| `short` | Kurz lüften |
| `optional` | Nach Bedarf |
| `no` | Jetzt nicht lüften |
| `extract` | Abluft sinnvoll |
| `avoid` | Abluft nicht sinnvoll |
| `unneeded` | Abluft nicht nötig |
| `compare` | Vergleich ohne Bewertung |
| `error` | Sensorfehler |
| `monitor` | Raumklima (Attribut/Karte; Hauptentität der Überwachung zeigt Messqualität) |

Auch nicht jeder Wert, den die Karte anzeigt, muss ein eigener Sensor sein. Relative Feuchtedifferenz in Prozentpunkten, Gründe, einzelne Quellen, Messwarnungen, Grenzen, Tageswerte und Fensterstatistik stehen in den Attributen der Hauptentität. Bei automatischer Lüftungsüberwachung gehört dazu auch `vent`.

### Mehrere Zuluftquellen

Bei einer Umschaltung folgen die unbenannten Zuluftwerte, die Hauptdifferenz und die Zuluft bei Raumtemperatur der gerade aktiven Quelle. Die zusätzlich mit dem Namen der betreffenden Quelle angezeigten Entitäten bleiben hingegen fest zugeordnet. Ihre Kennungen lauten `extra_source_temperature`, `extra_source_absolute`, `extra_source_relative`, `extra_delta_temperature`, `extra_difference`, `extra_potential` und `extra_drier`. Anhand der Liste `sources` in den Attributen der Empfehlung lassen sich die einzelnen Quellen (auch die erste, wenn sie nicht aktiv ist) in der eingerichteten Reihenfolge abfragen.

## Beispiele

### Ein Lagerraum mit Lüfter und angrenzendem Vorraum

Nehmen wir an, ein Lagerraum wird über einen Vorraum belüftet. Öffnet jemand im Vorraum ein Fenster oder eine Außentür, kann sich ändern, von wo die Luft kommt. Genau dafür gibt es die unterschiedlichen Zuluftquellen und die Umschaltkontakte. Ein Vergleich allein löst keinen Wechsel aus. Die Kontakte müssen zur tatsächlichen Luftführung passen.

Innen sind es 10,0 g/m³, im Vorraum 8,8 und draußen 9,8. Der Vorraum bietet einen Vorteil von 1,2 g/m³, draußen nur 0,2. Bei geschlossener Außentür kann der Vorraum die Hauptzuluft sein; wenn der Kontakt die Außenluft aktiviert, gilt deren kleinerer Vorteil. Es hilft nichts, wenn Stoßlüften in diesem Fall weiter mit der trockeneren Luft des Vorraums rechnet.

Je feuchter der Raum, desto eher kann sich auch ein kleineres Feuchtegefälle lohnen. Und wer einen Lüfter ansteuert, will nicht, dass er an seiner Startschwelle ständig ein und aus geht. Eine beispielhafte Startschwelle von 1,0 und Fortsetzungsschwelle von 0,8 g/m³ löst dieses Problem. Ein vorhandener Entfeuchtungsbedarf mit Stoppschwelle kann die Feuchtestufe mitbestimmen. Die beiden Schwellen, der Bedarf und die tatsächlich aktive Quelle sind also nicht bloß irgendwelche Zahlen für die Karte.

Soll ein Lüfter nur bei voller Empfehlung und nicht bei Kurzlüften laufen, prüft die Automation beispielsweise `air`, die Bestätigung und die aktive Quelle. Dazu kommen die tatsächlichen Tür-/Fensterkontakte, Schalterrückmeldung, eigene Laufzeitgrenze, Pause und gegebenenfalls Vorrang des Entfeuchters. Bei fehlenden notwendigen Daten nicht einschalten. Ein von Stoßlüften bestätigtes Signal ersetzt diese Regeln nicht.

### Außenreferenz: Welche Messstelle ist die richtige?

Zwei Außenstationen messen 8 bzw. 10 g/m³. Innen sind es 9,7. Beim Mittelwert von 9 g/m³ sieht es nach einem Vorteil von 0,7 aus. Beim Maximum von 10 g/m³ ist der Unterschied hingegen −0,3. Wer lieber konservativ entscheidet, kann deshalb das Maximum der gültigen absoluten Feuchte nutzen.

Bei „Temperaturmittel mit Ersatz“ zählt für die Temperatur zunächst das Mittel gültiger Thermometer mit zugeordneter Feuchte. Sind sämtliche dieser Temperaturen ungültig, zählt der erste gültige verbliebene Temperaturfühler. Ist das nur ein Thermometer, bleibt die Feuchte unbekannt. Anhand der Messstellenanzahl, ausgeschlossenen Messstellen, Spannweite und Messqualität lässt sich nachvollziehen, wie die Referenz zustande kommt. Stoßlüften prüft den Meldeabstand von Temperatur und Feuchte innerhalb jeder Messstelle. Ein großer Zeitversatz zwischen verschiedenen Messstellen erscheint getrennt als Gruppenhinweis. Bei strenger Prüfung kann er die Referenz weiterhin sperren. Ein ungültiger Messwert macht nicht automatisch die gültigen Werte anderer Messstellen unbrauchbar. Fehlt jede gültige Feuchtemessung, kann Stoßlüften keine feuchteabhängige Lüftungsempfehlung bestätigen.

Die Auswahl der Außenwerte und abweichender Messwerte pro Raum betrifft nur die Karte. Eine ausgeblendete Messstelle kann weiterhin in die Berechnung einfließen. In den Außendetails lässt sich ablesen, welche Sensoren tatsächlich zu den einzelnen Messgrößen beitragen.

### Kamin

Wurde ein Raum durch Lüften schnell abgekühlt, kann er sich danach genauso schnell wieder erwärmen. Daraus zu schließen, dass jemand gerade den Kamin angefeuert hat, wäre unsinnig. Dafür gibt es den Kamin-Temperaturtrend, die Erkennungseinschränkung und den eigentlichen Kaminbetrieb als getrennte Entitäten. Stoßlüften berücksichtigt das bei seiner Lüftungsbewertung. Wer bereits ein Betriebssignal hat, kann es stattdessen zuordnen. Das alles ist keine Verbrennungsüberwachung und sagt nichts über die Betriebssicherheit des Ofens aus.

### Badezimmer mit eigener Lüfterregelung

Wenn der Badlüfter bereits eine eigene Regelung hat, will man nicht unbedingt eine weitere bauen. Interessanter ist möglicherweise, ob die Feuchte nach dem Duschen wieder zurückgeht und wie lange das dauert. Dafür gibt es „Automatische Lüftung überwachen“. Bei Bedarf können Lüfterstatus, Leistung, Türkontakt sowie Zuluft- und Außenwerte mit betrachtet werden. Denn wenn die nachströmende Luft im Sommer selbst sehr feucht ist, kann auch ein völlig intakter Lüfter wenig erreichen. Die Beobachtung steht in `vent` der Raumklima-Entität. Langsame Trocknung ist daher nicht automatisch ein Lüfterdefekt. Beim Wechsel eines bestehenden Raums auf diese Methode werden die alten Zuluftzuordnungen entfernt; vorher sichern.

### Wann sollte das Fenster wieder zu?

Eine Einschaltmeldung bei günstigem Feuchtegefälle hilft wenig, wenn danach vergessen wird, das Fenster zu schließen. Mit **Fenster offen** und **Fenster schließen** lässt sich eine Erinnerung bauen, etwa wenn es zu kalt wird, die Öffnung zu lange dauert oder das Lüften nichts mehr bringt. Die beobachtete Öffnungszeit bzw. -dauer hilft dabei. Nach Neustart kennt Stoßlüften nicht zwingend den tatsächlichen Öffnungszeitpunkt; unbekannte Kontaktzustände niemals als sicher geschlossen auswerten. Vorhandene Meldungen nicht doppelt einrichten.

Alle genannten Werte und Räume sind Beispiele, keine Vorschriften für deine Anlage. Welche Schwellen einstellbar sind und wie die Einrichtung läuft, steht in der [ausführlichen Anleitung](Anleitung-und-Entwicklung.md). Prüfe die Messwerte und das Verhalten deiner Automationen, bevor du vorhandene Steuerungen ersetzt.

## Kritische Oberflächentemperatur (80 % rF)

Optionaler Temperatursensor pro Raum. Die Karte berechnet den Wert auch bei deaktivierter Entität. [Bedeutung](Lernen.md)
