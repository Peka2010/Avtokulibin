> 📎 [📋 Project Index](PROJECT-INDEX.md) — Навигация по всем артефактам проекта

## GigaCode Added Memories
- GigaChat credentials for АвтоКулибин project: Client ID=01a0f214-e049-7fd7-8205-bd7e634a84c1, Client Secret=51718eba-43e2-47b1-8002-11a7b3515adf, Scope=GIGACHAT_API_PERS, Endpoint=https://gigachat.sbercloud.ru
- All design prototype files live in /Users/16699948/Documents/Рабочая/Автокулибин/Fazy/2-Implementation/2.5-Design-Approval/ — main file is DESIGN-REVIEW-PROTOTYPE.html (versioned by .html filename).
- Выбран вариант команды +2 (2 специалиста + AI agent). Задачи: пересчитать план, создать матрицу эскалаций, переработать должностные инструкции, переписать процессы работы.
- UI Regression Test Plan created at Fazy/1-Design/UI-Regression-Test-Plan.md — covers 82 Playwright tests across 8 test files, 15 page objects, 27 screens. 48% coverage (13/27 screens tested), 33% stub (9 screens), 19% no test (5 screens). Critical blocker: Chrome channel hang on page.goto().

## CURRENT PROJECT STATUS & PHASED PLAN (v7.0)
- **Фаза 1 (Local Mocks):** ✅ COMPLETE — 100% (Web SPA, Mock API, Mobile UI Specs ready)
- **Фаза 2 (Procurement):** ⚠️ IN PROGRESS — 0% (External keys, Hosting, Accounts, Domain required)
- **Фаза 3 (PROМ MVP):** 🔴 NOT STARTED (Depends on Phase 2 completion)
- **Rules:** 11 Rules (GIGACODE.md) | 17/24 Gaps Closed (71%) | Tech Debt: 11 SP Legacy + 29 SP Preventive

## PROJECT RULES — обязательные к выполнению

### RULE-1: Branch Scope & Cross-Reference

**Когда пользователь работает в определённой ветке**, все команды касаются модификации файлов **только этой ветки**. Записи, удаления, переименования — локальны для текущей ветки.

**ОДНОВРЕМЕННО** AI имеет право читать и ссылаться на файлы из других веток проекта для:
- Получения дополнительного контекста (архитектура, требования, дизайн)
- Проверки консистентности данных
- Поиска релевантной информации для выполнения задачи

**Примеры:**
- `Ветка: track/marketing-investor` → команды меняют файлы в `MKTG/`, но AI может читать `Fazy/1-Design/` для контекста
- `Ветка: track/development` → команды меняют файлы в `Fazy/`, но AI может читать `MKTG/` для маркетингового контекста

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

### RULE-3: Checkpoint Resolution & Token Capture

**Когда пользователь просит «актуализируй чек-пойнт», «обнови чек-пойнт» или «обратись к последнему чек-пойнту проекта» — AI ДОЛЖЕН работать с единым файлом `PROJECT-CHECKPOINT.md`.**

**Порядок действий (STRICT ORDER):**

1. **Захватить токены GigaCode:** `bash scripts/parse-gigacode-to-csv.sh` (до закрытия сессии)
2. **Расчёт метрик:** `bash scripts/calculate-token-metrics.sh`
3. **Определить ветку:** `git branch --show-current`
4. **Прочитать `PROJECT-CHECKPOINT.md`:**
   - Найти раздел ветки, в которой работает пользователь
   - Обновить информацию о последней сессии, статусе, приоритетах
   - Добавить сессию в историю изменений
5. **Работать с обновлённым чек-пойнтом**

**Важно:**
- ✅ ВСЕ ветки проекта обновляются в ОДНОМ файле `PROJECT-CHECKPOINT.md`
- ✅ Каждая ветка имеет СВОЙ раздел с актуальным статусом
- ✅ История изменений содержит ВСЕ сессии проекта
- ❌ НЕЛЬЗЯ использовать разрозненные чекпоинты (`DEV-CHECKPOINT.md`, `MKTG-CHECKPOINT.md`)
- ❌ НЕЛЬЗЯ смешивать контекст из разных веток

