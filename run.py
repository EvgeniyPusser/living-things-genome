"""
run.py — запуск генома A58: калибровка по полосам, судьбы, варианты, экспорт.

Запуск:
    python run.py

1. Калибровка (единственные подобранные числа, гены M.1 и M.2):
   скорость повреждения правой и левой полосы подбирается так, чтобы
   ОБЫЧНЫЙ пористый асфальт (без стали, без прогрева) жил 11 и 17 лет —
   средние сроки Rijkswaterstaat (гены 8.1, 8.2).
2. Судьбы участка A58 как он есть: сталь 4 % (ген 4.11), прогрев 85 °C.
3. Варианты: сталь 0 / 4 / 8 %; температура 70 / 85 / 100 °C.
4. 50 лет жизни места: перекладки, прогревы, часы закрытия полосы
   для старой (190 с на точку) и новой машины (2,5 °C/с).
5. Запись data.js для index.html.
"""

from __future__ import annotations

import json

from genes_db import FAMILIES, SOURCES, all_genes, summary, value as g
from life import FATES, LANES, live, never

SEED = 1
YEARS_PLACE = 50


def calibrate() -> dict:
    """Подобрать скорость повреждения полос под 11 и 17 лет обычного ZOAB."""
    rates = {}
    for lane, target in (("right", g("8.1")), ("left", g("8.2"))):
        lo, hi = 0.001, 2.0
        for _ in range(50):
            mid = (lo + hi) / 2
            if live(lane, 0.0, mid, never, seed=SEED)["years"] > target:
                lo = mid
            else:
                hi = mid
        rates[lane] = (lo + hi) / 2
    return rates


def place_over(lane: str, steel: float, rate: float, policy, temp_c: float = 85.0) -> dict:
    """50 лет одного места полосы: слой за слоем."""
    months_left, resurf, heats, layer_no = YEARS_PLACE * 12, 0, 0, 0
    while months_left > 0:
        one = live(lane, steel, rate, policy, temp_c, seed=SEED * 100 + layer_no)
        months = int(round(one["years"] * 12))
        if one["alive"] or months >= months_left:
            # Слой дожил до конца 50 лет: перекладки нет, прогревы — пропорционально.
            heats += round(one["heatings"] * min(1.0, months_left / max(months, 1)))
            break
        resurf += 1
        heats += one["heatings"]
        months_left -= months
        layer_no += 1
    return {"resurfacings": resurf, "heatings": heats}


def closure_hours(heatings: int, resurfacings: int) -> dict:
    """Часы закрытия полосы за 50 лет.

    Прогрев полосы: 400 м / длина катушки (M.10) × время на точку.
    Старая машина: 190 с (ген 11.6). Новая: (85 − 20) / 2,5 °C/с (ген 11.7).
    Перекладка: в часах не считаем — данных нет; показываем числом перекладок.
    """
    points = g("6.6") / g("M.10")
    old = points * g("11.6") / 3600
    new = points * ((g("11H.1") - 20) / g("11.7")) / 3600
    return {"per_heating_old_h": round(old, 1), "per_heating_new_h": round(new, 1),
            "heating_old_h": round(heatings * old, 1), "heating_new_h": round(heatings * new, 1)}


def build() -> dict:
    rates = calibrate()
    steel_real = g("4.11")
    fates = {}
    for key, (policy, name) in FATES.items():
        per_lane = {}
        for lane in LANES:
            one = live(lane, steel_real, rates[lane], policy, seed=SEED, record=True)
            over = place_over(lane, steel_real, rates[lane], policy)
            per_lane[lane] = {
                "years": round(one["years"], 1), "heatings": one["heatings"],
                "curve": one["curve"], "stones_map": one["stones_map"], "history": one["history"],
                "over50": over, "closure": closure_hours(over["heatings"], over["resurfacings"]),
            }
        fates[key] = {"name": name, "lanes": per_lane}

    steel_table = {}
    for steel in (0.0, g("4.11"), g("4.10")):
        row = {}
        for key, (policy, _) in FATES.items():
            row[key] = {lane: round(live(lane, steel, rates[lane], policy, seed=SEED)["years"], 1) for lane in LANES}
        steel_table[f"{steel:g}"] = row

    temp_table = {}
    for temp in (70.0, 85.0, 100.0):
        temp_table[f"{temp:g}"] = {lane: round(live(lane, steel_real, rates[lane], FATES["S3"][0], temp, seed=SEED)["years"], 1)
                                   for lane in LANES}

    import genes_db
    ageing_table = {}
    original = genes_db.value("M.13")
    for share in (0.33, 0.5, 0.67):
        genes_db._INDEX["M.13"]["value"] = share
        ageing_table[f"{share:g}"] = {key: {lane: round(live(lane, steel_real, rates[lane], policy, seed=SEED)["years"], 1)
                                            for lane in LANES} for key, (policy, _) in FATES.items()}
    genes_db._INDEX["M.13"]["value"] = original

    genes = all_genes()
    for gene in genes:
        if gene["id"] == "M.1":
            gene["value"] = round(rates["right"], 4)
        if gene["id"] == "M.2":
            gene["value"] = round(rates["left"], 4)
    return {
        "summary": summary(), "families": FAMILIES, "sources": SOURCES, "genes": genes,
        "rates": rates, "fates": fates, "steel_table": steel_table, "temp_table": temp_table,
        "ageing_table": ageing_table, "max_years": 80,
        "thresholds": {"onset": g("M.3"), "resurfacing": g("M.5"), "zone2": 1 - g("11H.5") / 100},
    }


def main() -> None:
    data = build()
    with open("data.js", "w", encoding="utf-8") as f:
        f.write("window.A58 = " + json.dumps(data, ensure_ascii=False) + ";\n")
    s = data["summary"]
    print(f"genes: {s['total']} total, {s['in_model']} in model, by status {s['by_status']}")
    print(f"calibration: right {data['rates']['right']:.4f}/y, left {data['rates']['left']:.4f}/y")
    for key, fate in data["fates"].items():
        line = " | ".join(f"{lane}: {v['years']:5.1f} y, {v['heatings']:2d} heat, 50y resurf {v['over50']['resurfacings']}"
                          for lane, v in fate["lanes"].items())
        print(f"{key} {fate['name']['en']:<30} {line}")
    print("steel:", data["steel_table"])
    print("temperature (S3):", data["temp_table"])
    print("ageing share (M.13):", data["ageing_table"])


if __name__ == "__main__":
    main()
