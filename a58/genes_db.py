"""
genes_db.py — база генома участка A58. Каждый ген — из реального источника.

Статусы (откуда число):
    data    — измерено или прямо указано в источнике
    norm    — общая норма Нидерландов; для A58 не замерено
    fitted  — подобрано калибровкой под реальные итоги
    chosen  — выбрано нами, данных нет (модель без этого не работает)
    unknown — неизвестно; ген описан, значения нет

Колонка `model`: True — ген участвует в расчёте судьбы (life.py).
Остальные гены описывают объект; они войдут в модель, когда найдётся
числовая связь с жизнью дороги.

Источники (ключ → описание) — в словаре SOURCES ниже.
"""

from __future__ import annotations

SOURCES = {
    "L": "Q. Liu, Induction Healing of Porous Asphalt Concrete, PhD thesis, TU Delft, 2012 — https://resolver.tudelft.nl/uuid:dea292f3-15ee-490a-a59c-5365df63bc16",
    "L13": "Q. Liu, E. Schlangen, G. van Bochove, The first engineered self-healing asphalt road; how is it performing? ICSHM 2013 — https://repository.tudelft.nl/file/File_432e86f1-fdee-4f17-b0e5-c099964b44a1",
    "RWS": "Rijkswaterstaat, Zeer open asfaltbeton (ZOAB) — https://www.rijkswaterstaat.nl/wegen/wegbeheer/aanleg-wegen/zoab",
    "RWS01": "RWS DWW, Rijstrookbrede en rijbaanbrede onderhoudsstrategieën, 2001 — https://open.rijkswaterstaat.nl/@179040/rijstrookbrede-rijbaanbrede/",
    "ROA": "Rijkswaterstaat, Richtlijnen voor het ontwerpen van autosnelwegen, hoofdstuk III Dwarsprofielen, 1993 — https://open.rijkswaterstaat.nl/@78529/richtlijnen-ontwerpen-autosnelwegen-roa/",
    "HWA": "RWS DWW, Handleiding Wegenbouw — Ontwerp Hemelwaterafvoer, 1988 — https://open.rijkswaterstaat.nl/publish/pages/118710/handleiding_wegenbouw_ontwerp_hemelwaterafvoer.pdf",
    "PRESS14": "Verkeerskunde, 26.06.2014, Primeur self-healing asfalt in Vlissingen — https://www.verkeerskunde.nl/2014/06/26/primeur-self-healing-asfalt-in-vlissingen/",
    "TNO": "TNO, Data-driven approach increases road maintenance efficiency, 2023 — https://tno.nl/en/newsroom/insights/2023/06/data-road-maintenance-sustainable",
    "RF24": "Rijksfinanciën, Jaarverslag 2024, Instandhouding netwerken Rijkswaterstaat — https://www.rijksfinancien.nl/jaarverslag/2024/A/onderdeel/7645351",
    "RWS98": "RWS DWW, Tien jaar ervaring met zeer open asfaltbeton (ZOAB) — https://open.rijkswaterstaat.nl/publish/pages/122986/6-2-560-dww-wnu_.pdf",
    "RWS510": "RWS DWW, ZOAB, hoe lang gaat het mee? — https://open.rijkswaterstaat.nl/publish/pages/136951/6-2-510-dww.pdf",
    "BNL": "Bouwend Nederland, informatieblad lage-temperatuur asfalt — https://bnl-productie-umbraco.azurewebsites.net/media/16033/informatieblad-vbw-v2.pdf",
    "ECO": "Ecochain, CO2 van bitumen — https://ecochain.com/nl/?p=20645",
    "ZLD": "Provincie Zeeland, onderzoeksrapport verkeer (IB17) — https://www.zeeland.nl/sites/default/files/digitaalarchief/IB17_91ce631c.pdf",
    "EUR": "Official euro conversion rate: 1 EUR = 2.20371 NLG (Council Regulation (EC) No 2866/98)",
    "US": "Living Things: chosen for the model, no data (выбрано нами, данных нет)",
}

FAMILIES = {
    "F1": ("Грунт и насыпь", "Ground and embankment"),
    "F2": ("Основание", "Base"),
    "F3": ("Нижние слои асфальта", "Lower asphalt layers"),
    "F4": ("Верхний слой: состав", "Wearing course: composition"),
    "F4L": ("Верхний слой: лабораторные свойства (смесь 8 %)", "Wearing course: laboratory properties (8 % mix)"),
    "F4F": ("Верхний слой: керны с дороги A58 (4 %)", "Wearing course: field cores of A58 (4 %)"),
    "F5": ("Вода", "Water"),
    "F6": ("Геометрия", "Geometry"),
    "F7": ("Стыки и сооружения", "Joints and structures"),
    "F8": ("Нагрузка", "Loads"),
    "F9": ("Климат", "Climate"),
    "F10": ("Нервная система", "Nervous system"),
    "F11": ("Лечение: нагрев", "Healing: heating"),
    "F11H": ("Лечение: заживление", "Healing: recovery"),
    "F11C": ("Лечение: остывание и погода", "Healing: cooling and weather"),
    "F12": ("Предел и провал", "Limits and failure"),
    "F13": ("Старение", "Ageing"),
    "F14": ("Участок и история", "Section and history"),
    "F16": ("Иерархия: сеть, деньги, CO₂", "Hierarchy: network, money, CO₂"),
    "F15": ("Модель: выбранные и подобранные числа", "Model: chosen and fitted numbers"),
}

