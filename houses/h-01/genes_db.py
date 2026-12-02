"""
genes_db.py — генотип дома Living House H-01.

Генотип — пространство возможностей: всё, чем дом МОЖЕТ стать. Проекта нет;
конкретный дом (фенотип) собирает воплощение embody.py из этих генов.

Статусы (откуда значение):
    passport — взято из паспорта H-01 на портале (поле указано в колонке «где»)
    norm     — реальная норма; документ и пункт указаны
    invented — придумано для модели, данных нет
    unknown  — в паспорте прямо сказано, что не задано

Значение гена — одно из трёх:
    число или строка            — одно значение
    R(min, max, step)           — диапазон; воплощение берёт значение с шагом step
    O(("key", "ru", "en"), ...) — набор вариантов; воплощение выбирает один

Нормы взяты из документов Англии как один возможный участок: участок H-01 не выбран
(паспорт: «Site and climate are not yet fixed»). Другая страна — другие нормы.
"""

from __future__ import annotations

from math import prod

PASSPORT = "PASS"

SOURCES = {
    "PASS": "Living House H-01, passport on the Living Things portal, version 3 (2026-11-26), CC BY 4.0 — https://portal.living-things.org/#/passport/1b9cae28-9df7-45bd-b57a-645e5a733876",
    "NDSS": "DCLG, Technical housing standards — nationally described space standard, March 2015 — https://www.gov.uk/government/publications/technical-housing-standards-nationally-described-space-standard",
    "ADB": "HM Government, Approved Document B: Fire safety, Volume 1: Dwellings, 2019 edition — https://www.gov.uk/government/publications/fire-safety-approved-document-b",
    "ADF": "HM Government, Approved Document F: Ventilation, Volume 1: Dwellings, 2021 edition — https://www.gov.uk/government/publications/ventilation-approved-document-f",
    "ADK": "HM Government, Approved Document K: Protection from falling, collision and impact, 2013 edition — https://www.gov.uk/government/publications/protection-from-falling-collision-and-impact-approved-document-k",
    "ADL": "HM Government, Approved Document L: Conservation of fuel and power, Volume 1: Dwellings, 2021 edition — https://www.gov.uk/government/publications/conservation-of-fuel-and-power-approved-document-l",
    "EN1990": "EN 1990:2002 Eurocode — Basis of structural design",
    "EN1991": "EN 1991-1-1:2002 Eurocode 1 — Actions on structures: densities, self-weight, imposed loads for buildings",
    "ASM": "Living Building Assembly (Living Things 3D model): networks, centres c1/c2, repair network — https://evgeniypusser.github.io/living-building-assembly/",
    "INV": "Invented for the model by Claude, 2026-12-02: no data (придумано для модели, данных нет)",
}

FAMILIES = {
    "H1": ("Участок и климат", "Site and climate"),
    "H2": ("Программа", "Programme"),
    "H3": ("Планировка", "Layout"),
    "H4": ("Каркас", "Frame"),
    "H5": ("Оболочка", "Envelope"),
    "H6": ("Сети", "Networks"),
    "H7": ("Нервная система", "Nervous system"),
    "H8": ("Свойства", "Properties"),
    "H9": ("Конституция", "Constitution"),
    "H10": ("Ревизии и наследование", "Revisions and inheritance"),
    "H11": ("Судьба", "Fate"),
}


def R(lo: float, hi: float, step: float) -> dict:
    return {"min": lo, "max": hi, "step": step}


def O(*options: tuple[str, str, str]) -> dict:
    return {"options": [list(o) for o in options]}


YES_NO = (("no", "нет", "no"), ("yes", "да", "yes"))
SIDES = (("N", "север", "north"), ("E", "восток", "east"), ("S", "юг", "south"), ("W", "запад", "west"))

B = "data.details.buildings."

