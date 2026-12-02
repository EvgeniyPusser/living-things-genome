"""
embody.py — воплощение генотипа H-01 в конкретный дом (фенотип).

embody(seed) выбирает значение каждого гена-варианта и гена-диапазона, затем:
    1. согласует выборы между собой (регуляция: газовый котёл без газа невозможен и т. п.);
    2. считает программу — какие комнаты и какой площади;
    3. строит пятно этажей на сетке 1,2 м, ставит лестницу, холл и выращивает комнаты;
    4. ставит каркас, 12 панелей F-01…F-12 с датчиками M-01…M-12, центры и прочие датчики;
    5. прокладывает сети кратчайшими путями по клеткам;
    6. проверяет программу и Конституцию.

Одинаковый seed — тот же дом. Это не строительный проект: размеры и трассы условны.
"""

from __future__ import annotations

import math
import random
from collections import deque

import genes_db as G

CELL = 1.2  # м, ген 3.1
CELL_AREA = CELL * CELL

# Минимальная площадь двухэтажного дома (спальни, жильцы) → м², ген 2.7 (NDSS Table 1)
NDSS_GIA = {(2, 4): 79, (3, 4): 84, (3, 5): 93, (3, 6): 102, (4, 5): 97, (4, 6): 106, (4, 7): 115, (4, 8): 124}
NDSS_STORAGE = {2: 2.0, 3: 2.5, 4: 3.0}  # ген 2.14

HABITABLE = {"living", "kitchen-living", "kitchen-diner", "kitchen", "dining", "bed-double", "bed-single", "study"}
WET = {"kitchen", "kitchen-living", "kitchen-diner", "bath", "ensuite", "wc", "plant"}

ROOM_NAMES = {
    "entrance": ("Прихожая", "Entrance hall"), "living": ("Гостиная", "Living room"),
    "kitchen-living": ("Кухня-гостиная", "Kitchen-living"), "kitchen-diner": ("Кухня-столовая", "Kitchen-diner"),
    "kitchen": ("Кухня", "Kitchen"), "dining": ("Столовая", "Dining"), "wc": ("Туалет", "WC"),
    "plant": ("Техническая", "Plant room"), "study": ("Кабинет", "Study"),
    "bed-double": ("Спальня (2 места)", "Double bedroom"), "bed-single": ("Спальня (1 место)", "Single bedroom"),
    "bath": ("Ванная", "Bathroom"), "ensuite": ("Ванная при спальне", "En-suite"), "storage": ("Кладовая", "Storage"),
}

SIDE_VEC = {"N": (0, 1), "S": (0, -1), "E": (1, 0), "W": (-1, 0)}  # y вверх = север


# --- 1. выбор генов ------------------------------------------------------------
def choose(seed: int) -> dict:
    rng = random.Random(seed)
    picked = {}
    for g in G.all_genes():
        if G.kind(g["value"]) in ("options", "range"):
            options = G.choices(g["id"])
            picked[g["id"]] = options[rng.randrange(len(options))]
    return picked


def regulate(c: dict) -> list[dict]:
    """Согласовать выборы. Возвращает записи о поправках."""
    notes = []

    def fix(gid, new, ru, en):
        if c[gid] != new:
            notes.append({"gene": gid, "from": c[gid], "to": new, "ru": ru, "en": en})
            c[gid] = new

    if c["6.20"] == "gas" and c["1.21"] == "none":
        fix("6.20", "ashp", "газового котла нет без газа → воздушный тепловой насос", "no gas boiler without gas → air-source heat pump")
    if c["6.12"] == "combi" and c["6.20"] != "gas":
        fix("6.12", "hp" if c["6.20"] in ("ashp", "gshp") else "cylinder", "проточный котёл только с газом", "combi boiler needs gas")
    if c["6.12"] == "hp" and c["6.20"] not in ("ashp", "gshp"):
        fix("6.12", "cylinder", "бойлер теплового насоса без насоса невозможен", "heat-pump cylinder needs a heat pump")
    b = int(c["2.5"])
    p_lo, p_hi = min(p for (bb, p) in NDSS_GIA if bb == b), max(p for (bb, p) in NDSS_GIA if bb == b)
    p = min(max(int(c["2.6"]), p_lo), p_hi)
    fix("2.6", str(p), f"жильцов для {b} спален: от {p_lo} до {p_hi}", f"occupants for {b} bedrooms: {p_lo} to {p_hi}")
    if c["3.3"] in ("court", "U") and c["3.10"] == "smaller":
        fix("3.10", "same", "у дома со двором или П второй этаж такой же", "courtyard and U houses keep the same upper floor")
    if c["6.4"] == "ups-pv" and c["6.6"] == "none":
        fix("6.6", "3", "резерв с солнечными панелями требует панелей на крыше", "PV backup needs roof PV")
    return notes


# --- 2. программа ------------------------------------------------------------------
CIRC = 1.12              # холл и стены сверх площади комнат (придумано)
STAIR_AREA = 6 * CELL_AREA
# Меньше этого гостиную, кухню и т. п. не ужимаем при подгонке под норму (придумано)
FLEX_MIN = {"entrance": 2.0, "living": 11.0, "kitchen-living": 16.0, "kitchen-diner": 11.0, "kitchen": 5.0,
            "dining": 5.0, "plant": 2.0, "study": 5.0}
