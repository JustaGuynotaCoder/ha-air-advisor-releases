# Entitäten und Anwendungsfälle

[English](Entities-and-use-cases.md) · [Ausführliche Anleitung](Anleitung-und-Entwicklung.md) · [Übersicht](README.de.md)

Gilt für Air Advisor 0.6.0. Nicht jeder Raum braucht jede Entität. Ziel ist, die Gründe hinter der Lüftungsentscheidung in Home Assistant nutzbar zu machen, ohne für jeden Spezialfall erneut Template-Helfer anzulegen.

Air Advisor liest Messwerte, bewertet sie und stellt Informationen bereit. **Es steuert weder Fenster noch Lüfter, Heizung oder Entfeuchter.** Welche Entität in einer Automation benötigt wird, hängt vom jeweiligen Zweck ab. Unabhängige Gerätesicherungen, Handbetrieb und Fehlerbehandlung bleiben erhalten.

## Welche Entitäten brauche ich?

- Für das Raumdashboard genügen normalerweise Temperatur, Feuchte und Empfehlung.
- Für eine Feuchtewarnung **Feuchte hoch** aktivieren. Für eine Meldung einer geeigneten Lüftungsmöglichkeit **Lüften bestätigt**. Soll ein Lüfter ausschließlich bei voller Lüftungsempfehlung laufen (nicht bei Kurzlüftung oder Abluftempfehlung), den konkreten Empfehlungszustand, die tatsächliche aktive Quelle und eigene Schutzbedingungen prüfen.
- Bei mehreren möglichen Zuluftquellen die relevanten Zuluftwerte und **Aktive Zuluftquelle** aktivieren. Nicht allein aufgrund der **Besten Trocknungsquelle** eine Quelle auswählen.
- Optionale Entitäten sind, soweit angegeben, ab Werk deaktiviert. Nach Einrichtung der erforderlichen Eingaben das AA-Gerät unter **Einstellungen → Geräte & Dienste** öffnen, deaktivierte Entitäten anzeigen und gezielt benötigte aktivieren. Einige gibt es nur bei passender Bewertungsmethode oder Eingabe. Referenztemperatur, relative/absolute Referenzfeuchte sowie berechnete Stations-AH sind ab Werk aktiviert; normale Raumwerte und Hauptbewertung ebenso. Die Messwerte und der Trockener-Indikator der ersten Quelle sind im Vergleichsmodus ab Werk aktiv, in anderen bewertenden Methoden deaktiviert; zusätzliche benannte Quellen sind ab Werk aktiv. Kaminsensoren erscheinen bei passendem Modus. Zusätzliche Automationsindikatoren und ergänzende Trend-/Diagnosewerte sind ab Werk deaktiviert.
- Anzeigenamen folgen der HA-Sprache. Die Schlüssel unten sind die Übersetzungs-/Messwertkennungen im Code, **keine festen Home-Assistant-Entitäts-IDs**. Die Entität in der eigenen HA-Instanz auswählen. Übersetzte Anzeigetexte sind keine Rohzustände. Fehlende/unbekannte Daten sind weder Null noch eine positive Freigabe.

## Referenztabelle

Hier stehen die tatsächlichen Sensor- und Binärsensornamen aus 0.6.0. Die Voraussetzungen betreffen Existenz, Aktivierung oder sinnvolle Werte. Eine Entität kann auch vorhanden und ihr Zustand unbekannt sein, wenn die betreffende Funktion nicht eingerichtet oder der Messwert ungültig ist.

### Raumwerte und Bewertung

