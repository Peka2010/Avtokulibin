# 70 — Tech Debt: бэклог, оценка, закрытие

**Дата создания:** 2026-12-11 (Session 2612111)
**Дата обновления:** 2026-12-17 (Session 91 — TD-20: блок CI-секретов C-01…C-08 по L3-17, гейт `secret-scan` объявлен; TD-21/G-37: `mirror-backup` в CI на облачном раннере, бакет `antropych-mirror`) · 2026-12-15 (Session 89 — заведён **TD-22** (трек SDD v2.1.0, навигация и индексы, 19 SP, Sprint 26–27); TD-20: снята зависимость от B-BUG-57 (VERIFIED); TD-21 / G-37: расписание `mirror-backup` отложено до G-36, `untrack backups/` — команда PO не выдана; TD-19 сокращена 2 → 1 SP и зависит от Z2) · 2026-12-14 (Session 88, E3 — TD-17 переформулирован на CI-гейты, добавлены TD-19…TD-21)
**Источник:** `TECHNICAL-DEBT-BACKLOG.md` (TD-01…TD-13), RULE-8 (20-40% спринта на TD).

---

## Гейт: что/где/оценка/спринт

> **Гейт 70.1:** Каждая запись TD-XXX содержит: **что** (описание долга), **где** (файл/модуль), **оценка** (SP), **спринт** (назначение). Без этих полей задача не создаётся.

## Текущий бэклог

| ID | Debt Item | Где | SP | Статус | Спринт |
|----|-----------|-----|:--:|:------:|--------|
| TD-05 | Тестовое покрытие: fastapi TestClient tests | billing.py | 5 | 🟡 Частично | 22 |
| TD-08 | i18n: hardcoded RU strings в SSE | diagnosis.py:567,578,590 | 2 | 🔴 Не закрыт | 22 |
| TD-10 | Mock-to-DB migration: pytest.fixture | conftest.py | 2 | 🟡 Частично | 22 |
| TD-11 | Rate limiting на follow-up endpoint | diagnosis.py | 2 | 🔴 Не закрыт | 22 |
| TD-14 | Токен-лог GigaChat middleware для M8-M10 (`source=Backend`, kb_cache/context_bytes; триггер PLAN-TRIGGER-02) | src/backend (трек) | 3 | 🔴 Не начат | 22 |
| TD-15 | ₽/час ролей для «сравнения с наймом» — внести в `logs/pricing.csv` (role,*,hire_rate); отложено решением PO 2026-12-11, цифры бизнес-допущение — вносит только PO | logs/pricing.csv | 1 | 🔴 Ожидает данных PO | 22 |
| TD-16 | IDE-независимый учёт токенов: `scripts/collect-usage.ps1` + `logs/sources/` + адаптеры CLI(exact)/GIGAIDE(approx)/manual(billing), раздельные M1-exact/M1-approx, SOURCE FROZEN на каждый источник (ADR-016, B-BUG-55). **С 2026-12-15 — носитель закрытия B-BUG-55** (решение PO: CLI не используется; критерии в `docs/why/metrics-pipeline-2026-12.md` §Изменение условия закрытия) | scripts/, logs/ | 3 | 🔴 Не начат (приоритет повышен) | 23–24 |
| TD-17 | RULE-5 Level-1 **перенесён с локального pre-commit хука на CI-гейты** (SDD v2.0.0 / ADR-020: машина — зеркало, поэтому хук на ней не носитель защиты). Нужно: пайплайны `.gitverse/workflows/` с блокирующими проверками protected-файлов (`src/web/index.html`, `src/backend/src/routers/*`, `specs/*`) + снапшот в S3/зеркало; локальный хук — опционально | `.gitverse/workflows/`, `scripts/` | 2 | 🟡 Переформулирован (E3) | 23 (зависит от G-36) |
| TD-18 | Файлы IDE попадают в рабочее дерево: `.gigaide/gigaide.properties` переписывался индексацией при каждой паузе и коммитил timestamp-шум (6dcd2c1). Принято: `.gigaide/` в `.gitignore` + `git rm --cached` (Session 86); не закрыто — аналогичная ревизия прочих не-проектных файлов в индексе (в т.ч. `backups/**` — G-37) | `.gitignore`, индекс | 1 | 🟡 Частично | 23 |
| TD-19 | Висячие указатели правил и README (правка текстов по отчёту валидатора из TD-22 / зона Z2; `depends_on: [PLAN-Z2]`): `specs/INDEX.md` в main (появится на E4), «13 specs» vs «36 + 4 шаблона», `docs/archive/GIGACODE.md` (факт `rules-pre-reorg/`), `retrospective-sprint-1.md` путь, `BUG-TRACKER.md` в корне, Приложение D РЕГЛАМЕНТa (GIGACODE.md / Open-Spec v1.0.0 / `changes/CR-TEMPLATE.md` / «37 specs»), `docs/why/model-choice.md` (создан E2) | `README.md`, `.gigacode/rules/*`, `docs/agent-profiles/ROLE-ANALYSIS-v2.1.md` | 1 | 🟡 Частично (00/10/12/60 исправлены E3; README и Приложение D — E4/E7; валидатор — TD-22) | 24 |
| TD-20 | Реестр секретов и доступов `infrastructure/SECRETS-REGISTRY.md` (имя, владелец-роль, способ выпуска, срок ротации — **без значений**); регламент ротации, проверка секретов в CI. Основание: B-BUG-56 (VERIFIED), B-BUG-57 (**VERIFIED 2026-12-15** — ротация подтверждена PO), `13-runtime.md` §13.8 | `infrastructure/`, `.gitverse/workflows/` | 2 | 🟡 Частично (реестр создан 2026-12-14; **17.12 добавлен блок CI-секретов C-01…C-08 (конвенция имён по L3-17, значения только в GitVerse); гейт `secret-scan` объявлен блокирующим в `50-testing.md` — включение в `spec-validate` перенесено в волну CI (Sprint 25, не ждёт G-36)**) | 24 |
| TD-21 | Скрипт `scripts/mirror-sync.ps1`: `git clone --mirror`, `git bundle create`, загрузка снапшотов в S3 cloud.ru, проверка `bundle verify` и процедура восстановления `-Restore` (ADR-020, гейт 13.6 для зеркала) | `scripts/`, S3 | 2 | 🟡 Частично (скрипт создан, цикл Bundle/Verify/Restore проверен 2026-12-14; S3-клиент и **расписание — после G-36 (решение PO 2026-12-15, L3-12)**; `untrack backups/` — команда не выдана) | 24 |
| TD-22 | Фрагментация навигации: три устаревших корневых навигатора дублируют RULE-7 и содержат висячие пути; валидатор целостности указателей отсутствует при ссылках на него в `framework.md` и `14-reglament.md`; в самой норме был висячий указатель Roadmap на невводимый файл (исправлен зоной Z4 в RULE-7). Трек SDD v2.1.0: хаб `NAVIGACIYA.md` + гейт `nav-audit` + архивирование навигаторов (основание — `docs/sessions/session-89.md`, план `.gigacode/plans/1797319661290-swift-lagoon.plan.md`) | `NAVIGACIYA.md`, `README.md`, `.gigacode/rules/00-project.md` (RULE-7), `.gitverse/workflows/`, `scripts/`, `docs/archive/legacy/navigators-2026-11/` | 19 | 🔴 Не начат (Z1 выполнен 2026-12-15) | 26–27 |

