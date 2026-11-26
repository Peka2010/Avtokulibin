## GigaCode Added Memories
- GigaChat credentials for АвтоКулибин project: Client ID=01a0f214-e049-7fd7-8205-bd7e634a84c1, Client Secret=51718eba-43e2-47b1-8002-11a7b3515adf, Scope=GIGACHAT_API_PERS, Endpoint=https://gigachat.sbercloud.ru
- All design prototype files live in /Users/16699948/Documents/Рабочая/Автокулибин/Фазы/2-Implementation/2.5-Design-Approval/ — main file is DESIGN-REVIEW-PROTOTYPE.html (versioned by .html filename).
- Выбран вариант команды +2 (2 специалиста + AI agent). Задачи: пересчитать план, создать матрицу эскалаций, переработать должностные инструкции, переписать процессы работы.
- UI Regression Test Plan created at Фазы/1-Design/UI-Regression-Test-Plan.md — covers 82 Playwright tests across 8 test files, 15 page objects, 27 screens. 48% coverage (13/27 screens tested), 33% stub (9 screens), 19% no test (5 screens). Critical blocker: Chrome channel hang on page.goto().

## PROJECT RULES — обязательные к выполнению

### RULE-1: Branch Scope & Cross-Reference

**Когда пользователь работает в определённой ветке**, все команды касаются модификации файлов **только этой ветки**. Записи, удаления, переименования — локальны для текущей ветки.

**ОДНОВРЕМЕННО** AI имеет право читать и ссылаться на файлы из других веток проекта для:
- Получения дополнительного контекста (архитектура, требования, дизайн)
- Проверки консистентности данных
- Поиска релевантной информации для выполнения задачи

**Примеры:**
- `Ветка: track/marketing-investor` → команды меняют файлы в `MKTG/`, но AI может читать `Фазы/1-Design/` для контекста
- `Ветка: track/development` → команды меняют файлы в `Фазы/`, но AI может читать `MKTG/` для маркетингового контекста

**Запрещено:** Модифицировать файлы другой ветки без явного запроса пользователя «перенеси в другую ветку».

---

### RULE-2: Filename Convention — Underscores Over Spaces

**Все новые файлы и переименовываемые файлы проекта должны использовать нижнее подчёркивание `_` вместо пробелов между словами.**

**Правило:**
- ✅ `Бизнес-требования_AI-агент.md` — правильно
- ❌ `Бизнес-требования к AI-агенту.md` — неправильно
- ✅ `REST-api-GigaChat.yml` — правильно
- ❌ `REST api GigaChat.yml` — неправильно

**Применяется к:**
- Все новые создаваемые файлы
- При переименовании существующих файлов (если это уместно)
- В ссылках и refernces в markdown-файлах

**Цель:** Устранение проблем с CI/CD, shell-скриптами, ссылками и бинарными конфликтами.

---

### RULE-3: Checkpoint Branch-Awareness

**Когда пользователь просит «актуализируй чек-пойнт», «обнови чек-пойнт» или «обратись к последнему чек-пойнту проекта» — AI работает с файлом чек-пойнта той ветки, в которой пользователь находится.**

**Правило:**
- `Ветка: track/development` → работать с `DEV-CHECKPOINT.md` (ссылка через `CHECKPOINT.md` → `DEV-CHECKPOINT.md`)
- `Ветка: track/marketing-investor` → работать с `MKTG-MARKETING-TRACK-CHECKPOINT.md` (или аналогичным файлом чек-пойнта на этой ветке)

**Не путать:** Файл `.git/refs/stash` или `CHECKPOINT.md` symlink не должны сбивать с толку — всегда проверять `git branch` и брать чек-пойнт соответствующей ветки.

**Если чек-пойнт ветки не найден:** Сообщить пользователю, что чек-пойнт для текущей ветки не существует, и предложить создать его.

---

### RULE-4: Frozen Design & Logic — No Unapproved Changes

**Согласованные экранные формы, UI-логика и пользовательские сценарии ЗАМЕРЕЖЕНЫ.**

Это правило применяется ко ВСЕМ сотрудникам мультиагентной команды и всем AI-агентам.

**Что защищено:**