| Entität / Schlüssel | Voraussetzung oder Bedeutung | Wofür sie da ist |
| --- | --- | --- |
| **Temperatur** (`room_temperature`) | Raumtemperatur (°C); alle Raummethoden. | Zeigt die gemessene Temperatur für Komfort, Kälte- und Überhitzungskontrolle sowie Verlauf. Kein Thermostat-Sollwert. |
| **Relative Luftfeuchtigkeit** (`room_relative`) | Relative Raumluftfeuchte (%); alle Raummethoden. | Für Komfort- und Feuchtegrenzen. Die relative Feuchte ändert sich auch allein mit der Temperatur; sie sagt nicht allein, ob die Zuluft trockener ist. |
| **Absolute Luftfeuchtigkeit** (`absolute`) | Absolute Feuchte (g/m³); Raum oder Referenz. | Wassermenge pro Luftvolumen. Für Trocknungsvergleich und Wirkung von Lüftung/Entfeuchtung. AA berechnet sie für den Raum aus den Messwerten, sofern keine externe absolute Feuchte zugeordnet ist. |
| **Lüftungsempfehlung** (`status`) | Empfehlung als Enum; bewertete Räume. | Aktuelle Gesamtbewertung. Für Automationen, die genau zwischen Empfehlungsarten unterscheiden. Attribute enthalten auch Gründe, Quellen, Messwerte und Statistiken. |
| **Absolute Feuchtedifferenz** (`difference`) | Raum minus aktive Zuluft, absolute Feuchte (g/m³); bewertete Räume. | Positiv bedeutet Trocknungsvorteil, negativ höhere absolute Feuchte der Zuluft. Eine zum Raum und Zweck passende Schwelle verwenden. |
| **Zuluft bei Raumtemperatur** (`potential`) | Rechnerische relative Zuluftfeuchte bei Raumtemperatur (%); bewertete Räume. | Erklärt, warum kalte Außenluft mit hoher relativer Feuchte trotzdem einen warmen Raum trocknen kann. Keine Vorhersage des tatsächlichen Raumwerts nach Lüftung; über 100 % bedeutet rechnerische Übersättigung. |

### Zuluftvergleiche

| Entität / Schlüssel | Voraussetzung oder Bedeutung | Wofür sie da ist |
| --- | --- | --- |
| **Zulufttemperatur** (`source_temperature`) | Zulufttemperatur (°C); aktive/benannte Quelle. | Abkühlungspotenzial oder unerwünscht kalte/warme Zuluft prüfen, statt jede trockenere Quelle als günstig anzusehen. |
| **Absolute Zuluftfeuchte** (`source_absolute`) | Absolute Zuluftfeuchte (g/m³); aktive/benannte Quelle. | Feuchtegehalt der Zuluft vergleichen und nachvollziehen, welche Messung der Empfehlung zugrunde liegt. |
| **Relative Zuluftfeuchte** (`source_relative`) | Relative Zuluftfeuchte (%); aktive/benannte Quelle. | Zeigt die Feuchte bei der Zulufttemperatur; zur Kontrolle, nicht allein als Trocknungskriterium. |
| **Temperaturdifferenz** (`delta_temperature`) | Raum minus Zulufttemperatur (°C); aktive/benannte Quelle. | Positiv bedeutet kältere Zuluft. Für Wärmeverlust oder Abkühlung unabhängig vom Feuchtevorteil betrachten. |
| **Zuluft trockener** (`drier`) | An, wenn die gerundete absolute Feuchtedifferenz positiv ist; aktive/benannte Quelle. | Ein reiner physikalischer Vergleich, bewusst ohne Schwellen, Hysterese, Temperaturschutz oder Bestätigung. Für eigene Regeln nützlich, allein keine Lüfterfreigabe. |

### Empfehlung, Zeiten und Trends

