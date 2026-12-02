"""
a58.py — геном участка A58 (самозаживляющийся пористый асфальт) и его жизнь.

Гены взяты из черновика паспорта:
C:\\PROJECTS\\CLOSED NooSpere\\Ideas\\Living_Things_A58_passport_draft_2026-12-02.md
Номера полей паспорта и источников — те же, что в черновике.

Здесь же — состояние особи (судьба участка) и один шаг его жизни.

Состояние участка — четыре величины:
    a — старение битума, «годы на дороге»
    m — микротрещины в мастике, доля 0…1 (у каждого куска своя)
    s — потеря камней, доля 0…1 (у каждого куска своя)
    n — число прогревов

Один шаг = один месяц:
    1. a растёт на 1/12
    2. m растёт (ген G3), быстрее у старого битума
    3. если был прогрев — m уменьшается (G5); s НЕ меняется (G8)
    4. если m выше порога — растёт s (G4)
    5. если средняя s дошла до порога — конец жизни слоя (G10)
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field

from genome import (
    BEHAVIOUR, BODY, CHOSEN, FAILURE, FITTED, LIMIT, PUBLISHED, Gene, Genome, Param,
)

# Участок делится на куски: так виден «внутренний хаос».
PIECES = 10


def _g(gid, kind, ru, en, params=None, fields=(), sources=(), evidence=""):
    """Короткая запись гена."""
    return Gene(gid, kind, {"ru": ru, "en": en}, params or {}, tuple(fields), tuple(sources), evidence)


def a58_genome() -> Genome:
    """Геном A58 до калибровки. Подбираемые числа (FITTED) пока стоят «на глаз»."""
    genes = (
        _g("G1", BODY,
           "Смесь: пористый асфальт PA 0/16 + стальная вата 00",
           "Mix: porous asphalt PA 0/16 + steel wool 00",
           {"steel_share": Param(8.0, 1.5, 8.0, "% (basis to confirm)", PUBLISHED)},
           (3, 4), (1, 2, 3), "experiment"),
        _g("G2", BODY,
           "Сталь делает слой проводящим — его можно греть индукцией",
           "Steel makes the layer conductive, so it can be heated by induction",
           None, (1, 10), (1,), "experiment"),
        _g("G3", BODY,
           "Микротрещины в мастике растут от трафика и старения битума",
           "Micro-cracks in the mastic grow with traffic and bitumen ageing",
           {"growth": Param(0.06, 0.001, 1.0, "share/year", FITTED),
            "age_factor": Param(0.05, 0.0, 0.2, "1/year", CHOSEN),
            "spread": Param(0.15, 0.0, 0.5, "± share between pieces", CHOSEN)},
           (7, 13), (1,), "experiment"),
        _g("G4", BODY,
           "Если микротрещин много — камни начинают вылетать",
           "When micro-cracks are many, stones start to come loose",
           {"crack_threshold": Param(0.5, 0.2, 0.9, "share", CHOSEN),
            "stone_rate": Param(1.0, 0.1, 5.0, "share/year per excess", CHOSEN)},
           (1, 12), (1, 9), "experiment + operation"),
        _g("G5", BEHAVIOUR,
           "Прогрев до ≈85 °C закрывает долю микротрещин",
           "Heating to ≈85 °C closes a share of the micro-cracks",
           {"temperature": Param(85.0, 60.0, 90.0, "°C", PUBLISHED),
            "efficiency": Param(0.5, 0.0, 1.0, "share closed", FITTED),
            "age_weakening": Param(0.02, 0.0, 0.1, "1/year", CHOSEN)},
           (6, 12), (1, 3, 8), "experiment"),
        _g("G6", BEHAVIOUR,
           "Повторный прогрев не теряет силу",
           "Repeated heating keeps its effect",
           None, (12,), (1,), "experiment"),
        _g("G7", BEHAVIOUR,
           "Греть не слишком рано и не слишком поздно",
           "Heat neither too early nor too late",
           {"window_start": Param(0.8, 0.3, 1.0, "share of crack threshold", CHOSEN),
            "min_gap": Param(6.0, 1.0, 24.0, "months", CHOSEN)},
           (6, 11), (1,), "experiment (qualitative)"),
        _g("G8", LIMIT,
           "Вылетевший камень прогревом не вернуть",
           "A lost stone cannot be returned by heating",
           None, (12,), (1,), "follows from the mechanism"),
        _g("G9", LIMIT,
           "Нынешняя машина греет слишком медленно для практики",
           "The present machine heats too slowly to be practical",
           None, (6,), (1,), "experiment"),
        _g("G10", FAILURE,
           "Конец жизни слоя: потеря камней выше порога → перекладка",
           "End of life: stone loss above the threshold → resurfacing",
           {"stone_threshold": Param(0.2, 0.05, 0.5, "share", CHOSEN)},
           (12, 15), (9,), "operation (RWS practice)"),
        _g("G11", BODY,
           "Над мостовым стыком — много мелких трещин вместо одной, легко заживают",
           "Over the bridge joint: many small cracks instead of one, easy to heal",
           None, (3, 12), (1,), "experiment"),
    )
    blindness = (
        "traffic per lane",
        "inspection data after 2013",
        "salt and frost per year",
        "layer thickness",
        "state of the section today",
    )
    return Genome("A58-trial-section", genes, blindness)


@dataclass
class State:
    """Судьба одного участка. Меняется каждый месяц, геном — нет."""

    pieces: list                       # множитель скорости трещин у каждого куска (хаос)
    age: float = 0.0                   # a — годы
    cracks: list = field(default_factory=list)   # m по кускам
    stones: list = field(default_factory=list)   # s по кускам
    heatings: int = 0                  # n
    month: int = 0
    last_heating: int = -10**6         # месяц последнего прогрева
    history: list = field(default_factory=list)  # записи: (месяц, событие)

    @property
    def mean_cracks(self) -> float:
        return sum(self.cracks) / len(self.cracks)

    @property
    def mean_stones(self) -> float:
        return sum(self.stones) / len(self.stones)


def new_state(genome: Genome, rng: random.Random) -> State:
    """Новый слой. У каждого куска своя скорость трещин (внутренний хаос, G3 spread)."""
    spread = genome.value("G3", "spread")
    pieces = [max(0.1, 1.0 + rng.uniform(-spread, spread)) for _ in range(PIECES)]
    return State(pieces=pieces, cracks=[0.0] * PIECES, stones=[0.0] * PIECES)


def healing_efficiency(genome: Genome, age: float) -> float:
    """Регуляция: старый битум течёт хуже, поэтому прогрев закрывает меньшую долю.

    Сам ген G5 при этом не меняется — меняется только его проявление
    на этом участке.
    """
    base = genome.value("G5", "efficiency")
    weakening = genome.value("G5", "age_weakening")
    return base * max(0.2, 1.0 - weakening * age)


def step(genome: Genome, state: State, heat: bool) -> bool:
    """Один месяц жизни участка. Возвращает True, если слой ещё жив."""
    growth = genome.value("G3", "growth")
    age_factor = genome.value("G3", "age_factor")
    threshold = genome.value("G4", "crack_threshold")
    stone_rate = genome.value("G4", "stone_rate")

    state.month += 1
    state.age += 1 / 12

    if heat:
        efficiency = healing_efficiency(genome, state.age)
        state.heatings += 1
        state.last_heating = state.month
        state.history.append((state.month, "heating"))

    for i, speed in enumerate(state.pieces):
        crack = state.cracks[i] + growth * speed * (1 + age_factor * state.age) / 12
        if heat:
            crack *= 1 - efficiency          # G5: трещины закрываются
        crack = min(crack, 1.0)
        state.cracks[i] = crack
        if crack > threshold:                # G4: камни начинают вылетать
            state.stones[i] = min(1.0, state.stones[i] + stone_rate * (crack - threshold) / 12)
        # G8: камни назад не возвращаются — s только растёт.

    alive = state.mean_stones < genome.value("G10", "stone_threshold")
    if not alive:
        state.history.append((state.month, "end of life"))
    return alive
