# Фаза 0: Анализ и планирование — АвтоКулибин (DTSNSSUM)

**Дата:** 2026-09-28  
**Agent:** PM  
**Версия документа:** 2.0 (mock-first strategy)  
**Статус:** ✅ Завершена — все Quality Gate пройдены  

---

## Артефакты фазы

| # | Файл | Описание | Статус |
|---|------|----------|--------|
| 0.1 | `01-Requirements-Traceability-Matrix.md` | BRD → Epic → User Story traceability, 45 stories | ✅ |
| 0.2 | `02-User-Stories-Backlog.md` | User stories с Gherkin AC, 45 stories | ✅ |
| 0.3 | `03-Sprint-Plan-and-RICE-v2.md` | RICE scoring, 7 спринтов, ~82 задач, 445 sp, **mock-first** | ✅ |
| 0.4 | `04-Roadmap-v2.md` | Тема 1 (MVP) → Тема 2 (Growth) → Post-MVP | ✅ |
| 0.5 | `05-Risk-Register-v2.md` | 31 risks, **0 Critical**, 6 High, 14 Medium, 8 Low | ✅ |
| 0.6 | `06-Resource-Allocation-v2.md` | Agent utilization, dependencies, **120K/мес до Sprint 6** | ✅ |
| 0.7 | `07-Quality-Gate-Definition.md` | 55 критериев QG across 6 phases | ✅ |

*Примечание: файлы v1 заменены на v2.*

---

## Sprint 0 Summary (готов к запуску)

**Timeline:** 2026-09-29 → 2026-10-12  
**Agents:** DevOps, DB, Backend, Designer  
**Tasks:** 12  
**Story Points:** 61

**Ключевые deliverables:**
- K8s cluster + Helm chart deployed
- CI/CD pipeline green
- PostgreSQL schema ready
- SMS auth flow works
- JWT auth implemented
- Design tokens spec ready

---

## Key Decisions

| # | Decision | Rationale |
|---|----------|-----------|
| 1 | MVP фокус: "Владелец с ЛК" | Г2 гипотеза — два сегмента делят ресурсы. Без ЛК → Sprint 5 (monetization) |
| 2 | Инфраструктура-first (Sprint 0) | Без K8s + CI/CD нет foundation для остальных спринтов |
| 3 | Auth-first (Sprint 1) | Без регистрации нет ЛК, без ЛК нет персонализации |
| 4 | AI → Parts → Tech Cards (последовательно) | Tech Card зависит от Diagnosis, Parts independent |
| 5 | **Mock-first (включено v2)** | Mock → production только при blocking-триггере (Sprint 6). Экономия ~500K/мес до Sprint 6 |
| 6 | pgvector на PostgreSQL (не отдельный vector DB) | Simplifies infra, cost-effective, pgvector mature |

---

## Open Items → escalate к Human

| # | Вопрос | Impact | Recommendation |
|---|--------|--------|---------------|
| 1 | ~~GigaChat prod endpoint deadline?~~ | ~~Critical~~ → **Low** | **Mock-first. Запросить когда станет blocking (Sprint 6).** |
| 2 | NSM targets? | High | Назначить с PO до Sprint 3 |
| 3 | Admin Panel scope? | Medium | MVP: read-only → Post-MVP |
| 4 | SMS Gateway provider? | High | Выбрать до Sprint 0 |
| 5 | Payment Gateway provider? | Medium | Выбрать до Sprint 4 |

---

## Mock-First Strategy Summary (NEW v2)

### Что изменилось

| Параметр | v1 | v2 |
|----------|----|----|
| GigaChat deadline | Sprint 3 | **Sprint 6** |
| Critical risks | 2 | **0** |
| Monthly cost (Sprint 0-5) | 620K RUB | **120K RUB** (экономия 80%) |
| AI accuracy валидация | При подключении GigaChat | **Eval framework с Sprint 2** |
| Anti-injection | Sprint 4 | **Sprint 3** (раньше, critical) |
| Total tasks | 78 | **82** (+4 mock-first) |
| Total SP | 420 | **445** |

### Триггеры подключения GigaChat (blocking detection)

1. **AI accuracy < порога** → eval framework (TASK-028) покажет
2. **Real latency > SLA (3s p95)** → TASK-059 benchmarks
3. **Real throughput не выдерживает** → TASK-059 load test
4. **Пользователи жалуются на качество** → App analytics
5. **Production readiness** → TASK-074-076 (Sprint 6)

### Fallback

Если GigaChat навсегда недоступен → mock в prod с уведомлением пользователей. App работает.

---

## Переход к Фазе 1

**Статус QG-0:** All 10 criteria passed ✅  
**Grade:** `excellent`  

**Next:** Architect starts API design + Data modeling + Security threat modeling + Designer screen specs.

**Handoff data:**
- Sprint backlog (12 tasks for Sprint 0)
- User stories backlog (45 stories, prioritized by RICE)
- Requirements Traceability Matrix
- Roadmap (7 sprints, mock-first)
- Risk Register (31 risks, 0 Critical)
- Resource Allocation Matrix
- Quality Gate definitions
