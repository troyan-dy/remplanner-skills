## Планировка

Проект квартиры для remplanner-skills. Файлы RemPlanner `.plan` генерируй из JSON
(`python3 tools/remplanner_export.py`). Исправления вноси в генераторы.

### Как работать с набором

- По запросу пользователя запускай скил по имени из установленного набора. Если у агента нет команды
  для скилов, прочитай и выполни `.agents/skills/<имя>/SKILL.md`. Справочники скила ищи рядом с ним.
  Команды выполняй из корня квартиры. Подойдёт `python3`, `python` или `py -3` версии 3.9+.
- Порядок работы — `trace-bti`, `interview-household`, `plan-concepts`, `plan-feedback`.
  Для подсказки есть `ask-planner`. Предлагай следующий этап пользователю, дождись его выбора.
- Служебные скилы `check-plan`, `critique-plan`, `remplanner-export`, `remplanner-catalog` и
  `remplanner-screenshots` применяй по мере надобности. Если нет доступа к браузеру, отдай файлы `.plan`.

### Файлы

- `REQUIREMENTS.md` — жильцы, правила расстановки п. N, открытые вопросы. Личные данные: остаются в этой папке.
- `rules.json` — проверяемые правила для `tools/check_rules.py` (типы — `tools/reference/RULES.md`).
- `plan/source/` — план БТИ, экспликация, замеры; `plan/as_is.json` — квартира «как есть», строится
  `src/as_is.py`.
- `src/concepts_runNN.py` — генератор серии; `concepts/run-NN_<ГГГГ-ММ-ДД>/` — `<name>.json`, `<name>.plan`,
  `README.md` серии. Прошлые серии не правим, блоки из них импортируем.
- `screenshots/` — снимки RemPlanner всех серий подряд: `run-NN_<name>.png`, `as_is.png`.
- `tools/` обновляет `setup-remplanner-skills`. Здесь меняются только
  `tools/catalog/confirmed.json` и файлы для `remplanner-primitive`. Свои находки об интерфейсе RemPlanner —
  в `REMPLANNER_NOTES.md` в корне проекта. Формат плана —
  `tools/reference/PLAN_FORMAT.md`, эргономика — `tools/reference/ERGONOMICS.md`.

### Правила

- Несущее (`walls_bearing`: фасад, межквартирные, внутренние несущие, колонны) и ригели неприкосновенны:
  не двигать, не сносить, не прорезать. Менять можно `partitions`, `doors`, `furniture`, `zones`, `rooms`.
- Мокрые зоны (санузел, кухня, стирка) — только там, где их разрешают стояки и правила дома: смотри
  `REQUIREMENTS.md` «Исходные данные и ограничения».
- Перед сантехникой — `zones`: унитаз ≥ 60, раковина ≥ 70, вход в душ ≥ 70; коридор ≥ 85.
- Каждый новый размер, норматив или юридическое утверждение — с источником, иначе с пометкой «предположение».
- Каждая концепция проходит `tools/check_layout.py`, `tools/check_rules.py`; уступки от «желательно» —
  в `ergo_waivers` с обоснованием «что выигрываем».
