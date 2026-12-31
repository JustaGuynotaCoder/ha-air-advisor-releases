"""Local, read-only discovery for the interactive room setup."""

import math
import re
import unicodedata
from collections import defaultdict
from dataclasses import dataclass, field

from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from . import DOMAIN, entries


# Area matching uses full words. Keep e.g. 'Schlafzimmer' distinct from 'Schlafzimmer 2'.
def norm(value):
    text = (
        unicodedata.normalize("NFKD", str(value or "").casefold())
        .encode("ascii", "ignore")
        .decode()
    )
    text = re.sub(r"(?<=[a-z])(?=[0-9])|(?<=[0-9])(?=[a-z])", " ", text)
    return " ".join(re.findall("[a-z0-9]+", text))


def variants(value):
    raw = norm(value)
    return {raw, raw.replace("ue", "u").replace("oe", "o").replace("ae", "a")} - {""}


def outdoor(text):
    return bool(
        re.search(
            r"\b(aussen\w*|outdoor\w*|outside|exterior|draussen|garten|garden|wetterstation)\b",
            norm(text),
        )
    )


BAD = re.compile(
    r"\b(taupunkt|dewpoint|dew point|gefuhlt\w*|feels like|apparent|heat index|boden\w*|soil|wasser\w*|water|boiler|vorlauf\w*|rucklauf\w*|return|soll\w*|target|setpoint|offset|cpu|battery|batterie|prozessor|chip|device temperature|geratetemperatur|kalibrierung|calibration|prognose|forecast|trend|statistik|minimum|maximum|min|max|differenz|delta|heizkorper\w*|thermostat\w*|trv\w*|ventil\w*|zuluft\w*|temperaturanstieg|trocknungsvorteil|absolute|absolut\w*|abs|akku)\b"
)
TEMP = re.compile(
    r"\b(temperatur|temperature|temp|raumtemperatur|lufttemperatur|air temperature)\b"
)
HUM = re.compile(
    r"\b(luftfeuchtigkeit|luftfeuchte|humidity|feuchtigkeit|feuchte|rh|rf|hum)\b"
)


def sensor_kind(state):
    unit = state.attributes.get("unit_of_measurement")
    dc = state.attributes.get("device_class")
    txt = norm(state.entity_id + " " + state.name)
    if unit in ("g/m³", "g/m3"):
        return "absolute"
    if unit in ("°C", "°F") and dc in (None, "temperature"):
        return "temperature"
    if unit == "%" and (dc == "humidity" or (not dc and HUM.search(txt))):
        return "humidity"
    if not unit:
        if dc in ("temperature", "humidity"):
            return str(dc)
        if not dc and TEMP.search(txt):
            return "temperature"
        if not dc and HUM.search(txt):
            return "humidity"
    return None


def usable(state, kind):
    if not state:
        return False
    try:
        v = float(state.state)
    except (ValueError, TypeError):
        return False
    unit = state.attributes.get("unit_of_measurement")
    if not math.isfinite(v):
        return False
    if kind == "temperature":
        if unit == "°F":
            v = (v - 32) / 1.8
        return unit in ("°C", "°F", None) and -40 <= v <= 60
    if kind == "humidity":
        return unit in ("%", None) and 0 < v <= 100
    return unit in ("g/m3", "g/m³", None) and 0 <= v <= 130


def shape(eid):
    text = norm(eid.split(".", 1)[-1])
    return " ".join(TEMP.sub("", HUM.sub("", text)).split())


@dataclass
class Proposal:
    name: str
    area: str | None = None
    sensors: dict = field(default_factory=dict)
    candidates: dict = field(default_factory=lambda: defaultdict(list))
    origin: str = "area"

    @property
    def ready(self):
        return bool(self.sensors.get("temperature") and self.sensors.get("humidity"))


def suggest(row, preferred, devices):
    # A configured HA area sensor wins. An unavailable explicit choice is not
    # silently replaced by the first alternative.
    for kind in ("temperature", "humidity"):
        ids = row.candidates[kind]
        if preferred.get(kind):
            if preferred[kind] in ids:
                row.sensors[kind] = preferred[kind]
        elif len(ids) == 1:
            row.sensors[kind] = ids[0]
    if row.ready:
        return
    if any(v and k not in row.sensors for k, v in preferred.items()):
        return
    temps = (
        [row.sensors["temperature"]]
        if "temperature" in row.sensors
        else row.candidates["temperature"]
    )
    hums = (
        [row.sensors["humidity"]]
        if "humidity" in row.sensors
        else row.candidates["humidity"]
    )
    for key in (lambda eid: devices.get(eid), shape):
        pairs = [(t, h) for t in temps for h in hums if key(t) and key(t) == key(h)]
        if len(pairs) == 1:
            t, h = pairs[0]
            row.sensors.update(temperature=t, humidity=h)
            return
        if pairs:
            return