def programme(c: dict) -> dict:
    b, p = int(c["2.5"]), int(c["2.6"])
    margin = 1 + c["2.8"] / 100
    doubles = max(1, min(b, p - b))
    singles = b - doubles
    ground, upper = [("entrance", c["2.27"])], []
    kitchen = c["2.17"]
    if kitchen == "open":
        ground.append(("kitchen-living", c["2.16"] + c["2.18"]))
        ground.append(("dining", c["2.19"]))
    elif kitchen == "diner":
        ground.append(("living", c["2.16"]))
        ground.append(("kitchen-diner", c["2.18"] + c["2.19"]))
    else:
        ground += [("living", c["2.16"]), ("kitchen", c["2.18"]), ("dining", c["2.19"])]
    if c["2.20"] == "yes":
        ground.append(("wc", 1.8))
    ground.append(("plant", c["2.24"]))
    if c["2.25"] == "ground":
        ground.append(("study", 7.5))
    bedrooms = [("bed-double", 11.5 * margin)] * doubles + [("bed-single", 7.5 * margin)] * singles
    if c["2.26"] == "yes":
        ground.append(bedrooms.pop())
    upper += bedrooms
    upper.append(("bath", c["2.22"]))
    if c["2.21"] == "2":
        upper.append(("ensuite", 3.5))
    upper.append(("storage", NDSS_STORAGE[b]))
    if c["2.25"] == "upper":
        upper.append(("study", 7.5))
    gia_min = NDSS_GIA[(b, p)]
    gia_target = round(gia_min * margin, 1)
    # Подогнать программу под норму: спальни, ванные и кладовая не трогаем,
    # остальные комнаты ужимаются в одной пропорции, но не меньше FLEX_MIN.
    budget = (gia_target - 2 * STAIR_AREA) / CIRC
    flex = sum(a for k, a in ground + upper if k in FLEX_MIN)
    fixed = sum(a for k, a in ground + upper if k not in FLEX_MIN)
    scale = 1.0 if flex <= 0 else min(1.0, max(0.0, (budget - fixed) / flex))
    if scale < 1:
        ground = [(k, max(FLEX_MIN[k], a * scale) if k in FLEX_MIN else a) for k, a in ground]
        upper = [(k, max(FLEX_MIN[k], a * scale) if k in FLEX_MIN else a) for k, a in upper]
    # если второй этаж такой же, как первый, уравнять этажи: кабинет туда, где места больше нужно
    if c["3.10"] == "same":
        g_sum, u_sum = sum(a for _, a in ground), sum(a for _, a in upper)
        study = next((r for r in ground + upper if r[0] == "study"), None)
        if study and study in ground and g_sum - u_sum > study[1]:
            ground.remove(study)
            upper.append(study)
        elif study and study in upper and u_sum - g_sum > study[1]:
            upper.remove(study)
            ground.append(study)
    return {"bedrooms": b, "persons": p, "doubles": doubles, "singles": singles, "gia_min": gia_min,
            "gia_target": gia_target, "scale": round(scale, 2), "ground": ground, "upper": upper}


# --- 3. пятно, лестница, холл, комнаты ---------------------------------------------------
FILL = {"rect": 1.0, "L": 0.75, "U": 0.78, "court": 0.78, "stepped": 0.85, "T": 0.7}


def shape_mask(shape: str, w: int, d: int) -> set:
    cells = set()
    for x in range(w):
        for y in range(d):
            fx, fy = (x + 0.5) / w, (y + 0.5) / d
            cut = False
            if shape == "L":
                cut = fx > 0.55 and fy > 0.5
            elif shape == "U":
                cut = 1 / 3 < fx < 2 / 3 and fy > 0.5
            elif shape == "court":
                cut = 1 / 3 < fx < 2 / 3 and 1 / 3 < fy < 2 / 3
            elif shape == "stepped":
                cut = (fx > 0.66 and fy < 0.33) or (fx < 0.25 and fy > 0.75)
            elif shape == "T":
                cut = (fx < 1 / 3 or fx > 2 / 3) and fy < 0.5
            if not cut:
                cells.add((x, y))
    return cells


def footprint(shape: str, aspect: float, need_cells: int) -> tuple[set, int, int]:
    """Самое маленькое пятно нужной формы, где клеток не меньше need_cells, а стороны близки к aspect."""
    low = 6 if shape in ("court", "U", "T") else 5
    best = None
    for d in range(low, 40):
        for w in range(max(low, d), 60):
            ratio = w / d
            if abs(ratio - aspect) > 0.35 and not (aspect < 1.2 and w == d):
                continue
            n = len(shape_mask(shape, w, d))
            if n < need_cells:
                continue
            key = (n, abs(ratio - aspect))
            if best is None or key < best[0]:
                best = (key, w, d)
            break  # дальше по w пятно только больше
        if best and d * d * FILL[shape] > best[0][0] * 1.5:
            break
    _, w, d = best
    return shape_mask(shape, w, d), w, d


def neighbours(cell):
    x, y = cell
    return [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]


