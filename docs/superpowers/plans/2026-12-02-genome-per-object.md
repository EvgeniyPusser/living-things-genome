# Геном A58 в папку a58/ — план работ

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** перенести геном A58 из корня в `roads/a58/` (поправка: папки по типу объекта), Cloud DNA 0.7 — в `houses/living-house/`, а на главной поставить переадресацию на `a58/`.

**Architecture:** только перенос файлов через `git mv`, код не меняется. В корне остаются `index.html` (переадресация), `CNAME`, общий `README.md` и `docs/`.

**Tech Stack:** Python 3 (unittest), статический HTML, GitHub Pages.

**Spec:** `docs/superpowers/specs/2026-12-02-genome-per-object-design.md`

## Global Constraints

- `https://genome.living-things.org` должен сразу открывать геном A58: эта ссылка ушла в письме Схлангену.
- Ветку не переключать, ничего не коммитить: коммитит и пушит Женя.
- `CNAME` остаётся в корне без изменений.

## Review Focus

- Старая ссылка `https://genome.living-things.org/` → должна сразу открыть A58 (мета-тег refresh + `location.replace`), видимая ссылка остаётся на случай, если браузер не выполнит переадресацию.
- Ссылка с хвостом `/index.html` или с якорем `#...` → тоже должна попасть на A58; якорь переносится через `location.hash`.
- Относительные пути внутри `a58/index.html` (`data.js`) → должны работать из новой папки (проверка в браузере).
- Ссылки на `.md` в README → после переноса должны вести на существующие файлы.

---

### Task 1: Перенос A58 и переадресация

**Files:**
- Move: `index.html data.js genes_db.py life.py run.py test_life.py STUDY_A58.md ROAD_GENOME_CATALOGUE.md DATA.md GENOME_A58.md` → `a58/`
- Move: `README.md` → `a58/README.md`
- Create: `index.html` (переадресация), `README.md` (общий)

- [ ] **Step 1:** `git mv` перечисленных файлов в `a58/`.
- [ ] **Step 2:** в `a58/`: `python -m unittest test_life` → `OK`, 20 тестов.
- [ ] **Step 3:** в `a58/`: `python run.py`, затем `git diff --stat a58/data.js` → изменений нет.
- [ ] **Step 4:** создать корневой `index.html`: `<meta http-equiv="refresh" content="0; url=a58/">`, скрипт `location.replace("a58/" + location.hash)`, `<link rel="canonical" href="a58/">`, видимая ссылка «Genome A58 →».
- [ ] **Step 5:** создать корневой `README.md`: что за репозиторий, таблица геномов (A58 — `a58/`, H-01 — следующим шагом), правило «папка на объект», где замыслы.
- [ ] **Step 6:** открыть корень и `a58/index.html` через локальный сервер (`python -m http.server` в корне репозитория): корень переходит на A58, карта генома и ползунки работают, ошибок в консоли нет.
- [ ] **Step 7:** дать Жене текст коммита.
