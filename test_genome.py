"""
Проверки генома A58. Запуск (pytest не нужен):
    python -m unittest -v
"""

import random
import unittest

from a58 import a58_genome, new_state, step
from genome import Param, mutate, with_params
from run import BASELINE_YEARS, GAIN, by_sensors, calibrate, life, never, place_over, yearly


class GenomeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.genome = calibrate(a58_genome())

    def test_genes_cannot_be_changed(self):
        gene = self.genome.gene("G5")
        with self.assertRaises(TypeError):
            gene.params["temperature"] = Param(60, 60, 90, "°C", "chosen")
        with self.assertRaises(AttributeError):
            gene.id = "X"

    def test_fate_does_not_change_genome(self):
        before = self.genome.fingerprint()
        life(self.genome, yearly)
        life(self.genome, by_sensors)
        self.assertEqual(self.genome.fingerprint(), before)

    def test_calibration_hits_targets(self):
        self.assertAlmostEqual(life(self.genome, never)["years"], BASELINE_YEARS, delta=0.2)
        self.assertAlmostEqual(life(self.genome, yearly)["years"], BASELINE_YEARS * GAIN, delta=0.2)

    def test_calibration_returns_new_genome(self):
        raw = a58_genome()
        self.assertNotEqual(raw.value("G3", "growth"), self.genome.value("G3", "growth"))
        self.assertEqual(raw.value("G3", "growth"), 0.06)   # исходный не тронут

    def test_lost_stones_never_come_back(self):
        state = new_state(self.genome, random.Random(3))
        previous = 0.0
        for month in range(12 * 30):
            step(self.genome, state, heat=(month % 6 == 0))
            self.assertGreaterEqual(state.mean_stones, previous)
            previous = state.mean_stones

    def test_heating_closes_cracks(self):
        state = new_state(self.genome, random.Random(4))
        for _ in range(60):
            step(self.genome, state, heat=False)
        before = state.mean_cracks
        step(self.genome, state, heat=True)
        self.assertLess(state.mean_cracks, before)

    def test_sensor_fate_heats_only_inside_window(self):
        state = new_state(self.genome, random.Random(5))
        window = self.genome.value("G7", "window_start") * self.genome.value("G4", "crack_threshold")
        for _ in range(12 * 20):
            heat = by_sensors(self.genome, state)
            if heat:
                self.assertGreaterEqual(max(state.cracks), window)
            step(self.genome, state, heat)

    def test_same_seed_same_fate(self):
        self.assertEqual(life(self.genome, by_sensors, seed=9), life(self.genome, by_sensors, seed=9))

    def test_place_over_fifty_years_counts_layers(self):
        over = place_over(self.genome, never)
        self.assertEqual(over["heatings"], 0)
        self.assertEqual(over["resurfacings"], len(over["end_years"]))
        self.assertTrue(all(0 < year <= 50 for year in over["end_years"]))

    def test_mutation_stays_in_bounds_and_keeps_blindness(self):
        child = mutate(self.genome, "child", random.Random(1), strength=0.5)
        self.assertEqual(child.parent_id, self.genome.object_id)
        self.assertEqual(child.blindness, self.genome.blindness)
        self.assertNotEqual(child.fingerprint(), self.genome.fingerprint())
        for gene in child.genes:
            for p in gene.params.values():
                self.assertTrue(p.low <= p.value <= p.high)

    def test_with_params_keeps_original(self):
        changed = with_params(self.genome, "G5", efficiency=0.9)
        self.assertEqual(changed.value("G5", "efficiency"), 0.9)
        self.assertNotEqual(self.genome.value("G5", "efficiency"), 0.9)


if __name__ == "__main__":
    unittest.main()