def exterior(cell, mask) -> list[str]:
    out = []
    for side, (dx, dy) in SIDE_VEC.items():
        if (cell[0] + dx, cell[1] + dy) not in mask:
            out.append(side)
    return out


def place_stair(mask_g, mask_u, w, d, where, long_x: bool) -> set:
    sw, sd = (3, 2) if long_x else (2, 3)
    cx, cy = sum(x for x, _ in mask_g) / len(mask_g), sum(y for _, y in mask_g) / len(mask_g)
    target = {"centre": (cx, cy), "end": (0, cy) if long_x else (cx, 0), "side": (cx, 0) if long_x else (0, cy)}[where]
    best, best_score = None, None
    for x in range(w - sw + 1):
        for y in range(d - sd + 1):
            block = {(x + i, y + j) for i in range(sw) for j in range(sd)}
            if not block <= mask_g or not block <= mask_u:
                continue
            ring = {n for c in block for n in neighbours(c)} - block
            if not ring & mask_g:
                continue
            score = (x + sw / 2 - target[0]) ** 2 + (y + sd / 2 - target[1]) ** 2
            if best is None or score < best_score:
                best, best_score = block, score
    return best


def make_hall(mask, stair, circulation, long_x: bool, shorten: int = 0) -> set:
    """Коридор у лестницы. shorten — на сколько клеток укоротить каждый конец коридора:
    короче коридор — больше места комнатам; торцевые комнаты тогда выходят в торец коридора."""
    hall = set()
    xs = [x for x, _ in stair]
    ys = [y for _, y in stair]
    # коридор вдоль длинной стороны есть всегда; «центральный холл» добавляет поперечный
    def best_line(axis_vals, coord):
        """Ряд коридора рядом с лестницей, чтобы по обе стороны оставались полосы поглубже."""
        span = sorted({cell[coord] for cell in mask})
        best, best_depth = None, -1
        for line in (min(axis_vals) - 1, max(axis_vals) + 1):
            if line not in span:
                continue
            depth = min(sum(v < line for v in span), sum(v > line for v in span))
            if depth > best_depth:
                best, best_depth = line, depth
        return best

    if long_x:
        row = best_line(ys, 1)
        hall |= {(x, y) for (x, y) in mask if y == row}
    else:
        col = best_line(xs, 0)
        hall |= {(x, y) for (x, y) in mask if x == col}
    if circulation == "central":
        if long_x:
            col = max(xs) + 1 if any((max(xs) + 1, y) in mask for y in ys) else min(xs) - 1
            hall |= {(x, y) for (x, y) in mask if x == col}
        else:
            row = max(ys) + 1 if any((x, max(ys) + 1) in mask for x in xs) else min(ys) - 1
            hall |= {(x, y) for (x, y) in mask if y == row}
    hall -= stair
    if not any(n in hall for c in stair for n in neighbours(c)):
        # коридор не прошёл рядом с лестницей (узкое пятно) — площадка вокруг лестницы
        hall |= {n for c in stair for n in neighbours(c) if n in mask} - stair
    for _ in range(shorten):
        tips = {h for h in hall if sum(n in hall for n in neighbours(h)) <= 1
                and not any(n in stair for n in neighbours(h))}
        hall -= tips
    # оставить самую большую связную часть, касающуюся лестницы
    best = set()
    left = set(hall)
    while left:
        start = left.pop()
        seen, queue = {start}, deque([start])
        while queue:
            for n in neighbours(queue.popleft()):
                if n in left:
                    left.discard(n)
                    seen.add(n)
                    queue.append(n)
        touches = any(n in stair for cell in seen for n in neighbours(cell))
        if touches and len(seen) > len(best):
            best = seen
    return best


def components(cells: set) -> list[set]:
    left, out = set(cells), []
    while left:
        start = min(left)
        left.discard(start)
        comp, queue = {start}, deque([start])
        while queue:
            for n in neighbours(queue.popleft()):
                if n in left:
                    left.discard(n)
                    comp.add(n)
                    queue.append(n)
        out.append(comp)
    return out


