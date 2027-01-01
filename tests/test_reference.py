"""Outdoor measurement age and station selection in a local HA environment."""

import unittest
from datetime import UTC, datetime
from types import SimpleNamespace

from custom_components.air_advisor.reference import calculate
from custom_components.air_advisor.settings import BASE


class ReferenceTests(unittest.TestCase):
    def setUp(self):
        self.now = 1800000000
        self.states = {}
        self.hass = SimpleNamespace(states=self.states, data={})
        self.config = {
            **BASE,
            "room": "Outside",
            "method": "mean",
            "rid": "example",
            "members": [
                {"temperature": "sensor.single", "weight": 1},
                {"temperature": "sensor.paired", "humidity": "sensor.rh", "weight": 1},
            ],
        }
        self.reading("single", 6, 1)
        self.reading("paired", 4, 201)
        self.reading("rh", 90, 201)

    def reading(self, key, value, minutes):
        self.states["sensor." + key] = SimpleNamespace(
            state=str(value),
            attributes={},
            last_reported=datetime.fromtimestamp(self.now - minutes * 60, UTC),
        )

    def result(self, **options):
        return calculate(self.hass, self.config | options, self.now, record=False)

    def test_group_gap_is_not_a_station_fault(self):
        result = self.result()
        self.assertEqual(result["group_gap"], 200)
        self.assertEqual(result["quality"], "ok")
        self.assertEqual(result["issues"], [])
        self.assertEqual(result["temperature"], 5)
        self.assertIsNotNone(result["absolute"])

    def test_strict_still_blocks(self):
        result = self.result(strict=True)
        self.assertEqual(result["quality"], "error")
        self.assertTrue(result["group_blocked"])
        self.assertIsNone(result["absolute"])

    def test_pair_gap_does_not_blame_unpaired_station(self):
        self.reading("paired", 4, 1)
        result = self.result()
        self.assertEqual(result["details"]["sensor.rh"]["skew"], 200)
        self.assertNotIn("skew", result["details"]["sensor.single"])
        self.assertEqual(result["quality"], "limited")

    def test_invalid_humidity_is_never_used(self):
        for minutes in (720, 1440):
            self.reading("rh", 90, minutes)
            result = self.result()
            self.assertEqual(result["quality"], "error")
            self.assertFalse(result["used_humidity"])
            self.assertIsNone(result["absolute"])
            self.assertEqual(result["temperature"], 5)

    def test_temperature_reserve(self):
        result = self.result(method="paired_mean")
        self.assertEqual(result["used_temperature"], ["sensor.paired"])
        self.assertIsNone(result["group_gap"])
        self.assertEqual(result["temperature"], 4)

    def test_only_valid_pairs_report_dew_point(self):
        result = self.result()
        single, paired = result["stations"]
        self.assertNotIn("dew", single)
        self.assertAlmostEqual(paired["dew"], 2.51, delta=0.05)
        self.assertEqual(result["temperature"], 5)
        self.assertEqual(result["used_humidity"], ["sensor.rh"])
        self.reading("rh", 90, 800)
        self.assertNotIn("dew", self.result()["stations"][1])

    def test_unusable_readings_and_recovery(self):
        for unit in (0, 123, "", "°C", [], {}):
            self.states["sensor.rh"].attributes = {"unit_of_measurement": unit}
            result = self.result()
            self.assertEqual(result["quality"], "error")
            self.assertEqual(result["details"]["sensor.rh"]["issue"], "missing")
            self.assertIsNone(result["absolute"])
        for value in ("nan", "inf", "-inf", "-10", "101", "unavailable", ""):
            self.reading("rh", value, 1)
            self.assertIsNone(self.result()["relative"])
        self.reading("rh", 80, 1)
        self.assertIsNotNone(self.result()["absolute"])

    def test_remaining_pair(self):
        self.config["members"][0]["humidity"] = "sensor.other"
        self.reading("other", 70, 1)
        self.states["sensor.rh"].attributes = {"unit_of_measurement": 3}
        self.assertEqual(self.result()["used_humidity"], ["sensor.other"])
        self.reading("rh", 90, 900)
        result = self.result(method="primary")
        self.assertEqual(result["quality"], "limited")
        self.assertEqual(result["used_humidity"], ["sensor.other"])
        self.assertIsNotNone(result["absolute"])

    def test_bad_report_time(self):
        self.states["sensor.rh"].last_reported = "recent"
        self.assertIsNone(self.result()["absolute"])

    def test_new_report_same_value(self):
        self.reading("rh", 80, 800)
        self.assertIsNone(self.result()["relative"])
        self.reading("rh", 80, 1)
        self.assertIsNotNone(self.result()["relative"])

    def test_temperature_only(self):
        result = self.result(members=self.config["members"][:1])
        self.assertEqual(result["temperature"], 6)
        self.assertIsNone(result["absolute"])
        self.assertIsNone(result["relative"])