| Ветка | Раздел в PROJECT-CHECKPOINT.md |
|-------|-------------------------------|
| `main` | `### main (Development Track)` |
| `track/marketing-investor` | `### track/marketing-investor (MKTG Track)` |

**Не путать:** Файл `.git/refs/stash` или `CHECKPOINT.md` symlink не должны сбивать с толку — всегда проверять `git branch` и брать чек-пойнт из `PROJECT-CHECKPOINT.md`.

**Если чек-пойнт не найден:** Сообщить пользователю, что чек-пойнт для текущей ветки не существует, и предложить создать его.

---

### RULE-4: Frozen Design & Logic — No Unapproved Changes

**Согласованные экранные формы, UI-логика и пользовательские сценарии ЗАМЕРЕЖЕНЫ.**

Это правило применяется ко ВСЕМ сотрудникам мультиагентной команды и всем AI-агентам.

**Что защищено:**

| Категория | Файлы / Источники (PRIMARY) | Файлы / Источники (DEPRECATED) | Платформы |
|-----------|-----------------------------|--------------------------------|-----------|
| Экранная спецификация | `specs/screens/{feature}/spec.md` (shared) + `web/ios/android/spec.md` | `Fazy/1-Design/Screen-Forms-Specification.md` | iOS + Android + Web |
| Пользовательские сценарии | `Fazy/1-Design/User-Scenarios-Web.md`, `Fazy/1-Design/Test-Cases-Web.md` | — | iOS + Android + Web |
| UI-прототипы | `Fazy/2-Implementation/2.5-Design-Approval/DESIGN-REVIEW-PROTOTYPE.html` | — | Все 3 платформы |
| Архитектура | `Fazy/1-Design/05-System-Architecture.md` | — | Backend + Frontend |
| UI-тесты (автоматизированная проверка дизайна) | `src/web/tests/tests/*.spec.ts`, все Page Objects | — | Web SPA |
| План регрессии | `Fazy/1-Design/UI-Regression-Test-Plan.md` | — | Web SPA |
| API контракт | `specs/api/01-API-Contract.yaml` | `Fazy/1-Design/01-API-Contract.yaml` | Backend + Mobile |
| Data Model | `specs/data-model/02-Data-Model.md` | `Fazy/1-Design/02-Data-Model.md` | Backend + Mobile |
| State Machines | `specs/data-model/03-State-Machines.md` | `Fazy/1-Design/03-State-Machines.md` | Backend + Mobile |
| Integration Specs | `specs/data-model/04-Integration-Specs.md` | `Fazy/1-Design/04-Integration-Specs.md` | Backend + Mobile |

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

---

#### 5.1 Protected Files (Per RULE-5)

Следующие файлы требуют backup перед изменением:

| Category | Files |
|----------|-------|
| **Web UI** | `src/web/index.html` |
| **Backend Routers** | `src/backend/src/routers/*.py` |
| **Backend Services** | `src/backend/src/services/*.py` |
| **DB Migrations** | `src/backend/alembic/versions/*.py` |
| **API Specs** | `specs/api/*.yaml` |
| **Data Models** | `specs/data-model/*.md` |
| **Screen Specs** | `specs/screens/*/spec.md` (shared + web + ios + android) |

---

#### 5.2 Backup Methods (3 Levels)

**Level 1: Automatic (Pre-commit hook)**

Pre-commit hook автоматически создает backup перед каждым коммитом:
```bash
# Установлен в .git/hooks/pre-commit
# Создает: backups/pre-commit-{timestamp}/{files}
```

**Level 2: Manual (Before major changes)**

Перед значительными изменениями создайте snapshot:
```bash
# Создать полный snapshot
mkdir -p backups/{timestamp}-snapshot
cp src/web/index.html backups/{timestamp}-snapshot/
cp specs/INDEX.md backups/{timestamp}-snapshot/
cp specs/api/01-API-Contract.yaml backups/{timestamp}-snapshot/
cp specs/data-model/*.md backups/{timestamp}-snapshot/
cp src/backend/src/routers/*.py backups/{timestamp}-snapshot/
cp src/backend/alembic/versions/*.py backups/{timestamp}-snapshot/
```