def band_rooms(mask, stair, hall, rooms, long_x, rng, entrance_side=None, prefer_side=None) -> list[dict]:
    """Нарезка полос на комнаты.

    Коридор делит этаж на полосы (связные куски без холла и лестницы). Каждой полосе
    достаются комнаты; полоса режется поперёк — столбцами от коридора до наружной стены —
    на куски, пропорциональные нужным площадям. Так комнаты выходят и в холл, и к окну,
    а лишних клеток не остаётся.
    """
    free = set(mask) - stair - hall
    segs = []
    for comp in components(free):
        xs = {cell[0] for cell in comp}
        ys = {cell[1] for cell in comp}
        along = 0 if len(xs) >= len(ys) else 1  # резать поперёк длинной стороны полосы
        cols = sorted({cell[along] for cell in comp})
        exterior_sides = {sd for cell in comp for sd in exterior(cell, mask)}
        segs.append({"cells": comp, "cols": cols, "along": along, "rooms": [], "load": 0.0, "sides": exterior_sides})
    # распределить комнаты по полосам: сначала прихожая, потом каждой полосе по комнате, потом по свободному месту
    order = sorted(rooms, key=lambda r: (r[0] != "entrance", -r[1] - rng.random()))
    for kind, target in order:
        empty = [sg for sg in segs if not sg["rooms"]]
        if kind != "entrance" and empty:
            sg = max(empty, key=lambda sg: len(sg["cells"]) + rng.random())
            sg["rooms"].append((kind, target))
            sg["load"] += target
            continue
        def score(sg):
            room_left = len(sg["cells"]) * CELL_AREA - sg["load"] - target
            slots = len(sg["cols"]) - len(sg["rooms"])
            s = room_left + rng.random() * 3
            if slots <= 0:
                s -= 1000
            if kind == "entrance" and entrance_side in sg["sides"]:
                s += 500
            if prefer_side and kind in ("living", "kitchen-living") and prefer_side in sg["sides"]:
                s += 8
            return s
        sg = max(segs, key=score)
        sg["rooms"].append((kind, target))
        sg["load"] += target
    placed = []
    for sg in segs:
        if not sg["rooms"]:
            continue
        rs = sg["rooms"][:]
        rng.shuffle(rs)
        along = sg["along"]
        if any(k == "entrance" for k, _ in rs):  # прихожая — в конец полосы, ближний к входу
            ent = next(r for r in rs if r[0] == "entrance")
            rs.remove(ent)
            vec = SIDE_VEC.get(entrance_side, (0, 0))
            toward_start = (vec[along] < 0)
            rs = [ent] + rs if toward_start else rs + [ent]
        col_cells = {col: sorted(cell for cell in sg["cells"] if cell[along] == col) for col in sg["cols"]}
        total = len(sg["cells"])
        # спальням — вес с запасом над нормой, чтобы округление по столбцам не опустило их ниже нормы
        weight = [max(t, MIN_AREA.get(k, 0) * 1.12) for k, t in rs]
        want = sum(weight)
        bounds, acc = [], 0.0
        for t in weight:
            acc += t / want * total
            bounds.append(acc)
        groups = [set() for _ in rs]
        filled, i = 0, 0
        cols_left = len(sg["cols"])
        for col in sg["cols"]:
            rooms_after = len(rs) - i - 1
            # перейти к следующей комнате, если эта набрала свою долю и столбцов хватит остальным
            # спальня не отпускает столбцы, пока не набрала норму
            enough = len(groups[i]) * CELL_AREA >= MIN_AREA.get(rs[i][0], 0)
            if groups[i] and enough and filled >= bounds[i] - len(col_cells[col]) / 2 and i < len(rs) - 1:
                i += 1
            elif cols_left <= rooms_after and groups[i] and i < len(rs) - 1:
                i += 1
            groups[i] |= set(col_cells[col])
            filled += len(col_cells[col])
            cols_left -= 1
        for (kind, target), cells in zip(rs, groups):
            placed.append({"kind": kind, "target": round(target, 1), "need": math.ceil(target / CELL_AREA - 1e-9),
                           "cells": cells, "through": False})
    # комнаты, которым не нашлось полосы
    assigned = [k for sg in segs for k, _ in sg["rooms"]]
    for kind, target in rooms:
        if kind in assigned:
            assigned.remove(kind)
        else:
            placed.append({"kind": kind, "target": round(target, 1), "need": 1, "cells": set(), "through": True})
    for _ in range(2):  # прорубка коридора может разрезать комнату — склеить и проверить выход ещё раз
        fix_access(placed, hall, stair, mask)
        mend_pieces(placed, hall)
    prune_hall(placed, hall, stair)
    # порядок как в программе (для стабильных номеров комнат)
    rank = {k: n for n, (k, _) in enumerate(rooms)}
    placed.sort(key=lambda r: rank[r["kind"]])
    return placed


def mend_pieces(placed, hall) -> None:
    """Комната должна быть одним куском. Если нарезка или коридор разрезали её,
    оставляем самый большой кусок (а при равенстве — тот, что выходит в холл), остальные отдаём соседу."""
    changed = True
    while changed:
        changed = False
        for room in placed:
            parts = components(room["cells"])
            if len(parts) < 2:
                continue
            parts.sort(key=lambda part: (len(part), any(m in hall for c in part for m in neighbours(c))), reverse=True)
            for piece in parts[1:]:
                border = {m for c in piece for m in neighbours(c)}
                takers = [r for r in placed if r is not room and border & r["cells"]]
                room["cells"] -= piece
                if takers:
                    max(takers, key=lambda r: (len(border & r["cells"]), r["kind"]))["cells"] |= piece
                else:
                    hall |= piece
            changed = True


def fix_access(placed, hall, stair, mask) -> None:
    """Комнате без выхода в холл — продлить холл к ней кратчайшим путём через соседние комнаты."""
    for room in placed:
        cells = room["cells"]
        if not cells or any(m in hall for c in cells for m in neighbours(c)):
            continue
        queue = deque((h, []) for h in sorted(hall))
        seen = set(hall)
        path = None
        while queue and path is None:
            cell, trail = queue.popleft()
            for n in neighbours(cell):
                if n in cells:
                    path = trail
                    break
                if n in mask and n not in stair and n not in seen:
                    seen.add(n)
                    queue.append((n, trail + [n]))
        for cell in path or []:
            hall.add(cell)
            for r in placed:
                r["cells"].discard(cell)


