"""
hierarchy.py — что жизнь участка значит для уровней выше.

Уровни: участок → автострада A58 → сеть дорог (много участков) → планета.

Числа «цены» здесь ВЫБРАНЫ нами (данных нет) и помечены как выбранные.
Они нужны только для сравнения судеб между собой, а не как оценка в рублях.
"""

from __future__ import annotations

# Выбранные числа (CHOSEN). Заменить, когда будут данные Rijkswaterstaat.
CLOSURE_DAYS_RESURFACING = 3.0   # дней закрытия полосы на перекладку
CLOSURE_DAYS_HEATING = 0.5       # дней закрытия на прогрев
CO2_RESURFACING = 1.0            # условная единица CO₂ на перекладку
CO2_HEATING = 0.05               # доля от перекладки на один прогрев
NETWORK_SECTIONS = 200           # сколько участков в «сети» для волн
YEARS = 50


def levels_above(over50: dict) -> dict:
    """Из 50 лет жизни места — числа для автострады и планеты."""
    r, h = over50["resurfacings"], over50["heatings"]
    return {
        "closure_days": round(r * CLOSURE_DAYS_RESURFACING + h * CLOSURE_DAYS_HEATING, 1),
        "co2_units": round(r * CO2_RESURFACING + h * CO2_HEATING, 2),
        "chosen_numbers": {
            "closure_days_resurfacing": CLOSURE_DAYS_RESURFACING,
            "closure_days_heating": CLOSURE_DAYS_HEATING,
            "co2_resurfacing": CO2_RESURFACING,
            "co2_heating": CO2_HEATING,
        },
    }


def network_waves(genome, policies: dict, place_over) -> dict:
    """Сеть из NETWORK_SECTIONS участков, построенных в один год.

    У каждого участка свой внутренний хаос (своё зерно). Для каждой судьбы
    считаем, сколько перекладок приходится на каждый год — и пик.
    Это проверка тезиса «ОБЩЕЙ КАРТИНЫ» §10: одно правило на всех →
    синхронность → волны работ.
    """
    result = {}
    for key, policy in policies.items():
        per_year = [0] * YEARS
        for section in range(NETWORK_SECTIONS):
            for end in place_over(genome, policy, YEARS, seed=section + 1)["end_years"]:
                year = min(YEARS - 1, int(end))
                per_year[year] += 1
        result[key] = {"per_year": per_year, "peak": max(per_year), "total": sum(per_year)}
    return result
