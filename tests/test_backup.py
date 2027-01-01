"""Configuration compatibility and local file invariants."""

import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from custom_components.air_advisor import backup
from custom_components.air_advisor.validation import MAX_MEMBERS, MAX_ROOMS, MAX_SOURCES


class BackupTests(unittest.TestCase):
    def setUp(self):
        self.hass = SimpleNamespace(states={}, data={})
        registry = patch("homeassistant.helpers.entity_registry.async_get")
        self.registry = registry.start().return_value
        self.addCleanup(registry.stop)
        self.registry.async_get.return_value = None
        self.room = {
            "room": "Study",
            "profile": "living",
            "temperature": "sensor.study_t",
            "humidity": "sensor.study_h",
            "sources": [
                {"name": "North", "ref": "north", "keep_name": True},
                {
                    "name": "Adjacent",
                    "temperature": "sensor.adjacent_t",
                    "humidity": "sensor.adjacent_h",
                    "uid": "legacy_2",
                },
            ],
        }
        self.station = {
            "temperature": "sensor.t",
            "humidity": "sensor.h",
            "tag": "North",
            "weight": 1,
        }
        self.ref = {
            "room": "Weather",
            "profile": "reference",
            "members": [self.station],
            "method": "mean",
            "rid": "north",
            "sources": [],
        }
        self.payload = {
            "format": "air_advisor/1",
            "rooms": [self.ref, self.room],
            "defaults": {},
        }

    def test_roundtrip(self):
        before = deepcopy(self.payload)
        backup.validate(self.hass, self.payload)
        self.assertEqual(self.payload, before)
        self.room["sources"][1].pop("uid")
        backup.validate(self.hass, self.payload)
        self.assertNotIn("uid", self.room["sources"][1])

    def test_schema(self):
        for target, k, v in [
            (self.payload, "format", "air_advisor/2"),
            (self.payload, "extra", False),
            (self.payload, "defaults", {"_global": {"learn": "false"}}),
            (self.payload, "rooms", [self.room] * (MAX_ROOMS + 1)),
            (self.room, "sources", self.room["sources"] * MAX_SOURCES),
            (self.room, "humidity", "switch.one"),
            (self.room, "temperature", "light.one"),
            (self.room, "inherit", "age"),
            (self.room, "hysteresis", "false"),
            (self.room, "vent_learn", True),
            (self.room, "protect", "false"),
            (self.room, "positive", True),
            (self.room, "windows", ["sensor.window"]),
            (self.room, "ignore", [False]),
            (self.room, "room", "r" * 256),
            (self.ref, "members", [self.station] * (MAX_MEMBERS + 1)),
            (self.station, "weight", True),
            (self.station, "unknown", 1),
            (self.room["sources"][0], "uid", 1),
            (self.room["sources"][0], "uid", "legacy_2"),
            (self.room["sources"][0], "ref", "missing"),
            (self.room["sources"][0], "keep_name", "false"),
            (self.room["sources"][1], "uid", ""),
            (self.room["sources"][1], "second_h", "sensor.test"),
        ]:
            with (
                self.subTest(key=k),
                patch.dict(target, {k: v}),
                self.assertRaises(ValueError),
            ):
                backup.validate(self.hass, self.payload)

    def test_measurement_type_and_recursion(self):
        self.hass.states["sensor.study_t"] = SimpleNamespace(
            state="20", attributes={"unit_of_measurement": "%"}
        )
        with self.assertRaises(ValueError):
            backup.validate(self.hass, self.payload)
        self.hass.states.clear()
        self.registry.async_get.return_value = SimpleNamespace(platform="air_advisor")
        with self.assertRaises(ValueError):
            backup.validate(self.hass, self.payload)

    def test_local_files(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp) / "backups"
            name = backup.save(root, self.payload)
            self.assertEqual(root.stat().st_mode & 0o777, 0o700)
            self.assertEqual((root / name).stat().st_mode & 0o777, 0o600)
            self.assertEqual(backup.read(root, name), self.payload)
            (root / "AA_link.json").symlink_to(root / name)
            self.assertEqual(backup.files(root), [name])
            with self.assertRaises(OSError):
                backup.read(root, "AA_link.json")
            with self.assertRaises(ValueError):
                backup.read(root, "bad.json")
            (root / name).write_text('{"same":0,"same":1}')
            with self.assertRaises(ValueError):
                backup.read(root, name)
            with (root / name).open("wb") as stream:
                stream.truncate(backup.LIMIT + 1)
            with self.assertRaises(ValueError):
                backup.read(root, name)
            with patch("os.replace", side_effect=OSError), self.assertRaises(OSError):
                backup.save(root, self.payload)
            self.assertEqual(len(list(root.iterdir())), 2)