def scan(hass):
    areas = list(ar.async_get(hass).async_list_areas())
    entities = er.async_get(hass)
    registry = dr.async_get(hass)
    rows = {a.id: Proposal(a.name, a.id) for a in areas}
    labels = {
        a.id: set().union(*(variants(n) for n in (a.name, *a.aliases))) for a in areas
    }
    prefs = {
        a.id: {"temperature": a.temperature_entity_id, "humidity": a.humidity_entity_id}
        for a in areas
    }
    pinned = defaultdict(list)
    for aid, settings in prefs.items():
        for eid in settings.values():
            if eid:
                pinned[eid].append(aid)
    devices = {}
    loose = defaultdict(list)
    outside = Proposal(
        "Außenluft" if hass.config.language.startswith("de") else "Outdoor air"
    )
    for state in hass.states.async_all("sensor"):
        eid = state.entity_id
        entity = entities.async_get(eid)
        if state.attributes.get("air_advisor") or (
            entity
            and (
                entity.platform == DOMAIN
                or entity.disabled_by
                or entity.hidden_by
                or entity.entity_category
            )
        ):
            continue
        dev = (
            registry.async_get(entity.device_id)
            if entity and entity.device_id
            else None
        )
        if dev and dev.disabled_by:
            continue
        if dev:
            devices[eid] = dev.id
        assigned = (entity.area_id if entity else None) or (
            dev.area_id if dev else None
        )
        kind = sensor_kind(state)
        if not kind or not usable(state, kind):
            continue
        parts = [eid[7:], state.name]
        if dev:
            parts.extend((dev.name_by_user, dev.name))
        names = [v for part in parts if part for v in variants(part)]
        text = " ".join(names)
        if kind == "absolute":
            if outdoor(text) and not re.search(
                r"\b(zuluft|differenz|delta|trend)\b", text
            ):
                outside.candidates[kind].append(eid)
            continue
        if BAD.search(text) and not pinned.get(eid):
            continue
        if outdoor(text) or (assigned in rows and outdoor(rows[assigned].name)):
            outside.candidates[kind].append(eid)
        targets = pinned.get(eid) or ([assigned] if assigned else [])
        if not targets:
            matches = [
                (len(label), aid)
                for aid, aliases in labels.items()
                for label in aliases
                if any(
                    re.search(r"(?:^| )" + re.escape(label) + r"(?! [0-9])(?: |$)", n)
                    for n in names
                )
            ]
            if matches:
                best = max(x[0] for x in matches)
                targets = {aid for size, aid in matches if size == best}
                if len(targets) > 1:
                    continue
            elif not outdoor(text) and shape(eid):
                loose[shape(eid)].append((kind, eid))
        for aid in targets:
            if aid in rows:
                rows[aid].candidates[kind].append(eid)
    for aid, row in rows.items():
        suggest(row, prefs[aid], devices)
    # Also offer uniquely named matching pairs when no HA area exists.
    for name, pairs in loose.items():
        title = re.sub(r"\b(klima|climate|sensor|relative)\b", "", name).strip()
        if not title or not re.search("[a-z]", title):
            continue
        title = " ".join(title.title().split())
        words = title.split()
        mid = len(words) // 2
        if words[:mid] == words[mid:]:
            title = " ".join(words[:mid])
        row = Proposal(title, origin="name")
        for kind, eid in pairs:
            row.candidates[kind].append(eid)
        if len(row.candidates["temperature"]) == len(row.candidates["humidity"]) == 1:
            suggest(row, {}, devices)
            if not any(norm(r.name) == norm(row.name) for r in rows.values()):
                rows["pair:" + name] = row
    configured = [e.options or e.data for e in entries(hass)]
    hidden = {key for c in configured for key in c.get("hidden_rooms", [])}
    found = {}
    for key, row in sorted(
        rows.items(), key=lambda item: (not item[1].ready, item[1].name.casefold())
    ):
        if any(
            (row.area and row.area == c.get("area_id"))
            or norm(row.name) == norm(c["room"])
            or (row.ready and all(c.get(k) == v for k, v in row.sensors.items()))
            for c in configured
        ):
            continue
        if key not in hidden:
            found[key] = row
    suggest(outside, {}, devices)
    if (
        not outside.candidates["humidity"]
        and len(outside.candidates["absolute"]) == 1
        and len(outside.candidates["temperature"]) == 1
    ):
        outside.sensors["absolute"] = outside.candidates["absolute"][0]
    return found, outside