| Категория | Файлы / Источники (PRIMARY) | Файлы / Источники (DEPRECATED) | Платформы |
|-----------|-----------------------------|--------------------------------|-----------|
| Экранная спецификация | `specs/screens/{feature}/spec.md` (shared) + `web/ios/android/spec.md` | `Фазы/1-Design/Screen-Forms-Specification.md` | iOS + Android + Web |
| Пользовательские сценарии | `Фазы/1-Design/User-Scenarios-Web.md`, `Фазы/1-Design/Test-Cases-Web.md` | — | iOS + Android + Web |
| UI-прототипы | `Фазы/2-Implementation/2.5-Design-Approval/DESIGN-REVIEW-PROTOTYPE.html` | — | Все 3 платформы |
| Архитектура | `Фазы/1-Design/05-System-Architecture.md` | — | Backend + Frontend |
| UI-тесты (автоматизированная проверка дизайна) | `src/web/tests/tests/*.spec.ts`, все Page Objects | — | Web SPA |
| План регрессии | `Фазы/1-Design/UI-Regression-Test-Plan.md` | — | Web SPA |
| API контракт | `specs/api/01-API-Contract.yaml` | `Фазы/1-Design/01-API-Contract.yaml` | Backend + Mobile |
| Data Model | `specs/data-model/02-Data-Model.md` | `Фазы/1-Design/02-Data-Model.md` | Backend + Mobile |
| State Machines | `specs/data-model/03-State-Machines.md` | `Фазы/1-Design/03-State-Machines.md` | Backend + Mobile |
| Integration Specs | `specs/data-model/04-Integration-Specs.md` | `Фазы/1-Design/04-Integration-Specs.md` | Backend + Mobile |

**Запрещено БЕЗ прямого согласования Product Owner:**

- ❌ Модифицировать экранную спецификацию (добавление, изменение, удаление экранов)
- ❌ Менять логику работы экранов (состояния, переходы, API-контракты)
- ❌ Удалять или переименовывать согласованные сценарии пользователя
- ❌ Изменять UI-прототипы и wireframes
- ❌ Менять структуру и содержание согласованных UI-тестов (удалять, изменять ожидания)
- ❌ Реализовывать экраны, отличающиеся от спецификации, «как проще» или «как лучше»
- ❌ Добавлять новые экраны без создания соответствующей спецификации и утверждения

**Разрешено БЕЗ согласования:**

- ✅ Исправление опечаток и форматирования в документах (без изменения смысла)
- ✅ Рефакторинг технической реализации (переименование переменных, переструктурирование кода)
- ✅ Улучшение тестового покрытия (добавление новых тестов, улучшение assertions)
- ✅ Исправление багов, подтверждённых как отклонение от согласованного дизайна
- ✅ Обновление метаданных (дат, версий, статусов в чекпоинтах)

**Процедура изменения:**

1. **Инициатор** формулирует изменение в виде краткого описания: что, зачем, какие экраны/сценарии затрагиваются
2. **Product Owner** оцениваетimpact (колько экранов, сколько тестов, сколько платформ)
3. **PO утверждает или отклоняет** изменение
4. При утверждении:
   - Обновляется `Screen-Forms-Specification.md` (или соответствующий документ)
   - Обновляется чекпоинт ветки (`DEV-CHECKPOINT.md` / `MKTG-CHECKPOINT.md` / `FAZY-CHECKPOINT.md`)
   - AI-агенты получают новое согласованное состояние как источник истины

**Нарушение правила:**
- Любое несогласованное изменение дизайна или логики считается **критическим нарушением**
- AI-агент обязан отказаться от выполнения задачи, если она требует модификации защищённых артефактов без подтверждения Product Owner
- В случае спора — эскалация Product Owner, временная остановка модификации затронутого файла

**Пример нарушения:**
> Разработчик «улучшает» экран корзины (S-35), меняя расположение кнопки «Сохранить» без обновления спецификации и согласования с PO.
> **Правильно:** Сначала обновить `Screen-Forms-Specification.md`, утвердить у PO, потом реализовывать.

**Пример допустимого:**
> Разработчик находит баг: кнопка «Сохранить» на S-35 не кликабельна. Исправляет HTML/CSS.
> **Это OK** — багфикс, не изменение дизайна.

**Применимость к AI-агентам:**
- AI-агент ДОЛЖЕН прочитать это правило при старте сессии
- AI-агент НЕ ДОЛЖЕН модифицировать файлы из раздела «Что защищено» без явного запроса от Product Owner
- AI-агент ДОЛЖЕН проверить, не является ли задача модификацией согласованного дизайна, и в таком случае запросить подтверждение
- AI-агент МОЖЕТ предлагать улучшения дизайна, но только в формате рекомендации, не выполняя изменения

