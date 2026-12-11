# Reorg Diff — Step 2 (updated 2026-12-11 Session 2612111)

**Дата обновления:** 2026-12-11
**Источник:** .gigacode/rules/ (10 пронумерованных файлов), docs/why/, docs/agent-profiles/, docs/archive/rules-pre-reorg/

---

## ЗОНА 00 — `00-project.md`

**Статус:** ✅ Создан с нуля (источник: GIGACODE.md RULE-1…RULE-11)

| Элемент | Статус |
|---------|--------|
| `GIGACODE.md` (RULE-1…RULE-11) | ➡️ Переносится в `00-project.md` |
| **Новые строки в 00-project.md** | |
| | > **Указатель:** Все проектные правила хранятся **исключительно** в `.gigacode/rules/`. |
| | > **Правило смены модели:** Выбор LLM-модели — самодостаточный файл `docs/why/model-choice.md`. |
| | > **Проверка "новый implementer без единого вопроса":** При смене модели новый implementer читает `docs/why/model-choice.md` и задаёт ≤ 1 вопрос. |
| | > **Границы и стыковки мобильное↔веб:** Конгруэнтные изменения, cross-platform bug testing, исключения. |

**Удалено:** Строки про `~/.gigacode/rules/` (два места). Указатель — единственная строка о месте правил.

---

## ЗОНА 10 — `10-roles.md` (переименование из `10-agent-instructions.md`)

**Статус:** ✅ Создан с нуля, старые файлы → архив

| Элемент | Статус |
|---------|--------|
| `Multiagentnaya-komanda/PROFILI-AGENTOV-KOMANDY.md` | ➡️ Архив: `docs/archive/rules-pre-reorg/PROFILI-AGENTOV-KOMANDY.md` |
| `Multiagentnaya-komanda/MULTIAGENTNAYa-SISTEMA-PRODUKTA.md` | ➡️ Архив: `docs/archive/rules-pre-reorg/MULTIAGENTNAYa-SISTEMA-PRODUKTA.md` |
| `Multiagentnaya-komanda/retrospective-sprint-1.md` | ➡️ Архив: `docs/archive/rules-pre-reorg/retrospective-sprint-1.md` |
| **Новые файлы** | |
| | `docs/agent-profiles/PROFILI-AGENTOV-KOMANDY.md` (копия, полные профили 12 агентов) |
| | `docs/agent-profiles/MULTIAGENTNAYa-SISTEMA-PRODUKTA.md` (копия, полные профили 5 продуктовых агентов) |
| | `docs/agent-profiles/retrospective-sprint-1.md` (копия, ретроспектива Sprint 1) |
| | `.gigacode/rules/10-roles.md` (контракт 8 ролей + ссылка на docs/agent-profiles/) |
| | **Новая строка в 10-roles.md** |
| | > **Вне роли → 80:** Если проблема не входит ни в одну из восьми ролей — эскалировать в 80-escalation.md. |

---

## ЗОНА 20 — `20-scope.md`

**Статус:** ✅ Создан с нуля (без спринтового бэклога)

| Элемент | Статус |
|---------|--------|
| `GAP-FIX-PLAN-v1.0.md` | ➡️ Переносится в `20-scope.md` (gaps) |
| `Fazy/0-Analiz/02-User-Stories-Backlog.md` | ➡️ Ссылка в `20-scope.md` (user stories) |
| `SPRINT-BACKLOG-FINAL.md` | ➡️ Удалён из 20, перенесён в `30-planning.md` |
| **Новые строки в 20-scope.md** | |
| | > **Скоуп меняет только владелец продукта (Human PO) через 80-escalation.md.** |

---

## ЗОНА 30 — `30-planning.md`

**Статус:** ✅ Создан с нуля

