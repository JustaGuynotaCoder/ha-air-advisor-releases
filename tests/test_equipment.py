"""Contracts for automation inputs and room-specific observation filters."""

import unittest
from types import SimpleNamespace

from custom_components.lueften.advisor import Advice
from custom_components.lueften.equipment import (
    demand,
    device_context,
    humidity_pair,
    priority,
    source_key,
    valid_pair,
    validate_device,
)


class DeviceTest(unittest.TestCase):
    def setUp(self):
        self.hass = SimpleNamespace(states={})
        self.cfg = {
            "demand_id": "a",
            "demand_start": 64,
            "demand_stop": 56,
            "humidity": "sensor.rh",
        }

    def put(self, eid, state, **attrs):
        self.hass.states[eid] = SimpleNamespace(
            domain=eid.split(".")[0], state=str(state), attributes=attrs
        )

    def test_native_boundaries_and_new_room(self):
        store = {}
        for rh, expected in [
            (59, None),
            (64, True),
            (58, True),
            (None, None),
            (60, True),
            (56, False),
            (59, False),
            (65, True),
        ]:
            data = {"relative": rh, "details": {}, "issues": []}
            self.assertIs(demand(self.hass, self.cfg, data, store), expected)
        data["relative"] = 60
        self.assertIsNone(
            demand(self.hass, dict(self.cfg, demand_id="new"), data, store)
        )
        data["details"] = {"sensor.rh": {"issue": "old"}}
        self.assertIsNone(demand(self.hass, self.cfg, data, store))
        self.assertTrue(store["humidity_demand"]["on"])

    def test_external_pair_or_both_local(self):
        cfg = dict(self.cfg, start_sensor="number.h", stop_sensor="number.l")
        self.put("number.l", 51, unit_of_measurement="%")
        for value, unit in [
            (71, "%"),
            (51, "%"),
            (60, "W"),
            (50, "%"),
            ("unknown", "%"),
            ("nan", "%"),
        ]:
            self.put("number.h", value, unit_of_measurement=unit)
            self.assertEqual(humidity_pair(self.hass, cfg), (64, 56, True))
        self.put("number.h", 63, unit_of_measurement="%")
        self.assertEqual(humidity_pair(self.hass, cfg), (63, 51, False))
        self.put("number.l", 51, unit_of_measurement="%", restored=True)
        self.assertEqual(humidity_pair(self.hass, cfg), (64, 56, True))

    def test_config(self):
        self.assertTrue(valid_pair(70, 40))
        for x, y in [(60, 39), (71, 41), (62, 62), (61, 62), (None, 52)]:
            self.assertFalse(valid_pair(x, y))
        for extra in [
            {"start_sensor": "sensor.h"},
            {"need": "binary_sensor.loop"},
            {"location_value": "House"},
            {"fan_watts": 0},
        ]:
            with self.assertRaises(ValueError):
                validate_device(self.cfg | extra)

    def test_dryer_location_and_activity(self):
        cfg = {
            "dryer": "switch.unit",
            "location": "select.place",
            "location_value": "A",
            "dryer_activity": "sensor.w",
            "dryer_watts": 10,
        }
        self.put("switch.unit", "on")
        self.assertIsNone(device_context(self.hass, cfg)[1]["dryer"])
        for place, expected in [
            ("B", "away"),
            ("unknown", None),
            ("bad", None),
            ("A", None),
        ]:
            self.put("select.place", place, options=["A", "B"])
            self.assertEqual(device_context(self.hass, cfg)[1]["dryer"], expected)
        for value, unit, expected in [
            (9, "W", False),
            (10, "W", True),
            (0, "kW", None),
            ("nan", "W", None),
        ]:
            self.put("sensor.w", value, unit_of_measurement=unit)
            self.assertIs(device_context(self.hass, cfg)[1]["dryer"], expected)
        self.put("sensor.w", 0, unit_of_measurement="W", restored=True)
        self.assertIsNone(device_context(self.hass, cfg)[1]["dryer"])

    def test_timer(self):
        self.put("timer.p", "paused", remaining="0:02:30")
        self.assertEqual(
            priority(self.hass.states["timer.p"]), ("priority_paused", "0:02:30")
        )
        self.put("timer.p", "active")
        self.assertEqual(
            priority(self.hass.states["timer.p"]), ("priority_timer", "active")
        )

    def test_sources(self):
        source = {"name": "First", "temperature": "sensor.temp", "humidity": "sensor.h"}
        self.assertEqual(
            source_key(source, 0), source_key(dict(source, name="Renamed"), 1)
        )
        self.assertEqual(source_key(dict(source, uid="abc"), 1), "abc")
        self.assertEqual(source_key({"ref": "garden"}, 0), "garden")

    def test_channel_restart(self):
        advice = Advice()
        cfg = {"positive": 8, "neutral": 0, "negative": 0}
        for moment, channel, stable in [
            (0, "a", False),
            (480, "a", True),
            (481, "b", False),
            (960, "b", False),
            (961, "b", True),
        ]:
            state = {"status": "air", "reason": "dry", "decision_channel": channel}
            advice.finish(cfg, state, moment)
            self.assertEqual(state["stable"], stable)