**Дата введения:** 2026-11-09
**Владелец правила:** Product Owner, АвтоКулибин
**Кто обязан соблюдать:** Все члены мультиагентной команды (разработчики, QA, дизайнеры, AI-агенты)

---

### RULE-5: Mandatory Backup Before Changes

**Внесение любых изменений в рабочие файлы (код, конфигурацию, артефакты) ДОЛЖНО предваряться резервным копированием.**

Это правило применяется ко ВСЕМ участникам мультиагентной команды, включая AI-агентов.

**Правило:**

1. **Перед модификацией** любого файла (или группы файлов) AI/разработчик ДОЛЖЕН:
   - Создать копию оригинальных файлов в директорию `backups/` с timestamp
   - Формат имени: `backups/{timestamp}-{filename}` (например: `backups/2026-11-11T14-30-index.html`)
   - Зафиксировать в комментарии к будущему коммиту: `backup: backups/{timestamp}-{filename}`

2. **Автоматическая команда backup:**
   ```bash
   timestamp=$(date +%Y-%m-%dT%H-%M)
   mkdir -p backups
   cp {файлы} backups/${timestamp}- originals/
   ```

3. **Исключения (backup не требуется):**
   - ✅ Изменения только в новых файлах, которые ещё не были в git
   - ✅ Изменения в файлах `.md` (документация, чекпоинты)
   - ✅ Создание/модификация тестовых данных (mock data)
   - ✅ Обновление метаданных (дат, версий, статусов)

4. **Процедура recovery при сбое:**
   - Если после изменений система неработоспособна → **немедленный rollback** через `git restore`
   - Сломанная версия сохраняется в `backups/broken-{timestamp}-` для анализа
   - Восстановленная версия — из git HEAD
   - После recovery — анализ root cause перед повторной попыткой

**Пример нарушения:**
> AI-агент применяет 125 строк изменений в `index.html` без создания backup. Фикс "Сделать основным" ломает весь Dashboard.
> **Правильно:** Сначала `cp src/web/index.html backups/2026-11-11T14-30-index.html`, затем изменения. При сбое → `git restore src/web/index.html`, затем анализ.

**Пример допустимого:**
> QA-агент обновляет `BUG-TRACKER.md` — новое поле в таблице.
> **Это OK** — документация, backup не требуется.

**Дата введения:** 2026-11-11
**Владелец правила:** Product Owner, АвтоКулибин
**Кто обязан соблюдать:** Все члены мультиагентной команды (разработчики, QA, дизайнеры, AI-агенты)

---

### RULE-5.1: Automatic Backup Cleanup

**Правило:**
Backup-файлы старше 90 дней автоматически удаляются скриптом `cleanup-backups.sh`
запускаемым через scheduler (launchd на macOS, crontab на Linux) ежедневно в 03:00.

**Установка scheduler:**

macOS (launchd):
  1. Выполнить: ./docs/install-cleanup-scheduler.sh
  2. Plist создастся в ~/Library/LaunchAgents/com.autokulibin.cleanup-backups.plist
  3. Scheduler зарегистрируется автоматически

Linux (crontab):
  1. crontab -e
  2. Добавить: 0 3 * * * cd /path/to/project && ./cleanup-backups.sh 90

**Ручной запуск:**
  ./cleanup-backups.sh          # 90 дней (по умолчанию)
  ./cleanup-backups.sh 30       # 30 дней
  ./cleanup-backups.sh 365      # 365 дней

**Логи:**
  /tmp/autokulibin-cleanup.log            # Успешные удаления
  /tmp/autokulibin-cleanup-error.log      # Ошибки

**Проверка:**
  launchctl list | grep autokulibin      # macOS
  crontab -l                             # Linux
  tail -f /tmp/autokulibin-cleanup.log   # Логи

**Удаление scheduler:**
  launchctl unload ~/Library/LaunchAgents/com.autokulibin.cleanup-backups.plist

**Дата введения:** 2026-11-12
**Владелец правила:** Product Owner, АвтоКулибин
**Кто обязан соблюдать:** AI-агенты, DevOps

---

### RULE-5.2: Mandatory Feedback Tracking — All UI/UX Issues Registered as Bugs

**Каждое замечание пользователя по UI/UX/багам ДОЛЖНО быть зафиксировано в BUG-TRACKER.md в течение 1 часа с момента обнаружения.**

Это правило применяется ко ВСЕМ сотрудникам мультиагентной команды и AI-агентам.

**Правило:**