| Entität / Schlüssel | Voraussetzung oder Bedeutung | Wofür sie da ist |
| --- | --- | --- |
| **Bestätigte Empfehlung** (`confirmed`) | Bestätigte Empfehlung als Enum; optional. | Erlaubt einer Automation, eine bestätigte Kategorie von der sofortigen Anzeige zu unterscheiden. Beim Wechsel kann noch die vorige Kategorie angezeigt werden; aktuelle Empfehlung mitprüfen. |
| **Lüften empfohlen** (`recommended`) | Sofortige positive Empfehlung; optional. | Gilt für air, short oder extract; reagiert sofort. Für Anzeigen oder Meldungen ohne erforderliche Mindestdauer. |
| **Lüften bestätigt** (`stable`) | Bestätigte positive Empfehlung; optional. | An, wenn bestätigte und aktuelle Kategorie positiv sind. Vermeidet Reaktionen auf kurze Änderungen; Quellenwechsel setzt zurück, ungünstige Empfehlung beendet das positive Signal sofort, alte verwendete Werte können Bestätigung sperren. Nicht auf air beschränkt. |
| **Kurzlüften empfohlen** (`short_only`) | Aktuelle Empfehlung ist short; optional. | Für den Hinweis auf kurze Lüftung statt kalte Luft oder starke Trocknung wie eine unbegrenzte Lüftungsfreigabe zu behandeln. Aus bei Schließempfehlung. |
| **Entscheidungsgrund** (`reason`) | Maschinenlesbarer Entscheidungsgrund; optional. | Erklärt den Empfehlungswechsel (z. B. geringe Feuchte, kleiner Vorteil, Wärme, Kamin, Öffnungsdauer). Für Meldungen und Fehlersuche ohne Rätselraten anhand einer Farbe. |
| **Aktive Zuluftquelle** (`name`) | Name der aktiven Zuluftquelle; optional. | Wenn ein Raum Luft von verschiedenen Orten erhalten kann und eine Regel nur für eine Quelle gilt. Die aktive Quelle folgt Zuordnung/Kontakten, nicht automatisch der trockensten Messung. |
| **Beste Trocknungsquelle** (`best`) | Name der Quelle mit größtem positivem Trocknungsvorteil, sofern vorhanden; optional. | Vergleicht Alternativen. Nur Information, weder automatische Quellenauswahl noch Nachweis eines Luftstroms von dort. |
| **Taupunkt** (`dew`) | Raumtaupunkt (°C); optional in allen Raummethoden und Referenz. | Zum Vergleich mit bekannter Oberflächentemperatur und Einschätzen möglicher Kondensation. Kein Oberflächentemperatursensor und keine Schimmeldiagnose. |
| **Taupunkt Zuluft** (`source_dew`) | Taupunkt der aktiven Zuluft (°C); optional. | Für Taupunktvergleich bzw. bekannte kalte Oberflächen bei Zuluft und zur Plausibilitätsprüfung auffälliger Feuchtewerte. |
| **Temperaturänderung** (`temp_rate`) | Temperaturänderung (°C/h); optional. | Kurztrend, auf eine Stunde hochgerechnet aus etwa zehn Minuten. Erkennt rasche Abkühlung/Erwärmung; unterscheidet sich vom einstellbaren Kamin-Temperaturtrend. |
| **Relative Feuchteänderung** (`rh_rate`) | Änderung der relativen Feuchte (Prozentpunkte/h); optional. | Komfortänderung oder Feuchtespitzen beobachten. Mit Temperatur interpretieren; nicht unmittelbar Wasserentzug. |
| **Absolute Feuchteänderung** (`ah_rate`) | Änderung der absoluten Feuchte (g/m³/h); optional. | Änderung der Wassermenge in der Raumluft beim Lüften/Entfeuchten erkennen, einschließlich Feuchtespitzen. Keine Literzahl des entzogenen Wassers. |
| **Startschwelle** (`start`) | Errechnete Startschwelle (g/m³), soweit Methode vorhanden; optional. | Zeigt den für eine positive Empfehlung aktuell erforderlichen Trocknungsvorteil. Nützlich bei feuchteabhängigen Schwellen; ohne solche Schwelle ggf. unbekannt. |
| **Stoppschwelle** (`stop`) | Errechnete Fortsetzungsschwelle (g/m³), soweit vorhanden; optional. | Eine niedrigere Schwelle zum Fortsetzen derselben positiven Hystereseentscheidung verhindert Hin-und-her-Schalten nahe der Startgrenze. Kein Abschaltbefehl und nicht für jede Methode vorhanden. |
| **Empfehlung seit** (`since`) | Zeitpunkt des letzten Wechsels der sofortigen Empfehlung; optional. | Für Dauerprüfungen und Erklärungen. Nicht der tatsächliche Start eines Lüfters; keine zweite Wartezeit unbeabsichtigt addieren. |
| **Zuletzt Lüften empfohlen** (`last_positive`) | Zeitpunkt der letzten positiven Empfehlung; optional. | Für kürzliche Lüftungsmöglichkeiten oder lange ungünstige Zeiträume. Kein Nachweis, dass wirklich jemand ein Fenster geöffnet hat. |

