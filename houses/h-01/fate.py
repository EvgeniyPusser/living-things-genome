"""
fate.py — судьба воплощённого дома H-01: 60 лет, месяц за месяцем.

Что происходит (все числа — гены семейства H11 и H5, почти все придуманы, см. genes_db.py):
    • уплотнение шва каждой из 12 панелей стареет и однажды начинает пропускать воду
      (момент — распределение Вейбулла: срок службы 5.10, форма 11.2);
    • пока шов течёт, за панелью копится скрытое повреждение (11.5 за месяц);
      если его набралось больше REPLACE_CASSETTE, при ремонте меняют не уплотнение, а всю кассету;
    • датчики M-01…M-12 отказывают (11.6 в год); потеря сигнала — «неизвестно» (правило 2),
      датчик меняют (11.15), при замене шов осматривают;
    • сильная буря (11.13) сразу и видимо повреждает 11.14 панелей;
    • владелец меняется в среднем раз в 11.12 лет.

Судьбы:
    S0 — без нервной системы: ни датчиков, ни журнала. Протечку видят, когда проступили следы (11.4).
    S1 — нервная система по паспорту: датчики и журнал; запасных модулей нет, деталь заказывают (11.9).
    S2 — нервная система и общий запас модулей (правило 4): ремонт из запаса за 11.8, запас пополняется заказом.

Одинаковые house, fate, seed → одинаковая судьба.
"""

from __future__ import annotations

import math
import random

FATES = ("S0", "S1", "S2")
FATE_NAMES = {
    "S0": ("Без нервной системы", "No nervous system"),
    "S1": ("Датчики и журнал (паспорт)", "Sensors and log (passport)"),
    "S2": ("Датчики, журнал и общий запас модулей", "Sensors, log and a shared reserve"),
}
REPLACE_CASSETTE = 12  # единиц скрытого повреждения, после которых меняют кассету (придумано)


def _weibull(rng: random.Random, scale_years: float, shape: float) -> int:
    """Месяцев до отказа уплотнения."""
    return max(1, round(12 * scale_years * (-math.log(1 - rng.random())) ** (1 / shape)))


