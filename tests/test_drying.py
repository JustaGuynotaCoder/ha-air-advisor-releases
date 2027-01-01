"""Synthetic traces for the read-only ventilation profile."""

import unittest
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

spec = spec_from_file_location(
    "drying",
    Path(__file__).resolve().parents[1] / "custom_components/air_advisor/drying.py",
)
drying = module_from_spec(spec)
spec.loader.exec_module(drying)


class DryingTests(unittest.TestCase):
    def setUp(self):
        self.stats = {}
        self.now = 0

    def tick(self, ah, rh=60, inlet=7, outdoor=6, temperature=5, learn=True):
        self.now += 60
        return drying.observe(
            self.stats, self.now, 22, rh, ah, inlet, outdoor, False, learn, temperature
        )

    def cycle(self, duration=20, **kw):
        for _ in range(20):
            self.tick(10, **kw)
        for _ in range(duration):
            current = self.tick(13, 69, **kw)
        for _ in range(3):
            done = self.tick(10.2, **kw)
        self.assertEqual(done["state"], "normal")
        return current

    def test_slow_only_after_repetition(self):
        for _ in range(5):
            self.assertIsNone(self.cycle()["typical"])
        first = self.cycle(50)
        self.assertEqual(first["typical"], 20)
        self.assertNotEqual(first["state"], "slow")
        self.assertEqual(self.cycle(55)["state"], "slow")
        self.assertIsNone(self.cycle(55, temperature=27)["typical"])
        self.assertIsNone(self.cycle(55, outdoor=14)["typical"])
        self.assertIsNone(self.cycle(55, learn=False)["typical"])

    def test_humid_summer(self):
        self.tick(13, 68, 13.8, 15, 28)
        self.assertEqual(self.tick(16, 83, 13.8, 15, 28)["state"], "limited")
        for _ in range(50):
            self.tick(14, 72, 13.8, 15, 28)
        for _ in range(3):
            d = self.tick(13.2, 68, 13.8, 15, 28)
        self.assertEqual((d["state"], d["count"]), ("normal", 1))
        self.assertEqual(d["peak"], 83)
        self.assertEqual(d["high_minutes"], 50)

    def test_gap_and_sustained_high(self):
        self.tick(10)
        self.assertEqual(self.tick(12)["state"], "rising")
        self.assertEqual(self.tick(11.5)["state"], "falling")
        self.now += 1300
        self.assertEqual(self.tick(11.5)["state"], "normal")
        for _ in range(121):
            d = self.tick(11.5, 72)
        self.assertEqual(d["state"], "high")
        self.assertEqual(d["count"], 0)
        self.assertNotEqual(self.tick(11.5, 65)["state"], "high")

    def test_no_external_sensors(self):
        self.assertEqual(
            self.cycle(inlet=None, outdoor=None, temperature=None)["state"], "elevated"
        )
        self.assertEqual(self.tick(10)["mean"], 20)