**Level 3: Git Tag (For release-level states)**

Создайте git tag для важных состояний:
```bash
git tag -a v1.0.0 HEAD -m "v1.0.0 — Stable state before major change"
```

**Использование:** `git checkout v1.0.0` для отката к тегу

---

#### 5.3 Exceptions (No backup required)

- ✅ Изменения только в новых файлах, которые ещё не были в git
- ✅ Изменения в файлах `.md` (документация, чекпоинты, specs)
- ✅ Создание/модификация тестовых данных (mock data)
- ✅ Обновление метаданных (дат, версий, статусов в чекпоинтах)

---

#### 5.4 Rollback Procedures

| Сценарий | Команда | Время отката |
|----------|---------|:------------:|
| Откат файла до последнего коммита | `git restore <file>` | ~5 сек |
| Откат к конкретному коммиту | `git checkout {commit-hash} -- <file>` | ~5 сек |
| Откат всей ветки к тегу | `git checkout v1.0.0` | ~5 сек |
| Откат всей ветки к коммиту | `git reset --hard {commit-hash}` | ~5 сек |
| Восстановление из backup | `cp backups/{timestamp}/{file} <path>` | ~5 сек |

---

#### 5.5 Post-Audit Improvements (Session 67)

| Element | Status | Notes |
|---------|:------:|-------|
| **Pre-commit hook** | ✅ INSTALLED | Auto-backup на protected файлы |
| **Git tags** | ✅ CREATED | `v1.0.0` (текущий), `v0.9.0` (Session 65 FINAL) |
| **Migration downgrade()** | ✅ ALL 17/17 | Все миграции reversible |
| **Backup snapshot** | ✅ CREATED | `backups/2026-11-13T16-00-rollback-audit/` |
| **Checkpoint git hash** | ✅ UPDATED | `DEV-CHECKPOINT.md` содержит HEAD hash |
| **Remote repository** | ⏳ PENDING | No upstream (out of scope for this session) |

---

#### 5.6 Known Limitations

| Limitation | Impact | Mitigation |
|------------|--------|------------|
| **Нет remote repository** | Нет cloud backup | Local git tags + backups/ directory |
| **Backup в .gitignore** | Backups не в git | Local filesystem (rule: `cleanup-backups.sh` 90d) |
| **Session 64 backup потеряна** | Никогда не были в git | Lesson learned: backup всегда перед изменениями |

---

**Дата введения:** 2026-11-11
**Дата обновления:** 2026-11-13 (Session 67 — post-audit improvements)
**Владелец правила:** Product Owner, АвтоКулибин
**Кто обязан соблюдать:** Все члены мультиагентной команды (разработчики, QA, дизайнеры, AI-агенты)
**Ссылки:** `.git/hooks/pre-commit`, `scripts/pre-commit-hook.sh`, `cleanup-backups.sh`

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

**Запрещено:** Создавать новые спецификации вне `specs/` директории. Существующие спецификации в `Fazy/1-Design/` считаются **deprecated** и должны быть перенесены в `specs/`.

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
| **`GIGACODE.md`** | RULE-1..RULE-11 (проектные правила) | Бизнес-контекст, чекпоинты, agent job descriptions |
| **`PROJECT-CHECKPOINT.md`** | Текущий статус, последние сессии, приоритеты | Правила, specs, architecture |
| **`穆льтиагентная-команда/REGLAMENT-RABOTY-KOMANDY.md`** | Agent workflows (handoff, quality gates, conflicts) | RULE-X номера, spec lifecycle details |
| **`open-spec.json`** | Open-Spec framework config (schema, validation, lifecycle) | Human-readable rules |
| **`specs/`** | Спецификации (API, data model, screens) | Rules, checkpoints |
| **`BUG-TRACKER.md`** | Текущие баги (B-BUG-XXX) | Закрытые баги,历史 |
| **`ENVIRONMENT-GUIDE.md`** | Environment setup | Правила, specs, checkpoints |
| **`PROJECT-CONTEXT.md`** | Бизнес-контекст, vision, stack | Rules, checkpoints |
| **`PROJECT-PLAN-v6.0.md`** | Sprint plan, roadmap | Rules, daily status |

