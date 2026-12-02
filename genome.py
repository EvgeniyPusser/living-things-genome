"""
genome.py — общее устройство генома Living Things.

Геном объекта состоит из:
- генов (Gene): правил с числами, источниками и уровнем доказанности;
- «слепоты»: списка того, что при выведении генов НЕ измерялось.

Геном неизменяем (core). Судьба конкретной особи хранится отдельно,
в State, и меняет только проявление генов (регуляция), но не сами гены.

Новый геном для «потомка» получается мутацией (mutate): числа немного
сдвигаются в допустимых пределах, слепота передаётся целиком.
"""

from __future__ import annotations

import hashlib
import json
import random
from dataclasses import dataclass, field, replace
from types import MappingProxyType

# Статусы чисел внутри генов: откуда взято число.
PUBLISHED = "published"   # из публикации
FITTED = "fitted"         # подобрано калибровкой под опубликованные итоги
CHOSEN = "chosen"         # выбрано нами, данных нет

# Виды генов.
BODY, BEHAVIOUR, LIMIT, FAILURE = "body", "behaviour", "limit", "failure"


@dataclass(frozen=True)
class Param:
    """Число внутри гена.

    value — значение; low/high — допустимый разброс (для хаоса и мутаций);
    unit — единицы; status — откуда число (PUBLISHED, FITTED или CHOSEN).
    """

    value: float
    low: float
    high: float
    unit: str
    status: str

    def __post_init__(self) -> None:
        if not self.low <= self.value <= self.high:
            raise ValueError(f"value {self.value} вне пределов [{self.low}, {self.high}]")
        if self.status not in (PUBLISHED, FITTED, CHOSEN):
            raise ValueError(f"неизвестный статус {self.status}")


@dataclass(frozen=True)
class Gene:
    """Одно правило генома.

    id — короткий код (G1, G2…); kind — вид (тело, поведение, предел, провал);
    text — формулировка {'ru': ..., 'en': ...};
    params — числа гена (только для чтения);
    passport_fields — номера полей паспорта, из которых ген взят;
    sources — номера источников паспорта; evidence — уровень доказанности.
    """

    id: str
    kind: str
    text: dict
    params: MappingProxyType = field(default_factory=lambda: MappingProxyType({}))
    passport_fields: tuple = ()
    sources: tuple = ()
    evidence: str = ""

    def __post_init__(self) -> None:
        if self.kind not in (BODY, BEHAVIOUR, LIMIT, FAILURE):
            raise ValueError(f"неизвестный вид гена {self.kind}")
        # Делаем числа гена неизменяемыми.
        object.__setattr__(self, "params", MappingProxyType(dict(self.params)))
        object.__setattr__(self, "text", MappingProxyType(dict(self.text)))


@dataclass(frozen=True)
class Genome:
    """Геном объекта: неизменяемый набор генов + слепота + родословная."""

    object_id: str
    genes: tuple
    blindness: tuple = ()
    parent_id: str | None = None

    def gene(self, gene_id: str) -> Gene:
        """Найти ген по коду."""
        for g in self.genes:
            if g.id == gene_id:
                return g
        raise KeyError(gene_id)

    def value(self, gene_id: str, name: str) -> float:
        """Значение числа `name` в гене `gene_id`."""
        return self.gene(gene_id).params[name].value

    def fingerprint(self) -> str:
        """Отпечаток генома (SHA-256). Не меняется, пока геном не мутировал."""
        payload = [
            [g.id, g.kind, {k: [p.value, p.low, p.high] for k, p in sorted(g.params.items())}]
            for g in self.genes
        ]
        raw = json.dumps([self.object_id, payload, list(self.blindness)], sort_keys=True)
        return hashlib.sha256(raw.encode()).hexdigest()

    def to_dict(self) -> dict:
        """Геном в виде словаря (для страницы и записи в файл)."""
        return {
            "object_id": self.object_id,
            "parent_id": self.parent_id,
            "fingerprint": self.fingerprint(),
            "blindness": list(self.blindness),
            "genes": [
                {
                    "id": g.id, "kind": g.kind, "text": dict(g.text),
                    "params": {k: vars(p) for k, p in g.params.items()},
                    "passport_fields": list(g.passport_fields),
                    "sources": list(g.sources), "evidence": g.evidence,
                }
                for g in self.genes
            ],
        }


def with_params(genome: Genome, gene_id: str, **values: float) -> Genome:
    """Новый геном, где у гена `gene_id` заменены значения чисел.

    Нужен калибровке: подобранное число записывается в НОВЫЙ геном,
    старый не меняется.
    """
    genes = []
    for g in genome.genes:
        if g.id == gene_id:
            params = dict(g.params)
            for name, v in values.items():
                p = params[name]
                params[name] = replace(p, value=v, low=min(p.low, v), high=max(p.high, v))
            g = replace(g, params=params)
        genes.append(g)
    return replace(genome, genes=tuple(genes))


def mutate(genome: Genome, child_id: str, rng: random.Random, strength: float = 0.05) -> Genome:
    """Геном потомка.

    Каждое число сдвигается случайно не больше чем на `strength` от своего
    допустимого разброса (high - low) и остаётся внутри [low, high].
    Слепота родителя передаётся целиком. Родитель не меняется.
    """
    genes = []
    for g in genome.genes:
        params = {}
        for name, p in g.params.items():
            step = (p.high - p.low) * strength * rng.uniform(-1.0, 1.0)
            params[name] = replace(p, value=min(p.high, max(p.low, p.value + step)))
        genes.append(replace(g, params=params))
    return Genome(child_id, tuple(genes), genome.blindness, parent_id=genome.object_id)
