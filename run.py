"""
run.py — запуск генома A58: калибровка, четыре судьбы, экспорт для страницы.

Запуск:
    python run.py

Что делает:
1. Калибровка. Подбирает два числа генома (FITTED), которых нет в публикациях:
   - скорость роста трещин (G3 growth) — так, чтобы без прогрева слой жил
     BASELINE_YEARS лет (средний срок пористого асфальта по Rijkswaterstaat);
   - долю трещин, закрываемую прогревом (G5 efficiency) — так, чтобы прогрев
     раз в год давал GAIN × BASELINE_YEARS лет (утверждение авторов: +50–100 %).
2. Запускает четыре судьбы (правила «когда греть») на одном и том же участке.
3. Считает 50 лет жизни места и уровни выше (hierarchy.py).
4. Пишет data.js — его читает index.html.

Все выводы верны только при этих двух калибровочных числах.
"""

from __future__ import annotations

import json
import random

from a58 import a58_genome, new_state, step
from genome import Genome, with_params
from hierarchy import levels_above, network_waves

BASELINE_YEARS = 11.5   # без прогрева: средний срок ZOAB по Rijkswaterstaat (11–12 лет)
GAIN = 2.0              # прогрев раз в год: «удвоение» (верхняя граница +50–100 %)
SEED = 1
MAX_MONTHS = 12 * 80


# ----------------------------------------------------------------------
# Судьбы: правила «когда греть». Каждое получает геном и состояние.
# ----------------------------------------------------------------------
def never(genome, state):
    """S0: никогда не греть."""
    return False


def yearly(genome, state):
    """S1: раз в год, по календарю."""
    return state.month % 12 == 0


def every_4_5_years(genome, state):
    """S2: раз в 4,5 года, по календарю (вариант из вторичного источника)."""
    return state.month % 54 == 0


def by_sensors(genome, state):
    """S3: дорога сама решает — греть, когда трещины вошли в окно G7.

    Нужны датчики трещин, которых у A58 нет. Окно начинается с доли
    window_start от порога выкрашивания; между прогревами не меньше min_gap месяцев.
    """
    window = genome.value("G7", "window_start") * genome.value("G4", "crack_threshold")
    gap = genome.value("G7", "min_gap")
    return max(state.cracks) >= window and state.month - state.last_heating >= gap


FATES = {
    "S0": (never, {"ru": "никогда не греть", "en": "never heat"}),
    "S1": (yearly, {"ru": "раз в год (календарь)", "en": "every year (calendar)"}),
    "S2": (every_4_5_years, {"ru": "раз в 4,5 года (календарь)", "en": "every 4.5 years (calendar)"}),
    "S3": (by_sensors, {"ru": "по датчикам (решает дорога)", "en": "by sensors (the road decides)"}),
}


# ----------------------------------------------------------------------
# Одна жизнь слоя
# ----------------------------------------------------------------------
def life(genome: Genome, policy, seed: int = SEED, record: bool = False) -> dict:
    """Прожить один слой до конца жизни. Возвращает срок, прогревы и (по желанию) кривые."""
    rng = random.Random(seed)
    state = new_state(genome, rng)
    curve = []
    alive = True
    while alive and state.month < MAX_MONTHS:
        alive = step(genome, state, policy(genome, state))
        if record:
            curve.append([round(state.month / 12, 3), round(state.mean_cracks, 4), round(state.mean_stones, 4)])
    return {"years": state.month / 12, "heatings": state.heatings, "curve": curve, "alive": alive}


def place_over(genome: Genome, policy, years: int = 50, seed: int = SEED) -> dict:
    """50 лет жизни одного места: слой за слоем. Считает перекладки и прогревы."""
    months_left, resurfacings, heatings, ends, layer = years * 12, 0, 0, [], 0
    while months_left > 0:
        rng = random.Random(seed * 1000 + layer)
        state = new_state(genome, rng)
        alive = True
        while alive and state.month < months_left:
            alive = step(genome, state, policy(genome, state))
        heatings += state.heatings
        months_left -= state.month
        if not alive:
            resurfacings += 1
            ends.append(years - months_left / 12)
        layer += 1
    return {"resurfacings": resurfacings, "heatings": heatings, "end_years": [round(e, 2) for e in ends]}


# ----------------------------------------------------------------------
# Калибровка
# ----------------------------------------------------------------------
def _bisect(f, lo, hi, target, increasing, steps=60):
    """Найти x в [lo, hi], при котором f(x) ≈ target (f монотонна)."""
    for _ in range(steps):
        mid = (lo + hi) / 2
        if (f(mid) < target) == increasing:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def calibrate(genome: Genome) -> Genome:
    """Подобрать G3 growth и G5 efficiency. Возвращает НОВЫЙ геном."""
    growth = _bisect(lambda g: life(with_params(genome, "G3", growth=g), never)["years"],
                     0.001, 1.0, BASELINE_YEARS, increasing=False)
    genome = with_params(genome, "G3", growth=growth)
    target = BASELINE_YEARS * GAIN
    efficiency = _bisect(lambda e: life(with_params(genome, "G5", efficiency=e), yearly)["years"],
                         0.0, 1.0, target, increasing=True)
    return with_params(genome, "G5", efficiency=efficiency)


# ----------------------------------------------------------------------
# Экспорт
# ----------------------------------------------------------------------
def build() -> dict:
    """Всё, что показывает страница."""
    genome = calibrate(a58_genome())
    fates = {}
    for key, (policy, name) in FATES.items():
        one = life(genome, policy, record=True)
        over = place_over(genome, policy)
        fates[key] = {
            "name": name,
            "years": round(one["years"], 2),
            "heatings": one["heatings"],
            "curve": one["curve"][::3],          # каждый 3-й месяц — хватает для графика
            "over50": over,
            "levels": levels_above(over),
        }
    return {
        "calibration": {
            "baseline_years": BASELINE_YEARS, "gain": GAIN,
            "growth": genome.value("G3", "growth"),
            "efficiency": genome.value("G5", "efficiency"),
        },
        "genome": genome.to_dict(),
        "fates": fates,
        "network": network_waves(genome, {k: v[0] for k, v in FATES.items()}, place_over),
    }


def main() -> None:
    data = build()
    with open("data.js", "w", encoding="utf-8") as f:
        f.write("window.A58 = " + json.dumps(data, ensure_ascii=False) + ";\n")
    c = data["calibration"]
    print(f"calibration: growth={c['growth']:.4f}/year, efficiency={c['efficiency']:.3f}")
    for key, fate in data["fates"].items():
        o = fate["over50"]
        print(f"{key} {fate['name']['en']:<30} life {fate['years']:5.1f} y | heatings {fate['heatings']:3d} | "
              f"50 y: resurfacings {o['resurfacings']}, heatings {o['heatings']}")
    print("network peak resurfacings per year:", {k: v["peak"] for k, v in data["network"].items()})


if __name__ == "__main__":
    main()
