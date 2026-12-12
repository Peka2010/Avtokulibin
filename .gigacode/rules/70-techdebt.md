# 70 — Tech Debt: бэклог, оценка, закрытие

**Дата создания:** 2026-12-11 (Session 2612111)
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
| TD-16 | IDE-независимый учёт токенов: `scripts/collect-usage.ps1` + `logs/sources/` + адаптеры CLI(exact)/GIGAIDE(approx)/manual(billing), раздельные M1-exact/M1-approx, SOURCE FROZEN на каждый источник (ADR-016, B-BUG-55) | scripts/, logs/ | 3 | 🔴 Не начат | 23 |

> **Закрытые:** TD-01, TD-02, TD-03, TD-04, TD-06, TD-07, TD-09, TD-12 (8/15).

## Гейт: раз-в-спринт остаток

> **Гейт 70.2:** Раз в спринт Planner запускает аудит 70-techdebt.md: пересчитывает SP-остаток, обновляет статусы, переназначает спринты. Результат — запись в 90-retrospective.md (метрика TD carry-over).

## Правила

- **RULE-8:** 20-40% мощности спринта резервируется на Tech Debt.
- **Критический TD:** Блокирующие/критические задачи TD помещаются в ближайший спринт полностью, вытесняя бизнес-задачи.
- **Legacy TD:** TD-01…TD-13 — legacy debt от code-review. Новые TD — из ретроспектив (90-retrospective.md).

---

**Владелец:** Architect Agent (TechDebt-Owner)
**Связанные файлы:** `00-project.md`, `10-roles.md`, `30-planning.md`, `90-retrospective.md`