def prune_hall(placed, hall, stair) -> None:
    """Отрезать тупиковые концы коридора и отдать их соседним комнатам, если они никому не нужны для выхода."""
    changed = True
    while changed:
        changed = False
        for h in sorted(hall):
            if any(n in stair for n in neighbours(h)):
                continue
            if sum(n in hall for n in neighbours(h)) > 1:
                continue  # не тупик
            rooms_here = [r for r in placed if any(n in r["cells"] for n in neighbours(h))]
            if not rooms_here:
                continue
            needed = False
            for r in rooms_here:
                contacts = {m for x in r["cells"] for m in neighbours(x) if m in hall}
                if contacts <= {h}:
                    needed = True
            if needed:
                continue
            taker = min(rooms_here, key=lambda r: (len(r["cells"]) / max(1, r["need"]), r["kind"]))
            hall.discard(h)
            taker["cells"].add(h)
            changed = True


def connected(cells: set) -> bool:
    if not cells:
        return True
    start = next(iter(cells))
    seen, queue = {start}, deque([start])
    while queue:
        for n in neighbours(queue.popleft()):
            if n in cells and n not in seen:
                seen.add(n)
                queue.append(n)
    return len(seen) == len(cells)


def finish_rooms(placed, mask, hall, floor: int, start_index: int) -> list[dict]:
    out = []
    for n, r in enumerate(placed):
        cells = r["cells"]
        ext = sorted({s for c in cells for s in exterior(c, mask)})
        touches_hall = any(m in hall for c in cells for m in neighbours(c))
        ru, en = ROOM_NAMES[r["kind"]]
        out.append({"id": f"SP-{start_index + n}", "kind": r["kind"], "ru": ru, "en": en, "floor": floor,
                    "cells": sorted(cells), "area": round(len(cells) * CELL_AREA, 1), "target": r["target"],
                    "exterior": ext, "hall": touches_hall and not r["through"]})
    return out


ATTEMPTS = 15
SHORTEN = (0, 1, 2, 3, 99)  # 99 — только площадка у лестницы, коридор прорубается к комнатам по нужде
MIN_AREA = {"bed-double": 11.5, "bed-single": 7.5}


def layout_penalty(rooms) -> float:
    """Чем хуже раскладка, тем больше: недостача площади, комнаты без окна и без выхода в холл."""
    p = 0.0
    for r in rooms:
        lack = max(0.0, r["target"] - r["area"])
        p += lack * (3 if r["kind"].startswith("bed") else 2 if r["kind"] in HABITABLE else 1)
        p += 40 * max(0.0, MIN_AREA.get(r["kind"], 0) - r["area"])
        if r["kind"] in HABITABLE and not r["exterior"]:
            p += 15
        if not r["hall"]:
            p += 100
        if not r["cells"]:
            p += 200
        if r["kind"] == "entrance" and not r["exterior"]:
            p += 100
    return p


# --- 4. каркас, панели, датчики, центры ------------------------------------------------
def columns(mask, bay_cells: int) -> list[tuple[int, int]]:
    pts = set()
    xs = [x for x, _ in mask]
    ys = [y for _, y in mask]
    for gx in range(min(xs), max(xs) + 2, bay_cells):
        for gy in range(min(ys), max(ys) + 2, bay_cells):
            if any(c in mask for c in ((gx, gy), (gx - 1, gy), (gx, gy - 1), (gx - 1, gy - 1))):
                pts.add((gx, gy))
    for (x, y) in mask:  # углы пятна
        for (px, py) in ((x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)):
            around = [(px, py), (px - 1, py), (px, py - 1), (px - 1, py - 1)]
            inside = sum(a in mask for a in around)
            if inside in (1, 3):
                pts.add((px, py))
    return sorted(pts)


def perimeter_edges(mask) -> list[dict]:
    edges = []
    for (x, y) in mask:
        for side in exterior((x, y), mask):
            edges.append({"cell": (x, y), "side": side})
    return edges


