# Wann zeigt die Karte Minuten an?

[English](Learning.md) · [Anleitung](Anleitung-und-Entwicklung.md)

**Kurz lüften · ca. 5–8 min** bedeutet, dass die Zielfeuchte nach dieser Zeit bei der ursprünglichen Raumtemperatur erreichbar sein könnte. Beim Öffnen wechselt die Anzeige zum Fensterstatus. Empfiehlt die Karte früher zu schließen, hat das Vorrang. Die Schätzung schaltet keine Geräte und verändert keine Freigaben.

## Einrichtung

Bei Wohnklima, Trocknung und Sommerkühlung findest du die Auswahl unter **Lüftung → Lüftung erkennen**. Auch bei der manuellen Einrichtung kannst du sie aufrufen. Unter **Lüftung → Fenster und Lüftungserfolg** muss **Lüftungserfolg erfassen** aktiv sein. Vorhandene Fensterkontakte genügen.

- **Mit Kontakten** wählst du die Fenster unter **Raum und Sensoren → CO₂ und Fensterkontakte**. Öffnest du währenddessen ein weiteres Fenster, bleibt die normale Statistik erhalten. Der wechselnde Luftaustausch eignet sich aber nicht zum Lernen. Sind mehrere Fensterkombinationen plausibel, entfällt die Zeitangabe.
- **Ohne Kontakte** kannst du vermutete Lüftungen anzeigen lassen. Sie erscheinen mit Anzahl und Uhrzeit in der Statistik. Daraus entstehen weder eine Öffnungsdauer noch ein Schließhinweis oder Lerndaten. Ohne Kontakte und ohne Haken ist die Erkennung aus.
- **Bei Entfeuchter, mechanischer Lüftung oder Klimaanlage** wählst du die Gerätearten und je Gerät einen eigenen Betriebszustand. Bereits zugeordnete Lüfter und Entfeuchter berücksichtigt SL ebenfalls. Aktiv, unbekannt oder zu wenige Statussignale unterbrechen die Auswertung. Ein Betriebssensor ist meist aussagekräftiger als ein dauerhaft aktiver Automatikmodus. Für ein Bad mit selbst geregelter Abluft bleibt die separate Überwachung sinnvoll.
- **Nach einem Umbau** kannst du unter **Lüftung → Lerndaten zur Fensterlüftung löschen** die Erfahrungswerte und vermuteten Lüftungen des Raums zurücksetzen. Bestehende Fensterstatistik, Einstellungen und HA-Verlauf bleiben bestehen. Das Abschalten der Erfassung pausiert das Lernen. Sichere für den vollständigen Datenbestand HA.

## Warum diese Empfehlung?

Im Wohnklima liegt das voreingestellte Ziel bei 55 %. Ab 60 % Raumfeuchte sinkt der übliche erforderliche Unterschied von 2,5 auf 1,5 g/m³. Bei einem Unterschied von 2,0 g/m³ kann SL deshalb bei 61 % zum Lüften raten und bei 58 % nur einen geringen Nutzen sehen. Temperatur, Kamin, CO₂, Kühlung und Feuchtespitzen können das Ergebnis ändern.

Maßgeblich ist die aktive Zuluft. Eine weitere Vergleichsquelle zählt erst nach einem Wechsel. Bei aktivierter Hysterese im Vergleichsbetrieb verhindert die niedrigere Stoppschwelle ständiges Umschalten. Die Wartezeit für Automationen betrifft die bestätigte Empfehlung.

In den Details stehen bei vorhandener Schätzung das Feuchteziel und gegebenenfalls die erwartete Abkühlung. Unter **Messqualität, Geräte und Statistik → Lüftung erkennen** siehst du die Zahl vergleichbarer Vorgänge für Feuchte und Abkühlung. Fünf sind das Minimum. Die Anzahl kann bei veränderter Witterung wieder sinken. Die Uhrzeit der letzten Auswertung schließt die Nachbeobachtung ein.

## Was bedeutet die kritische Oberflächentemperatur?

Bei 21 °C und 55 % Raumfeuchte liegt der Taupunkt bei 11,6 °C. Schon bei 15,0 °C hätte eine Oberfläche bei gleichem Wasserdampfpartialdruck etwa 80 % relative Feuchte. Eine 13 °C kalte Wand läge bei rund 91 %. Über längere Zeit kann hohe Oberflächenfeuchte Schimmel begünstigen, auch ohne sichtbares Wasser.

Die Wandtemperatur ist unbekannt. 80 % sind eine Orientierung. Es gibt keine automatische Warnung und keine Änderung der Lüftungsempfehlung. Der Wert steht in den Raumdetails neben dem Taupunkt. Die zusätzliche Entität ist zunächst deaktiviert.

## Wie lernt SL?

- Ohne Kontakt prüft SL über 2 bis 15 Minuten, ob die absolute Feuchte um mindestens 1,5 g/m³ sinkt. Bei mindestens 1 °C Abkühlung und kälterer Zuluft genügen 0,6 g/m³. Die Zuluft muss mindestens 1 g/m³ trockener als die Ausgangsluft sein. Höchstens ein Hinweis je 30 Minuten. Andere Ursachen bleiben möglich.
- Mit Kontakt wertet SL vollständig beobachtete Öffnungen von 3 bis 60 Minuten aus. Für verzögerte Meldungen wartet es nach dem Schließen fünf Minuten. Die bisherige Nachmessung nach standardmäßig 30 Minuten bleibt bestehen. Temperatur und Feuchte müssen nach Beginn und nahe am Ende neu gemeldet worden sein. Das Lernen akzeptiert höchstens zwei Minuten Versatz beim Wertepaar am Ende. Die gesonderte Altersgrenze von 30 Minuten ändert die üblichen Sensorwarnungen nicht.
- Ein Neustart bei offenem Fenster, ein Wechsel der Zuluft, aktive Geräte und unzuverlässige Messwerte schließen Vorgänge aus. SL vergleicht dieselben Sensoren und Fenster bei ähnlicher Ausgangstemperatur (±3 °C), Temperaturdifferenz (±5 °C) und Feuchtedifferenz (±2 g/m³). Bis zu 200 Vorgänge innerhalb eines Jahres werden je Raum berücksichtigt. Nach einem Sensorwechsel werden passende Werte separat ausgewählt. Bei Rückkehr zur alten Konfiguration können frühere Werte wieder passen.
- Mindestens fünf Beobachtungen und mindestens drei Viertel der benötigten Werte müssen innerhalb von ±35 % des jeweiligen Medians liegen. Bei kälterer Zuluft braucht SL auch belastbare Erfahrungswerte zur Abkühlung. Bei CO₂-Bedarf, Kühlung, Feuchtespitzen, unerreichbarem Ziel oder zu wenig Temperaturreserve bleibt die Minutenangabe aus.
- Die Zeitspanne beruht auf zwei getrennten exponentiellen Modellen. Die Feuchtewerte werden auf die Ausgangstemperatur bezogen. Wind, Öffnungsweite, Heizung, Feuchtespeicherung und Messort begrenzen die Aussagekraft. Die Spanne beschreibt Erfahrungswerte und ist keine garantierte Dauer.

Alle Lernschwellen sind vorläufige Annahmen der Integration. [Quellen](Sources.md) · [Formeln und vollständige Kriterien auf Englisch](Learning.md)