# Колонки: id, семейство, название RU, название EN, значение, единицы, статус, источник, где, model
_ROWS = [
    # --- F1 Грунт и насыпь ------------------------------------------------
    ("1.1", "F1", "Тип грунта", "Soil type", None, "", "unknown", "", "", False),
    ("1.2", "F1", "Высота песчаной насыпи", "Sand embankment height", None, "m", "unknown", "", "", False),
    ("1.3", "F1", "Уровень грунтовых вод", "Groundwater level", None, "m", "unknown", "", "", False),
    ("1.4", "F1", "Ожидаемая осадка", "Expected settlement", None, "mm", "unknown", "", "", False),
    # --- F2 Основание -----------------------------------------------------
    ("2.1", "F2", "Материал основания: несвязный щебень", "Base material: unbound granular", "unbound granular", "", "data", "L", "ch. 7.5.2", False),
    ("2.2", "F2", "Толщина основания", "Base thickness", 300, "mm", "data", "L", "ch. 7.5.2", False),
    ("2.3", "F2", "Степень уплотнения основания", "Base compaction", None, "%", "unknown", "", "", False),
    # --- F3 Нижние слои ---------------------------------------------------
    ("3.1", "F3", "Толщина плотного асфальта под верхним слоем", "Dense asphalt thickness below wearing course", 200, "mm", "data", "L", "ch. 7.5.2", False),
    ("3.2", "F3", "Тип нижних слоёв: плотный асфальтобетон", "Lower layers type: dense asphalt concrete", "dense AC", "", "data", "L", "ch. 7.5.2", False),
    ("3.3", "F3", "Число нижних слоёв", "Number of lower layers", None, "", "unknown", "", "", False),
    ("3.4", "F3", "Марка битума нижних слоёв", "Binder grade of lower layers", None, "", "unknown", "", "", False),
    ("3.5", "F3", "Доля вторичного асфальта", "Recycled asphalt share", None, "%", "unknown", "", "", False),
    ("3.6", "F3", "Конструкция 50+200+300 мм — «обычная для автострад Нидерландов»", "50+200+300 mm structure is 'normal for Dutch highways'", "typical", "", "data", "L", "ch. 7.5.2", False),
    # --- F4 Верхний слой: состав (табл. 7.2) --------------------------------
    ("4.1", "F4", "Тип верхнего слоя: пористый асфальт PA 0/16 (ZOAB)", "Wearing course type: porous asphalt PA 0/16 (ZOAB)", "PA 0/16", "", "data", "L", "table 7.2", False),
    ("4.2", "F4", "Толщина верхнего слоя", "Wearing course thickness", 50, "mm", "data", "L", "ch. 7.5.2", False),
    ("4.3", "F4", "Просев через сито 16 мм (норма 93–100 %)", "Passing 16 mm sieve (spec 93–100 %)", 97.7, "%", "data", "L", "table 7.2", False),
    ("4.4", "F4", "Просев через сито 11,2 мм (норма 64–76 %)", "Passing 11.2 mm sieve (spec 64–76 %)", 69.8, "%", "data", "L", "table 7.2", False),
    ("4.5", "F4", "Просев через сито 8 мм", "Passing 8 mm sieve", 34.7, "%", "data", "L", "table 7.2", False),
    ("4.6", "F4", "Просев через сито 5,6 мм", "Passing 5.6 mm sieve", 20.5, "%", "data", "L", "table 7.2", False),
    ("4.7", "F4", "Песок, просев через 2 мм (норма 11–19 %)", "Sand, passing 2 mm (spec 11–19 %)", 16.0, "%", "data", "L", "table 7.2", False),
    ("4.8", "F4", "Наполнитель (норма 3–6 %)", "Filler (spec 3–6 %)", 4.5, "%", "data", "L", "table 7.2", False),
    ("4.9", "F4", "Битум, % от массы камня, песка и наполнителя (не меньше 4,5)", "Bitumen, % of stone+sand+filler (min 4.5)", 5.2, "%", "data", "L", "table 7.2", False),
    ("4.10", "F4", "Сталь задуманная: вата 00, лабораторный оптимум", "Steel planned: wool 00, laboratory optimum", 8, "% vol. of bitumen", "data", "L", "ch. 5.2.2", True),
    ("4.11", "F4", "Сталь воплощённая на A58", "Steel embodied on A58", 4, "% vol. of bitumen", "data", "L", "table 7.2, ch. 7.1", True),
    ("4.12", "F4", "Почему 4 %: больше 4 % сбивается в комки на заводе", "Why 4 %: above 4 % wool forms balls in the plant", "balling", "", "data", "L", "ch. 7.1", False),
    ("4.13", "F4", "Тип волокна: стальная вата 00", "Fibre type: steel wool 00", "wool 00", "", "data", "L", "ch. 5.2.2", False),
    ("4.14", "F4", "Длина волокна до смешивания", "Fibre length before mixing", 9.5, "mm", "data", "L", "ch. 5.2.2", False),
    ("4.15", "F4", "Волокно сильно укорачивается в мешалке", "Fibre strongly shortened by the mixer", "shortened", "", "data", "L", "ch. 7.1", False),
    ("4.16", "F4", "Время смешивания на заводе — в 6 раз дольше обычного", "Plant mixing time — 6× normal", 6, "× normal", "data", "L", "ch. 7.2", False),
    ("4.17", "F4", "Смешивание, шаг 1: вата + битум + наполнитель", "Mixing step 1: wool + bitumen + filler", 100, "s", "data", "L", "ch. 7.6", False),
    ("4.18", "F4", "Смешивание, шаг 2: + камень и песок", "Mixing step 2: + stone and sand", 200, "s", "data", "L", "ch. 7.6", False),
    ("4.19", "F4", "Пористость кернов со сталью сразу после укладки", "Air voids of steel cores right after construction", 16.1, "%", "data", "L", "ch. 7.4.4", False),
    ("4.20", "F4", "Пористость обычных кернов через 6 месяцев трафика", "Air voids of plain cores after 6 months of traffic", 8.2, "%", "data", "L", "ch. 7.4.4", False),
    ("4.21", "F4", "Пористость ZOAB по норме — «около 20 %»", "ZOAB voids per RWS — about 20 %", 20, "%", "norm", "RWS", "page ZOAB", False),
    ("4.22", "F4", "Доля ZOAB среди верхних слоёв в Нидерландах", "ZOAB share of top layers in NL", 90, "%", "norm", "TNO", "2023", False),
    ("4.23", "F4", "Марка битума верхнего слоя", "Binder grade of wearing course", None, "", "unknown", "", "", False),
    # --- F4L Лабораторные свойства (смесь 8 %, гл. 5) ----------------------
    ("4L.1", "F4L", "Cantabro, без стали, сухие", "Cantabro, no steel, dry", 14.84, "% loss", "data", "L", "fig. 5.4", False),
    ("4L.2", "F4L", "Cantabro, без стали, после воды", "Cantabro, no steel, wet", 18.74, "% loss", "data", "L", "fig. 5.4", False),
    ("4L.3", "F4L", "Cantabro, 8 % ваты 00, сухие", "Cantabro, 8 % wool 00, dry", 8.01, "% loss", "data", "L", "fig. 5.4", True),
    ("4L.4", "F4L", "Cantabro, 8 % ваты 00, после воды", "Cantabro, 8 % wool 00, wet", 11.06, "% loss", "data", "L", "fig. 5.4", False),
    ("4L.5", "F4L", "Минимальная потеря: волокно тип 1 (при ~15 %)", "Min particle loss: fibre type 1 (at ~15 %)", 8.77, "% loss", "data", "L", "ch. 5.2.2", False),
    ("4L.6", "F4L", "Минимальная потеря: вата 00 (при ~8 %)", "Min particle loss: wool 00 (at ~8 %)", 8.27, "% loss", "data", "L", "ch. 5.2.2", False),
    ("4L.7", "F4L", "Минимальная потеря: вата 000 (при ~8 %)", "Min particle loss: wool 000 (at ~8 %)", 8.01, "% loss", "data", "L", "ch. 5.2.2", False),
    ("4L.8", "F4L", "Потеря при оптимуме проводимости: волокно 1 (20 %)", "Loss at conductivity optimum: fibre 1 (20 %)", 10.31, "% loss", "data", "L", "ch. 5.2.2", False),
    ("4L.9", "F4L", "Потеря при оптимуме проводимости: вата 00 (12 %)", "Loss at conductivity optimum: wool 00 (12 %)", 13.49, "% loss", "data", "L", "ch. 5.2.2", False),
    ("4L.10", "F4L", "Потеря при оптимуме проводимости: вата 000 (10 %)", "Loss at conductivity optimum: wool 000 (10 %)", 13.66, "% loss", "data", "L", "ch. 5.2.2", False),
    ("4L.11", "F4L", "Оптимум для быстрого нагрева: волокно тип 1", "Optimum for fastest heating: fibre type 1", 20, "% vol.", "data", "L", "table 4.2", False),
    ("4L.12", "F4L", "Оптимум для быстрого нагрева: вата 00", "Optimum for fastest heating: wool 00", 12, "% vol.", "data", "L", "table 4.2", False),
    ("4L.13", "F4L", "Оптимум для быстрого нагрева: вата 000", "Optimum for fastest heating: wool 000", 10, "% vol.", "data", "L", "table 4.2", False),
    ("4L.14", "F4L", "Оптимум проводимости мастики: вата 000", "Mastic conductivity optimum: wool 000", 6.02, "% vol.", "data", "L", "ch. 4", False),
    ("4L.15", "F4L", "Прочность на растяжение (лаб. Heijmans), без стали, сухие", "ITS (Heijmans lab), plain, dry", 0.927, "MPa", "data", "L", "table 7.3", False),
    ("4L.16", "F4L", "Прочность на растяжение, без стали, после воды", "ITS, plain, wet", 0.768, "MPa", "data", "L", "table 7.3", False),
    ("4L.17", "F4L", "Водостойкость ITSR, без стали", "ITSR, plain", 85, "%", "data", "L", "table 7.3", False),
    ("4L.18", "F4L", "Прочность на растяжение, 4 % стали, сухие", "ITS, 4 % steel, dry", 0.987, "MPa", "data", "L", "table 7.3", False),
    ("4L.19", "F4L", "Прочность на растяжение, 4 % стали, после воды", "ITS, 4 % steel, wet", 0.932, "MPa", "data", "L", "table 7.3", False),
    ("4L.20", "F4L", "Водостойкость ITSR, 4 % стали", "ITSR, 4 % steel", 94, "%", "data", "L", "table 7.3", False),
    ("4L.21", "F4L", "RSAT, потеря камней, без стали (среднее 3 плит)", "RSAT stone loss, plain (mean of 3 slabs)", 11.11, "g", "data", "L", "table 7.4", False),
    ("4L.22", "F4L", "RSAT, потеря камней, 4 % стали (среднее)", "RSAT stone loss, 4 % steel (mean)", 5.16, "g", "data", "L", "table 7.4", False),
    ("4L.23", "F4L", "RSAT: 24 ч испытания ≈ 7 лет трафика", "RSAT: 24 h test ≈ 7 years of traffic", 7, "years", "data", "L", "ch. 7.1", False),
    ("4L.24", "F4L", "RSAT: давление шины", "RSAT tyre contact pressure", 0.6, "N/mm²", "data", "L", "ch. 7.1", False),
    # --- F4F Керны с дороги A58 (4 %, гл. 7.4) -------------------------------
    ("4F.1", "F4F", "Cantabro, обычные керны, свежие", "Cantabro, plain cores, fresh", 34.7, "% loss", "data", "L", "ch. 7.4.2", True),
    ("4F.2", "F4F", "Cantabro, керны со сталью, свежие", "Cantabro, steel cores, fresh", 23.6, "% loss", "data", "L", "ch. 7.4.2", True),
    ("4F.3", "F4F", "Cantabro, обычные керны, состаренные", "Cantabro, plain cores, aged", 37.7, "% loss", "data", "L", "ch. 7.4.2", True),
    ("4F.4", "F4F", "Cantabro, керны со сталью, состаренные", "Cantabro, steel cores, aged", 27.5, "% loss", "data", "L", "ch. 7.4.2", True),
    ("4F.5", "F4F", "Прочность на растяжение при 5 °C, обычные", "ITS at 5 °C, plain", 2.06, "MPa", "data", "L", "table 7.7", False),
    ("4F.6", "F4F", "Прочность на растяжение при 5 °C, со сталью", "ITS at 5 °C, steel", 2.13, "MPa", "data", "L", "table 7.7", False),
    ("4F.7", "F4F", "Деформация до разрушения со сталью — больше на", "Tensile deformation at failure with steel — higher by", 42.1, "%", "data", "L", "ch. 7.4.3", False),
    ("4F.8", "F4F", "Водостойкость ITSR кернов со сталью (норма ≥ 80 %)", "ITSR of steel cores (spec ≥ 80 %)", 94.1, "%", "data", "L", "ch. 7.4.3", False),
    ("4F.9", "F4F", "Усталость, свежие керны 4 %: N = 5848,1·σ^−4,7847", "Fatigue, fresh 4 % cores: N = 5848.1·σ^−4.7847", 5848.1, "coef.", "data", "L", "fig. 7.22", False),
    ("4F.10", "F4F", "Усталость, состаренные керны 4 %: N = 2036,3·σ^−4,8734", "Fatigue, aged 4 % cores: N = 2036.3·σ^−4.8734", 2036.3, "coef.", "data", "L", "fig. 7.22", True),
    ("4F.11", "F4F", "Усталость: обычные и со сталью почти одинаковы", "Fatigue: plain and steel cores similar", "similar", "", "data", "L", "ch. 7.4.5", True),
    ("4F.12", "F4F", "Жёсткость (мастер-кривая) Ge, обычные", "Stiffness master curve Ge, plain", 11413.51, "MPa", "data", "L", "table 7.8", False),
    ("4F.13", "F4F", "Жёсткость (мастер-кривая) Ge, 4 % стали", "Stiffness master curve Ge, 4 % steel", 9731.771, "MPa", "data", "L", "table 7.8", False),
    ("4F.14", "F4F", "Мастер-кривая fc, обычные", "Master curve fc, plain", 1118.686, "Hz", "data", "L", "table 7.8", False),
    ("4F.15", "F4F", "Мастер-кривая fc, 4 % стали", "Master curve fc, 4 % steel", 991.7344, "Hz", "data", "L", "table 7.8", False),
    ("4F.16", "F4F", "Мастер-кривая me, обычные", "Master curve me, plain", 0.36934, "", "data", "L", "table 7.8", False),
    ("4F.17", "F4F", "Мастер-кривая me, 4 % стали", "Master curve me, 4 % steel", 0.370498, "", "data", "L", "table 7.8", False),
    ("4F.18", "F4F", "Мастер-кривая k, обычные", "Master curve k, plain", 0.371481, "", "data", "L", "table 7.8", False),
    ("4F.19", "F4F", "Мастер-кривая k, 4 % стали", "Master curve k, 4 % steel", 0.397298, "", "data", "L", "table 7.8", False),
    ("4F.20", "F4F", "Сдвиг log(aT) при 5 °C, обычные", "Shift log(aT) at 5 °C, plain / steel", 2.20371, "", "data", "L", "table 7.9", False),
    ("4F.21", "F4F", "Сдвиг log(aT) при 5 °C, сталь", "Shift log(aT) at 5 °C, steel", 2.02653, "", "data", "L", "table 7.9", False),
    ("4F.22", "F4F", "Сдвиг log(aT) при 10 °C, обычные", "Shift log(aT) at 10 °C, plain", 1.46914, "", "data", "L", "table 7.9", False),
    ("4F.23", "F4F", "Сдвиг log(aT) при 10 °C, сталь", "Shift log(aT) at 10 °C, steel", 1.35101, "", "data", "L", "table 7.9", False),
    ("4F.24", "F4F", "Модуль мастики (наноиндентирование), обычные", "Mortar indentation modulus, plain", 2.0, "GPa", "data", "L", "table 7.10", False),
    ("4F.25", "F4F", "Модуль мастики, со сталью", "Mortar indentation modulus, steel", 2.28, "GPa", "data", "L", "table 7.10", False),
    ("4F.26", "F4F", "Твёрдость мастики, обычные", "Mortar hardness, plain", 24.2, "as in source", "data", "L", "table 7.10", False),
    ("4F.27", "F4F", "Твёрдость мастики, со сталью", "Mortar hardness, steel", 33.8, "as in source", "data", "L", "table 7.10", False),
    ("4F.28", "F4F", "Модуль мастики, обычные состаренные", "Mortar modulus, plain aged", 2.85, "GPa", "data", "L", "table 7.10", False),
    # --- F5 Вода ----------------------------------------------------------
    ("5.1", "F5", "Минимальный поперечный уклон автострады", "Minimum cross slope, motorway", 2.5, "%", "norm", "HWA", "ch. 1; ROA §4", False),
    ("5.2", "F5", "Минимальный поперечный уклон других дорог", "Minimum cross slope, other roads", 2.0, "%", "norm", "HWA", "ch. 1", False),
    ("5.3", "F5", "Отвод воды: вбок через обочину в придорожную канаву", "Drainage: sideways over verge into ditch", "verge→ditch", "", "norm", "HWA", "ch. 1", False),
    ("5.4", "F5", "Лоток для ZOAB: ширина", "Gutter for ZOAB top layer: width", 0.40, "m", "norm", "HWA", "fig. 4", False),
    ("5.5", "F5", "Лоток для ZOAB: глубина", "Gutter for ZOAB top layer: depth", 0.05, "m", "norm", "HWA", "fig. 4", False),
    ("5.6", "F5", "Засорение пор, частота очистки", "Pore clogging, cleaning frequency", None, "", "unknown", "", "", False),
    ("5.7", "F5", "Как устроен край участка A58", "Edge construction of A58 section", None, "", "unknown", "", "", False),
    # --- F6 Геометрия -----------------------------------------------------
    ("6.1", "F6", "Ширина полосы при 120 км/ч", "Lane width at 120 km/h", 3.50, "m", "norm", "ROA", "§4.3.1", False),
    ("6.2", "F6", "Ширина полосы при 90 км/ч", "Lane width at 90 km/h", 3.25, "m", "norm", "ROA", "§4.3.1", False),
    ("6.3", "F6", "Аварийная полоса", "Hard shoulder width", 3.25, "m (or 3.50)", "norm", "ROA", "introduction", False),
    ("6.4", "F6", "Ширина покрытия 2×2 при 120 км/ч", "Pavement width 2×2 at 120 km/h", 12.0, "m", "norm", "ROA", "introduction", False),
    ("6.5", "F6", "Число полос на участке A58", "Number of lanes on A58 section", None, "", "unknown", "", "", False),
    ("6.6", "F6", "Длина участка", "Section length", 400, "m", "data", "L", "ch. 7.3", True),
    # --- F7 Стыки ---------------------------------------------------------
    ("7.1", "F7", "На участке есть мост", "The section includes a bridge", "yes", "", "data", "L", "ch. 7.4; L13", False),
    ("7.2", "F7", "Сплошной асфальт поверх шва: много мелких трещин вместо одной", "Continuous asphalt over the joint: many small cracks instead of one", "multiple cracks", "", "data", "L13", "ch. 2", False),
    # --- F8 Нагрузка ------------------------------------------------------
    ("8.1", "F8", "Средний срок ZOAB в правой полосе", "Average ZOAB life, right lane", 11, "years", "data", "RWS", "page ZOAB", True),
    ("8.2", "F8", "Средний срок ZOAB в левой полосе", "Average ZOAB life, left lane", 17, "years", "data", "RWS", "page ZOAB", True),
    ("8.3", "F8", "Стратегия: замена правой полосы примерно через", "Strategy: right lane replaced after about", 8, "years", "data", "RWS01", "summary", False),
    ("8.4", "F8", "Стратегия: замена всего полотна примерно через", "Strategy: whole carriageway replaced after about", 15, "years", "data", "RWS01", "summary", False),
    ("8.5", "F8", "Интенсивность движения на A58", "Traffic volume on A58", None, "veh/day", "unknown", "", "", False),
    ("8.6", "F8", "Доля грузовиков", "Truck share", None, "%", "unknown", "", "", False),
    # --- F9 Климат --------------------------------------------------------
    ("9.1", "F9", "Температура воздуха при укладке", "Air temperature at construction", 8, "°C", "data", "L", "ch. 7.3", False),
    ("9.2", "F9", "Циклы мороз–оттепель в год", "Freeze–thaw cycles per year", None, "", "unknown", "", "", False),
    ("9.3", "F9", "Соль против гололёда", "De-icing salt", None, "", "unknown", "", "", False),
    # --- F10 Нервная система ----------------------------------------------
    ("10.1", "F10", "Постоянные датчики трещин на участке", "Permanent crack sensors on the section", 0, "count", "data", "L", "ch. 7 (none described)", True),
    ("10.2", "F10", "Осмотр экспертами после двух зим: повреждений нет", "Expert inspection after two winters: no damage", "no damage", "", "data", "L", "ch. 7.3", False),
    ("10.3", "F10", "Частота осмотров", "Inspection frequency", None, "", "unknown", "", "", False),
    # --- F11 Нагрев -------------------------------------------------------
    ("11.1", "F11", "Индукционная машина: мощность", "Induction machine power", 50, "kW", "data", "L", "ch. 7.4.1", False),
    ("11.2", "F11", "Индукционная машина: частота", "Induction machine frequency", 70, "kHz", "data", "L", "ch. 7.4.1", False),
    ("11.3", "F11", "Скорость нагрева кернов A58, катушка 30 мм", "Heating speed of A58 cores, coil at 30 mm", 0.1971, "°C/s", "data", "L", "table 7.6", False),
    ("11.4", "F11", "Скорость нагрева, катушка 20 мм", "Heating speed, coil at 20 mm", 0.2472, "°C/s", "data", "L", "table 7.6", False),
    ("11.5", "F11", "Скорость нагрева, катушка 10 мм", "Heating speed, coil at 10 mm", 0.3442, "°C/s", "data", "L", "table 7.6", True),
    ("11.6", "F11", "Время нагрева 20 → 85 °C при 10 мм", "Time to heat 20 → 85 °C at 10 mm", 190, "s", "data", "L", "ch. 7.4.1", True),
    ("11.7", "F11", "Более новое устройство: скорость нагрева", "Newer device heating speed", 2.5, "°C/s", "data", "L", "ch. 7.4.1", True),
    ("11.8", "F11", "Лабораторные образцы 4 % (Marshall): скорость нагрева", "Lab Marshall samples 4 %: heating speed", 0.3412, "°C/s", "data", "L", "ch. 7.1", False),
    ("11.9", "F11", "Стекание битума при нагреве (КТ): не обнаружено", "Binder drainage on heating (CT): none", "none", "", "data", "L", "ch. 7.4.1", False),
    ("11.10", "F11", "Нагрев не вызывает дополнительного старения", "Induction heating causes no extra ageing", "no", "", "data", "L", "summary", False),
    ("11.11", "F11", "Глубина прогрева в модели авторов: верх за 30 с", "Heated depth in authors' model: top in 30 s", 20, "mm", "data", "L", "ch. 7.5.3", False),
    ("11.12", "F11", "Первый прогрев на дороге", "First field heating", "2014-06-25", "", "data", "PRESS14", "", False),
    # --- F11H Заживление ---------------------------------------------------
    ("11H.1", "F11H", "Оптимальная температура прогрева", "Optimal heating temperature", 85, "°C", "data", "L", "ch. 6.5.3", True),
    ("11H.2", "F11H", "С 70 до 85 °C — «резкий рост» заживления", "70 → 85 °C: 'dramatic increase' of healing", "dramatic", "", "data", "L", "ch. 6.5.3", True),
    ("11H.3", "F11H", "При 100 °C хуже: вспучивание и стекание битума", "At 100 °C worse: swelling and binder drainage", "worse", "", "data", "L", "ch. 6.5.3", True),
    ("11H.4", "F11H", "Зона 1: жёсткость 85 % — восстанавливается сама за 4 ч", "Zone 1: stiffness 85 % — recovers by itself in 4 h", 85, "% stiffness", "data", "L", "ch. 7.4.8", True),
    ("11H.5", "F11H", "Зона 2: жёсткость 54 % — прогрев восстанавливает полностью", "Zone 2: stiffness 54 % — full recovery with heating", 54, "% stiffness", "data", "L", "ch. 7.4.8", True),
    ("11H.6", "F11H", "Зона 3: жёсткость 24 % — только частично («поздно»)", "Zone 3: stiffness 24 % — only partial ('too late')", 24, "% stiffness", "data", "L", "ch. 7.4.8", True),
    ("11H.7", "F11H", "Керн A58: исходная усталостная жизнь", "A58 core: original fatigue life", 335336, "cycles", "data", "L", "ch. 7.4.9", True),
    ("11H.8", "F11H", "Керн A58: нагрузка до 24 % жёсткости", "A58 core: loading until 24 % stiffness", 305520, "cycles", "data", "L", "ch. 7.4.9", True),
    ("11H.9", "F11H", "Керн A58: жизнь после прогрева", "A58 core: life after heating", 179880, "cycles", "data", "L", "ch. 7.4.9", True),
    ("11H.10", "F11H", "Керн A58: продление жизни прогревом", "A58 core: fatigue life extension", 44.8, "%", "data", "L", "ch. 7.4.9", True),
    ("11H.11", "F11H", "Балки: повреждение 52,2 % → продление 51,7 %", "Beams: damage 52.2 % → extension 51.7 %", 51.7, "%", "data", "L", "fig. 6.27", False),
    ("11H.12", "F11H", "Балки: повреждение 73,1 % → продление 63,9 %", "Beams: damage 73.1 % → extension 63.9 %", 63.9, "%", "data", "L", "fig. 6.27", False),
    ("11H.13", "F11H", "Балки: исходная усталостная жизнь", "Beams: original fatigue life", 95700, "cycles", "data", "L", "ch. 6.5.4", False),
    ("11H.14", "F11H", "4 цикла с прогревом: усталостная жизнь", "4 cycles with heating: fatigue life", 277720, "cycles", "data", "L", "ch. 6.5.6", False),
    ("11H.15", "F11H", "4 цикла с прогревом: во сколько раз дольше", "4 cycles with heating: times longer", 2.9, "×", "data", "L", "ch. 6.5.6", True),
    ("11H.16", "F11H", "Только отдых без прогрева: продление", "Rest only, no heating: extension", 56.7, "%", "data", "L", "ch. 6.5.6", False),
    ("11H.17", "F11H", "Отдых после прогрева в опытах", "Rest after heating in tests", 18, "h", "data", "L", "ch. 6.5.6", False),
    ("11H.18", "F11H", "Повторный прогрев не снижает заживление", "Reheating does not decrease healing", "no decrease", "", "data", "L", "summary", True),
    ("11H.19", "F11H", "«Не греть слишком рано»", "'Do not heat too early'", "rule", "", "data", "L", "ch. 6.5.4", True),
    # --- F11C Остывание и погода ---------------------------------------------
    ("11C.1", "F11C", "Поверхность: 85 → 12,4 °C за 1 час (ветер 7 м/с)", "Surface: 85 → 12.4 °C in 1 h (wind 7 m/s)", 12.4, "°C", "data", "L", "ch. 7.5.3", False),
    ("11C.2", "F11C", "Поверхность: 85 → 10,34 °C за 3 часа", "Surface: 85 → 10.34 °C in 3 h", 10.34, "°C", "data", "L", "ch. 7.6", False),
    ("11C.3", "F11C", "Низ прогретого слоя через 1 час", "Bottom of heated layer after 1 h", 13.1, "°C", "data", "L", "ch. 7.5.3", False),
    ("11C.4", "F11C", "Середина плотного слоя: нагрев за 4 часа", "Middle of dense layer: warming over 4 h", 2.2, "°C", "data", "L", "ch. 7.5.3", False),
    ("11C.5", "F11C", "Граница с основанием: нагрев", "Interface with base: warming", 1.3, "°C", "data", "L", "ch. 7.5.3", False),
    ("11C.6", "F11C", "Заживление идёт только первый час после прогрева", "Healing only in the first hour after heating", 1, "h", "data", "L", "ch. 7.5.3", False),
    ("11C.7", "F11C", "Греть в безветренный тёплый солнечный день", "Heat on a calm, warm, sunny day", "rule", "", "data", "L", "ch. 7.6", False),
    # --- F12 Предел и провал --------------------------------------------------
    ("12.1", "F12", "Конец жизни ZOAB — выкрашивание", "ZOAB end of life — ravelling", "ravelling", "", "data", "RWS", "page ZOAB; RWS01", True),
    ("12.2", "F12", "Пористый асфальт живёт «иногда вдвое меньше» плотного", "Porous asphalt life 'sometimes only half' of dense", 0.5, "×", "data", "L", "summary", False),
    ("12.3", "F12", "Порог выкрашивания для ремонта (норма RWS)", "Ravelling intervention level (RWS)", None, "", "unknown", "", "", False),
    # --- F13 Старение -------------------------------------------------------------
    ("13.1", "F13", "240 ч при 85 °C ≈ 5 лет на дороге", "240 h at 85 °C ≈ 5 years in the field", 5, "years", "data", "L", "ch. 7.4.2", True),
    ("13.2", "F13", "Старение снижает заживление в среднем на", "Ageing decreases healing on average by", 3, "%", "data", "L", "ch. 6.5.3", True),
    ("13.3", "F13", "Старые слои более хрупкие — сильнее выкрашиваются", "Aged layers are more brittle — more ravelling", "brittle", "", "data", "L", "ch. 7.4.5", True),
    # --- F14 Участок -------------------------------------------------------------
    ("14.1", "F14", "Дата укладки", "Construction date", "2010-12-11", "", "data", "L", "ch. 7.3", True),
    ("14.2", "F14", "Подрядчик", "Contractor", "Heijmans-Breijn", "", "data", "L", "ch. 7.3", False),
    ("14.3", "F14", "Финансирование", "Financed by", "Rijkswaterstaat", "", "data", "L", "ch. 7.3", False),
    ("14.4", "F14", "Наука", "Research", "TU Delft Microlab", "", "data", "L", "", False),
    ("14.5", "F14", "Состояние сегодня", "Condition today", None, "", "unknown", "", "", False),
    # --- F16 Иерархия -------------------------------------------------------------
    ("H.1", "F16", "Главные проезжие части автострад RWS (2024)", "RWS main carriageways (2024)", 5862, "km", "data", "RF24", "Instandhouding, kerncijfers", True),
    ("H.2", "F16", "Соединительные дороги и съезды RWS (2024)", "RWS connecting roads and ramps (2024)", 1623, "km", "data", "RF24", "kerncijfers", False),
    ("H.3", "F16", "Доля сети под ZOAB в 1998 г.", "Share of network with ZOAB in 1998", 43, "%", "data", "RWS98", "", False),
    ("H.4", "F16", "Площадь ZOAB в 1998 г.", "ZOAB area in 1998", 33, "km²", "data", "RWS98", "", False),
    ("H.5", "F16", "Замена слоя ZOAB, цена (1998, гульдены за м²)", "ZOAB layer replacement cost (1998, guilders/m²)", 22.40, "NLG/m²", "data", "RWS98", "", True),
    ("H.6", "F16", "Курс: гульденов за 1 евро (фиксированный)", "Guilders per euro (fixed rate)", 2.20371, "NLG/EUR", "data", "EUR", "", True),
    ("H.7", "F16", "Замена ZOAB «каждые 10–15 лет»", "ZOAB replaced 'every 10–15 years'", "10–15", "years", "data", "RWS510", "", False),
    ("H.8", "F16", "Газ на производство асфальта", "Natural gas for asphalt production", 9, "m³/t", "data", "BNL", "", True),
    ("H.9", "F16", "CO₂ от битума (нижняя граница)", "CO₂e of bitumen (low)", 500, "kg CO₂e/t bitumen", "data", "ECO", "", True),
    ("H.10", "F16", "CO₂ от битума (верхняя граница)", "CO₂e of bitumen (high)", 620, "kg CO₂e/t bitumen", "data", "ECO", "", True),
    ("H.11", "F16", "Доля грузовиков на A58 — больше", "Truck share on A58 — more than", 10, "%", "data", "ZLD", "", False),
    ("H.12", "F16", "Цена прогрева 1 м²", "Cost of heating 1 m²", None, "EUR/m²", "unknown", "", "", False),
    ("H.13", "F16", "Цена часа закрытия полосы", "Cost of one lane-closure hour", None, "EUR/h", "unknown", "", "", False),
]