### Grenzen, Kontakte und Diagnose

| Entität / Schlüssel | Voraussetzung oder Bedeutung | Wofür sie da ist |
| --- | --- | --- |
| **Lüftungsdauer** (`minutes`) | Beobachtete Öffnungsdauer (min); optional bei Fensterkontakten. | Für Erinnerungen und Auswertung einer Öffnung. Ein beim Start bereits offenes Fenster kann nur teilweise beobachtet worden sein. |
| **Öffnung beobachtet seit** (`opened_at`) | Zeitpunkt der beobachteten Öffnung; optional bei Fensterkontakten. | Für zeitbezogene Erinnerungen und Ereignisvergleich. Nach Neustart nicht zwingend der tatsächliche Öffnungszeitpunkt. |
| **CO₂** (`co2`) | Zugeordnetes CO₂ (ppm); optional für bewertete Räume mit Sensor. | Zeigt den bei der Klimabewertung berücksichtigten Wert. Nützlich bei Konflikten zwischen Luftqualität und Feuchte-/Temperaturzielen. |
| **CO₂ erhöht** (`co2_high`) | An ab eingestellter CO₂-Schwelle; optional bei Sensor. | Für Luftqualitätsmeldungen oder Kombination mit der konkreten Empfehlung. Eine CO₂-Warnung allein ist keine Gesamtbewertung. |
| **Feuchte hoch** (`high`) | Relative Raumfeuchte ab eingestellter Obergrenze; optional. | Warnung bei feuchtem Raum, unabhängig davon, ob Zuluft hilft. Kann trotz ungünstiger Lüftung aktiv sein. |
| **Feuchte niedrig** (`low`) | Relative Raumfeuchte unter eingestellter Untergrenze; optional. | Vor unnötiger weiterer Trocknung warnen bzw. diese vermeiden; unabhängig vom positiven reinen Trocknungsvorteil. |
| **Zu kalt** (`cold`) | Raumtemperatur an/unter Mindestwert; optional. | Für separate Temperaturmeldungen oder eigenen Geräteschutz, kein Heizungs-Schaltbefehl. |
| **Zu warm** (`hot`) | Raumtemperatur an/über Höchstwert; optional. | Für Hinweise bei Überwärmung oder Kühlentscheidungen; sagt nicht, dass die Zuluft zur Kühlung geeignet ist. |
| **Temperatur begrenzt Lüftung** (`temp_limit`) | Entscheidungsgrund cold, warm oder cold_air; optional. | Zeigt, wann die Temperatur die aktuelle Bewertung begrenzt. Kein Ersatz für die getrennten Kälte-/Wärmeindikatoren. |
| **Kamin begrenzt Lüftung** (`fire_limit`) | Entscheidungsgrund fire; optional bei Kaminmodus. | Zeigt, dass der Kamin der Grund für die eingeschränkte Lüftungsempfehlung ist; getrennt vom Kaminbetrieb selbst. |
| **Fenster offen** (`opened`) | Mindestens ein zugeordnetes tatsächliches Raumfenster offen; optional. | Unterscheidet tatsächliche Öffnung von Empfehlung. Unbekannte Kontakte gelten nicht als sicher geschlossen. Umschaltkontakte separat konfigurieren. |
| **Fenster schließen** (`close`) | Empfehlung zum Fensterschließen; optional bei Kontakten. | Für Erinnerung bei Abkühlung, Zeitgrenze, zu geringer Trocknung oder weiteren Schließkriterien. Braucht Fensterkontakte; kein physisches Schließkommando. |
| **Ersatzmesspaar aktiv** (`backup`) | Ersatzmesspaar bzw. gewählter Temperatur-/Feuchte-Fallback aktiv; optional für bewerteten Raum/Referenz. | Zeigt Ersatzbetrieb bei entsprechend konfigurierten Messpaaren oder Primärverfahren. Eine ungenutzte Messstelle bedeutet nicht zwingend Ersatzbetrieb. |
| **Messwerte prüfen** (`fault`) | Mess- oder Bewertungsproblem; optional. | Diagnose auch für unabhängige Vergleichs- oder optionale Messwerte. Messdetails ansehen; keine reine Freigabe für die aktive Quelle. Ungültig ist nicht gleich gültige Null oder Aus. |