> **Закрытые:** TD-01, TD-02, TD-03, TD-04, TD-06, TD-07, TD-09, TD-12 (8 из 22; TD-17/TD-18 добавлены Session 86, TD-19…TD-21 — Session 88 этап E3, TD-22 — Session 89). Открыто: 13 записей = 46 SP (27 SP legacy + 19 SP трек SDD v2.1.0). Для TD-19 и TD-22 согласовано распределение: валидатор `scripts/audit-rules-pointers.ps1` создаётся один раз в TD-22 (зона Z2), TD-19 сокращена до правок текстов по его отчёту.

## Гейт: раз-в-спринт остаток

> **Гейт 70.2:** Раз в спринт Planner запускает аудит 70-techdebt.md: пересчитывает SP-остаток, обновляет статусы, переназначает спринты. Результат — запись в 90-retrospective.md (метрика TD carry-over).

## Правила

- **RULE-8:** 20-40% мощности спринта резервируется на Tech Debt.
- **Критический TD:** Блокирующие/критические задачи TD помещаются в ближайший спринт полностью, вытесняя бизнес-задачи.
- **Legacy TD:** TD-01…TD-13 — legacy debt от code-review. Новые TD — из ретроспектив (90-retrospective.md).

---

**Владелец:** Architect Agent (TechDebt-Owner)
**Связанные файлы:** `00-project.md`, `10-roles.md`, `30-planning.md`, `90-retrospective.md`