| Элемент | Статус |
|---------|--------|
| `Sprints.md` | ➡️ Ссылка в `30-planning.md` (данные Sprint 0-21) |
| `Fazy/0-Analiz/03-Sprint-Plan-and-RICE.md` | ➡️ Ссылка в `30-planning.md` (RICE) |
| `SPRINT-IMPLEMENTATION-PLAN.md` | ➡️ Ссылка в `30-planning.md` (Sprint 17-19) |
| **Новые строки в 30-planning.md** | |
| | 1. Planner читает 20-scope.md... |
| | 2. Planner декомпозирует epic на задачи ≤ 8 SP... |
| | 3. Planner рассчитывает capacity спринта... |
| | 4. Planner назначает задачи ролям... |
| | 5. Planner коммитит спринт-план... |
| | 6. Planner обновляет 20-scope.md... |
| | > **План коммитится, не живёт в чате.** |
| | > **Planner не меняет скоуп без записи в 20.** |
| | > **Данные Sprint 0–21/RICE/IMPLEMENTATION-PLAN — артефакт в репозитории, не тело файла.** |

---

## ЗОНА 40 — `40-workflow.md` (создан с нуля)

| Элемент | Статус |
|---------|--------|
| Источник | DEVELOPMENT-PROTOCOL.md (§7), QG-файлы в Fazy/ |
| **Создаётся** | `.gigacode/rules/40-workflow.md` |
| **Новые строки** | |
| | 6 шагов цикла задачи (Планирование → Проектирование → Реализация → Тестирование → Ревью → Закрытие) |
| | > **Правило трафика:** Каждый шаг цикла — **коммит в репозиторий**, не обсуждение в чате. Артефакты шагов (контракты, код, тесты, отчёты) — источник истины. Чат — только для эскалаций (80-escalation.md) и ретроспектив (90-retrospective.md). Если артефакт не закоммичен — шаг не завершён. |
| | > **в чат только имена файлов и diff** |

---

## ЗОНА 50 — `50-testing.md` (создан с нуля)

| Элемент | Статус |
|---------|--------|
| Источник | DEVELOPMENT-PROTOCOL.md (§7), QG-файлы в Fazy/ |
| **Создаётся** | `.gigacode/rules/50-testing.md` |
| **Новые строки** | |
| | Порог ≥ 80%, Tester меряет и пишет результат |
| | Юнит на бизнес-логику из 60 + интеграционные мобильное↔веб |
| | Дизайн-чеки tester не пишет |
| | CI не принимает коммит reviewer ниже порога |

---

## ЗОНА 60 — `60-defects.md`

**Статус:** ✅ Создан с нуля (источник: BUG-TRACKER.md)

| Элемент | Статус |
|---------|--------|
| `BUG-TRACKER.md` | ➡️ Переносится в `60-defects.md` |
| **Новая строка в 60-defects.md** | |
| | > **Гейт 60.1:** Каждый дефект регистрируется **в момент появления** — при обнаружении багфиксом, тестом, ручным тестированием, эскалацией. Задержка регистрации > 1 часа → эскалация в 80-escalation.md (P2). |

---

## ЗОНА 70 — `70-techdebt.md`

**Статус:** ✅ Создан с нуля (источник: TECHNICAL-DEBT-BACKLOG.md)

| Элемент | Статус |
|---------|--------|
| `TECHNICAL-DEBT-BACKLOG.md` | ➡️ Переносится в `70-techdebt.md` |
| **Новые строки в 70-techdebt.md** | |
| | > **Гейт 70.1:** Каждая запись TD-XXX содержит: **что** (описание долга), **где** (файл/модуль), **оценка** (SP), **спринт** (назначение). |
| | > **Гейт 70.2:** Раз в спринт Planner запускает аудит 70-techdebt.md: пересчитывает SP-остаток, обновляет статусы, переназначает спринты. |

---

## ЗОНА 80 — `80-escalation.md` (UPDATED step 2)

**Статус:** ✅ Обновлён (закрытый список L3 изменён)