### Kaminerkennung

| Entität / Schlüssel | Voraussetzung oder Bedeutung | Wofür sie da ist |
| --- | --- | --- |
| **Temperaturanstieg** (`slope`) | Kamin-Temperaturanstieg (°C/h); automatischer Kaminmodus. | Nutzen des eingestellten rollierenden Erkennungsfensters; erklärt Start/Verlängerung der geschätzten Kaminaktivität. Anders als Kurztrend Grundlage der Kaminerkennung. |
| **Kaminbetrieb** (`fire`) | Kaminbetrieb; automatisch oder externes Signal. | Berücksichtigt Betrieb bzw. gespeicherte Nachwärme bei der Lüftungsbewertung. Automatische Schätzung kann Nachwärme einschließen; kein Verbrennungs- oder Sicherheitssensor. |
| **Kaminerkennung eingeschränkt** (`blocked`) | Kaminerkennung eingeschränkt; nur automatischer Modus. | Erklärt, warum ein Anstieg nach Lüftung nicht automatisch als neu angefeuerter Kamin gilt. Die Sperre gilt für Erkennung, nicht als Sicherheitseinrichtung. |

### Gemeinsame Außenreferenz und Raumklimaüberwachung

| Entität / Schlüssel | Voraussetzung oder Bedeutung | Wofür sie da ist |
| --- | --- | --- |
| **Referenztemperatur** (`temperature`) | Aggregierte Referenztemperatur (°C); Referenzeintrag. | Gemeinsame Quelle für mehrere Räume, ggf. mit reinen Temperaturfühlern; Diagnoseattribute benennen verwendete Messstellen. |
| **Relative Referenzluftfeuchtigkeit** (`relative`) | Abgeleitete relative Referenzfeuchte (%); Referenzeintrag. | Aus aggregierter Temperatur und absoluter Feuchte berechnet, nicht zwingend arithmetisches Mittel der Stations-RF. Reiner Temperaturrückfall erfindet keine Feuchte. |
| **Verwendete Messstellen** (`count`) | Anzahl unterschiedlicher Stationen für Temperatur und/oder absolute Feuchte; optional bei Referenz. | Redundanz prüfen. Eine nur für Temperatur genutzte Station zählt mit; nicht zwingend Anzahl der Feuchtemessungen. |
| **Nicht verwendete Messstellen** (`excluded`) | Anzahl konfigurierter Stationen ohne Beitrag zu einer der beiden Aggregationen; optional bei Referenz. | Erkennen, wie viel der Gruppe ungenutzt ist. Je nach Aggregation können ungenutzte Stationen normal sein und sind nicht automatisch defekt. |
| **Temperaturspanne** (`spread_temperature`) | Max minus Min verfügbarer gültiger Stations-Temperaturen (°C); optional bei Referenz. | Abweichungen und Messort-Einflüsse prüfen; unbekannt bei weniger als zwei Werten. |
| **Spanne absolute Feuchte** (`spread_absolute`) | Max minus Min verfügbarer gültiger absoluter Feuchtewerte (g/m³); optional bei Referenz. | Abweichungen der Feuchtewerte erkennen; hilft bei konservativer Aggregation statt Schätzen anhand relativer Feuchte. |
| **Messqualität** (`quality`) | Referenzqualität als Enum, ok / limited / error; optional bei Referenz. | Unterscheidet verwendbare, eingeschränkte Gruppe von ungültiger Referenz. Details und tatsächliche Werte prüfen; keine erfundene absolute Feuchte. |
| **Absolute Luftfeuchtigkeit {tag}** (`station_absolute`) | Berechnete absolute Feuchte einer einzelnen mit relativer Feuchte konfigurierten Messstelle (g/m³); Referenz. | Einzelmessstelle gegenüber der Aggregation kontrollieren. Für bereits zugeordnete absolute Feuchte keine zusätzliche berechnete Entität. |
| **Raumklima** (`climate`) | Qualität der Raummessung als Enum, ok / limited / outdated / error; Anzeige- und Lüftungsüberwachungsmodus. | Für Räume ohne konkrete Lüftungsempfehlung. Attribute enthalten Messwerte/Trends und bei autom. Lüftungsüberwachung vent-Beobachtung. Keine Zusicherung, dass Lüfter fehlerfrei ist. |