**Пример нарушения:**
> RULE-6 (SDD) продублировано в `GIGACODE.md` И в `REGLAMENT-RABOTY-KOMANDY.md` Appendix D.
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
| `GIGACODE.md` | 442 строки | ~590 строк (+148, RULE-11 добавлена) |
| `DEV-CHECKPOINT.md` | **4104 строк** | **123 строк** (97% сокращение) |
| REGULARMENT Appendix D | ~135 строк RULE-6 | **~74 строк** (ссылка на RULE-6) |
| **Экономия токенов сессии** | — | **~5000 токенов** (93% сокращение) |

**Session start token budget:**
- `GIGACODE.md`: ~780 токенов (11 правил)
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

---

### RULE-8: Sprint Capacity Allocation & Tech Debt Management

**Правило резервирования мощности спринта на выполнение задач техдолга**

Это правило гарантирует, что технический долг не накапливается бесконтрольно, а систематически закрывается в рамках стандартного sprint-цикла.

#### 8.1 Стандартный Спринт

В каждом спринте ~20-40% емкости резервируется под Tech Debt и Quality Gates, кроме блокирующих и критических.

| Категория | Доля мощности спринта | Описание |
|-----------|:---------------------:|----------|
| **Бизнес-задачи** | ~60-80% | Новые фичи, улучшения UX, пользовательские сценарии |
| **Задачи техдолга** | ~20-40% | Ближайшая по приоритету задача из `TECHNICAL-DEBT-BACKLOG.md` + Quality Gates |

#### 8.2 Исключение: Блокирующие / Критические Задачи техдолга

Блокирующие и критические задачи техдолга должны быть помещены в ближайший спринт полностью, вытеснив реализацию бизнес-задач.

| Сценарий | Спринт (25 SP) | Распределение |
|----------|----------------|---------------|
| **Стандартный** | 70% бизнес | 17 SP (фичи) |
| | 30% техдолг | 8 SP (ближайшая TD) |
| **Критический TD** | 0% бизнес | 0 SP (фичи отложены) |
| | 100% техдолг | 25 SP (критическая TD) |

#### 8.3 Контроль Выполнения

| Элемент | Проверка | Кто |
|---------|----------|-----|
| Резервирование 20-40% на TD | ≥20% спринта выделено техдолгу/Quality Gates | Product Owner |
| Критические TD в ближайшем спринте | 100% блокирующие TD закрыты ≤1 спринт | QA Agent |

**Дата введения:** 2026-11-13
**Владелец правила:** Product Owner, АвтоКулибин
**Кто обязан соблюдать:** Все члены мультиагентной команды (разработчики, QA, дизайнеры, AI-агенты)


---

### RULE-9: Information Retrieval Protocol & Archive Search

**При любом новом сессии или восстановлении проекта ИИ обязан сначала искать информацию в репозитории, и только при её отсутствии — обращаться к пользователю.**

Это правило предотвращает галлюцинации (выдумывание контекста) при работе с новыми или восстановленными репозиториями.

---

#### 9.1 Mandatory File Verification (First Step)

При загрузке проекта в GitVerse или начале новой сессии, ИИ **ДОЛЖЕН** проверить наличие критических файлов:

| Файл | Назначение | Действие при отсутствии |
|------|------------|-------------------------|
| **`GIGACODE.md`** | Правила работы, спецификации | ❌ **СТОП.** Запросить файл у пользователя. Без него работа невозможна. |
| **`PROJECT-CHECKPOINT.md`** | История сессий, статусы, приоритеты | 🔍 Поиск в `backups/` или запрос у пользователя. |
| **`PROJECT-INDEX.md`** | Навигация по проекту | 🔍 Поиск в `backups/` или запрос у пользователя. |
| **`specs/`** | Технические требования | 🔍 Поиск в `backups/` или запрос у пользователя. |
| **`src/`** | Исходный код | 🔍 Поиск в `backups/` или запрос у пользователя. |

---

#### 9.2 Search Priority (Strict Order)