| Элемент | Статус |
|---------|--------|
| `Fazy/2-Implementation/2.5-Design-Approval/ESCALATION-MATRIX-v1.0.md` | ➡️ Переносится в `80-escalation.md` |
| **Обновлённые строки в 80-escalation.md (step 2)** | |
| | **Закрытый список L3 (ровно четыре пункта):** |
| | > **L3-1 (а):** изменение скоупа/приоритетов — 20-scope.md. |
| | > **L3-2 (б):** изменение архитектуры/границ — 00-project.md. |
| | > **L3-3 (в):** изменение порога покрытия или определения «готово». |
| | > **L3-4 (г):** любой спор, дважды поднятый на L2. |
| | > **Правило:** Агент не задаёт человеку вопрос вне L3. L1 и L2 решаются коммитами в файлы правил. L3 — единственный уровень, где человек (Human PO) участвует в принятии решения. |
| | > **Гейт 80.1:** Эскалация регистрируется **в момент появления** проблемы. |
| **Удалено из L3** | "Изменение сроков релиза > 2 недель или бюджета > 10%", "Критические уязвимости (P0 security), инциденты безопасности (data breach)", "Изменение скоупа MVP (добавление/удаление epic, изменение 20-scope.md)" |

---

## ЗОНА 90 — `90-retrospective.md`

**Статус:** ✅ Создан с нуля

| Элемент | Статус |
|---------|--------|
| `Multiagentnaya-komanda/retrospective-sprint-1.md` | ➡️ Архив: `docs/archive/rules-pre-reorg/retrospective-sprint-1.md` |
| `RETROSPECTIVE-PHASE2.md` | ➡️ Архив: `docs/archive/rules-pre-reorg/RETROSPECTIVE-PHASE2.md` |
| **Новые строки в 90-retrospective.md** | |
| | > **Гейт 90.1:** Ретроспектива спринта начинается с трёх вопросов: Что пошло не так? Что пошло хорошо? Что изменим? |
| | > **Гейт 90.2:** Изменение правила = обновление `rules/` + `why/`. |
| | > **Гейт 90.3:** Раз в три спринта Process-Owner запускает сверку семи целей проекта. |

---

## ДОПОЛНИТЕЛЬНО — Архив и why

| Элемент | Статус |
|---------|--------|
| `docs/why/00-project.md` | ✅ Создаётся с нуля (источник: GIGACODE.md) |
| `docs/why/10-roles.md` | ✅ Создаётся с нуля (источник: PROFILI-AGENTOV, MULTIAGENTNAYa-SISTEMA) |
| `docs/why/20-scope.md` | ✅ Создаётся с нуля (источник: GAP-FIX-PLAN, User-Stories-Backlog) |
| `docs/why/30-planning.md` | ✅ Создаётся с нуля (источник: Sprints.md, 03-Sprint-Plan-and-RICE, SPRINT-IMPLEMENTATION-PLAN) |
| `docs/why/40-workflow.md` | ✅ Создаётся с нуля (источник: DEVELOPMENT-PROTOCOL.md, QG-файлы) |
| `docs/why/50-testing.md` | ✅ Создаётся с нуля (источник: DEVELOPMENT-PROTOCOL.md, QG-файлы) |
| `docs/why/60-defects.md` | ✅ Создаётся с нуля (источник: BUG-TRACKER.md) |
| `docs/why/70-techdebt.md` | ✅ Создаётся с нуля (источник: TECHNICAL-DEBT-BACKLOG.md) |
| `docs/why/80-escalation.md` | ✅ Создаётся с нуля (источник: ESCALATION-MATRIX-v1.0.md) |
| `docs/why/90-retrospective.md` | ✅ Создаётся с нуля (источник: retrospective-sprint-1.md, RETROSPECTIVE-PHASE2.md) |
| `docs/archive/rules-pre-reorg/` | ✅ Копии всех старых плоских файлов |

---

**Стоп. Жду "применяй" по зонам в порядке 00+20 → 10 → 80 → 40,50,60,70 → 90, коммит на зону, архив и why отдельным коммитом.**
