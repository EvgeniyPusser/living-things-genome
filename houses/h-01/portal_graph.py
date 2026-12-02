"""
portal_graph.py — воплощённый дом H-01 в формате портала living-house-model 1.0.

Формат: git-living-things/house-model/FORMAT.md, проверка validateModel() в graph.js.
Это топологический граф без размеров: узлы (участок, здание, этажи, помещения, элементы,
датчики, центры, сети, запасы, устройства) и связи между ними.
Файл прикладывается к паспорту H-01 как *.living-house.json — помощник «Живой дом» его откроет.
"""

from __future__ import annotations

import datetime

RULES_EN = [
    "Keep the loadbearing frame and escape routes in every state; automation may only observe, log and notify.",
    "Every event is logged with the element ID and time; lost signal means \"unknown\", never \"normal\".",
    "A replaced module must fit the existing bracket grid and pass the same verification as the original.",
    "Keep a shared reserve of spare modules before spending it on a single repair.",
    "Every change is a numbered revision accepted only with its verification record.",
]

SENSOR_KIND = {"leak": "leak", "rain": "humidity", "temperature": "temperature", "humidity": "humidity", "co2": "co2"}


def to_portal_graph(house: dict, updated: str | None = None) -> dict:
    c = house["choices"]
    nodes, links = [], []

    def node(nid, ntype, name, kind=None):
        n = {"id": nid, "type": ntype, "name": name}
        if kind is not None:
            n["kind"] = kind
        nodes.append(n)
        return nid

    def link(ltype, a, b):
        links.append({"type": ltype, "from": a, "to": b})

    site = node("SITE-1", "site", "Site (not fixed)")
    building = node("B-1", "building", "Living House H-01")
    link("contains", site, building)
    storeys = [node(f"ST-{f + 1}", "storey", ("Ground floor", "Upper floor")[f]) for f in range(2)]
    for st in storeys:
        link("contains", building, st)

    # тело: фундамент, колонны, перекрытия, крыша, лестница, панели
    foundation = node("F-1", "foundation", "Foundation (" + c["4.6"] + ")")
    link("contains", building, foundation)
    cols = []
    for i, _ in enumerate(house["columns"]):
        cid = node(f"COL-{i + 1}", "column", f"Column {i + 1}")
        cols.append(cid)
        link("contains", storeys[0], cid)
        link("supports", cid, foundation)
    slab1 = node("S-1", "slab", "Ground slab")
    slab2 = node("S-2", "slab", "First-floor slab")
    roof = node("R-1", "roof", "Roof (" + c["3.22"] + ")")
    link("contains", storeys[0], slab1)
    link("contains", storeys[1], slab2)
    link("contains", building, roof)
    link("supports", slab1, foundation)
    for cid in cols:
        link("supports", slab2, cid)
        link("supports", roof, cid)
    stair = node("STR-1", "stair", "Stair (" + c["3.6"] + ")")
    link("contains", storeys[0], stair)
    link("supports", stair, slab1)
    walls = {}
    for i, p in enumerate(house["panels"]):
        wid = node(f"W-{i + 1}", "wall", f"Facade panel {p['id']} (non-loadbearing, {p['length']} m)")
        walls[p["id"]] = wid
        link("contains", storeys[0], wid)
        link("supports", wid, slab1)
    for a, b in zip(house["panels"], house["panels"][1:] + house["panels"][:1]):
        link("adjacent", walls[a["id"]], walls[b["id"]])

    # помещения
    spaces = {}
    for fl in house["floors"]:
        st = storeys[fl["floor"]]
        hall = node(f"SP-H{fl['floor'] + 1}", "space", ("Hall, ground floor", "Landing, upper floor")[fl["floor"]])
        spaces[hall] = hall
        link("contains", st, hall)
        for r in fl["rooms"]:
            sid = node(r["id"], "space", f"{r['en']} ({r['area']} m²)")
            spaces[r["id"]] = sid
            link("contains", st, sid)
    entrance = next(r["id"] for fl in house["floors"] for r in fl["rooms"] if r["kind"] == "entrance")
    door = node("DR-1", "door", "Entrance door")
    link("contains", storeys[0], door)
    link("adjacent", door, walls[house["panels"][0]["id"]])
    win = 0
    for fl in house["floors"]:
        for r in fl["rooms"]:
            if r["exterior"] and r["kind"] not in ("plant", "storage"):
                win += 1
                wid = node(f"WIN-{win}", "window", f"Window, {r['en']}")
                link("contains", storeys[fl["floor"]], wid)

    # нервы и мозг
    centres = {}
    for ce in house["centres"]:
        cid = node("C-" + ce["id"][1:], "centre", ce["en"])
        centres[ce["id"]] = cid
    for s in house["sensors"]:
        sid = node("SN-" + s["id"], "sensor", s["en"], SENSOR_KIND[s["type"]])
        target = walls.get(s["target"]) or spaces.get(s["target"]) or (roof if s["target"] == "roof" else None)
        if target:
            link("observes", sid, target)
        link("transmits", sid, centres["c1"])

    # сети
    kind = {"power": "power", "data": "data", "water": "water", "drain": "water", "heat": "water", "air": "air",
            "gas": "gas", "repair": "repair"}
    nets = {}
    for i, n in enumerate(house["networks"]):
        nid = node(f"N-{i + 1}", "network", n["en"], kind[n["key"]])
        nets[n["key"]] = nid
        for target in n["served"]:
            t = walls.get(target) or spaces.get(target)
            if t:
                link("serves", nid, t)
    rain = node(f"N-{len(nets) + 1}", "network", "Rainwater (" + c["6.16"] + ")", "water")
    link("serves", rain, roof)

    # запасы, устройства, роботы
    backup = node("RS-1", "reserve", f"Backup supply for gateway and log ({c['6.5']} kWh)", "control")
    link("feeds", backup, nets["power"])
    spares = node("RS-2", "reserve", "Shared reserve of spare modules (rule 4)", "structural")
    if "repair" in nets:
        link("feeds", spares, nets["repair"])
    heat = node("D-1", "device", "Heating: " + c["6.20"] + ", thermostat T-01", "heating")
    vent = node("D-2", "device", "Ventilation: " + c["6.26"], "ventilation")
    link("controls", centres["c1"], heat)
    link("controls", centres["c1"], vent)
    for fl in house["floors"]:
        for r in fl["rooms"]:
            if r["kind"] not in ("storage",):
                link("actsOn", heat, spaces[r["id"]])
                link("actsOn", vent, spaces[r["id"]])
    valve = node("D-3", "device", "Isolation valves (" + c["6.10"] + (", close automatically" if c["6.11"] == "yes" else ", manual") + ")", "valve")
    link("controls", centres["c1"], valve)
    link("actsOn", valve, spaces[entrance])
    if c["6.39"] == "sealant":
        seal = node("M-1", "material", "Sealant fed to joints", "leak-sealing")
        link("controls", centres["c1"], seal)
        for wid in walls.values():
            link("heals", seal, wid)
    if c["6.40"] == "yes":
        robot = node("RB-1", "robot", "Facade robot (works only under a work order)")
        link("controls", centres["c1"], robot)
        for wid in walls.values():
            link("actsOn", robot, wid)

    lo = c["6.23"] - c["6.24"]
    hi = c["6.23"] + c["6.24"]
    rules = [{"id": f"K{i + 1}", "kind": "principle", "text": t} for i, t in enumerate(RULES_EN)]
    rules.append({"id": "L1", "kind": "limit", "sensorKind": "temperature", "min": lo, "max": hi})
    rules.append({"id": "L2", "kind": "limit", "sensorKind": "leak", "min": 0, "max": 0})
    return {
        "format": "living-house-model", "version": "1.0",
        "meta": {"name": f"Living House H-01 · embodiment {house['seed']}", "author": "Living Things genome (houses/h-01)",
                 "updated": updated or datetime.date.today().isoformat()},
        "nodes": nodes, "links": links,
        "constitution": {"priorities": ["safety", "health", "comfort", "economy"], "rules": rules},
        "dna": {"stiffenMaxPercent": c["4.16"]},
    }