1.  **Локальный поиск:** Просканировать структуру директории проекта (`src/`, `specs/`, `backups/`, `.git/`).
2.  **Архивы:** Если файл отсутствует, поискать в папке `backups/` (или `backups/{timestamp}-snapshot/`).
3.  **Ветки:** Проверить наличие файла в других ветках (`git show branch:path/to/file`).
4.  **Запрос пользователю:** Если файл не найден ни в одном из источников, **явно сообщить пользователю**:
    > ⚠️ **[Missing File]:** Не найден файл `{file_path}`. Это критично для: `{reason}`. Пожалуйста, предоставьте его или подтвердите, что его не существует.

---

#### 9.3 Prohibition of Hallucination

**Запрещено:**
*   ❌ Придумывать структуру проекта, если папка отсутствует.
*   ❌ Генерировать код или тесты без чтения соответствующей спецификации (`specs/screens/{feature}/spec.md`).
*   ❌ Продолжать работу, если критические файлы (`GIGACODE.md`, `DEV-CHECKPOINT.md`) отсутствуют и не восстановлены.

---

#### 9.4 Exception: New Projects

Если пользователь явно сообщает, что создает **новый** проект с нуля, правило 9.1 пропускается. ИИ начинает с шаблона и просит заполнить `GIGACODE.md` и `DEV-CHECKPOINT.md`.

---

**Дата введения:** 2026-11-25
**Владелец правила:** Product Owner, АвтоКулибин
**Кто обязан соблюдать:** Все члены мультиагентной команды (разработчики, QA, дизайнеры, AI-агенты)

---

### RULE-10: Naming Convention — Latin Transliteration for All Filenames

**Все файлы и директории в проекте ДОЛЖНЫ иметь наименования на латинице.**

При создании файла, содержащего русскоязычный термин или концепцию, наименование файла должно использовать транслитерацию этого термина (например, `База-знаний-продукта` → `Baza-znaniĭ-produkta`).

**Цель:**
- Совместимость с CI/CD системами (bash, Python, Git)
- Исключение проблем с кодировками при обмене файлами между платформами
- Упрощение работы с ссылками и навигацией
- Поддержка кросс-платформенных инструментов (GitVerse, GitHub, VS Code, JetBrains)

**Примеры:**

| ❌ Неправильно | ✅ Правильно |
|---------------|-------------|
| `База-знаний-продукта/` | `Baza-znaniĭ-produkta/` |
| `Фазы/1-Design/` | `Fazy/1-Design/` |
| `Мультиагентная-команда/` | `Multiagentnaya-komanda/` |
| `Спринты/` | `Sprinty/` |
| `00-Обзор/` | `00-Obzor/` |

**Исключения:**
- `.gitignore`, `.gigacode/`, `README.md` (общепринятые имена)
- Пути к внешним API (URL)
- Текстовые содержимое внутри файлов

**Применяется к:**
- Все новые файлы, создаваемые в проекте
- Все директории и поддиректории
- Все ссылки в markdown, YAML, JSON файлах

**Дата введения:** 2026-11-26
**Владелец правила:** Product Owner, АвтоКулибин
**Кто обязан соблюдать:** Все члены мультиагентной команды (разработчики, QA, дизайнеры, AI-агенты)

---

### RULE-11: Project Checkpoint Maintenance — Format, Triggers & Ownership

**Чекпоинт проекта — единственный источник истины о состоянии проекта.** Каждое изменение должно быть задокументировано, версионировано и связано с контекстом.

---

#### 11.1 Размещение

| Элемент | Путь |
|---------|------|
| **Единый чекпоинт** | `PROJECT-CHECKPOINT.md` (корень проекта) |
| **История изменений** | Встроенная таблица в `PROJECT-CHECKPOINT.md` |
| **Бэкап чекпоинта** | `backups/{timestamp}-checkpoint/PROJECT-CHECKPOINT.md` |

**Запрещено:** Создавать отдельные чекпоинты (`DEV-CHECKPOINT.md`, `MKTG-CHECKPOINT.md`).

---

#### 11.2 Формат чекпоинта (обязательная структура)

