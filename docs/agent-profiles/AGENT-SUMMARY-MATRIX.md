# Сводная матрица зависимостей и приоритеты команды (перенос из PROFILI-AGENTOV-KOMANDY.md)

**Источник:** ``docs/archive/legacy/multiagentnaya-komanda/PROFILI-AGENTOV-KOMANDY.md`` v1.0.0, строки 750–813. **Перенесён:** 2026-12-14 (Session 88, E1).
**Назначение:** трассировка «кто от кого ждёт данные» ( ROLE↔ROLE) и приоритетная волна включения агентов. Действующий контракт ролей — ``.gigacode/rules/10-roles.md`` v2.1 (14 ролей); здесь исторический состав 12 агентов разработки.

---

## Сводная матрица зависимостей

| Агент | Ждёт от Архитектора | Ждёт от PM | Ждёт от Безопасности | Ждёт от Дизайнера | Ждёт от DB | Ждёт от AI |
|---|---:|---:|---:|---:|---:|---:|
| PM | ✦ | — | ✦ | — | — | — |
| Архитектор | — | ✦ | ✦ | — | — | ✦ |
| Безопасность | ✦ | — | — | — | ✦ | ✦ |
| Дизайнер | — | ✦ | — | — | — | — |
| Backend | ✦ | ✦ | ✦ | — | ✦ | ✦ |
| iOS | ✦ | — | — | ✦ | — | — |
| Android | ✦ | — | — | ✦ | — | — |
| DB | ✦ | — | — | — | — | ✦ |
| QA | ✦ | ✦ | — | — | — | — |
| AI | — | ✦ | ✦ | — | — | — |
| DevOps | ✦ | — | ✦ | — | ✦ | — |
| BusTester | — | ✦ | — | — | — | — |

✦ = ожидает входные данные

---

## Приоритетная реализация

### Sprint 1-2 (P0-агенты, ядро)
1. **Agent-PM** — orchestration backbone
2. **Agent-Architect** — API-контракты + data-модели
3. **Agent-AI** — промпты для диагностического агента

### Sprint 3-4 (P0-агенты, реализация)
4. **Agent-Security** — security requirements + review
5. **Agent-Backend** — API implementation
6. **Agent-QA** — test plans + API tests

### Sprint 5-6 (P0-агенты, UI + интеграция)
7. **Agent-Designer** — design system + MVP screens
8. **Agent-AI** — knowledge base + evaluation
9. **Agent-Backend** — billing integration

### Sprint 7-8 (P1-агенты, мобильные)
10. **Agent-Frontend-iOS** — iOS client
11. **Agent-Frontend-Android** — Android client
12. **Agent-DB** — migrations + vector DB

### Sprint 9-10 (P1-агенты, релиз)
13. **Agent-DevOps** — CI/CD + K8s deployment
14. **Agent-BusTester** — acceptance testing + gap analysis

---

## Итоги согласования (2026-09-28)

| Пункт | Решение |
|---|---|
| Состав команды (12 агентов) | ✅ Утверждено |
| Приоритеты P0/P1 | ✅ Оставлены как предложено |
| Quality Gate thresholds | ✅ Оставлены как предложено |
| Приоритезация спринтов (10 спринтов) | ✅ Утверждена, пересмотр после Sprint 10 |
| Системные промпты | ✅ Contract-level описание достаточно |

**Статус:** Все профили агентов команды согласованы.

---

*Документ будет обновляться по мере изменения требований или состава команды.*