def live(house: dict, fate: str, seed: int, years: int | None = None) -> dict:
    c = house["choices"]
    from genes_db import gene
    years = years or gene("11.1")["value"]
    months = years * 12
    seal_life, shape = c["5.10"], gene("11.2")["value"]
    rain_share = c["11.3"]
    hidden_until_visible = c["11.4"]
    damage_per_month = gene("11.5")["value"]
    sensor_monthly = 1 - (1 - c["11.6"] / 100) ** (1 / 12)
    detect = gene("11.7")["value"]
    fast_repair, order_time = gene("11.8")["value"], c["11.9"]
    reserve_size = c["11.11"]
    owner_every = gene("11.12")["value"]
    storm_year, storm_panels = gene("11.13")["value"], int(c["11.14"])
    sensor_swap = gene("11.15")["value"]
    nervous = fate in ("S1", "S2")

    env = random.Random(seed)            # среда: уплотнения, дождь, бури, владельцы
    obs = random.Random(seed * 31 + 7)   # наблюдение: датчики и замечание протечек
    panels = [p["id"] for p in house["panels"]]
    fail_at = {p: _weibull(env, seal_life, shape) for p in panels}
    leak_since = {p: None for p in panels}
    damage = {p: 0.0 for p in panels}
    sensor_ok = {p: nervous for p in panels}
    sensor_back = {p: None for p in panels}
    repair_at = {p: None for p in panels}
    stock = reserve_size if fate == "S2" else 0
    restock = []
    next_owner = round(12 * env.expovariate(1 / owner_every))

    stats = {"leaks": 0, "early": 0, "late": 0, "storm_hits": 0, "seals": 0, "cassettes": 0, "sensors": 0,
             "unknown_months": 0, "owners": 1, "history_lost": 0, "log": 0, "leak_months": 0,
             "wait_months": 0, "repairs": 0}
    yearly = {"damage": [], "leaking": []}
    events = []

    def note(m, panel, ru, en):
        if nervous:
            stats["log"] += 1
        if len(events) < 80:
            events.append({"month": m, "panel": panel, "ru": ru, "en": en})

    def order_repair(m, p, how):
        nonlocal stock
        if repair_at[p] is not None:
            return
        if stock > 0:
            stock -= 1
            restock.append(m + order_time)
            wait = fast_repair
        else:
            wait = order_time
        stats["wait_months"] += wait
        repair_at[p] = m + wait
        if how == "early":
            stats["early"] += 1
        else:
            stats["late"] += 1

    for m in range(1, months + 1):
        raining = env.random() < rain_share
        arrived = [t for t in restock if t <= m]
        if arrived:
            stock += len(arrived)
            restock[:] = [t for t in restock if t > m]
        # буря
        if m % 12 == 0 and env.random() < storm_year:
            hit = env.sample(panels, storm_panels)
            stats["storm_hits"] += len(hit)
            for p in hit:
                damage[p] += REPLACE_CASSETTE
                if leak_since[p] is None:
                    leak_since[p] = m
                    stats["leaks"] += 1
                note(m, p, f"буря повредила {p}", f"storm damaged {p}")
                order_repair(m, p, "late")
        for p in panels:
            # уплотнение отказало
            if leak_since[p] is None and m >= fail_at[p]:
                leak_since[p] = m
                stats["leaks"] += 1
            # датчик
            if nervous and sensor_ok[p] and obs.random() < sensor_monthly:
                sensor_ok[p] = False
                sensor_back[p] = m + sensor_swap
                note(m, p, f"нет сигнала {p}: состояние «неизвестно»", f"no signal from {p}: state unknown")
            if nervous and not sensor_ok[p]:
                stats["unknown_months"] += 1
                if m >= sensor_back[p]:
                    sensor_ok[p] = True
                    stats["sensors"] += 1
                    note(m, p, f"датчик {p} заменён, шов осмотрен", f"sensor at {p} replaced, joint inspected")
                    if leak_since[p] is not None:
                        order_repair(m, p, "early")
            # течёт
            if leak_since[p] is not None:
                stats["leak_months"] += 1
                damage[p] += damage_per_month
                if repair_at[p] is None:
                    if nervous and sensor_ok[p] and raining and obs.random() < detect:
                        note(m, p, f"влага за швом {p}", f"moisture behind joint {p}")
                        order_repair(m, p, "early")
                    elif m - leak_since[p] >= hidden_until_visible:
                        note(m, p, f"следы протечки на {p}", f"visible leak marks at {p}")
                        order_repair(m, p, "late")
            # ремонт
            if repair_at[p] is not None and m >= repair_at[p]:
                stats["repairs"] += 1
                if damage[p] >= REPLACE_CASSETTE:
                    stats["cassettes"] += 1
                    note(m, p, f"кассета {p} заменена, проверка повторена", f"cassette {p} replaced, verification repeated")
                else:
                    stats["seals"] += 1
                    note(m, p, f"уплотнение {p} заменено", f"seal of {p} replaced")
                damage[p] = 0.0
                leak_since[p] = None
                repair_at[p] = None
                fail_at[p] = m + _weibull(env, seal_life, shape)
        # смена владельца
        if m >= next_owner:
            stats["owners"] += 1
            if not nervous:
                stats["history_lost"] += 1
            note(m, None, "новый владелец" + ("" if nervous else ": история дома утеряна"),
                 "new owner" + ("" if nervous else ": the house history is lost"))
            next_owner = m + max(12, round(12 * env.expovariate(1 / owner_every)))
        if m % 12 == 0:
            yearly["damage"].append(round(sum(damage.values()), 1))
            yearly["leaking"].append(sum(v is not None for v in leak_since.values()))
    stats["mean_wait"] = round(stats["wait_months"] / max(1, stats["early"] + stats["late"]), 2)
    stats["mean_leak_months"] = round(stats["leak_months"] / max(1, stats["leaks"]), 2)
    return {"fate": fate, "seed": seed, "years": years, "stats": stats, "yearly": yearly, "events": events}


def compare(house: dict, runs: int = 200) -> dict:
    """Средние по runs жизням для каждой судьбы (одинаковые seed для всех судеб)."""
    out = {}
    for fate in FATES:
        lives = [live(house, fate, 1000 + i) for i in range(runs)]
        keys = lives[0]["stats"].keys()
        mean = {k: round(sum(l["stats"][k] for l in lives) / runs, 2) for k in keys}
        years = len(lives[0]["yearly"]["damage"])
        curve = [round(sum(l["yearly"]["damage"][y] for l in lives) / runs, 2) for y in range(years)]
        out[fate] = {"ru": FATE_NAMES[fate][0], "en": FATE_NAMES[fate][1], "mean": mean, "damage_curve": curve,
                     "example": lives[0]}
    return out