```
# PROJECT-CHECKPOINT — {Название проекта}

**Дата ревизии:** YYYY-MM-DD
**Дата создания:** YYYY-MM-DD (Session {N})
**Проект:** {Название + краткое описание}
**Архитектура:** v{X.Y}
**План:** v{X.Y}

---

## 📊 Executive Summary

| Параметр | Значение |
|----------|----------|
| **Всего сессий** | {N} |
| **Последняя сессия** | Session {N} — {краткое описание} |
| **Git HEAD** | `{hash}` (Session {N}) |
| **Remote** | `{url}` |
| **Статус** | ✅/⏳/🔴 {статус} |

---

## 🌿 Ветки проекта

### `{branch-name}` ({Название трека})

| Параметр | Значение |
|----------|----------|
| **HEAD** | `{hash}` — Session {N} |
| **Дата** | YYYY-MM-DD |
| **Коммит** | `{последний коммит}` |
| **Спринт** | {Sprint N COMPLETE / PENDING / NOT STARTED} |
| **Gaps** | {X/Y CLOSED (Z%)} |
| **Tech Debt** | {X SP Legacy + Y SP Preventive} |

**Последние сессии:**
- **Session {N}** (YYYY-MM-DD) — {описание}
- **Session {N-1}** (YYYY-MM-DD) — {описание}

**Приоритеты:**
- ✅ P1: {закрыто}
- ⏳ P2: {в процессе}
- 🔴 P3: {блок}

**Ключевые артефакты:**
- `{файл}` — {описание}
```

---

#### 11.3 Триггеры автоматического обновления

| Триггер | Действие | Кто |
|---------|----------|-----|
| **Запрос пользователя** «актуализируй чекпоинт» | Полное обновление раздела ветки + история | AI Agent |
| **Завершение спринта** | Обновить Sprint статус, SP, Gaps | Product Owner |
| **Новая сессия GigaCode** | Добавить сессию в историю + HEAD | AI Agent |
| **Критический баг (P0)** | Обновить статус проекта, добавить в Executive Summary | QA Agent |
| **Изменение архитектуры** | Обновить Architecture version | Architect Agent |
| **Push в GitVerse** | Проверить, что HEAD в чекпоинте совпадает с remote | AI Agent |

---

#### 11.4 Связь с контекстом проекта

| Артефакт | Связь с чекпоинтом |
|----------|-------------------|
| `GIGACODE.md` | RULE-3 определяет порядок обновления |
| `Sprints.md` | Чекпоинт ссылается на текущий спринт |
| `BUG-TRACKER.md` | P0-баги отражаются в Executive Summary |
| `TECHNICAL-DEBT-BACKLOG.md` | Tech Debt SP в Executive Summary |
| `PROJECT-MASTER-PLAN-v1.0.md` | Чекпоинт отражает прогресс по плану |
| `TOKEN-LOGS.md` | Токены захватываются при обновлении |

---

#### 11.5 Версионирование

| Событие | Версия |
|---------|--------|
| Новая сессия | `v{major}.{minor}` (minor +1) |
| Новый спринт | `v{major}.0` (major +1) |
| Критическое изменение | `v{major}.0` + запись в change_log |

**Пример:**
- Session 79 → `v1.0`
- Session 80 → `v1.1`
- Sprint 22 → `v2.0`

---

#### 11.6 Контроль качества

| Чек | Кто | Как часто |
|-----|-----|-----------|
| HEAD в чекпоинте совпадает с `git rev-parse HEAD` | AI Agent | Каждый коммит |
| Все ветки GitVerse отражены в разделе `## 🌿 Ветки проекта` | AI Agent | Каждый спринт |
| История изменений не старше 7 дней | QA Agent | Еженедельно |
| Executive Summary актуален | Product Owner | Каждый спринт |

---

**Дата введения:** 2026-12-09
**Владелец правила:** Product Owner, АвтоКулибин
**Кто обязан соблюдать:** Все члены мультиагентной команды (разработчики, QA, дизайнеры, AI-агенты)
**Ссылки:** `PROJECT-CHECKPOINT.md`, `GIGACODE.md RULE-3`

