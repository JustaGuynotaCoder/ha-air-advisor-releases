# Sources and assumptions

[English explanation](Learning.md) · [Deutsche Erläuterung](Lernen.md)

- [WMO training material, humidity, slide 13](https://etrp.wmo.int/pluginfile.php/97653/mod_folder/content/0/Training%20Material/5_1_Humidity%20Part%201%20Introduction.pdf#page=13). Magnus approximation over liquid water, with 6.112 hPa, 17.62 and 243.12 °C. The inverse gives a temperature for a chosen pressure. At subzero temperatures this is a water reference, not a frost point.
- [German Environment Agency, mould guide, p. 25](https://www.umweltbundesamt.de/system/files/medien/4031/publikationen/240513_uba_fb_schimmelleitfaden_0.pdf#page=25). Persistent surface humidity around 70–80% can be relevant. Time and material matter. The card uses 80% for comparison.
- [German Environment Agency, indoor CO₂ guidance](https://www.umweltbundesamt.de/system/files/medien/4031/bilder/dateien/hygienische_leitwerte_0.pdf). The guidance distinguishes below 1,000 ppm, 1,000–2,000 ppm and above 2,000 ppm. The configurable 1,200 ppm threshold is a project default.
- [NIST, tracer gas decay](https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir7478.pdf#page=10) and [DTU, moisture buffering](https://orbit.dtu.dk/files/2415500/byg-r126.pdf). The exponential approach describes idealised mixing. Water vapour and temperature also respond to materials and heat sources. The fitted time constants describe observed responses.
- [Fresh Air Advisor 0.8.1](https://github.com/michalpospiech/ha-fresh-air-advisor/tree/0.8.1) provided a comparison for separate cooling and moisture learning, post-close sampling and inference without contacts. Stoßlüften uses its own observation selection, robust ranges and decision rules.

Room targets, source differences, hysteresis, appliance filters, fireplace lockouts and all learning thresholds are product choices. They are not building standards.