# Колонки: id, семейство, название RU, название EN, значение, единицы, статус, источник, где
_ROWS = [
    # --- H1 Участок и климат ---------------------------------------------
    ("1.1", "H1", "Участок", "Site", None, "", "unknown", "PASS", "data.conditions"),
    ("1.2", "H1", "Климат", "Climate", None, "", "unknown", "PASS", "data.conditions"),
    ("1.3", "H1", "Климатическая зона", "Climate zone", O(("cold", "холодная", "cold"), ("temperate", "умеренная", "temperate"), ("hot-dry", "жаркая сухая", "hot and dry"), ("hot-humid", "жаркая влажная", "hot and humid")), "", "invented", "INV", ""),
    ("1.4", "H1", "Расчётная зимняя температура", "Winter design temperature", R(-25, 5, 5), "°C", "invented", "INV", ""),
    ("1.5", "H1", "Расчётная летняя температура", "Summer design temperature", R(25, 45, 5), "°C", "invented", "INV", ""),
    ("1.6", "H1", "Осадки за год", "Annual rainfall", R(200, 1400, 200), "mm", "invented", "INV", ""),
    ("1.7", "H1", "Снеговая нагрузка", "Snow load", R(0, 2, 0.5), "kPa", "invented", "INV", ""),
    ("1.8", "H1", "Базовая скорость ветра", "Basic wind speed", R(20, 30, 2.5), "m/s", "invented", "INV", ""),
    ("1.9", "H1", "Уклон участка", "Site slope", O(("flat", "ровный", "flat"), ("gentle", "пологий", "gentle"), ("steep", "крутой", "steep")), "", "invented", "INV", ""),
    ("1.10", "H1", "Грунт", "Soil", O(("rock", "скала", "rock"), ("gravel", "гравий", "gravel"), ("sand", "песок", "sand"), ("clay", "глина", "clay"), ("fill", "слабая насыпь", "weak fill")), "", "invented", "INV", ""),
    ("1.11", "H1", "Грунтовые воды", "Groundwater", O(("deep", "глубоко", "deep"), ("shallow", "близко", "shallow")), "", "invented", "INV", ""),
    ("1.12", "H1", "Ориентация главного фасада", "Main facade orientation", O(*SIDES), "", "invented", "INV", ""),
    ("1.13", "H1", "Соседство", "Neighbours", O(("detached", "отдельно стоящий", "detached"), ("semi", "сблокирован с одним", "semi-detached"), ("terraced", "в ряду", "terraced")), "", "invented", "INV", ""),
    ("1.14", "H1", "Ширина участка", "Plot width", R(12, 30, 2), "m", "invented", "INV", ""),
    ("1.15", "H1", "Сторона подъезда", "Access side", O(*SIDES), "", "invented", "INV", ""),
    ("1.16", "H1", "Внешнее электроснабжение", "External power", "available in normal operation", "", "passport", "PASS", "data.conditions"),
    ("1.17", "H1", "Водопровод", "Water supply", "connected", "", "passport", "PASS", "data.interfaces"),
    ("1.18", "H1", "Входы среды: дождь, влажность и температура снаружи", "Environment inputs: rain, outdoor humidity, outdoor temperature", "rain, outdoor humidity, outdoor temperature", "", "passport", "PASS", B + "environmentInterface"),
    ("1.19", "H1", "Выходы: дождевая вода, теплообмен, энергия", "Outputs: drained rainwater, heat exchange, energy", "drained rainwater, heat exchange, energy consumption", "", "passport", "PASS", "data.interfaces"),
    ("1.20", "H1", "Канализация", "Sewage", O(("sewer", "городская сеть", "public sewer"), ("septic", "септик", "septic tank")), "", "invented", "INV", ""),
    ("1.21", "H1", "Газ", "Gas", O(("none", "нет", "none"), ("mains", "сетевой", "mains")), "", "invented", "INV", ""),
    ("1.22", "H1", "Связь", "Data connection", O(("fibre", "оптика", "fibre"), ("mobile", "мобильная", "mobile")), "", "invented", "INV", ""),
    # --- H2 Программа ----------------------------------------------------
    ("2.1", "H2", "Тип: дом на одну семью", "Type: single-family dwelling", "single-family dwelling", "", "passport", "PASS", B + "projectBrief"),
    ("2.2", "H2", "Этажей", "Storeys", 2, "", "passport", "PASS", B + "projectBrief"),
    ("2.3", "H2", "Стадия", "Stage", "concept", "", "passport", "PASS", "data.stage"),
    ("2.4", "H2", "Площадь дома", "Floor area", None, "m²", "unknown", "PASS", "data.characteristics"),
    ("2.5", "H2", "Спален", "Bedrooms", O(("2", "2", "2"), ("3", "3", "3"), ("4", "4", "4")), "", "invented", "INV", ""),
    ("2.6", "H2", "Жильцов", "Occupants", O(("4", "4", "4"), ("5", "5", "5"), ("6", "6", "6")), "", "invented", "INV", ""),
    ("2.7", "H2", "Минимальная площадь двухэтажного дома (спальни/жильцы → м²)", "Minimum floor area, two-storey house (bedrooms/persons → m²)", "2b4p 79 · 3b4p 84 · 3b5p 93 · 3b6p 102 · 4b5p 97 · 4b6p 106 · 4b7p 115 · 4b8p 124", "m²", "norm", "NDSS", "Table 1"),
    ("2.8", "H2", "Запас площади сверх нормы", "Floor area above the minimum", R(0, 30, 5), "%", "invented", "INV", ""),
    ("2.9", "H2", "Двухместная спальня, не меньше", "Double bedroom, at least", 11.5, "m²", "norm", "NDSS", "item 10d"),
    ("2.10", "H2", "Одноместная спальня, не меньше", "Single bedroom, at least", 7.5, "m²", "norm", "NDSS", "item 10c"),
    ("2.11", "H2", "Ширина главной спальни, не меньше", "Main double bedroom width, at least", 2.75, "m", "norm", "NDSS", "item 10e"),
    ("2.12", "H2", "Ширина других двухместных спален, не меньше", "Other double bedroom width, at least", 2.55, "m", "norm", "NDSS", "item 10e"),
    ("2.13", "H2", "Ширина одноместной спальни, не меньше", "Single bedroom width, at least", 2.15, "m", "norm", "NDSS", "item 10c"),
    ("2.14", "H2", "Встроенные кладовые (2 / 3 / 4 спальни)", "Built-in storage (2 / 3 / 4 bedrooms)", "2.0 / 2.5 / 3.0", "m²", "norm", "NDSS", "Table 1"),
    ("2.15", "H2", "Высота потолка не меньше 2,3 м на 75 % площади", "Ceiling height at least 2.3 m over 75 % of the floor area", 2.3, "m", "norm", "NDSS", "item 10i"),
    ("2.16", "H2", "Гостиная", "Living room", R(16, 30, 2), "m²", "invented", "INV", ""),
    ("2.17", "H2", "Кухня", "Kitchen arrangement", O(("open", "открытая с гостиной", "open to the living room"), ("separate", "отдельная", "separate"), ("diner", "кухня-столовая", "kitchen-diner")), "", "invented", "INV", ""),
    ("2.18", "H2", "Площадь кухни", "Kitchen area", R(8, 16, 2), "m²", "invented", "INV", ""),
    ("2.19", "H2", "Площадь столовой", "Dining area", R(8, 14, 2), "m²", "invented", "INV", ""),
    ("2.20", "H2", "Туалет на первом этаже", "Ground-floor WC", O(*YES_NO), "", "invented", "INV", ""),
    ("2.21", "H2", "Ванных наверху", "Upstairs bathrooms", O(("1", "1", "1"), ("2", "2 (одна при спальне)", "2 (one en-suite)")), "", "invented", "INV", ""),
    ("2.22", "H2", "Площадь ванной", "Bathroom area", R(4, 8, 1), "m²", "invented", "INV", ""),
    ("2.23", "H2", "Техническая зона", "Plant zone", "plant zone on the model", "", "passport", "PASS", B + "spatialProject"),
    ("2.24", "H2", "Площадь технической комнаты", "Plant room area", R(3, 8, 1), "m²", "invented", "INV", ""),
    ("2.25", "H2", "Кабинет", "Study", O(("none", "нет", "none"), ("ground", "на первом этаже", "ground floor"), ("upper", "на втором этаже", "upper floor")), "", "invented", "INV", ""),
    ("2.26", "H2", "Спальня на первом этаже", "Bedroom on the ground floor", O(*YES_NO), "", "invented", "INV", ""),
    ("2.27", "H2", "Прихожая", "Entrance hall", R(3, 8, 1), "m²", "invented", "INV", ""),
    ("2.28", "H2", "Кухня рядом с гостиной или столовой", "Kitchen next to living or dining", "rule", "", "invented", "INV", ""),
    ("2.29", "H2", "Ванная рядом со спальнями", "Bathroom next to bedrooms", "rule", "", "invented", "INV", ""),
    ("2.30", "H2", "Мокрые помещения друг над другом", "Wet rooms stacked", O(("stacked", "друг над другом", "stacked"), ("free", "свободно", "free")), "", "invented", "INV", ""),
    ("2.31", "H2", "Люди — часть системы", "People act as part of the system", "owner acknowledges events; specialist performs and closes repairs", "", "passport", "PASS", "data.subsystems"),
    ("2.32", "H2", "Владелец утверждает затраты, изменения и новые правила", "Owner approves costs, changes and new rules", "owner", "", "passport", "PASS", B + "ownerConstitution"),
    ("2.33", "H2", "Специалист подтверждает работы и возврат в строй", "Specialist confirms work and return to service", "maintenance specialist", "", "passport", "PASS", B + "ownerConstitution"),
    ("2.34", "H2", "Жильцы видят тревоги, важные для их безопасности", "Occupants see safety-relevant alerts", "occupants", "", "passport", "PASS", B + "ownerConstitution"),
    # --- H3 Планировка ---------------------------------------------------
    ("3.1", "H3", "Мелкая сетка планировки", "Planning grid", 1.2, "m", "invented", "INV", ""),
    ("3.2", "H3", "Шаг каркаса", "Structural bay", O(("3.6", "3,6 м", "3.6 m"), ("4.8", "4,8 м", "4.8 m"), ("6.0", "6,0 м", "6.0 m")), "", "invented", "INV", ""),
    ("3.3", "H3", "Форма пятна", "Footprint shape", O(("rect", "прямоугольник", "rectangle"), ("L", "Г", "L"), ("U", "П", "U"), ("court", "со двором", "courtyard"), ("stepped", "ступенчатая", "stepped"), ("T", "Т", "T")), "", "invented", "INV", ""),
    ("3.4", "H3", "Отношение сторон", "Aspect ratio", R(1.0, 2.0, 0.25), "", "invented", "INV", ""),
    ("3.5", "H3", "Место лестницы", "Stair position", O(("centre", "в центре", "centre"), ("side", "у стены", "side"), ("end", "в торце", "end")), "", "invented", "INV", ""),
    ("3.6", "H3", "Тип лестницы", "Stair type", O(("straight", "прямая", "straight"), ("quarter", "с поворотом на 90°", "quarter-turn"), ("dogleg", "двухмаршевая", "dogleg")), "", "invented", "INV", ""),
    ("3.7", "H3", "Ядро служб", "Service core", O(("with-stair", "при лестнице", "next to the stair"), ("wall", "у наружной стены", "on an outer wall")), "", "invented", "INV", ""),
    ("3.8", "H3", "Вход", "Entrance", O(("front", "с главного фасада", "main facade"), ("side", "сбоку", "side")), "", "invented", "INV", ""),
    ("3.9", "H3", "Жилые комнаты обращены", "Living rooms face", O(("sun", "к солнцу", "the sun"), ("garden", "в сад", "the garden"), ("any", "куда угодно", "any side")), "", "invented", "INV", ""),
    ("3.10", "H3", "Второй этаж", "Upper floor", O(("same", "как первый", "same as ground"), ("smaller", "меньше, с террасой", "smaller, with a terrace")), "", "invented", "INV", ""),
    ("3.11", "H3", "Высота этажа", "Storey height", R(2.7, 3.3, 0.3), "m", "invented", "INV", ""),
    ("3.12", "H3", "Ширина холла", "Hall width", 1.2, "m", "invented", "INV", ""),
    ("3.13", "H3", "Холл", "Circulation", O(("spine", "коридор вдоль дома", "spine corridor"), ("central", "центральный холл", "central hall")), "", "invented", "INV", ""),
    ("3.14", "H3", "Доля открытой планировки", "Open-plan share", R(0, 60, 20), "%", "invented", "INV", ""),
    ("3.15", "H3", "Остекление от площади пола", "Glazing to floor area", R(15, 35, 5), "%", "invented", "INV", ""),
    ("3.16", "H3", "Окно для эвакуации со второго этажа: открывание ≥ 0,33 м², ≥ 450 мм, низ ≤ 1100 мм от пола", "Escape window upstairs: opening ≥ 0.33 m², ≥ 450 mm, bottom ≤ 1100 mm above floor", 0.33, "m²", "norm", "ADB", "para 2.10"),
    ("3.17", "H3", "Начало координат: пересечение осей A/1 на уровне чистого пола", "Origin: axes A/1 at finished floor level", "A/1, FFL", "", "passport", "PASS", "data.characteristics"),
    ("3.18", "H3", "Единицы модели", "Model units", "mm", "", "passport", "PASS", "data.characteristics"),
    ("3.19", "H3", "Файл модели (план)", "Model file (planned)", "H-01-R01.ifc", "", "passport", "PASS", B + "spatialProject"),
    ("3.20", "H3", "Показать: оба этажа, каркас, фасад, техзону, трассы", "Show: both storeys, frame, facade, plant zone, service routes", "both storeys", "", "passport", "PASS", B + "spatialProject"),
    ("3.21", "H3", "Терраса или балкон", "Terrace or balcony", O(("none", "нет", "none"), ("terrace", "терраса", "ground terrace"), ("balcony", "балкон", "upper balcony")), "", "invented", "INV", ""),
    ("3.22", "H3", "Форма крыши", "Roof form", O(("flat", "плоская", "flat"), ("mono", "односкатная", "mono-pitch"), ("gable", "двускатная", "gable")), "", "invented", "INV", ""),
    ("3.23", "H3", "Выход на крышу", "Roof access", O(("none", "нет", "none"), ("hatch", "люк", "hatch")), "", "invented", "INV", ""),
    ("3.24", "H3", "Лестница: подъём ≤ 220 мм, проступь ≥ 220 мм, уклон ≤ 42°, 2R+G 550–700 мм", "Stair: rise ≤ 220 mm, going ≥ 220 mm, pitch ≤ 42°, 2R+G 550–700 mm", "220 / 220 / 42° / 550–700", "mm", "norm", "ADK", "section 1, private stair"),
    ("3.25", "H3", "Высота над лестницей", "Headroom over the stair", 2.0, "m", "norm", "ADK", "para 1.10"),
    ("3.26", "H3", "Ограждение лестниц и площадок в доме", "Guarding of stairs and landings in a dwelling", 900, "mm", "norm", "ADK", "Diagram 3.1"),
    # --- H4 Каркас -------------------------------------------------------
    ("4.1", "H4", "Путь нагрузки: перекрытия → колонны и связи → фундамент", "Load path: slabs → columns and bracing → foundation", "slabs → columns, bracing → foundation", "", "passport", "PASS", B + "loads"),
    ("4.2", "H4", "Элементы каркаса", "Frame elements", "foundation, columns, floor slabs, bracing", "", "passport", "PASS", "data.composition"),
    ("4.3", "H4", "Фасад не несущий, на отдельных кронштейнах", "Facade non-loadbearing, on separate brackets", "non-loadbearing", "", "passport", "PASS", B + "loads"),
    ("4.4", "H4", "Расчёт конструкций", "Structural calculation", None, "", "unknown", "PASS", B + "loads"),
    ("4.5", "H4", "Материал каркаса", "Frame material", O(("clt", "дерево CLT", "CLT timber"), ("steel", "сталь", "steel"), ("rc", "железобетон", "reinforced concrete")), "", "invented", "INV", ""),
    ("4.6", "H4", "Фундамент", "Foundation", O(("strip", "ленточный", "strip"), ("pad", "столбчатый", "pad"), ("raft", "плита", "raft"), ("piles", "сваи", "piles")), "", "invented", "INV", ""),
    ("4.7", "H4", "Связи", "Bracing", O(("cross", "крестовые связи", "cross bracing"), ("shear", "диафрагмы", "shear walls"), ("rigid", "жёсткие узлы", "rigid frame")), "", "invented", "INV", ""),
    ("4.8", "H4", "Полезная нагрузка на перекрытие жилья", "Imposed load on dwelling floors", "1.5–2.0", "kN/m²", "norm", "EN1991", "Table 6.2, category A floors"),
    ("4.9", "H4", "Полезная нагрузка на лестницу", "Imposed load on stairs", "2.0–4.0", "kN/m²", "norm", "EN1991", "Table 6.2, category A stairs"),
    ("4.10", "H4", "Полезная нагрузка на недоступную крышу", "Imposed load on inaccessible roof", "0–1.0", "kN/m²", "norm", "EN1991", "Table 6.10, category H"),
    ("4.11", "H4", "Срок службы здания по расчёту", "Design working life of a building", 50, "years", "norm", "EN1990", "Table 2.1, category 4"),
    ("4.12", "H4", "Ветровая нагрузка на крепления", "Wind load on fixings", None, "", "unknown", "PASS", B + "loads"),
    ("4.13", "H4", "Несущий каркас сохраняется в любом состоянии", "Loadbearing frame kept in every state", "always", "", "passport", "PASS", "data.rules"),
    ("4.14", "H4", "Подозрение на повреждение каркаса → отдельный аварийный план", "Suspected frame damage → separate emergency plan", "restrict access, hand over to specialist", "", "passport", "PASS", B + "damageScenarios"),
    ("4.15", "H4", "Общая сетка кронштейнов", "Common bracket grid", "common", "", "passport", "PASS", "data.body"),
    ("4.16", "H4", "Запас утолщения элементов (ДНК сборки)", "Element stiffening reserve (assembly DNA)", R(0, 20, 10), "%", "invented", "ASM", "v0.4-C"),
    # --- H5 Оболочка -----------------------------------------------------
    ("5.1", "H5", "Число сменных панелей", "Replaceable panels", 12, "", "passport", "PASS", "data.body"),
    ("5.2", "H5", "Коды панелей", "Panel IDs", "F-01 … F-12", "", "passport", "PASS", "data.body"),
    ("5.3", "H5", "Дренируемая полость за панелями", "Drained cavity behind the panels", "drained cavity", "", "passport", "PASS", "data.body"),
    ("5.4", "H5", "Панель меняется по отдельности", "A panel is replaced individually", "individually", "", "passport", "PASS", "data.description"),
    ("5.5", "H5", "Полость за швом должна быть сухой; влага — событие", "Cavity behind a joint should stay dry; moisture is an event", "dry", "", "passport", "PASS", B + "climate"),
    ("5.6", "H5", "Ширина модуля панели", "Panel module width", R(1.2, 3.6, 1.2), "m", "invented", "INV", ""),
    ("5.7", "H5", "Кассета", "Cassette", O(("opaque", "глухая", "opaque"), ("glazed", "остеклённая", "glazed"), ("pv", "с солнечной панелью", "PV"), ("louvre", "вентиляционная решётка", "louvre")), "", "invented", "INV", ""),
    ("5.8", "H5", "Облицовка", "Cladding", O(("fibre-cement", "фиброцемент", "fibre cement"), ("aluminium", "алюминий", "aluminium"), ("timber", "дерево", "timber"), ("ceramic", "керамика", "ceramic")), "", "invented", "INV", ""),
    ("5.9", "H5", "Уплотнение шва", "Joint seal", O(("epdm", "EPDM-прокладка", "EPDM gasket"), ("silicone", "силиконовый герметик", "silicone sealant"), ("tape", "лента и прокладка", "tape and gasket")), "", "invented", "INV", ""),
    ("5.10", "H5", "Срок службы уплотнения", "Seal service life", R(10, 25, 5), "years", "invented", "INV", ""),
    ("5.11", "H5", "Срок службы кассеты", "Cassette service life", R(30, 50, 10), "years", "invented", "INV", ""),
    ("5.12", "H5", "Уровень теплозащиты", "Insulation level", O(("limiting", "предельный по норме", "limiting values"), ("notional", "эталонный по норме", "notional dwelling")), "", "invented", "INV", ""),
    ("5.13", "H5", "U стены: предел / эталон", "Wall U-value: limiting / notional", "0.26 / 0.18", "W/m²K", "norm", "ADL", "Table 4.1; notional dwelling"),
    ("5.14", "H5", "U крыши: предел / эталон", "Roof U-value: limiting / notional", "0.16 / 0.11", "W/m²K", "norm", "ADL", "Table 4.1; notional dwelling"),
    ("5.15", "H5", "U пола: предел / эталон", "Floor U-value: limiting / notional", "0.18 / 0.13", "W/m²K", "norm", "ADL", "Table 4.1; notional dwelling"),
    ("5.16", "H5", "U окна: предел / эталон", "Window U-value: limiting / notional", "1.6 / 1.2", "W/m²K", "norm", "ADL", "Table 4.1; notional dwelling"),
    ("5.17", "H5", "U двери: предел / эталон", "Door U-value: limiting / notional", "1.6 / 1.0", "W/m²K", "norm", "ADL", "Table 4.1; notional dwelling"),
    ("5.18", "H5", "Воздухопроницаемость при 50 Па: предел / эталон", "Air permeability at 50 Pa: limiting / notional", "8 / 5", "m³/(h·m²)", "norm", "ADL", "Table 4.1; notional dwelling"),
    ("5.19", "H5", "Остекление", "Glazing", O(("double", "двойное", "double"), ("triple", "тройное", "triple")), "", "invented", "INV", ""),
    ("5.20", "H5", "Защита от солнца", "Shading", O(("none", "нет", "none"), ("blinds", "наружные жалюзи", "external blinds"), ("overhang", "козырёк", "overhang")), "", "invented", "INV", ""),
    ("5.21", "H5", "Датчик влаги за нижним швом каждой панели", "Moisture sensor behind the lower joint of each panel", "one per panel", "", "passport", "PASS", "data.sensors"),
    ("5.22", "H5", "Совместимая кассета ставится на ту же сетку без изменения каркаса", "A compatible cassette fits the same grid without changing the frame", "same grid", "", "passport", "PASS", B + "morphogenesis"),
    # --- H6 Сети ---------------------------------------------------------
    ("6.1", "H6", "Электричество: ввод → щит E-01 → вентиляция, шлюз, датчики", "Power: service entry → board E-01 → ventilation, gateway, sensors", "entry → E-01", "", "passport", "PASS", B + "supplyProject"),
    ("6.2", "H6", "Резервное питание шлюза и журнала", "Backup supply for the gateway and log", "battery backup", "", "passport", "PASS", B + "supplyProject"),
    ("6.3", "H6", "Время работы от резерва", "Backup runtime", None, "h", "unknown", "PASS", "data.claims[2].limits"),
    ("6.4", "H6", "Тип резерва", "Backup type", O(("ups", "аккумулятор (ИБП)", "battery UPS"), ("ups-pv", "аккумулятор и солнечные панели", "battery and PV")), "", "invented", "INV", ""),
    ("6.5", "H6", "Ёмкость резерва", "Backup capacity", R(0.5, 5, 0.5), "kWh", "invented", "INV", ""),
    ("6.6", "H6", "Солнечные панели на крыше", "Roof PV", O(("none", "нет", "none"), ("3", "3 кВт", "3 kWp"), ("6", "6 кВт", "6 kWp")), "", "invented", "INV", ""),
    ("6.7", "H6", "Схема электросети", "Power topology", O(("radial", "радиальная", "radial"), ("ring", "кольцевая", "ring final circuits")), "", "invented", "INV", ""),
    ("6.8", "H6", "Таблица нагрузок", "Load schedule", None, "", "unknown", "PASS", B + "supplyProject"),
    ("6.9", "H6", "Водопровод с отсекающими кранами", "Water supply with isolation devices", "isolation devices", "", "passport", "PASS", "data.subsystems"),
    ("6.10", "H6", "Отсекающие краны", "Isolation valves", O(("main", "один на вводе", "one at the entry"), ("floor", "на каждый этаж", "per floor"), ("room", "на каждое мокрое помещение", "per wet room")), "", "invented", "INV", ""),
    ("6.11", "H6", "Кран сам закрывается при протечке", "Valve closes itself on a leak", O(*YES_NO), "", "invented", "INV", ""),
    ("6.12", "H6", "Горячая вода", "Hot water", O(("cylinder", "бойлер", "cylinder"), ("combi", "проточный котёл", "combi boiler"), ("hp", "бойлер теплового насоса", "heat-pump cylinder")), "", "invented", "INV", ""),
    ("6.13", "H6", "Трубы водопровода", "Water pipes", O(("pex", "сшитый полиэтилен", "PEX"), ("copper", "медь", "copper")), "", "invented", "INV", ""),
    ("6.14", "H6", "Канализационных стояков", "Soil stacks", O(("1", "1", "1"), ("2", "2", "2")), "", "invented", "INV", ""),
    ("6.15", "H6", "Дождевая вода отводится", "Rainwater drained", "drained", "", "passport", "PASS", "data.interfaces"),
    ("6.16", "H6", "Куда идёт дождевая вода", "Rainwater destination", O(("sewer", "в ливнёвку", "storm sewer"), ("soakaway", "в грунт", "soakaway"), ("tank", "в бак для полива", "reuse tank")), "", "invented", "INV", ""),
    ("6.17", "H6", "Датчик дождя помогает понять влагу за панелью", "Rain sensor helps interpret moisture behind a panel", "R-01", "", "passport", "PASS", B + "environmentInterface"),
    ("6.18", "H6", "Отопление с комнатным термостатом T-01", "Heating with room thermostat T-01", "thermostat T-01", "", "passport", "PASS", "data.subsystems"),
    ("6.19", "H6", "Резервный режим отопления — по проекту отопления", "Fallback heating mode — by the heating design", None, "", "unknown", "PASS", "data.control"),
    ("6.20", "H6", "Источник тепла", "Heat source", O(("ashp", "воздушный тепловой насос", "air-source heat pump"), ("gshp", "грунтовый тепловой насос", "ground-source heat pump"), ("gas", "газовый котёл", "gas boiler"), ("electric", "электрический", "direct electric")), "", "invented", "INV", ""),
    ("6.21", "H6", "Приборы отопления", "Heat emitters", O(("ufh", "тёплый пол", "underfloor"), ("radiators", "радиаторы", "radiators")), "", "invented", "INV", ""),
    ("6.22", "H6", "Диапазон температуры вокруг уставки", "Temperature range around the setpoint", None, "K", "unknown", "PASS", B + "climate"),
    ("6.23", "H6", "Уставка днём", "Day setpoint", R(19, 22, 1), "°C", "invented", "INV", ""),
    ("6.24", "H6", "Допуск вокруг уставки", "Band around the setpoint", R(0.5, 2, 0.5), "K", "invented", "INV", ""),
    ("6.25", "H6", "Механическая вентиляция", "Mechanical ventilation", "mechanical", "", "passport", "PASS", "data.subsystems"),
    ("6.26", "H6", "Тип вентиляции", "Ventilation system", O(("mvhr", "приточно-вытяжная с рекуперацией", "MVHR"), ("mev", "постоянная вытяжка", "continuous extract (MEV)"), ("fans", "вытяжные вентиляторы", "intermittent fans")), "", "invented", "INV", ""),
    ("6.27", "H6", "Общий воздухообмен, не меньше", "Whole-dwelling ventilation, at least", 0.3, "l/s per m²", "norm", "ADF", "Table 1.3"),
    ("6.28", "H6", "Общий воздухообмен по спальням (1/2/3/4/5)", "Whole-dwelling ventilation by bedrooms (1/2/3/4/5)", "19 / 25 / 31 / 37 / 43", "l/s", "norm", "ADF", "Table 1.3"),
    ("6.29", "H6", "Вытяжка кухни: над плитой / иначе", "Kitchen extract: cooker hood / other", "30 / 60", "l/s", "norm", "ADF", "Table 1.1"),
    ("6.30", "H6", "Вытяжка ванной", "Bathroom extract", 15, "l/s", "norm", "ADF", "Table 1.1"),
    ("6.31", "H6", "Вытяжка туалета", "WC extract", 6, "l/s", "norm", "ADF", "Table 1.1"),
    ("6.32", "H6", "Вытяжка постирочной", "Utility room extract", 30, "l/s", "norm", "ADF", "Table 1.1"),
    ("6.33", "H6", "КПД рекуперации", "Heat recovery efficiency", R(70, 90, 5), "%", "invented", "INV", ""),
    ("6.34", "H6", "Контроллер и шлюз ведут журнал и шлют уведомления", "Controller and gateway keep the log and send notifications", "local controller, gateway", "", "passport", "PASS", "data.subsystems"),
    ("6.35", "H6", "Шлюз пишет потерю связи с любым датчиком", "Gateway logs loss of contact with any sensor", "logged", "", "passport", "PASS", "data.claims[1].mechanism"),
    ("6.36", "H6", "Сеть датчиков", "Sensor network", O(("bus", "проводная шина", "wired bus"), ("mesh", "беспроводная сетка", "wireless mesh"), ("star", "беспроводная звезда", "wireless star")), "", "invented", "INV", ""),
    ("6.37", "H6", "Панель владельца: код элемента, время, показание, статус проверки", "Owner dashboard: element ID, time, reading, verification status", "local dashboard", "", "passport", "PASS", B + "ownerInterface"),
    ("6.38", "H6", "Копия журнала вне дома", "Off-site copy of the log", O(*YES_NO), "", "invented", "INV", ""),
    ("6.39", "H6", "Сеть ремонтного материала к швам", "Repair material network to joints", O(("none", "нет", "none"), ("sealant", "подача герметика к швам", "sealant feed to joints")), "", "invented", "ASM", "v0.2-A"),
    ("6.40", "H6", "Фасадный робот", "Facade robot", O(*YES_NO), "", "invented", "ASM", "v0.5-D"),
    ("6.41", "H6", "Трассы сетей", "Service routes", O(("riser", "стояк в ядре", "riser in the core"), ("distributed", "распределённо", "distributed")), "", "invented", "INV", ""),
    ("6.42", "H6", "Сторона ввода сетей", "Service entry side", O(*SIDES), "", "invented", "INV", ""),
    ("6.43", "H6", "Отключение внешней сети не стирает запись о состоянии дома", "An outage of external supply does not erase the record of the house", "log survives", "", "passport", "PASS", "data.claims[2].effect"),
    # --- H7 Нервная система ----------------------------------------------
    ("7.1", "H7", "Датчики влаги M-01…M-12, по одному на панель", "Moisture sensors M-01…M-12, one per panel", "M-01 … M-12", "", "passport", "PASS", "data.composition"),
    ("7.2", "H7", "Показание M: сухо / мокро", "M reading: dry / wet", "dry/wet", "", "passport", "PASS", B + "minimumSensors"),
    ("7.3", "H7", "Датчик дождя R-01: да / нет", "Rain sensor R-01: yes / no", "yes/no", "", "passport", "PASS", B + "minimumSensors"),
    ("7.4", "H7", "Датчик комнатной температуры T-01", "Room temperature sensor T-01", "T-01", "", "passport", "PASS", "data.composition"),
    ("7.5", "H7", "Опрос в демонстрации", "Polling in the demonstration", 60, "s", "passport", "PASS", B + "minimumSensors"),
    ("7.6", "H7", "Опрос в работе", "Polling in operation", R(60, 600, 60), "s", "invented", "INV", ""),
    ("7.7", "H7", "Запись: код элемента и время", "Record: element ID and time", "ID + time", "", "passport", "PASS", "data.sensors"),
    ("7.8", "H7", "Проверка качества сигнала", "Signal quality check", "checked", "", "passport", "PASS", B + "nervousSystem"),
    ("7.9", "H7", "Потеря сигнала — «неизвестно», никогда «норма»", "Lost signal means unknown, never normal", "unknown", "", "passport", "PASS", "data.rules"),
    ("7.10", "H7", "Журнал остаётся в доме", "The log stays on site", "on site", "", "passport", "PASS", B + "nervousSystem"),
    ("7.11", "H7", "Местный контроллер (центр c1)", "Local controller (centre c1)", "c1", "", "passport", "PASS", B + "nervousSystem"),
    ("7.12", "H7", "Второй центр c2", "Second centre c2", O(*YES_NO), "", "invented", "ASM", "v0.2-A"),
    ("7.13", "H7", "Датчики влажности в комнатах", "Room humidity sensors", O(("none", "нет", "none"), ("wet", "в мокрых помещениях", "wet rooms"), ("all", "во всех комнатах", "all rooms")), "", "invented", "INV", ""),
    ("7.14", "H7", "Датчики CO₂", "CO₂ sensors", O(("none", "нет", "none"), ("bedrooms", "в спальнях", "bedrooms"), ("habitable", "во всех жилых", "all habitable rooms")), "", "invented", "INV", ""),
    ("7.15", "H7", "Датчики протечки под приборами", "Leak sensors under appliances", O(*YES_NO), "", "invented", "INV", ""),
    ("7.16", "H7", "Диагностика несущего каркаса", "Diagnosis of the loadbearing frame", "not performed", "", "passport", "PASS", "data.claims[1].limits"),
    ("7.17", "H7", "Датчики каркаса в будущей ревизии", "Frame sensors in a later revision", O(("none", "нет", "none"), ("strain", "тензодатчики в узлах", "strain gauges at nodes")), "", "invented", "INV", ""),
    ("7.18", "H7", "Щит здания питает шлюз и датчики", "The building board powers the gateway and sensors", "E-01", "", "passport", "PASS", "data.networks"),
    ("7.19", "H7", "Владелец подтверждает событие, специалист закрывает после проверки", "Owner acknowledges an event, specialist closes it after testing", "acknowledge → close", "", "passport", "PASS", B + "ownerInterface"),
    ("7.20", "H7", "Термостат сравнивает T-01 с уставкой и проверяет возврат в диапазон", "Thermostat compares T-01 to the setpoint and verifies return to range", "T-01 → heat → verify", "", "passport", "PASS", "data.control"),
    ("7.21", "H7", "Отказ T-01 пишется в журнал, владелец получает уведомление", "T-01 failure is logged and the owner notified", "logged, notified", "", "passport", "PASS", "data.control"),
    # --- H8 Свойства -----------------------------------------------------
    ("8.1", "H8", "Восстановление: протечка замечена до видимых повреждений, шов восстановлен без разборки", "Recovery: leak detected before visible damage, joint restored without dismantling", "recovery", "", "passport", "PASS", "data.claims[0].effect"),
    ("8.2", "H8", "Диагностика: дом знает, какая панель или комната отклонилась и когда", "Diagnosis: the house knows which panel or room deviates and when", "diagnosis", "", "passport", "PASS", "data.claims[1].effect"),
    ("8.3", "H8", "Регуляция: температура в диапазоне; отключение сети не стирает запись", "Regulation: temperature in range; outage does not erase the record", "regulation", "", "passport", "PASS", "data.claims[2].effect"),
    ("8.4", "H8", "Сохранение: ремонты не ставят под угрозу каркас и выход людей", "Preservation: repairs never compromise the frame or escape", "preservation", "", "passport", "PASS", "data.claims[3].effect"),
    ("8.5", "H8", "Адаптация: оболочка меняется, каркас и история непрерывны", "Adaptation: the envelope changes, the structure and record stay continuous", "adaptation", "", "passport", "PASS", "data.claims[4].effect"),
    ("8.6", "H8", "Наследование: опыт переходит к следующему владельцу и зданиям", "Inheritance: experience passes to the next owner and buildings", "inheritance", "", "passport", "PASS", "data.claims[5].effect"),
    ("8.7", "H8", "Проверка восстановления: обрызгивание шва F-04 до и после замены (план)", "Recovery test: spray test of joint F-04 before and after replacement (planned)", "planned", "", "passport", "PASS", "data.claims[0].proof"),
    ("8.8", "H8", "Проверка диагностики: журнал M-04, R-01, T-01 при обрызгивании и потере датчика (план)", "Diagnosis test: M-04, R-01, T-01 log during spray test and sensor loss (planned)", "planned", "", "passport", "PASS", "data.claims[1].proof"),
    ("8.9", "H8", "Регуляция опирается на тепловую модель: 2 % по теплу, 0,23 K по температуре", "Regulation rests on a thermal model: 2 % on heat demand, 0.23 K on temperature", "2 % / 0.23 K", "", "passport", "PASS", "data.claims[2].proof"),
    ("8.10", "H8", "Адаптация: модуль только на совместимую сетку; смена назначения — с владельцем и инженером", "Adaptation: modules only on the compatible grid; change of use with owner and engineer", "limited", "", "passport", "PASS", "data.claims[4].limits"),
    ("8.11", "H8", "Все свойства — стадия концепта, доказательства авторские", "All properties: concept stage, author's evidence", "concept", "", "passport", "PASS", "data.claims[0].evidence"),
    ("8.12", "H8", "Морфогенез v2: удаление двух клеток → обход по тем же правилам (31 тест)", "Morphogenesis v2: two cells removed → bypass by the same rules (31 tests)", "31 tests", "", "passport", "PASS", "data.claims[4].proof"),
    # --- H9 Конституция (не меняется ни в одном воплощении) --------------
    ("9.1", "H9", "Правило 1: каркас и пути эвакуации сохраняются; автоматика только наблюдает, пишет и сообщает", "Rule 1: frame and escape routes kept; automation only observes, logs and notifies", "rule 1", "", "passport", "PASS", "data.rules"),
    ("9.2", "H9", "Правило 2: каждое событие в журнале с кодом и временем; потеря сигнала — «неизвестно»", "Rule 2: every event logged with ID and time; lost signal means unknown", "rule 2", "", "passport", "PASS", "data.rules"),
    ("9.3", "H9", "Правило 3: новый модуль — на ту же сетку и с той же проверкой", "Rule 3: a replacement module fits the same grid and passes the same verification", "rule 3", "", "passport", "PASS", "data.rules"),
    ("9.4", "H9", "Правило 4: держать общий запас модулей, прежде чем тратить его на один ремонт", "Rule 4: keep a shared reserve of spare modules before spending it on a single repair", "rule 4", "", "passport", "PASS", "data.rules"),
    ("9.5", "H9", "Правило 5: каждое изменение — нумерованная ревизия с записью проверки", "Rule 5: every change is a numbered revision with its verification record", "rule 5", "", "passport", "PASS", "data.rules"),
    ("9.6", "H9", "Порядок приоритетов", "Priorities", "safety, health, comfort, economy", "", "invented", "INV", ""),
    ("9.7", "H9", "При спорах действуют требования безопасности и текущая ревизия", "During disputes, safety requirements and the current revision apply", "safety first", "", "passport", "PASS", B + "ownerConstitution"),
    ("9.8", "H9", "Сервисный доступ — только по наряду", "Service access limited to the work order", "work order", "", "passport", "PASS", B + "ownerConstitution"),
    ("9.9", "H9", "Работы на панелях разрешает специалист", "A maintenance specialist authorises panel work", "specialist", "", "passport", "PASS", B + "constitution"),
    ("9.10", "H9", "Изменения Конституции версионируются", "Constitution changes are versioned", "versioned", "", "passport", "PASS", B + "ownerInterface"),
    # --- H10 Ревизии и наследование --------------------------------------
    ("10.1", "H10", "R01 — первая публичная версия", "R01: first public version", "R01", "", "passport", "PASS", "data.changes"),
    ("10.2", "H10", "R01 → R02: глухая кассета F-04 → совместимый модуль", "R01 → R02: opaque cassette F-04 → compatible module", "R02", "", "passport", "PASS", B + "morphogenesis"),
    ("10.3", "H10", "Новый модуль получает новый код, датчик переподключается, проверка повторяется", "New module gets a new ID, its sensor is reconnected, verification repeated", "new ID", "", "passport", "PASS", B + "morphogenesis"),
    ("10.4", "H10", "При смене владельца: техническая история и пересмотр доступа", "On change of owner: technical history and access review", "history handed over", "", "passport", "PASS", B + "ownerConstitution"),
    ("10.5", "H10", "Разборка: реестр модулей для повторного использования", "Disassembly: register of reusable modules", "register", "", "passport", "PASS", B + "lifecyclePlan"),
    ("10.6", "H10", "Ввод: проверить датчики, записать базовую ревизию", "Commissioning: check sensors, record the baseline revision", "baseline", "", "passport", "PASS", B + "lifecyclePlan"),
    ("10.7", "H10", "Работа: плановые осмотры и осмотры по событию", "Operation: scheduled and event-driven inspection", "inspections", "", "passport", "PASS", B + "lifecyclePlan"),
    ("10.8", "H10", "Перенос правил на другие здания описан, но не показан", "Transfer of rules to other buildings described, not demonstrated", "not demonstrated", "", "passport", "PASS", "data.claims[5].limits"),
    ("10.9", "H10", "Перенос настроек управления проверять на принимающем здании", "Transferred control settings must be verified on the receiving building", "verify", "", "passport", "PASS", "data.transfer"),
    ("10.10", "H10", "Лицензия", "Licence", "CC BY 4.0", "", "passport", "PASS", "data.license"),
    ("10.11", "H10", "Ревизия оболочки раз в", "Envelope revision every", R(5, 15, 5), "years", "invented", "INV", ""),
    ("10.12", "H10", "Плановый осмотр раз в", "Scheduled inspection every", R(6, 24, 6), "months", "invented", "INV", ""),
    # --- H11 Судьба ------------------------------------------------------
    ("11.1", "H11", "Срок жизни в модели", "Life simulated", 60, "years", "invented", "INV", ""),
    ("11.2", "H11", "Форма распределения отказов уплотнения (Вейбулл)", "Seal failure shape (Weibull)", 3, "", "invented", "INV", ""),
    ("11.3", "H11", "Доля месяцев с дождём", "Share of months with rain", R(0.2, 0.6, 0.1), "", "invented", "INV", ""),
    ("11.4", "H11", "Скрытая протечка до видимых следов (без датчиков)", "Hidden leak until visible (no sensors)", R(6, 24, 6), "months", "invented", "INV", ""),
    ("11.5", "H11", "Скрытое повреждение за месяц протечки", "Hidden damage per month of leak", 1, "unit", "invented", "INV", ""),
    ("11.6", "H11", "Отказы датчиков за год", "Sensor failures per year", R(2, 10, 2), "%", "invented", "INV", ""),
    ("11.7", "H11", "Вероятность заметить протечку за дождливый месяц (рабочий датчик)", "Chance to detect a leak in a rainy month (working sensor)", 0.9, "", "invented", "INV", ""),
    ("11.8", "H11", "Ремонт из запаса", "Repair from stock", 1, "months", "invented", "INV", ""),
    ("11.9", "H11", "Ремонт с заказом кассеты", "Repair with an ordered cassette", R(2, 6, 1), "months", "invented", "INV", ""),
    ("11.10", "H11", "Общий запас модулей есть", "A shared reserve of modules exists", "yes", "", "passport", "PASS", "data.rules"),
    ("11.11", "H11", "Размер запаса", "Reserve size", R(1, 3, 1), "modules", "invented", "INV", ""),
    ("11.12", "H11", "Смена владельца в среднем раз в", "Change of owner on average every", 12, "years", "invented", "INV", ""),
    ("11.13", "H11", "Сильная буря за год (вероятность)", "Severe storm per year (chance)", 0.02, "", "invented", "INV", ""),
    ("11.14", "H11", "Буря повреждает панелей", "A storm damages panels", R(1, 3, 1), "", "invented", "INV", ""),
    ("11.15", "H11", "Замена датчика", "Sensor replacement", 1, "months", "invented", "INV", ""),
    ("11.16", "H11", "V3: ветви с общим запасом в строю на шаге 8 — 372 из 500, без запаса — 0", "V3: branches with shared stock in service at step 8 — 372 of 500, without — 0", "372 / 500 vs 0", "", "passport", "PASS", "data.claims[3].proof"),
    ("11.17", "H11", "Тепловая устойчивость: 72 ч без отопления в самое холодное время", "Thermal resilience: 72 h heating failure in the coldest window", 72, "h", "passport", "PASS", B + "climate"),
    ("11.18", "H11", "Отказ отопления за год (вероятность)", "Heating failure per year (chance)", 0.1, "", "invented", "INV", ""),
    ("11.19", "H11", "Перенос настроек: сходство зданий не предсказало пользу (200 целей, 19 климатов)", "Transfer: building similarity did not predict benefit (200 targets, 19 climates)", "200 / 19", "", "passport", "PASS", "data.transfer"),
]


