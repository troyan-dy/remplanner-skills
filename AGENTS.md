# Разработка remplanner-skills

Здесь хранятся исходники набора. Пишем по-русски для владельцев квартир в РФ и СНГ.
Если пользователь хочет спланировать квартиру, работай в отдельной папке. Открой
`skills/setup-remplanner-skills/SKILL.md` для подготовки или `skills/ask-planner/SKILL.md`
для выбора шага. Без меню скилов читай `skills/<имя>/SKILL.md` по запросу пользователя.

## Устройство

- `skills/<name>/SKILL.md` — один скил в папке; справочные файлы скила лежат рядом с его `SKILL.md`.
- Пользовательские скилы запускаются явно. Укажи `disable-model-invocation: true` для Claude Code и
  `policy.allow_implicit_invocation: false` в `agents/openai.yaml` для Codex. Следующий пользовательский
  этап предложи по имени. В `description` служебного скила перечисли, когда он нужен.
- Для всех клиентов есть один набор `skills/`. Служебные скилы вызывай по имени («примени `check-plan`»).
  Учти агентов, которые могут лишь читать файлы и выполнять команды. Браузер и субагенты необязательны.
- Python-инструменты живут в `skills/setup-remplanner-skills/toolkit/`; setup копирует их в `tools/` проекта
  квартиры. Остальные скилы обращаются к `tools/` проекта, а не к папке плагина.
- Корневой `plugin.json` использует Agent Plugins, каталог Codex — `.agents/plugins/marketplace.json`.
  Каждый скил — в `.claude-plugin/plugin.json` (`skills`) и в таблице README. `ask-planner` — карта всех
  пользовательских скилов: добавил, переименовал или поменял место скила во флоу — поправь `ask-planner`.
- После правки манифестов: `claude plugin validate . --strict`.

## Содержимое

- Никаких данных конкретной квартиры и жильцов: адресов, планов, требований. Пример — только выдуманная
  квартира в `skills/setup-remplanner-skills/toolkit/example/`.
- Каталог RemPlanner (`remplanner_catalog.json`) не коммитим: он собирается у пользователя из публичного JS.
- Каждый норматив и размер — с источником или пометкой «предположение».
- Инструменты — Python 3.9+ без сторонних пакетов (selftest проходит на 3.9.6).

## Релизы

Каждый коммит в `main` — релиз (так велел владелец репозитория). Claude Code обновляет плагин у пользователей
по `version`, без бампа изменения до них не дойдут.

1. Обнови версию в `plugin.json`, `.claude-plugin/plugin.json` и `skills/setup-remplanner-skills/toolkit/VERSION`.
   Повышай patch для исправлений и minor для новых скилов, инструментов, типов правил или несовместимых
   правок формата (пока версия 0.x).
2. В `CHANGELOG.md` — раздел `## X.Y.Z — ГГГГ-ММ-ДД` с тем, что изменилось для пользователя.
3. `claude plugin validate . --strict` и selftest, коммит, тег `vX.Y.Z`, `git push origin main vX.Y.Z`.
4. `gh release create vX.Y.Z --title vX.Y.Z --notes-file <раздел CHANGELOG>`.

## Проверка инструментов

- `python3 -m unittest discover -s tests` проверяет упаковку, установку и обновление проекта.
- `python3 skills/setup-remplanner-skills/toolkit/selftest.py` проверяет генераторы, экспорт и обе проверки
  на выдуманной квартире во временной папке. Ожидается `selftest: ok`. Подходит встроенный каталог.
