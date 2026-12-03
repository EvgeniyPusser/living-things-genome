"""Тесты генома H-01:  python -m unittest test_house  (из папки houses/h-01)."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest

import embody
import fate
import genes_db as G
import portal_graph

HERE = os.path.dirname(os.path.abspath(__file__))
PORTAL_GRAPH_JS = os.path.normpath(os.path.join(HERE, "..", "..", "..", "git-living-things", "house-model", "graph.js"))
SEEDS = (1, 2, 3, 4, 5, 6)


def resolve(data: dict, path: str):
    """Значение по пути вида data.details.buildings.loads или data.claims[2].limits."""
    cur = data
    for part in path.split("."):
        m = re.fullmatch(r"(\w+)(?:\[(\d+)\])?", part)
        cur = cur[m.group(1)]
        if m.group(2) is not None:
            cur = cur[int(m.group(2))]
    return cur


class Genes(unittest.TestCase):
    def test_count_and_statuses(self):
        genes = G.all_genes()
        self.assertGreaterEqual(len(genes), 200)
        self.assertEqual({g["status"] for g in genes}, {"passport", "norm", "invented", "unknown"})
        self.assertEqual(len({g["id"] for g in genes}), len(genes))

    def test_every_gene_has_a_known_source_and_family(self):
        for g in G.all_genes():
            self.assertIn(g["source"], G.SOURCES, g["id"])
            self.assertIn(g["family"], G.FAMILIES, g["id"])

    def test_norms_name_the_clause(self):
        for g in G.all_genes():
            if g["status"] == "norm":
                self.assertTrue(g["where"], g["id"])

    def test_passport_genes_point_to_real_fields(self):
        with open(os.path.join(HERE, "passport_h01.json"), encoding="utf-8") as f:
            row = json.load(f)
        for g in G.all_genes():
            if g["status"] in ("passport", "unknown"):
                self.assertEqual(g["source"], "PASS", g["id"])
                value = resolve(row, g["where"])
                self.assertTrue(value, g["id"] + " → " + g["where"])

    def test_variants(self):
        self.assertGreaterEqual(G.variant_count(), 10 ** 12)


class Embodiment(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.houses = {s: embody.embody(s) for s in SEEDS}

    def test_same_seed_same_house(self):
        a = embody.embody(1)
        self.assertEqual(json.dumps(a, sort_keys=True, default=list), json.dumps(self.houses[1], sort_keys=True, default=list))

    def test_different_seeds_different_plans(self):
        plans = {json.dumps([fl["mask"] for fl in h["floors"]]) for h in self.houses.values()}
        self.assertGreater(len(plans), 3)

    def test_panels_and_sensors(self):
        for h in self.houses.values():
            self.assertEqual([p["id"] for p in h["panels"]], [f"F-{i:02d}" for i in range(1, 13)])
            ids = {s["id"] for s in h["sensors"]}
            self.assertTrue({f"M-{i:02d}" for i in range(1, 13)} <= ids)
            self.assertTrue({"R-01", "T-01"} <= ids)

    def test_stair_on_both_floors_and_rooms_open_onto_hall(self):
        for h in self.houses.values():
            g, u = h["floors"]
            self.assertEqual(g["stair"], u["stair"])
            self.assertTrue(set(map(tuple, g["stair"])) <= set(map(tuple, u["mask"])))
            for fl in h["floors"]:
                for r in fl["rooms"]:
                    self.assertTrue(r["hall"], (h["seed"], r["id"]))

    def test_rooms_do_not_overlap(self):
        for h in self.houses.values():
            for fl in h["floors"]:
                taken = [tuple(c) for r in fl["rooms"] for c in r["cells"]] + [tuple(c) for c in fl["hall"]] + [tuple(c) for c in fl["stair"]]
                self.assertEqual(len(taken), len(set(taken)))
                self.assertTrue(set(taken) <= set(map(tuple, fl["mask"])))

    def test_rooms_are_whole(self):
        for h in self.houses.values():
            for fl in h["floors"]:
                for r in fl["rooms"]:
                    self.assertEqual(len(embody.components({tuple(c) for c in r["cells"]})), 1, (h["seed"], r["id"]))

    def test_constitution_checks_present(self):
        for h in self.houses.values():
            ids = {c["id"] for c in h["checks"] if c["group"] == "constitution"}
            self.assertTrue({"frame", "stair", "exit", "access", "rule1", "sensors"} <= ids)

    def test_auto_valve_breaks_rule_1(self):
        for h in self.houses.values():
            rule1 = next(c for c in h["checks"] if c["id"] == "rule1")
            self.assertEqual(rule1["ok"], h["choices"]["6.11"] == "no")

    def test_regulation_keeps_choices_consistent(self):
        for s in range(1, 60):
            c = embody.choose(s)
            embody.regulate(c)
            if c["6.20"] == "gas":
                self.assertEqual(c["1.21"], "mains")
            if c["6.12"] == "combi":
                self.assertEqual(c["6.20"], "gas")
            self.assertIn((int(c["2.5"]), int(c["2.6"])), embody.NDSS_GIA)


class Page(unittest.TestCase):
    def test_links_to_the_platform_germ_and_digital_dna(self):
        with open(os.path.join(HERE, "index.html"), encoding="utf-8") as f:
            html = f.read()
        self.assertIn("Что такое зачаток и цифровая ДНК|What the germ and digital DNA are", html)
        self.assertIn("https://portal.living-things.org/platform/?lang=", html)


class PortalGraph(unittest.TestCase):
    def test_portal_accepts_the_graph(self):
        node = shutil.which("node")
        if not node or not os.path.exists(PORTAL_GRAPH_JS):
            self.skipTest("нет Node или репозитория портала рядом: " + PORTAL_GRAPH_JS)
        with tempfile.TemporaryDirectory() as tmp:
            files = []
            for s in SEEDS:
                path = os.path.join(tmp, f"h{s}.json")
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(portal_graph.to_portal_graph(embody.embody(s), "2026-12-03"), f)
                files.append(path)
            out = subprocess.run([node, os.path.join(HERE, "validate_portal.mjs"), PORTAL_GRAPH_JS, *files],
                                 capture_output=True, text=True, check=True)
            for path, result in json.loads(out.stdout).items():
                self.assertTrue(result["ok"], (path, result))

    def test_ids_unique(self):
        g = portal_graph.to_portal_graph(embody.embody(2))
        ids = [n["id"] for n in g["nodes"]]
        self.assertEqual(len(ids), len(set(ids)))


class Fate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.house = embody.embody(1)
        cls.cmp = fate.compare(cls.house, runs=60)

    def test_same_seed_same_fate(self):
        a = fate.live(self.house, "S1", 5)
        b = fate.live(self.house, "S1", 5)
        self.assertEqual(a, b)

    def test_sensors_find_leaks_early(self):
        self.assertEqual(self.cmp["S0"]["mean"]["early"], 0)
        self.assertGreater(self.cmp["S1"]["mean"]["early"], self.cmp["S1"]["mean"]["late"])

    def test_nervous_system_means_less_hidden_damage(self):
        self.assertLess(self.cmp["S1"]["mean"]["cassettes"], self.cmp["S0"]["mean"]["cassettes"])

    def test_reserve_shortens_waiting(self):
        self.assertLess(self.cmp["S2"]["mean"]["mean_wait"], self.cmp["S1"]["mean"]["mean_wait"])

    def test_history_lost_only_without_log(self):
        self.assertGreater(self.cmp["S0"]["mean"]["history_lost"], 0)
        self.assertEqual(self.cmp["S1"]["mean"]["history_lost"], 0)
        self.assertEqual(self.cmp["S0"]["mean"]["log"], 0)


if __name__ == "__main__":
    unittest.main()