## Warum verschiedene Lüftungssignale?

| Rohzustand der Empfehlung | Bedeutung |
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
| `monitor` | Raumklima (Karte/Statusattribut; Raumklima-Entität zeigt Messqualität) |

Beide positiven Empfehlungs-Binärsensoren umfassen `air`, `short` und `extract` und bedeuten deshalb nicht dasselbe wie **Zuluft trockener**. Trockenere Zuluft kann den Raum auskühlen, einen zu kleinen Vorteil bringen oder unnötig sein. Eine **bestätigte** positive Empfehlung braucht die eingestellte Wartezeit; die aktuelle Empfehlung muss ebenfalls positiv sein. Beim Wechsel zwischen positiven Kategorien kann die bestätigte Kategorie kurz von der aktuellen abweichen. Ein Quellenwechsel setzt die Bestätigung zurück. Ungünstige Empfehlung oder ungültige Daten können das positive Signal sofort aufheben.

Nicht jede Karteninformation ist eine separate Entität: z. B. relative Feuchtedifferenz (Prozentpunkte), Quellenliste und Einzelbewertung, Messwarnungen, Temperatur-/Feuchtegrenzen, beobachtete Tageshöchst- und Tiefstwerte, Fensterstatistik und automatische Lüftungsbeobachtung (`vent`). Diese bei Bedarf aus den Attributen der Hauptbewertungs-/Raumklima-Entität lesen. Die Referenztemperatur stellt Diagnose und verwendete Messstellen bereit. Nicht eigens doppelte Entitäten anlegen, nur um die Karte nachzubauen.

**Zur ersten Quelle:** Die unbeschrifteten Zuluft-Messwerte und Zuluft-trockener-Indikatoren sowie Haupt-Differenz/Potenzial folgen der aktuell aktiven Quelle. Zusätzliche mit Quellnamen beschriftete Werte bleiben der jeweiligen konfigurierten Quelle zugeordnet; sie werden nicht automatisch zur Steuerung ausgewählt. Alle Einzelquellen, auch die erste konfigurierte Quelle, wenn sie inaktiv ist, stehen im Attribut `sources` der Hauptentität in Konfigurationsreihenfolge. `extra_source_temperature`, `extra_source_absolute`, `extra_source_relative`, `extra_delta_temperature`, `extra_difference`, `extra_potential` und `extra_drier` sind Kennungen für diese zusätzlichen Quellwerte, keine anderen Berechnungsmethoden.

## Praxisbeispiele

### Lagerraum mit Zuluft über einen Vorraum

Angenommen, ein Lagerraum besitzt einen Lüfter, der Luft aus dem Vorraum nachströmen lässt. Im Vorraum ist manchmal ein Fenster geöffnet. Hauptzuluft ist der Vorraum, Außenluft eine separate Vergleichsquelle. Einen kontaktgesteuerten Wechsel nur dann ausdrücklich einrichten, wenn der offene Kontakt den tatsächlichen relevanten Luftweg verändert. Der Umschaltkontakt ist nicht dasselbe wie der Fensterkontakt des Lagerraums.

Bei 10,0 g/m³ absoluter Feuchte im Lagerraum, 8,8 im Vorraum und 9,8 außen hat der Vorraum 1,2 g/m³ Trocknungsvorteil, außen nur 0,2. Der Vergleich bleibt verfügbar, solange der Vorraum aktiv ist. Wählt der Kontakt Außenluft, bewertet AA stattdessen deren 0,2 Vorteil. Ein größerer Vorteil im Vorraum ist kein Grund, so zu tun, als käme die Zuluft immer noch von dort.

