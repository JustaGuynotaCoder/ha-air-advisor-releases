"""Known curves with delayed reports, exclusions and independent estimates."""

import json
import unittest
from math import exp

from custom_components.lueften.advisor import dew, surface80
from custom_components.lueften.engine import saturation
from custom_components.lueften.learning import Observer, equivalent, stable


class SurfaceTests(unittest.TestCase):
    def test_examples(self):
        self.assertAlmostEqual(surface80(21, 55), 15.036, 3)
        self.assertEqual(dew(21, 55), 11.61)
        for temp in (-20, 0, 20, 45):
            self.assertAlmostEqual(surface80(temp, 80), temp)
            for humidity in (15, 50, 80, 100):
                limit = surface80(temp, humidity)
                self.assertGreater(limit, dew(temp, humidity))
                self.assertGreater(surface80(temp, 100), temp)

    def test_invalid(self):
        for r in (0, -1, 101, 0.001, float("nan")):
            self.assertIsNone(surface80(21, r))


class LearningTests(unittest.TestCase):
    def setUp(self):
        self.o = Observer()
        self.store = {}
        self.c = {"windows": ["A"], "rh_target": 55, "t_min": 18, "duration_max": 20, "drop": 3}
        self.d = {
            "temperature": 21,
            "absolute": saturation(21) * 0.65,
            "source_temperature": 6,
            "source_absolute": equivalent(5, 21, 6),
            "status": "short",
        }
        self.time = 2000
        self.step()

    def step(
        self,
        dt=0,
        opened=False,
        block=None,
        stamps=None,
        source="north",
        windows=None,
        **extra,
    ):
        now = self.time + dt
        return self.o.update(
            self.store,
            self.c,
            self.d | extra | {"opened": opened},
            now,
            [source],
            windows or (["A"] if opened else []),
            stamps or [now, now],
            block,
        )

    def cycle(self, delayed=False, temp=True):
        self.step(1, True)
        duration = 6
        a = 5 + (self.d["absolute"] - 5) * exp(-duration / 18)
        t = 6 + 15 * exp(-duration / 90) if temp else 21
        end = {"temperature": t, "absolute": equivalent(a, 21, t)}
        if delayed:
            self.step(361, stamps=[self.time, self.time])
            self.step(421, **end)
        else:
            self.step(361, **end)
        self.step(661, **end)
        self.time += 3600
        return self.step()

    def test_five_cycles(self):
        for _ in range(4):
            self.assertNotIn("range", self.cycle())
        result = self.cycle(True)
        self.assertEqual(result["range"], [5, 6])
        self.assertEqual(result["loss"], [0.8, 1.0])
        self.o = Observer()
        self.store = json.loads(json.dumps(self.store))
        self.assertEqual(self.step(), result)
        self.assertNotIn("range", self.step(source="west"))
        self.assertNotIn("range", self.step(block="quality"))
        for cond in [
            {"status": "no"},
            {"co2_high": True},
            {"cooling_now": True},
            {"close": True},
            {"opened": True},
        ]:
            self.assertNotIn("range", self.step(**cond))

    def test_no_temperature_support(self):
        for _ in range(5):
            r = self.cycle(temp=False)
        self.assertEqual((r["h"], r["t"], r["state"]), (5, 0, "cooling"))
        self.assertNotIn("range", r)

    def test_limits(self):
        for _ in range(5):
            self.cycle()
        self.c.update(t_min=20.5)
        self.assertNotIn("range", self.step())
        self.c.update(t_min=18, duration_max=4)
        self.assertNotIn("range", self.step())

    def test_exclusions(self):
        for why, kw in [
            ("source", {"source": "west"}),
            ("changed", {"windows": ["A", "B"]}),
            ("quality", {"block": "quality"}),
            ("disturbed", {"absolute": 14}),
            ("device", {"block": "device"}),
        ]:
            self.step(1, True)
            self.step(200, True, **kw)
            self.step(361)
            self.assertEqual(self.store["last"]["reason"], why)
            self.assertNotIn("events", self.store)
            self.time += 3600

    def test_multiple_windows(self):
        self.c["windows"] = ["A", "B"]
        for _ in range(5):
            r = self.cycle()
        self.assertEqual(r["pattern"], ["A"])
        self.store["events"].append(self.store["events"][0] | {"windows": ["B"]})
        self.assertEqual(self.step()["state"], "combination")

    def test_restart_unknown_opening(self):
        self.o = Observer()
        self.step(1, True)
        self.step(361)
        self.assertEqual(self.store["last"]["reason"], "partial")
        self.assertNotIn("events", self.store)

    def test_no_reports(self):
        self.step(1, True)
        for dt in (361, 661):
            self.step(dt, stamps=[self.time + dt, self.time])
        self.assertEqual(self.store["last"]["reason"], "reports")

    def test_inference(self):
        self.c.update(windows=[], infer=True)
        self.step()
        self.step(300, absolute=9, block="device")
        self.step(360, absolute=9)
        self.assertNotIn("suspected", self.store)
        self.step(420)
        self.step(600, absolute=9)
        self.step(680)
        self.step(900, absolute=9)
        self.assertEqual(self.store["suspected_count"], 1)
        self.assertNotIn("events", self.store)

    def test_inference_source_change(self):
        self.c.update(windows=[], infer=True)
        self.step()
        self.step(300, absolute=9, source="south")
        self.assertNotIn("suspected", self.store)

    def test_outliers(self):
        self.assertEqual(stable([10] * 5 + [100]), [10] * 5)
        self.assertFalse(stable([3, 5, 20, 40, 42]))