def all_genes() -> list[dict]:
    """Все гены в виде словарей."""
    keys = ("id", "family", "ru", "en", "value", "unit", "status", "source", "where")
    return [dict(zip(keys, row)) for row in _ROWS]


_INDEX: dict | None = None


def gene(gene_id: str) -> dict:
    global _INDEX
    if _INDEX is None:
        _INDEX = {g["id"]: g for g in all_genes()}
    return _INDEX[gene_id]


def kind(value) -> str:
    """'options', 'range', 'value' или 'none'."""
    if isinstance(value, dict) and "options" in value:
        return "options"
    if isinstance(value, dict) and "step" in value:
        return "range"
    return "none" if value is None else "value"


def range_values(value: dict) -> list[float]:
    n = round((value["max"] - value["min"]) / value["step"])
    return [round(value["min"] + i * value["step"], 6) for i in range(n + 1)]


def choices(gene_id: str) -> list:
    """Что может выбрать воплощение: ключи вариантов или значения диапазона."""
    v = gene(gene_id)["value"]
    k = kind(v)
    if k == "options":
        return [o[0] for o in v["options"]]
    if k == "range":
        return range_values(v)
    return [v]


def variant_count() -> int:
    """Сколько разных генотипов-выборов даёт геном (произведение по всем генам)."""
    return prod(len(choices(g["id"])) for g in all_genes())


def summary() -> dict:
    genes = all_genes()
    counts: dict[str, int] = {}
    for g in genes:
        counts[g["status"]] = counts.get(g["status"], 0) + 1
    kinds: dict[str, int] = {}
    for g in genes:
        k = kind(g["value"])
        kinds[k] = kinds.get(k, 0) + 1
    return {"total": len(genes), "by_status": counts, "by_kind": kinds, "variants": variant_count()}