1. **Мгновенная регистрация:**
   - Любое замечание по дизайну, логике, поведению → BUG-TRACKER.md
   - Формат записи:
     ```
     | **B-BUG-XXX** | **[SEVERITY]: Описание** — spec ОПРЕДЕЛЯЕТ..., Фактическая реализация... | Экран X | FE-XXX-01 (task) | 🟡 **IN PROGRESS** | Frontend/Full-Stack | Sprint YY | **2026-MM-DD** |
     ```
   - Severity: P0 Critical / P1 High / 🟡 MEDIUM / 🔵 LOW
   - Связь с задачей: `FE-XXX-01` → соответствует задаче в бэклоге

2. **Контекстная фиксация:**
   - Все замечания фиксируются в PROJECT RULES (GIGACODE.md) для предотвращения повторения
   - Пример правила: **"Все кнопки на одном экране должны быть одинакового размера"** → RULE-5.2.1
   - Пример правила: **"Свободный ввод без фильтра мусорит справочниками"** → RULE-5.2.2

3. **Сквозная передача агентам:**
   - Баг из BUG-TRACKER.md ДОЛЖЕН быть связан с Designer Agent (для дизайн-багов)
   - Баг ДОЛЖЕН быть связан с Frontend Agent (для реализации)
   - Designer Agent анализирует дизайн-баги при каждом запуске сессии
   - Frontend Agent включает баги из BUG-TRACKER.md в план спринта

4. **Запрещено:**
   - ❌ Игнорировать замечания пользователя
   - ❌ Исправлять в коде без регистрации в BUG-TRACKER.md
   - ❌ Переносить "на потом" без подтверждения PO
   - ❌ Менять UI без обновления спецификации в Screen-Forms-Specification.md

5. **Исключения:**
   - ✅ Опечатки в текстовых элементах (без логики)
   - ✅ Форматирование комментариев в коде
   - ✅ Обновление дат/версий в чекпоинтах

**Пример нарушения:**
> Пользователь: "Кнопки разных размеров." AI: "Ок, исправлю" → меняет в коде, не регистрирует баг.
> **Правильно:** Зарегистрировать B-BUG-48 → подключить Designer Agent → исправить → обновить спецификацию.

**Пример допустимого:**
> QA-агент: "Нужно добавить проверку валидации." → B-BUG-48 → Designer Agent создает дизайн → FE Agent реализует → статус RESOLVED.

**Дата введения:** 2026-11-13
**Владелец правила:** Product Owner, АвтоКулибин
**Кто обязан соблюдать:** Все члены мультиагентной команды (разработчики, QA, дизайнеры, AI-агенты)

---

### RULE-6: Spec-Driven Development (Open-Spec Framework)

**Все новые функции и изменения реализации ДОЛЖНЫ базироваться на спецификациях в `specs/` директории.**

Это правило вводит формальный фреймворк Open-Spec для управления жизненным циклом спецификаций.

**Конфигурация фреймворка:** `open-spec.json`

---

#### 6.1 Directory Structure

```
specs/
├── api/                          # API контракты (OpenAPI)
├── data-model/                   # Модели данных, state machines, интеграции
├── screens/                      # UI экранная спецификация (по фиче + по платформе)
│   ├── {feature}/               # Каждый фича — изолированная директория
│   │   ├── spec.md              # Shared: wireframes, fields, validation, states, transitions, API, support button
│   │   ├── web/spec.md          # Web: HTML structure, CSS classes, JS API, router, ARIA
│   │   ├── ios/spec.md          # iOS: SwiftUI Views, NavigationStack, SF Symbols, Accessibility
│   │   └── android/spec.md      # Android: @Composables, NavController, Material3, Accessibility
│   ├── auth/
│   │   ├── spec.md
│   │   ├── web/spec.md
│   │   ├── ios/spec.md
│   │   └── android/spec.md
│   ├── garage/
│   ├── diagnosis/
│   ├── parts/
│   ├── collections/
│   ├── techcards/
│   ├── billing/
│   ├── profile/
│   └── global/
├── design-system/                # Design tokens, компоненты (TBD)
├── agent-protocols/              # Agent-to-agent протоколы (TBD)
├── scripts/                      # Валидационные скрипты
└── INDEX.md                      # Индекс всех спецификаций
```

**Платформы:** Web (Vanilla JS + HTML + CSS), iOS (SwiftUI), Android (Jetpack Compose)

**Правило:** Каждая фича в `specs/screens/` ДОЛЖНА иметь ровно 4 файла:
1. `spec.md` — shared spec (wireframes, fields, validation, states, transitions, API, support button)
2. `web/spec.md` — Web-спецификация
3. `ios/spec.md` — iOS-спецификация
4. `android/spec.md` — Android-спецификация

