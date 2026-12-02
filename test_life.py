"""
Проверки базы генов и модели жизни A58. Запуск (pytest не нужен):
    python -m unittest -v
"""

import unittest

import numpy as np

from genes_db import SOURCES, all_genes, summary, value as g
from life import (
    ageing_ratio, by_sensors, healed_share, live, never, new_layer, step, steel_ratio,
    temperature_factor, yearly,
)
from run import calibrate


class GeneBaseTests(unittest.TestCase):
    def test_every_known_gene_has_a_source(self):
        for gene in all_genes():
            if gene["status"] in ("data", "norm"):
                self.assertTrue(gene["source"] in SOURCES, gene["id"])
                self.assertIsNotNone(gene["value"], gene["id"])

    def test_unknown_genes_have_no_value(self):
        for gene in all_genes():
            if gene["status"] == "unknown":
                self.assertIsNone(gene["value"], gene["id"])

    def test_gene_ids_are_unique(self):
        ids = [gene["id"] for gene in all_genes()]
        self.assertEqual(len(ids), len(set(ids)))

    def test_size_and_model_share(self):
        s = summary()
        self.assertGreater(s["total"], 150)
        self.assertGreater(s["by_status"]["data"], 100)

    def test_real_numbers_from_the_thesis(self):
        self.assertEqual(g("4.11"), 4)          # сталь на дороге
        self.assertEqual(g("6.6"), 400)         # длина участка
        self.assertEqual(g("4F.2"), 23.6)       # Cantabro керны со сталью


class DerivedNumbersTests(unittest.TestCase):
    def test_ageing_ratio_from_fatigue_lines(self):
        self.assertAlmostEqual(ageing_ratio(), 5848.1 / 2036.3, places=6)

    def test_steel_ratio_from_cantabro(self):
        self.assertAlmostEqual(steel_ratio(0, 0), 1.0)
        self.assertAlmostEqual(steel_ratio(4, 0), 34.7 / 23.6, places=6)
        self.assertAlmostEqual(steel_ratio(4, 5), 37.7 / 27.5, places=6)
        self.assertAlmostEqual(steel_ratio(8, 0), 14.84 / 8.01, places=6)

    def test_healing_zones(self):
        d = np.array([0.10, 0.30, 0.46, 0.76, 0.95])
        share = healed_share(d)
        self.assertEqual(share[0], 0.0)                 # зона 1: лечит себя сам
        self.assertEqual(share[1], 1.0)                 # зона 2: полностью
        self.assertAlmostEqual(share[2], 1.0, places=9)
        late = 0.448 / (305520 / 335336)
        self.assertAlmostEqual(share[3], late, places=6)  # зона 3: частично
        self.assertAlmostEqual(share[4], late, places=6)

    def test_temperature_optimum(self):
        self.assertEqual(temperature_factor(85), 1.0)
        self.assertLess(temperature_factor(70), 1.0)
        self.assertLess(temperature_factor(100), 1.0)


class LifeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rates = calibrate()

    def test_calibration_matches_rijkswaterstaat(self):
        self.assertAlmostEqual(live("right", 0, self.rates["right"], never)["years"], 11, delta=0.5)
        self.assertAlmostEqual(live("left", 0, self.rates["left"], never)["years"], 17, delta=0.5)

    def test_right_lane_dies_first(self):
        self.assertGreater(self.rates["right"], self.rates["left"])

    def test_stones_never_come_back(self):
        layer = new_layer("right", 4, self.rates["right"], seed=3)
        previous = 0.0
        for month in range(12 * 30):
            step(layer, heat=(month % 6 == 0))
            self.assertGreaterEqual(layer.stones.mean(), previous)
            previous = layer.stones.mean()

    def test_heating_does_not_heal_ageing(self):
        layer = new_layer("right", 4, self.rates["right"], seed=4)
        for _ in range(12 * 8):
            step(layer, heat=False)
        aged_before = layer.aged.copy()
        step(layer, heat=True)
        self.assertTrue(np.all(layer.aged >= aged_before))

    def test_heating_helps_but_moderately(self):
        base = live("right", 4, self.rates["right"], never)["years"]
        heated = live("right", 4, self.rates["right"], yearly)["years"]
        self.assertGreater(heated, base)
        self.assertLess(heated, base * 3)

    def test_sensor_rule_waits_for_zone_two(self):
        layer = new_layer("right", 4, self.rates["right"], seed=5)
        for _ in range(12 * 20):
            heat = by_sensors(layer)
            if heat:
                self.assertGreaterEqual(layer.total.mean(), 1 - g("11H.5") / 100)
            if not step(layer, heat):
                break

    def test_same_seed_same_result(self):
        a = live("left", 4, self.rates["left"], by_sensors, seed=7)
        b = live("left", 4, self.rates["left"], by_sensors, seed=7)
        self.assertEqual(a["years"], b["years"])


if __name__ == "__main__":
    unittest.main()
