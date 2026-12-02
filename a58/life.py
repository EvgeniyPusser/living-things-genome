"""
life.py — жизнь верхнего слоя участка A58 по генам из genes_db.py.

Участок 400 м (ген 6.6) делится на клетки по 1 м в каждой из двух полос:
правая (тяжёлая) и левая. Всего 800 клеток. В каждой клетке свои
значения из-за внутреннего хаоса: уплотнение (M.8) и сталь (M.9).

Состояние клетки:
    D — потеря жёсткости мастики, 0…1 (0 — новая, 1 — разрушена)
    R — доля вылетевших камней, 0…1 (выкрашивание)

Один шаг = один месяц:
    1. Повреждение растёт и делится на две части: заживающую D и от старения A
       (доля старения — M.13; по RWS и Лю выкрашивание идёт в основном после
       сильного старения битума, гены 12.1, 13.3). Рост: скорость полосы (M.1/M.2, подобраны под 11 и 17 лет,
       гены 8.1/8.2) × уплотнение клетки × старение.
       Старение: усталостная жизнь кернов A58 после «5 лет» (ген 13.1)
       короче в N_fresh/N_aged раз (гены 4F.9, 4F.10). Сталь на рост D
       не влияет: усталость обычных и стальных кернов одинакова (4F.11).
    2. Если был прогрев — D уменьшается по трём зонам (гены 11H.4–11H.10),
       с поправкой на температуру (11H.1–11H.3, M.6, M.7)
       и на старение (13.2). R не уменьшается: камень не вернуть.
    3. Если D выше зоны 3 (M.3) — растёт R. Сталь замедляет R во столько раз,
       во сколько у кернов A58 меньше потеря в тесте Cantabro (4F.1–4F.4).
    4. Если средняя R полосы дошла до порога (M.5) — конец жизни слоя (12.1).

Числа, которых нет в данных, — только гены со статусом chosen/fitted (M.*).
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from genes_db import value as g

CELL_M = 1.0                      # длина клетки, м
WARM_MONTHS = range(5, 10)        # май–сентябрь (ген M.14)
SETTINGS = {"weather": "warm", "steel_mode": "a"}   # варианты модели (меняет run.py)
LANES = ("right", "left")
MONTHS_MAX = 12 * 80


# ----------------------------------------------------------------------
# Числа, выведенные из генов (каждое — одной строкой и с объяснением)
# ----------------------------------------------------------------------
def ageing_ratio(stress_mpa: float = 1.0) -> float:
    """Во сколько раз усталостная жизнь короче после «5 лет» (гены 4F.9, 4F.10).

    N = A · σ^(−b). Свежие: A=5848,1, b=4,7847. Состаренные: A=2036,3, b=4,8734.
    При σ = 1 МПа отношение = 5848,1 / 2036,3 ≈ 2,87.
    """
    fresh = g("4F.9") * stress_mpa ** -4.7847
    aged = g("4F.10") * stress_mpa ** -4.8734
    return fresh / aged


def ageing_factor(age: float) -> float:
    """Множитель скорости повреждения в возрасте `age` лет.

    1 при укладке, ageing_ratio() в 5 лет (ген 13.1). Между и дальше —
    прямая линия: это допущение формы, данных между точками нет.
    """
    return 1.0 + (ageing_ratio() - 1.0) * age / g("13.1")


def steel_ratio(steel: float, age: float) -> float:
    """Во сколько раз сталь замедляет выкрашивание (тест Cantabro).

    4 % (керны A58): свежие 34,7/23,6 ≈ 1,47; состаренные 37,7/27,5 ≈ 1,37.
    8 % (лаборатория): свежие 14,84/8,01 ≈ 1,85; после старения — то же
    снижение, что у 4 % (M.11, допущение: кернов 8 % с дороги нет).
    Между 0, 4 и 8 % — прямая линия.
    """
    t = min(age / g("13.1"), 1.0)
    r4 = (g("4F.1") / g("4F.2")) * (1 - t) + (g("4F.3") / g("4F.4")) * t
    fresh8 = g("4L.1") / g("4L.3")
    r8 = fresh8 * (1 - t) + fresh8 * (g("4F.3") / g("4F.4")) / (g("4F.1") / g("4F.2")) * t
    if steel <= 4:
        return 1.0 + (r4 - 1.0) * steel / 4
    return r4 + (r8 - r4) * min(steel - 4, 4) / 4


def healed_share(damage: np.ndarray) -> np.ndarray:
    """Какая доля потери жёсткости уходит после прогрева при 85 °C (керны A58).

    Зона 1: жёсткость ≥ 85 % (D ≤ 0,15) — асфальт восстанавливается сам,
            прогрев ничего не добавляет → 0.
    Зона 2: жёсткость 54 % (D = 0,46) — прогрев восстанавливает полностью → 1.
    Зона 3: жёсткость 24 % (D = 0,76) — только частично: продление 44,8 %
            при израсходованных 305 520 / 335 336 ≈ 91 % жизни → 0,448/0,911 ≈ 0,49.
    Между 0,46 и 0,76 — прямая линия; выше 0,76 — остаётся 0,49 (данных нет).
    """
    zone1 = 1 - g("11H.4") / 100
    zone2 = 1 - g("11H.5") / 100
    zone3 = 1 - g("11H.6") / 100
    late = (g("11H.10") / 100) / (g("11H.8") / g("11H.7"))
    share = np.where(damage <= zone1, 0.0, 1.0)
    between = (damage > zone2) & (damage <= zone3)
    share = np.where(between, 1.0 - (1.0 - late) * (damage - zone2) / (zone3 - zone2), share)
    return np.where(damage > zone3, late, share)


def temperature_factor(temp_c: float) -> float:
    """Заживление при другой температуре относительно 85 °C (ген 11H.1 — оптимум).

    70 °C → M.6, 100 °C → M.7 (форма рис. 6.25 у Лю, значения выбраны нами).
    Между точками — прямая линия.
    """
    points = [(70.0, g("M.6")), (g("11H.1"), 1.0), (100.0, g("M.7"))]
    return float(np.interp(temp_c, [p[0] for p in points], [p[1] for p in points]))


# ----------------------------------------------------------------------
# Состояние слоя
# ----------------------------------------------------------------------
@dataclass
class Layer:
    """Один слой одной полосы: клетки, их хаос и судьба."""

    lane: str
    steel: float
    rate: float                         # скорость повреждения полосы, 1/год
    compaction: np.ndarray              # множитель роста D по клеткам (хаос M.8)
    steel_local: np.ndarray             # множитель действия стали по клеткам (хаос M.9)
    damage: np.ndarray = None           # D — заживающая часть повреждения
    aged: np.ndarray = None             # A — часть от старения битума, прогрев её не лечит
    stones: np.ndarray = None           # R
    month: int = 0
    heatings: int = 0
    last_heating: int = -10**6
    history: list = field(default_factory=list)

    def __post_init__(self):
        n = len(self.compaction)
        self.damage = np.zeros(n)
        self.aged = np.zeros(n)
        self.stones = np.zeros(n)

    @property
    def total(self) -> np.ndarray:
        """Полная потеря жёсткости = заживающая часть + часть от старения."""
        return np.minimum(1.0, self.damage + self.aged)

    @property
    def age(self) -> float:
        return self.month / 12

    @property
    def calendar_month(self) -> int:
        """Месяц года (1–12). Слой уложен в декабре (ген 14.1)."""
        return (11 + self.month) % 12 + 1

    def can_heat(self) -> bool:
        """Можно ли греть в этом месяце: по умолчанию только май–сентябрь (M.14)."""
        return SETTINGS["weather"] == "any" or self.calendar_month in WARM_MONTHS


def ravelling_onset(layer: "Layer") -> np.ndarray:
    """С какой потери жёсткости начинают вылетать камни.

    Толкование (а), в модели по умолчанию: порог M.3 одинаковый, сталь
    только замедляет потерю камней.
    Толкование (б), вариант M.15: сталь ещё и отодвигает порог. Керны со
    сталью 4 % растягиваются до разрушения на 42,1 % больше (ген 4F.7), и
    часть оставшегося запаса (1 − порог) уходит в эту пластичность:
    порог_б = порог + (1 − порог) · (1 − 1 / (1 + 0,421 · сталь/4 · хаос стали)).
    """
    onset = g("M.3")
    if SETTINGS["steel_mode"] != "b" or layer.steel <= 0:
        return np.full(len(layer.steel_local), onset)
    gain = 1 + (g("4F.7") / 100) * (layer.steel / 4) * layer.steel_local
    return onset + (1 - onset) * (1 - 1 / gain)


def new_layer(lane: str, steel: float, rate: float, seed: int) -> Layer:
    """Новый слой полосы. Хаос клеток — своё зерно у каждой полосы и слоя."""
    rng = np.random.default_rng(seed)
    n = int(g("6.6") / CELL_M)
    compaction = 1.0 + rng.uniform(-g("M.8"), g("M.8"), n)
    steel_local = 1.0 + rng.uniform(-g("M.9"), g("M.9"), n)
    return Layer(lane, steel, rate, compaction, steel_local)


def step(layer: Layer, heat: bool, temp_c: float = 85.0) -> bool:
    """Один месяц жизни слоя. Возвращает True, пока слой жив."""
    layer.month += 1
    age = layer.age
    growth = layer.rate * layer.compaction * ageing_factor(age) / 12
    share_age = g("M.13")
    layer.damage = layer.damage + growth * (1 - share_age)
    layer.aged = layer.aged + growth * share_age

    if heat:
        ageing_loss = 1 - (g("13.2") / 100) * age / g("13.1")
        # Доля заживления зависит от полной потери жёсткости (зоны 1–3),
        # но лечится только заживающая часть D, не старение A.
        share = healed_share(layer.total) * temperature_factor(temp_c) * max(ageing_loss, 0.0)
        layer.damage = layer.damage * (1 - share)
        layer.heatings += 1
        layer.last_heating = layer.month
        layer.history.append((layer.month, "heating"))

    onset = ravelling_onset(layer)
    ratio = 1.0 + (steel_ratio(layer.steel, age) - 1.0) * layer.steel_local
    excess = np.clip(layer.total - onset, 0.0, None)
    layer.stones = np.minimum(1.0, layer.stones + g("M.4") * excess / ratio / 12)   # камни не возвращаются

    alive = layer.stones.mean() < g("M.5")
    if not alive:
        layer.history.append((layer.month, "end of life"))
    return alive


# ----------------------------------------------------------------------
# Правила «когда греть» (судьбы)
# ----------------------------------------------------------------------
def never(layer: Layer) -> bool:
    return False


def yearly(layer: Layer) -> bool:
    """Раз в год, в июне (или в декабре годовщины, если погоду не учитываем)."""
    if SETTINGS["weather"] == "any":
        return layer.month % 12 == 0
    return layer.calendar_month == 6


def every_4_5_years(layer: Layer) -> bool:
    """Раз в 4,5 года: как только прошло 54 месяца и месяц подходит для прогрева."""
    return layer.month - max(layer.last_heating, 0) >= 54 and layer.can_heat()


def by_sensors(layer: Layer) -> bool:
    """Дорога решает сама: греть, когда средняя потеря жёсткости полосы
    дошла до зоны 2 (жёсткость 54 %, ген 11H.5), не чаще раза в M.12 месяцев."""
    zone2 = 1 - g("11H.5") / 100
    return (layer.total.mean() >= zone2 and layer.month - layer.last_heating >= g("M.12")
            and layer.can_heat())


FATES = {
    "S0": (never, {"ru": "никогда не греть", "en": "never heat"}),
    "S1": (yearly, {"ru": "раз в год (календарь)", "en": "every year (calendar)"}),
    "S2": (every_4_5_years, {"ru": "раз в 4,5 года (календарь)", "en": "every 4.5 years (calendar)"}),
    "S3": (by_sensors, {"ru": "по датчикам (решает дорога)", "en": "by sensors (the road decides)"}),
}


def live(lane: str, steel: float, rate: float, policy, temp_c: float = 85.0,
         seed: int = 1, record: bool = False) -> dict:
    """Прожить один слой до конца. Возвращает срок, прогревы, кривые и карту клеток."""
    layer = new_layer(lane, steel, rate, seed)
    curve, alive = [], True
    while alive and layer.month < MONTHS_MAX:
        alive = step(layer, policy(layer), temp_c)
        if record and layer.month % 3 == 0:
            curve.append([round(layer.age, 2), round(float(layer.total.mean()), 4), round(float(layer.stones.mean()), 4)])
    return {
        "years": layer.month / 12, "heatings": layer.heatings, "alive": alive,
        "curve": curve, "stones_map": [round(float(x), 3) for x in layer.stones] if record else [],
        "history": layer.history if record else [],
    }
