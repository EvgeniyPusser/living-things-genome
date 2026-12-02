"""
run.py — собрать данные страницы генома H-01.

    python run.py

Пишет:
    data.js                                  — гены, воплощения, судьбы для index.html
    examples/H-01-seed-<n>.living-house.json — воплощения в формате портала (приложить к паспорту)
"""

from __future__ import annotations

import json
import math
import os
import sys

import embody
import fate
import genes_db as G
import portal_graph

SEEDS = list(range(1, 13))
FATE_RUNS = 100
UPDATED = "2026-12-03"


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    with open("passport_h01.json", encoding="utf-8") as f:
        passport = json.load(f)
    summary = G.summary()
    os.makedirs("examples", exist_ok=True)
    houses = []
    for seed in SEEDS:
        h = embody.embody(seed)
        graph = portal_graph.to_portal_graph(h, UPDATED)
        name = f"examples/H-01-seed-{seed}.living-house.json"
        with open(name, "w", encoding="utf-8") as f:
            json.dump(graph, f, ensure_ascii=False, indent=1)
        cmp = fate.compare(h, FATE_RUNS)
        h["portal"] = {"file": name, "nodes": len(graph["nodes"]), "links": len(graph["links"])}
        h["fates"] = cmp
        houses.append(h)
        ok = "yes" if h["constitution_ok"] else "no"
        print(f"seed {seed:2d}: {h['choices']['3.3']:7s} {h['metrics']['gia']:6.1f} m², constitution {ok}, "
              f"cassettes S0/S1/S2 {cmp['S0']['mean']['cassettes']}/{cmp['S1']['mean']['cassettes']}/{cmp['S2']['mean']['cassettes']}")
    data = {
        "passport": {"title": passport["data"]["title"], "url": passport["url"], "version": passport["version"],
                     "updated": passport["updated"], "author": passport["data"]["author"]},
        "families": G.FAMILIES, "sources": G.SOURCES, "genes": G.all_genes(),
        "summary": {**{k: v for k, v in summary.items() if k != "variants"},
                    "variants_log10": round(math.log10(summary["variants"]), 1)},
        "fate_names": fate.FATE_NAMES, "fate_runs": FATE_RUNS, "houses": houses,
    }
    with open("data.js", "w", encoding="utf-8") as f:
        f.write("// Собрано run.py — не править руками.\nconst D = ")
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")
    print("genes", summary["total"], summary["by_status"], "variants ~10^%.1f" % math.log10(summary["variants"]))
    print("data.js", os.path.getsize("data.js") // 1024, "KB")


if __name__ == "__main__":
    main()