Bei feuchteabhängiger Hysterese vermeiden z. B. 1,0 g/m³ Start- und 0,8 g/m³ Fortsetzungsschwelle ständiges Umschalten nahe der Grenze. Ein separates externes Entfeuchtungsbedarfssignal und seine Stoppschwelle können die Wahl der Stufe beeinflussen. **Startschwelle**, **Stoppschwelle**, **Aktive Zuluftquelle**, **Lüftungsempfehlung** und **Lüften bestätigt** sind hier gemeinsam sinnvoll. Eine Lüfterautomation sollte die gewünschte Kategorie (z. B. `air`), deren Bestätigung und aktive Quelle prüfen und zusätzlich eigene echte Kontakte, Leistungs-/Schalterrückmeldung, Mindestpause und maximale Laufzeit berücksichtigen. Ausfall der Quelle oder benötigter Werte gilt nicht als Freigabe. Gerätevorrang, Standort und Schutz eines mobilen Entfeuchters bleiben außerhalb von AA.

### Zwei Außenstationen und ein Temperaturersatz

Zwei Temperatur-/Feuchtestationen melden 8 und 10 g/m³, innen sind es 9,7 g/m³. Das Mittel ist 9; der Vergleich ergibt +0,7 Trocknungsvorteil. Beim **Maximum** der absoluten Feuchte ist die Referenz 10 und der Vergleich ergibt −0,3. Das Maximum ist sinnvoll für bewusst konservative Trocknungsentscheidungen. Keiner der Werte behauptet, die Feuchte genau an deinem Fenster zu kennen. Bei der Temperaturaggregation kann das Mittel der verfügbaren Thermometer verwendet werden, die einem Feuchtemesspaar zugeordnet sind, mit dem ersten gültigen verbliebenen Temperaturfühler als Ersatz, falls kein Thermometer eines Messpaars gültig ist. Referenzqualität, Messstellenanzahl/-ausschluss und Spanne helfen, Abweichungen zu erkennen. Steht nur ein reiner Temperaturersatz zur Verfügung, bleibt Feuchte unbekannt.

### Wohnraum mit Kamin

Automatische Schätzung aktivieren oder vorhandenes Betriebssignal zuordnen. Getrennte Kaminaktivität, Temperaturanstieg, Erkennungssperre und Einschränkung der Empfehlung erklären insbesondere, warum ein starker Temperaturanstieg nach Lüften nicht unbedingt als neuer Kaminbetrieb erkannt werden soll. Hohe Feuchte kann dennoch eine abweichende Empfehlung bedingen. Keine dieser Entitäten ist Rauchmelder, Gerätesteuerung oder Ersatz einer unabhängigen Sicherheitseinrichtung.

### Badezimmer mit eigener Lüfterregelung

**Automatische Lüftung überwachen** wählen, statt eine fiktive Außenzuluft oder eine empfohlene Lüftersteuerung einzurichten. Temperatur und Feuchte reichen zur Beobachtung der Trocknung nach einem Feuchteanstieg. Optional helfen Lüfterstatus, Leistung, Türkontakt und passende Zuluft-/Außenmesspaare, Trocknung im Sommer oder bei feuchter Zuluft zu beurteilen. Hauptentität **Raumklima** und ihr Attribut `vent` enthalten die Beobachtung; **Messwerte prüfen** weist auf Eingabeprobleme hin. Langsame Trocknung allein beweist keinen Lüfterdefekt. Beim Wechsel eines bestehenden Raums auf Überwachungsmodus werden frühere Zuluftzuordnungen entfernt; daher vorher sichern.

### Erinnerung bei geöffnetem Fenster

Den tatsächlichen Zustand **Fenster offen** und **Fenster schließen** für eine Meldung kombinieren, wenn die eingestellten Zeit-/Temperatur-/Feuchtekriterien erfüllt sind. Wo verfügbar beobachteten Öffnungszeitpunkt bzw. Dauer nutzen, doppelte Meldungen vermeiden. Ein bereits beim Start offenes Fenster kann nur teilweise beobachtet worden sein. Unbekannter Kontakt gilt nie als sicher geschlossen.

Einrichtung und genaue einstellbare Schwellen stehen in der [ausführlichen Anleitung](Anleitung-und-Entwicklung.md) und im [englischen Einstiegsleitfaden](Getting-started.md). Die Beispiele sind fiktiv; eigene Quellen, Grenzwerte, Messgültigkeit und tatsächliche Wirkung vor Anbindung einer Automation prüfen.