**Запрещено:** Создавать новые спецификации вне `specs/` директории. Существующие спецификации в `Фазы/1-Design/` считаются **deprecated** и должны быть перенесены в `specs/`.

---

#### 6.2 Spec Frontmatter Metadata

**Каждая спецификация в `specs/` ДОЛЖНА иметь YAML frontmatter:**

```yaml
---
spec: {feature-identifier}
version: "1.0.0"
status: draft | review | approved | implemented | deprecated
owner: {agent-role}
approved_by: Product Owner
approved_date: "2026-MM-DD"
last_updated: "2026-MM-DD"
scope: [list of screen IDs, API tags, or feature areas]
related_tasks: [FE-XXX, BE-XXX]
related_tests: [path/to/test.ts]
change_log: [{date, version, description}]
---
```

**Обязательные поля:** `spec`, `version`, `status`, `owner`, `last_updated`

**Валидация:** Запускать `python specs/scripts/validate-spec-metadata.py specs/` перед коммитом.

---

#### 6.3 Spec Lifecycle

| Status | Описание | Действие |
|--------|----------|----------|
| `draft` | Спецификация пишется, не готова для реализации | Agent создает |
| `review` | Готова, на проверке PO/архитектором | Agent → PO |
| `approved` | Одобрена PO, заморожена per RULE-4 | PO approves |
| `implemented` | Реализована, проверена тестами | QA verifies |
| `deprecated` | Заменена новой версией | PO + Architect |

**Процедура изменения утвержденной спецификации:**

1. Создать Change Request: `changes/CR-{n}.md`
2. Описать проблему, предложение, impact analysis
3. PO одобряет CR
4. Создать новую версию спецификации (version bump)
5. Старая версия → `status: deprecated`
6. Обновить `change_log` в frontmatter

---

#### 6.4 Agent Responsibilities

| Agent | Создает/Обновляет | Читает перед реализацией |
|-------|-------------------|--------------------------|
| **Architect** | `api/*`, `data-model/*` | — |
| **Designer** | `screens/{feature}/spec.md` (shared) | `api/*` (для API mapping) |
| **Frontend Web** | `screens/{feature}/web/spec.md` (related_tasks) | `screens/{feature}/*` (shared + web) |
| **Frontend iOS** | `screens/{feature}/ios/spec.md` (related_tasks) | `screens/{feature}/*` (shared + ios) |
| **Frontend Android** | `screens/{feature}/android/spec.md` (related_tasks) | `screens/{feature}/*` (shared + android) |
| **Backend** | `api/*` (related_tasks) | `api/*`, `data-model/*` |
| **QA** | Все (related_tests, status) | Все |

**Запрещено Backend/Frontend агентам реализовывать без чтения соответствующей спецификации.**

**Правило платформ:** Designer создает shared spec (`spec.md`) + platform specs (`web/spec.md`, `ios/spec.md`, `android/spec.md`). Каждый platform agent читает shared spec + свой platform spec.

---

#### 6.5 Validation

**Обязательные проверки перед коммитом:**

```bash
# 1. OpenAPI contract validation (для API контрактов)
openapi-spec-validator --strict specs/api/01-API-Contract.yaml

# 2. Spec metadata validation (для всех .md спецификаций)
python specs/scripts/validate-spec-metadata.py specs/

# 3. Markdown lint (для screen specs)
markdownlint specs/screens/ --config .markdownlint-cli2.yaml
```

**CI/CD Integration:** Эти проверки ДОЛЖНЫ быть добавлены в `.github/workflows/pipeline.yml` (TBD).

---

#### 6.6 Traceability

**Каждая спецификация ДОЛЖНА иметь:**

| Поле | С чем связано |
|------|--------------|
| `related_tasks` | SberTrack/JIRA задачи (FE-XXX, BE-XXX) |
| `related_tests` | Файлы тестов, которые проверяют compliance |
| `related_specs` | Другие спецификации, от которых зависит |

**Баги из BUG-TRACKER.md ДОЛЖНЫ ссылаться на спецификацию и раздел**, если баг связан с нарушением spec.

Пример: `B-BUG-47: Missing engine field — specs/screens/garage/spec.md §Car Card fields`

---

#### 6.7 Implementation Checklist

Перед маркой спецификации как `implemented`:

- [ ] Все `related_tasks` закрыты
- [ ] Все `related_tests` проходят
- [ ] Реализация соответствует wireframes, fields, validation, states из spec
- [ ] API endpoints matching OpenAPI schema exactly
- [ ] Каждый экран имеет [⚙️] support button per Support-Feature-Design.md
- [ ] Spec frontmatter updated with task/test references
- [ ] QA verifies and confirms

---

**Дата введения:** 2026-11-13
**Владелец правила:** Product Owner, АвтоКулибин
**Кто обязан соблюдать:** Все члены мультиагентной команды (разработчики, QA, дизайнеры, AI-агенты)
**Ссылка:** `open-spec.json`, `specs/INDEX.md`

---

### RULE-7: Single Source of Truth — No Rule Duplication

**Каждое правило проекта должно существовать ТОЛЬКО В ОДНОМ файле.**

Это правило предотвращает дублирование правил между файлами и минимизирует токены сессии.

---

#### 7.1 File Responsibilities Matrix

| Файл | Содержит | НЕ содержит |
|------|----------|-------------|
| **`GIGACODE.md`** | RULE-1..RULE-7 (проекtnые правила) | Бизнес-контекст, чекпоинты, agent job descriptions |
| **`DEV-CHECKPOINT.md`** | Текущий статус, последние 3 сессии, приоритеты | Правила, specs, architecture |
| **`穆льтиагентная-команда/РЕГЛАМЕНТ-РАБОТЫ-КОМАНДЫ.md`** | Agent workflows (handoff, quality gates, conflicts) | RULE-X номера, spec lifecycle details |
| **`open-spec.json`** | Open-Spec framework config (schema, validation, lifecycle) | Human-readable rules |
| **`specs/`** | Спецификации (API, data model, screens) | Rules, checkpoints |
| **`BUG-TRACKER.md`** | Текущие баги (B-BUG-XXX) | Закрытые баги,历史 |
| **`ENVIRONMENT-GUIDE.md`** | Environment setup | Правила, specs, checkpoints |
| **`PROJECT-CONTEXT.md`** | Бизнес-контекст, vision, stack | Rules, checkpoints |
| **`PROJECT-PLAN-v6.0.md`** | Sprint plan, roadmap | Rules, daily status |

**Пример нарушения:**
> RULE-6 (SDD) продублировано в `GIGACODE.md` И в `РЕГЛАМЕНТ-РАБОТЫ-КОМАНДЫ.md` Appendix D.
> **Исправлено:** RULE-6 — полный текст в `GIGACODE.md`, Appendix D — короткая ссылка на RULE-6.

---

#### 7.2 Cross-Reference Rule

**Если правило относится к более чем одному файлу:**
1. Главный источник — `GIGACODE.md` (если это правило проекта/процесса)
2. Ссылка из других файлов: `> See GIGACODE.md RULE-X`
3. НИКОГДА не копировать полный текст

**Исключения (правило 7.2.1):**
- `open-spec.json` — machine-readable format, не человекочитаемый
- `specs/` — спецификации как data artifacts, не правила

---

#### 7.3 Token Budget Optimization

| Метрика | До оптимизации | После оптимизации |
|---------|:-------------:|:----------------:|
| `GIGACODE.md` | 437 строк | 442 строк (+5, RULE-7 добавлена) |
| `DEV-CHECKPOINT.md` | **4104 строк** | **123 строк** (97% сокращение) |
| REGULARMENT Appendix D | ~135 строк RULE-6 | **~74 строк** (ссылка на RULE-6) |
| **Экономия токенов сессии** | — | **~5000 токенов** (93% сокращение) |

**Session start token budget:**
- `GIGACODE.md`: ~570 токенов (8 правил)
- `DEV-CHECKPOINT.md`: ~160 токенов (123 строки)
- **Итого:** ~730 токенов вместо ~6000+

---

#### 7.4 Audit Schedule

| Чек | Кто | Как часто |
|-----|-----|-----------|
| Проверка дубликатов | QA Agent + Human PO | Каждый спринт |
| Обновление RULE-4 spec paths | Architect Agent | При миграции specs |
| Обновление DEV-CHECKPOINT.md trim | Architect Agent | После Session 66+ |
| Проверка RULE-7 compliance | QA Agent | Перед коммитом в GIGACODE |

---

**Дата введения:** 2026-11-13
**Владелец правила:** Product Owner, АвтоКулибин
**Кто обязан соблюдать:** Все члены мультиагентной команды (разработчики, QA, дизайнеры, AI-агенты)
