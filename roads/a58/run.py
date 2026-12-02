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
import numpy as np

import life
from life import FATES, LANES, SETTINGS, live, never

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


NETWORK_SECTIONS = 100


def network_waves(rate: float, steel: float) -> dict:
    """Сеть из NETWORK_SECTIONS участков правой полосы, 50 лет.

    Два случая: все участки уложены в один год, и уложены равномерно за 10 лет.
    У каждого участка свой хаос (своё зерно). Считаем перекладки по годам и пик.
    Это проверка тезиса «ОБЩЕЙ КАРТИНЫ» §10: одно правило на всех → волны работ.
    """
    result = {}
    for key, (policy, _) in FATES.items():
        per_case = {}
        for case, spread in (("same_year", 0), ("over_10_years", 10)):
            per_year = [0] * YEARS_PLACE
            for k in range(NETWORK_SECTIONS):
                start = (k * spread) // NETWORK_SECTIONS if spread else 0
                t, layer_no = float(start), 0
                while t < YEARS_PLACE:
                    one = live("right", steel, rate, policy, seed=1000 + k * 37 + layer_no)
                    t += one["years"]
                    if t < YEARS_PLACE and not one["alive"]:
                        per_year[int(t)] += 1
                    layer_no += 1
            per_case[case] = {"per_year": per_year, "peak": max(per_year), "total": sum(per_year)}
        result[key] = per_case
    return result


def netherlands_scale(fates: dict) -> dict:
    """Грубый пересчёт на сеть Нидерландов — только правые полосы.

    Правых полос: главные проезжие части RWS (H.1) × доля ZOAB (4.22),
    по одной правой полосе на проезжую часть (допущение), ширина 3,50 м (6.1).
    Перекладок в год ≈ длина / срок слоя. Цена — по цене 1998 года (H.5, H.6),
    без инфляции. CO₂ — только от битума (H.9, H.10), газ — H.8;
    масса слоя = 50 мм (4.2) × плотность (M.16); доля битума = 5,2 / 105,2 (4.9).
    """
    km = g("H.1") * g("4.22") / 100
    width = g("6.1")
    eur_m2 = g("H.5") / g("H.6")
    tonnes_m2 = g("4.2") / 1000 * g("M.16")
    bitumen_share = g("4.9") / (100 + g("4.9"))
    out = {"right_lane_km": round(km), "eur_per_m2_1998": round(eur_m2, 2),
           "co2_kg_m2": [round(tonnes_m2 * bitumen_share * g("H.9"), 2), round(tonnes_m2 * bitumen_share * g("H.10"), 2)],
           "gas_m3_m2": round(tonnes_m2 * g("H.8"), 2), "fates": {}}
    for key, f in fates.items():
        life_years = f["lanes"]["right"]["years"]
        area = km * 1000 * width / life_years                # м² в год
        out["fates"][key] = {
            "km_per_year": round(km / life_years),
            "area_km2_per_year": round(area / 1e6, 2),
            "million_eur_per_year_1998": round(area * eur_m2 / 1e6, 1),
            "co2_kt_per_year": [round(area * c / 1e6, 1) for c in out["co2_kg_m2"]],
            "gas_million_m3_per_year": round(area * out["gas_m3_m2"] / 1e6, 2),
        }
    return out


# Гены, которые можно «покрутить» на странице: (ген, значения, нужна ли перекалибровка)
SWEEPS = [
    ("4.11", [0, 2, 4, 6, 8], False),            # сталь на дороге
    ("4F.4", [20.0, 27.5, 32.0, 37.7], False),     # Cantabro состаренных кернов со сталью (37,7 = как без стали)
    ("M.13", [0.2, 0.33, 0.5, 0.67, 0.8], False),  # доля старения
    ("11H.1", [70, 77.5, 85, 92.5, 100], False),   # температура прогрева
    ("M.3", [0.66, 0.71, 0.76, 0.81, 0.86], True), # порог начала выкрашивания
    ("M.5", [0.10, 0.15, 0.20, 0.25, 0.30], True), # порог перекладки
    ("M.8", [0.0, 0.075, 0.15, 0.3], True),        # разброс уплотнения
    ("M.12", [3, 6, 12, 24], False),               # датчики: минимальный интервал
]


def _right_rate() -> float:
    """Скорость правой полосы под 11 лет обычного ZOAB (для перекалибровки)."""
    lo, hi = 0.001, 2.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if live("right", 0.0, mid, never, seed=SEED)["years"] > g("8.1"):
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def gene_sweeps(rates: dict) -> dict:
    """Как один ген меняет судьбу правой полосы (S0 — без прогрева, S3 — по датчикам).

    Значение гена меняется на время расчёта и возвращается обратно.
    Для порогов и разброса скорость перекалибровывается, чтобы обычный ZOAB
    по-прежнему жил 11 лет: иначе ген «двигал бы» и саму калибровку.
    Ген 11H.1 здесь — температура, до которой греют (оптимум — 85 °C).
    """
    import genes_db
    out = {}
    for gene_id, values, recal in SWEEPS:
        original = genes_db.value(gene_id)
        rows = {"values": values, "S0": {"years": [], "curves": []}, "S3": {"years": [], "curves": []}}
        for v in values:
            steel, temp = g("4.11"), 85.0
            if gene_id == "4.11":
                steel = v
            elif gene_id == "11H.1":
                temp = v
            else:
                genes_db._INDEX[gene_id]["value"] = v
            rate = _right_rate() if recal else rates["right"]
            for key in ("S0", "S3"):
                one = live("right", steel, rate, FATES[key][0], temp, seed=SEED, record=True)
                rows[key]["years"].append(round(one["years"], 1))
                rows[key]["curves"].append([[p[0], p[2]] for p in one["curve"][::2]])
            genes_db._INDEX[gene_id]["value"] = original
        out[gene_id] = rows
    return out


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

    # Погода: греть в любой месяц или только в мае–сентябре (M.14)
    weather_table = {}
    for mode in ("any", "warm"):
        SETTINGS["weather"] = mode
        weather_table[mode] = {key: {lane: [round(r["years"], 1), r["heatings"]] for lane in LANES
                                     for r in [live(lane, steel_real, rates[lane], policy, seed=SEED)]}
                               for key, (policy, _) in FATES.items()}
    SETTINGS["weather"] = "warm"

    # Два толкования стали: (а) замедляет потерю камней; (б) ещё и отодвигает порог (M.15)
    steel_mode_table = {}
    for mode in ("a", "b"):
        SETTINGS["steel_mode"] = mode
        steel_mode_table[mode] = {f"{st:g}": {key: {lane: round(live(lane, st, rates[lane], FATES[key][0], seed=SEED)["years"], 1)
                                                     for lane in LANES} for key in ("S0", "S3")}
                                  for st in (0.0, g("4.11"), g("4.10"))}
    SETTINGS["steel_mode"] = "a"

    sweeps = gene_sweeps(rates)
    network = network_waves(rates["right"], steel_real)
    nl = netherlands_scale(fates)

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
        "weather_table": weather_table, "steel_mode_table": steel_mode_table,
        "network": network, "nl": nl, "sweeps": sweeps,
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
    print("weather:", data["weather_table"])
    print("steel modes:", data["steel_mode_table"])
    print("network peaks:", {k: {c: v[c]["peak"] for c in v} for k, v in data["network"].items()})
    print("NL:", data["nl"])
    print("sweeps:", {k: {"values": v["values"], "S0": v["S0"]["years"], "S3": v["S3"]["years"]} for k, v in data["sweeps"].items()})


if __name__ == "__main__":
    main()