# Числа модели, которых нет в данных. Помечены явно.
MODEL_ROWS = [
    ("M.1", "F15", "Скорость повреждения в правой полосе", "Damage rate, right lane", None, "1/year", "fitted", "US", "calibrated to gene 8.1 (11 years)", True),
    ("M.2", "F15", "Скорость повреждения в левой полосе", "Damage rate, left lane", None, "1/year", "fitted", "US", "calibrated to gene 8.2 (17 years)", True),
    ("M.3", "F15", "Камни начинают вылетать с потери жёсткости (зона 3)", "Stones start to come loose from stiffness loss (zone 3)", 0.76, "share", "chosen", "US", "mapping of gene 11H.6 to the road", True),
    ("M.4", "F15", "Скорость выкрашивания на единицу превышения", "Ravelling rate per unit excess", 1.0, "1/year", "chosen", "US", "", True),
    ("M.5", "F15", "Порог перекладки: средняя потеря камней", "Resurfacing threshold: mean stone loss", 0.2, "share", "chosen", "US", "gene 12.3 unknown", True),
    ("M.6", "F15", "Заживление при 70 °C относительно 85 °C", "Healing at 70 °C relative to 85 °C", 0.5, "×", "chosen", "US", "shape of fig. 6.25 (gene 11H.2)", True),
    ("M.7", "F15", "Заживление при 100 °C относительно 85 °C", "Healing at 100 °C relative to 85 °C", 0.8, "×", "chosen", "US", "shape of fig. 6.25 (gene 11H.3)", True),
    ("M.8", "F15", "Разброс уплотнения между клетками участка", "Compaction spread between cells", 0.15, "±share", "chosen", "US", "inner chaos", True),
    ("M.9", "F15", "Разброс стали между клетками (комки, укорочение)", "Steel spread between cells (balls, shortening)", 0.10, "±share", "chosen", "US", "inner chaos; genes 4.12, 4.15", True),
    ("M.10", "F15", "Длина катушки машины вдоль полосы", "Machine coil length along the lane", 1.0, "m", "chosen", "US", "for closure time", True),
    ("M.13", "F15", "Доля повреждения от старения битума (прогрев её не лечит)", "Share of damage from bitumen ageing (not healed by heating)", 0.5, "share", "chosen", "US", "genes 12.1, 13.3: ravelling mainly after strong ageing", True),
    ("M.14", "F15", "Греть только в тёплые месяцы: с мая по сентябрь", "Heat only in warm months: May to September", "5–9", "months", "chosen", "US", "gene 11C.7: calm, warm, sunny day", True),
    ("M.15", "F15", "Толкование стали (б): сталь отодвигает порог выкрашивания", "Steel reading (b): steel moves the ravelling onset", None, "", "chosen", "US", "gene 4F.7: +42.1 % deformation; variant only", True),
    ("M.16", "F15", "Плотность уложенного пористого асфальта", "Density of laid porous asphalt", 2.0, "t/m³", "chosen", "US", "for CO₂ and gas per m²", True),
    ("M.12", "F15", "Датчики: не греть чаще, чем раз в", "Sensors: heat no more often than once in", 6, "months", "chosen", "US", "", True),
    ("M.11", "F15", "Влияние 8 % стали после старения (нет данных по кернам 8 %)", "Effect of 8 % steel after ageing (no 8 % core data)", None, "×", "chosen", "US", "lab fresh ratio scaled like 4 % cores", True),
]


def all_genes() -> list[dict]:
    """Все гены базы в виде словарей."""
    keys = ("id", "family", "ru", "en", "value", "unit", "status", "source", "where", "model")
    return [dict(zip(keys, row)) for row in _ROWS + MODEL_ROWS]


_INDEX = None


def value(gene_id: str):
    """Значение гена по коду (ошибка, если гена нет или значение неизвестно)."""
    global _INDEX
    if _INDEX is None:
        _INDEX = {gene["id"]: gene for gene in all_genes()}
    gene = _INDEX[gene_id]
    if gene["value"] is None:
        raise ValueError(f"ген {gene_id} без значения ({gene['status']})")
    return gene["value"]


def summary() -> dict:
    """Сколько генов каждого статуса и сколько участвует в модели."""
    genes = all_genes()
    counts = {}
    for g in genes:
        counts[g["status"]] = counts.get(g["status"], 0) + 1
    return {"total": len(genes), "by_status": counts, "in_model": sum(g["model"] for g in genes)}