def panels(mask) -> list[dict]:
    edges = perimeter_edges(mask)
    cx = sum(x for x, _ in mask) / len(mask) + 0.5
    cy = sum(y for _, y in mask) / len(mask) + 0.5

    def angle(e):
        x, y = e["cell"]
        dx, dy = SIDE_VEC[e["side"]]
        return math.atan2(y + 0.5 + dy * 0.5 - cy, x + 0.5 + dx * 0.5 - cx)

    edges.sort(key=angle)
    out = []
    for i in range(12):
        group = edges[i * len(edges) // 12:(i + 1) * len(edges) // 12]
        sides = [e["side"] for e in group]
        out.append({"id": f"F-{i + 1:02d}", "edges": [[e["cell"][0], e["cell"][1], e["side"]] for e in group],
                    "side": max(set(sides), key=sides.count), "length": round(len(group) * CELL, 1),
                    "sensor": f"M-{i + 1:02d}"})
    return out


# --- 5. сети ---------------------------------------------------------------------------
def bfs_path(mask, start, goal) -> list:
    if start == goal:
        return [start]
    prev, queue = {start: None}, deque([start])
    while queue:
        c = queue.popleft()
        for n in neighbours(c):
            if n in mask and n not in prev:
                prev[n] = c
                if n == goal:
                    path = [n]
                    while prev[path[-1]] is not None:
                        path.append(prev[path[-1]])
                    return path[::-1]
                queue.append(n)
    return []


def centre_cell(cells):
    cx = sum(x for x, _ in cells) / len(cells)
    cy = sum(y for _, y in cells) / len(cells)
    return min(cells, key=lambda c: ((c[0] - cx) ** 2 + (c[1] - cy) ** 2, c))


NETWORKS = {
    "power": ("Электричество", "Power", lambda r: True),
    "data": ("Данные", "Data", lambda r: True),
    "water": ("Водопровод", "Water supply", lambda r: r["kind"] in WET),
    "drain": ("Канализация", "Drainage", lambda r: r["kind"] in WET),
    "heat": ("Отопление", "Heating", lambda r: r["kind"] in HABITABLE or r["kind"] in ("bath", "ensuite")),
    "air": ("Вентиляция", "Ventilation", lambda r: r["kind"] in HABITABLE or r["kind"] in WET),
    "gas": ("Газ", "Gas", lambda r: r["kind"] == "plant"),
}


def route_networks(c, floors, riser, entry) -> list[dict]:
    out = []
    names = dict(NETWORKS)
    if c["1.21"] == "none" or c["6.20"] != "gas":
        names.pop("gas")
    if c["6.39"] == "sealant":
        names["repair"] = ("Ремонтный материал", "Repair material", None)
    for key, (ru, en, serves) in names.items():
        segments, served = [], []
        for f, fl in enumerate(floors):
            start = entry if f == 0 else riser
            core_path = bfs_path(fl["mask"], start, riser) if f == 0 else [riser]
            paths = [core_path]
            if key == "repair":
                targets = [tuple(p["edges"][0][:2]) for p in fl.get("panels", [])]
                served += [p["id"] for p in fl.get("panels", [])]
            else:
                rooms = [r for r in fl["rooms"] if r["cells"] and serves(r)]
                targets = [centre_cell([tuple(x) for x in r["cells"]]) for r in rooms]
                served += [r["id"] for r in rooms]
            for t in targets:
                paths.append(bfs_path(fl["mask"], riser, t))
            cells = sorted({cc for p in paths for cc in p})
            if len(cells) > 1 or targets:
                segments.append({"floor": f, "paths": [[list(cc) for cc in p] for p in paths if len(p) > 1]})
        length = sum(len(p) - 1 for s in segments for p in s["paths"]) * CELL
        out.append({"key": key, "ru": ru, "en": en, "segments": segments, "served": served,
                    "length": round(length, 1)})
    return out


# --- 6. проверки -----------------------------------------------------------------------
def checks(c, prog, floors, pans, sensors, gia) -> list[dict]:
    rooms = [r for fl in floors for r in fl["rooms"]]
    out = []

    def add(cid, group, ok, ru, en, note=""):
        out.append({"id": cid, "group": group, "ok": bool(ok), "ru": ru, "en": en, "note": note})

    entrance = next((r for r in rooms if r["kind"] == "entrance"), None)
    add("frame", "constitution", True, "Несущий каркас есть", "Loadbearing frame present")
    add("stair", "constitution", all(fl["stair"] for fl in floors), "Лестница связывает этажи", "Stair connects the storeys")
    add("exit", "constitution", entrance is not None and entrance["exterior"] and entrance["hall"],
        "Выход наружу из прихожей", "Exit to outside from the entrance hall")
    no_access = [r["id"] for r in rooms if not r["hall"]]
    add("access", "constitution", not no_access, "Из каждой комнаты есть выход в холл (путь эвакуации)",
        "Every room opens onto the hall (escape route)", ", ".join(no_access))
    auto = c["6.11"] == "yes"
    add("rule1", "constitution", not auto,
        "Правило 1: автоматика только наблюдает, пишет и сообщает", "Rule 1: automation only observes, logs and notifies",
        "кран сам закрывается при протечке — нужно новое правило Конституции, утверждённое владельцем" if auto else "")
    add("sensors", "constitution", len(pans) == 12 and all(p["sensor"] in sensors for p in pans),
        "12 панелей, у каждой датчик влаги", "12 panels, each with a moisture sensor")
    add("gia", "programme", gia >= prog["gia_min"], f"Площадь {gia:.0f} м² ≥ нормы {prog['gia_min']} м²",
        f"Floor area {gia:.0f} m² ≥ minimum {prog['gia_min']} m²")
    target = prog["gia_target"]
    add("compact", "programme", gia <= target * 1.2, f"Площадь {gia:.0f} м² не больше цели {target:.0f} м² + 20 %",
        f"Floor area {gia:.0f} m² within target {target:.0f} m² + 20 %")
    broken = [r["id"] for r in rooms if not r["cells"] or not connected({tuple(x) for x in r["cells"]})]
    add("whole", "programme", not broken, "Каждая комната — один непустой кусок", "Every room is one non-empty piece",
        ", ".join(broken))
    small = [r["id"] for r in rooms if (r["kind"] == "bed-double" and r["area"] < 11.5) or (r["kind"] == "bed-single" and r["area"] < 7.5)]
    add("bedrooms", "programme", not small, "Спальни не меньше нормы", "Bedrooms at least the minimum", ", ".join(small))
    dark = [r["id"] for r in rooms if r["kind"] in HABITABLE and not r["exterior"]]
    add("daylight", "programme", not dark, "У жилых комнат есть наружная стена (окно)",
        "Habitable rooms have an outside wall (window)", ", ".join(dark))
    escape = [r["id"] for r in rooms if r["floor"] == 1 and r["kind"] in HABITABLE and not r["exterior"]]
    add("escape", "programme", not escape, "Наверху у жилых комнат возможно окно для эвакуации",
        "Upstairs habitable rooms can have an escape window", ", ".join(escape))
    clear = c["3.11"] - 0.3
    add("height", "programme", clear >= 2.3, f"Чистая высота {clear:.1f} м ≥ 2,3 м", f"Clear height {clear:.1f} m ≥ 2.3 m")
    return out


GROWTHS = 4
GROWTH_STEP = 0.06


def trim_around(mask: set, stair: set, cells: int) -> set:
    """Второй этаж меньше первого: оставить cells клеток, ближайших к лестнице (обход в ширину)."""
    keep, queue = set(stair), deque(sorted(stair))
    while queue and len(keep) < cells:
        for n in neighbours(queue.popleft()):
            if n in mask and n not in keep and len(keep) < cells:
                keep.add(n)
                queue.append(n)
    return keep


def trim_far(mask: set, stair: set, cells: int) -> set:
    """Пятно на сетке 1,2 м округляется вверх. Лишние клетки срезаем с угла, дальнего от лестницы
    (получается уступ), пока площадь не станет нужной. Пятно остаётся связным."""
    keep = set(mask)
    sx = sum(x for x, _ in stair) / len(stair)
    sy = sum(y for _, y in stair) / len(stair)
    while len(keep) > cells:
        corners = [c for c in keep if c not in stair and sum(n in keep for n in neighbours(c)) <= 2
                   and connected(keep - {c})]
        if not corners:
            break
        far = max(corners, key=lambda c: (abs(c[0] - sx) + abs(c[1] - sy), c))
        keep.discard(far)
    return keep


def layout(c, prog, seed, need_g, need_u, upper_smaller, prefer, entry_side) -> dict:
    need = max(need_g, need_u)
    mask_g, w, d = footprint(c["3.3"], c["3.4"], math.ceil(need / CELL_AREA))
    long_x = w >= d
    stair = place_stair(mask_g, mask_g, w, d, c["3.5"], long_x)
    if stair is not None:
        mask_g = trim_far(mask_g, stair, math.ceil(need / CELL_AREA))
    mask_u = set(mask_g)
    if upper_smaller and stair is not None and need_u < need_g:
        mask_u = trim_around(mask_g, stair, math.ceil(need_u / CELL_AREA))
    floors = []
    index = 1
    fits = stair is not None
    for f, (mask, rooms) in enumerate(((mask_g, prog["ground"]), (mask_u, prog["upper"]))):
        best = None
        for attempt in range(ATTEMPTS):  # несколько раскладок, берём лучшую
            hall = make_hall(mask, stair, c["3.13"], long_x, shorten=SHORTEN[attempt % len(SHORTEN)])
            placed = band_rooms(mask, stair, hall, rooms, long_x, random.Random(seed * 1000 + f * 100 + attempt),
                                entry_side if f == 0 else None, prefer)
            done = finish_rooms(placed, mask, hall, f, index)
            score = layout_penalty(done)
            if best is None or score < best[0]:
                best = (score, hall, done)
            if score == 0:
                break
        _, hall, done = best
        index += len(done)
        fits = fits and all(r["cells"] and r["area"] >= MIN_AREA.get(r["kind"], 0) and r["hall"] for r in done)
        floors.append({"floor": f, "mask": mask, "stair": sorted(stair), "hall": sorted(hall), "rooms": done})
    return {"mask_g": mask_g, "mask_u": mask_u, "w": w, "d": d, "long_x": long_x, "stair": stair,
            "floors": floors, "fits": fits,
            "penalty": sum(layout_penalty(fl["rooms"]) for fl in floors)}


# --- воплощение целиком ------------------------------------------------------------------
def embody(seed: int) -> dict:
    c = choose(seed)
    notes = regulate(c)
    prog = programme(c)
    need_g = sum(a for _, a in prog["ground"]) * CIRC + STAIR_AREA
    need_u = sum(a for _, a in prog["upper"]) * CIRC + STAIR_AREA
    upper_smaller = c["3.10"] == "smaller"
    prefer = {"sun": "S", "garden": {"N": "S", "S": "N", "E": "W", "W": "E"}[c["1.15"]], "any": None}[c["3.9"]]
    entry_side = c["1.15"] if c["3.8"] == "front" else {"N": "E", "E": "S", "S": "W", "W": "N"}[c["1.15"]]
    best = None
    for growth in range(GROWTHS):  # программа не влезла — тело дома подрастает
        k = 1 + GROWTH_STEP * growth
        body = layout(c, prog, seed, need_g * k, need_u * k, upper_smaller, prefer, entry_side)
        body["growth"] = growth
        if body["fits"]:
            best = body
            break
        # ничего не влезло целиком — берём раскладку, где недочёты и лишняя площадь вместе меньше
        excess = max(0.0, (len(body["mask_g"]) + len(body["mask_u"])) * CELL_AREA - prog["gia_target"])
        body["penalty"] += excess
        if best is None or body["penalty"] < best["penalty"]:
            best = body
    body = best
    growth = body["growth"]
    mask_g, mask_u, w, d, long_x, stair, floors = (body[k] for k in ("mask_g", "mask_u", "w", "d", "long_x", "stair", "floors"))
    pans = panels(mask_g)
    floors[0]["panels"] = pans
    floors[1]["panels"] = []
    bay_cells = round(float(c["3.2"]) / CELL)
    cols = columns(mask_g, bay_cells)

    # нервная система
    living = next((r for r in floors[0]["rooms"] if r["kind"] in ("living", "kitchen-living") and r["cells"]),
                  next(r for r in floors[0]["rooms"] if r["cells"]))
    sensors = {p["sensor"]: {"id": p["sensor"], "type": "leak", "target": p["id"], "ru": "Влага за нижним швом " + p["id"],
                             "en": "Moisture behind the lower joint of " + p["id"], "cell": p["edges"][0][:2], "floor": 0}
               for p in pans}
    sensors["R-01"] = {"id": "R-01", "type": "rain", "target": "roof", "ru": "Дождь", "en": "Rain", "cell": None, "floor": 1}
    sensors["T-01"] = {"id": "T-01", "type": "temperature", "target": living["id"], "ru": "Температура в комнате",
                       "en": "Room temperature", "cell": list(centre_cell([tuple(x) for x in living["cells"]])), "floor": 0}
    extra = 0
    for fl in floors:
        for r in fl["rooms"]:
            if not r["cells"]:
                continue
            spot = list(centre_cell([tuple(x) for x in r["cells"]]))
            wanted = []
            if c["7.13"] == "all" or (c["7.13"] == "wet" and r["kind"] in WET):
                wanted.append(("humidity", "Влажность", "Humidity"))
            if c["7.14"] == "habitable" and r["kind"] in HABITABLE or c["7.14"] == "bedrooms" and r["kind"].startswith("bed"):
                wanted.append(("co2", "CO₂", "CO₂"))
            if c["7.15"] == "yes" and r["kind"] in WET:
                wanted.append(("leak", "Протечка под прибором", "Appliance leak"))
            for t, ru, en in wanted:
                extra += 1
                sid = f"X-{extra:02d}"
                sensors[sid] = {"id": sid, "type": t, "target": r["id"], "ru": f"{ru} · {r['ru']}", "en": f"{en} · {r['en']}",
                                "cell": spot, "floor": fl["floor"]}
    plant = next(r for r in floors[0]["rooms"] if r["kind"] == "plant")
    riser = (centre_cell([tuple(x) for x in plant["cells"]]) if c["3.7"] == "wall" and plant["cells"]
             else min((tuple(h) for h in floors[0]["hall"]), key=lambda h: min(abs(h[0] - s[0]) + abs(h[1] - s[1]) for s in stair)))
    centres = [{"id": "c1", "ru": "Местный контроллер и шлюз", "en": "Local controller and gateway", "floor": 0,
                "cell": list(centre_cell([tuple(x) for x in plant["cells"]]) if plant["cells"] else riser)}]
    if c["7.12"] == "yes":
        centres.append({"id": "c2", "ru": "Второй центр", "en": "Second centre", "floor": 1, "cell": list(riser)})
    side_cells = [cell for cell in mask_g if c["6.42"] in exterior(cell, mask_g)]
    entry = min(side_cells, key=lambda cell: abs(cell[0] - riser[0]) + abs(cell[1] - riser[1]))
    nets = route_networks(c, floors, riser, entry)

    gia = round(sum(len(fl["mask"]) for fl in floors) * CELL_AREA, 1)
    chk = checks(c, prog, floors, pans, sensors, gia)
    constitution_ok = all(x["ok"] for x in chk if x["group"] == "constitution")
    for fl in floors:
        fl["mask"] = sorted(fl["mask"])
    return {
        "seed": seed, "choices": c, "regulation": notes, "programme": prog,
        "grid": {"cell": CELL, "w": w, "d": d, "long_x": long_x}, "floors": floors,
        "columns": cols, "bay": float(c["3.2"]), "panels": pans, "sensors": list(sensors.values()),
        "centres": centres, "riser": list(riser), "entry": list(entry), "networks": nets,
        "metrics": {"gia": gia, "footprint": round(len(mask_g) * CELL_AREA, 1),
                    "perimeter": round(len(perimeter_edges(mask_g)) * CELL, 1), "rooms": sum(len(fl["rooms"]) for fl in floors),
                    "columns": len(cols), "sensors": len(sensors), "network_length": round(sum(n["length"] for n in nets), 1)},
        "checks": chk, "constitution_ok": constitution_ok, "growth": growth,
    }
