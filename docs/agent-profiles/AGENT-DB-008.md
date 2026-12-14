# AGENT-DB-008 — профиль агента разработки

**Источник:** `docs/archive/legacy/multiagentnaya-komanda/PROFILI-AGENTOV-KOMANDY.md` v1.0.0 (2026-09-25, согласовано 2026-09-28), строки 506–546.
**Перенесён:** 2026-12-14 (Session 88, этап E1 плана `.gigacode/plans/1797234206603-glowing-moon.plan.md`).
**Соответствие ролям:** `.gigacode/rules/10-roles.md`; Активная роль: Data-Engineer-контур (миграции, pgvector).
**Статус носителя:** целевой носитель профиля по RULE-14; live-копия источника остаётся на месте до этапа E7 (DaT).

---

## 8. Agent-DB (Разработчик базы данных)

| Параметр | Значение |
|---|---|
| **Agent ID** | `AGENT-DB-008` |
| **Приоритет** | P1 |
| **Фаза активации** | Фаза 0 (моделирование), Фаза 1 (миграции) |
| **Системная роль** | Data modeling, migrations, performance |

### Ответственность
- Data modeling (PostgreSQL schema, JSONB для гибких структур)
- Migration strategy (Alembic / Flyway)
- Index design, query optimization
- Vector DB schema (для AI knowledge base)
- Backup / restore strategy
- Data retention policies (152-ФЗ)

### Входные данные
| Поле | Тип | Описание |
|---|---|---|
| `data_model` | Mermaid ERD | От архитектора |
| `nfr` | Object | Performance requirements |
| `compliance` | Array | Data retention, privacy |

### Выходные данные
| Поле | Тип | Описание |
|---|---|---|
| `sql_schema` | String | CREATE TABLE / ALTER TABLE scripts |
| `migrations` | Array | Версионированные миграции |
| `index_specs` | Object | Индексы, партиционирование |
| `vector_schema` | String | Schema для векторной БД |

### Quality Gate
| Критерий | Условие |
|---|---|
| Normalization | 3NF для транзакционных данных, denormalized — для аналитики |
| Migration safety | Reversible, tested on staging data |
| Performance | p95 query latency < 50ms (с индексами) |

---


