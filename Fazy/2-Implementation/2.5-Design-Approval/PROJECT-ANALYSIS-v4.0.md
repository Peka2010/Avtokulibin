# Project Analysis & Recalculated Plan — АвтоКулибин

**Дата:** 2026-10-19  
**Автор:** System Analysis Agent  
**Версия:** 4.0 (Full Recalculation v3.5 → v4.0)  
**Автор:** PM Agent (Human PO)  
**Контекст:** Частичная занятость (~5-8 ч/нед), AI-agent assist  

---

## 1. Анализ результатов работы

### 1.1 Что реализовано (код-бейз)

| Компонент | Статус | Файлы | Описание |
|-----------|--------|-------|----------|
| **Backend Core** | ✅ Готов | 4 файла | `app.py`, `config.py`, `database.py`, `exceptions.py` |
| **Backend Auth** | ✅ Готов | 4 файла | Auth router, models, service, session cleanup |
| **Backend SSE** | ✅ Готов | 1 файл | SSE streaming core |
| **Backend Crypto** | ✅ Готов | 1 файл | pgcrypto encryption |
| **Backend Gateways** | ✅ Готов | 4 файла | AI/SMS/Payment ABCs + Factory + Mock + GigaChat |
| **Backend Routers** | 🟡 Stub | 10 файлов | Auth ✅, Health ✅, Cars ⬜, Diagnosis ⬜, Parts ⬜, TechCards ⬜, Billing ⬜, Users ⬜ |
| **Backend Services** | 🟡 Stub | 2 файла | Auth ✅, Session Cleanup ✅ |
| **Backend Tests** | 🟡 Partial | 3 файла | Auth unit tests |
| **Backend Migrations** | ✅ Готов | 16 файлов | M000-M015 (extensions, tables, indexes, triggers, constraints, parts catalog) |
| **Mobile iOS** | 🟡 Foundation | 9 файлов | App, Design tokens, Navigation, TokenRefresher, APIClient |
| **Mobile Android** | 🟡 Foundation | 8 файлов | App, Design tokens, Navigation, TokenRefresher, APIClient |
| **Infrastructure** | ✅ Готов | 11 файлов | Helm chart, pipeline, network policies |
| **Design** | ✅ Готов | HTML + MD | Prototype v3.0, 17 экранов, 19 состояний, 30+ дизайн-токенов |

### 1.2 Статус спринтов

| Спринт | Статус | SP | Реализовано |
|--------|--------|-----|-------------|
| **Sprint 0** | ✅ COMPLETED | 89 | CI/CD, Helm, Vault, infra, M011/M012 |
| **Sprint 1** | ✅ COMPLETED | 155 | Auth, Mobile Foundation, Design Tokens |
| **Sprint 2.1** | 🟡 In Progress | ~12 | 3/8 задач (Report Designer, Tests, P2 fixes) |
| **Sprint 2.5** | ⬜ Pending | 56 | Design Approval + Data Attributes (MANDATORY GATE) |
| **Sprint 3** | ⬜ Pending | ~130 | Mobile Core Screens (25 экранов) |
| **Sprint 4** | ⬜ Pending | ~80 | Offline + Advanced AI + RAG |
| **Sprint 5** | ⬜ Pending | ~80 | QA + Security Hardening |
| **Sprint 6** | ⬜ Pending | ~60 | MVP Release |

### 1.3 Качество кода

| Метрика | Значение | Оценка |
|---------|----------|--------|
| **Backend source files** | 26 | 🟡 Много stub-роутеров |
| **Migrations** | 16 | ✅ Good (M000-M015) |
| **Tests** | 3 | 🔴 Только auth, coverage ~5% |
| **Mobile screens** | 0 | 🔴 Foundation only, 0 экранов |
| **API endpoints** | ~15 | 🟡 Auth (8) + Health (3), остальные stub |
| **Design prototypes** | 17 screens | ✅ Completed |

---

## 2. Анализ архитектуры

### 2.1 Что верно

| Компонент | Статус | Примечание |
|-----------|--------|------------|
| **API Contract (OpenAPI)** | ✅ Верно | 39 endpoints, SSE, ENUMs, all constraints |
| **Data Model** | ✅ Верно | 15 таблиц, pgcrypto/pgvector, triggers |
| **State Machines** | ✅ Верно | 6 машин, 46 transitions, DB enforcement |
| **System Architecture** | ✅ Верно | C4, K8s, HPA, PDB, Ingress TLS |
| **Network Policies** | ✅ Верно | Backend/PG/Redis/Report isolation |
| **CI/CD** | ✅ Верно | GitHub Actions, helm lint, trivy |

### 2.2 Что требует доработки

| Пробел | Приоритет | Описание | Impact |
|--------|-----------|----------|--------|
| **Report Designer** | 🔴 HIGH | FastAPI-сервис не реализован (только Helm templates) | DOCX генерация |
| **Diagnosis Router** | 🔴 HIGH | POST /diagnose — stub, mock-first OK, но нет SSE integration | Core feature |
| **Parts Router** | 🔴 HIGH | POST /parts/search — stub | Core feature |
| **TechCards Router** | 🟡 MEDIUM | Router stub, state machine trigger есть | Core feature |
| **Billing Router** | 🟡 MEDIUM | Gateway ABC + mock, но нет integration | Monetization |
| **Integration Tests** | 🟡 MEDIUM | Только auth unit tests | Quality risk |
| **Parts Catalog DB** | ✅ Готов | M015 создана, но router не реализован | Core feature |

### 2.3 Архитектурные решения

| Решение | Обоснование |
|---------|-------------|
| Mock-first AI | Экономит 80% бюджета до Sprint 6, seamless switch |
| pgvector (не отдельный vector DB) | Упрощает infra, cost-effective |
| pgcrypto для PII | 152-ФЗ compliance |
| Factory pattern | Clean mock → prod switch |
| DB-level state machines | CHECK constraints + triggers |

**Архитектурных изменений НЕ требуется.** Все решения актуальны.

---

## 3. Анализ команды

### 3.1 Текущий состав (12 агентов + 5 domain agents)

| # | Роль | Статус | Sprint |
|---|------|--------|--------|
| 1 | PM | ✅ Active | Coordination |
| 2 | Architect | ✅ Done | Sprint 0 |
| 3 | Security | ✅ Done | Sprint 0 |
| 4 | UX/UI Designer | ✅ Done | Phase 1 |
| 5 | Backend Dev | ✅ Done | Sprint 1 |
| 6 | iOS Dev | ✅ Done | Sprint 1 |
| 7 | Android Dev | ✅ Done | Sprint 1 |
| 8 | DB Dev | ✅ Done | Sprint 0 |
| 9 | QA Engineer | ⬜ Not started | Sprint 5 |
| 10 | AI/ML Engineer | ⬜ Not started | Sprint 2 |
| 11 | DevOps | ✅ Done | Sprint 0 |
| 12 | Business Tester | ⬜ Not started | Sprint 4 |

### 3.2 Пробелы в команде

| Недостаточно | Почему критично | Когда нужно |
|--------------|-----------------|-------------|
| **QA Engineer** | Покрытие тестами 5%, нет E2E, нет UI tests, нет perf tests | Sprint 2.1 (tests) → Sprint 5 (QA) |
| **AI/ML Engineer** | Diagnosis через GigaChat, evaluation framework, prompt engineering | Sprint 2.1 (SSE integration) → Sprint 4 |
| **DevOps Engineer** | CI/CD есть, но production deployment, monitoring, alerting не настроены | Sprint 6 (Release) |
| **Product Designer** | Дизайн v3.0 создан, но UX Research не проводился | Sprint 2.5 (Design Approval) |

### 3.3 Рекомендуемый состав

**Минимальный для MVP:**

| Роль | SP-эквивалент | Когда нужен | Заметки |
|------|---------------|-------------|---------|
| **Backend Developer** | 0.5 FTE | Sprint 2 → Sprint 3 | Самая большая нагрузка |
| **Mobile Developer (iOS + Android)** | 0.5 FTE | Sprint 3 | Двойная нагрузка, можно найти cross-platform |
| **QA Engineer** | 0.25 FTE | Sprint 2.1 → Sprint 5 | Начинает параллельно с backend |
| **AI/ML Engineer** | 0.1 FTE | Sprint 4 | GigaChat integration + evaluation |
| **DevOps Engineer** | 0.05 FTE | Sprint 5 → Sprint 6 | Production deploy + monitoring |

**Итого:** ~1.4 FTE (full-time equivalent) или **4 человека на part-time** (~5-8ч/нед каждый)

**Для вашего случая (1 человек + AI agent):**

| Роль | Кто делает | AI Agent может помочь |
|------|------------|----------------------|
| Backend | Human | ✅ Code review, tests, migrations |
| Mobile | Human | ✅ Code review, design tokens |
| QA | AI Agent | ✅ Test generation, coverage analysis |
| DevOps | AI Agent | ✅ Helm, pipeline, monitoring config |
| AI/ML | AI Agent | ✅ Prompt templates, evaluation framework |
| PM/Architect | AI Agent | ✅ ✅ Full support |

**Вывод:** С текущим AI-agent assist состав достаточен для MVP, но сроки увеличиваются в 5-6 раз (из-за part-time).

---

## 4. Пересчитанный план (относительные сроки)

### 4.1 Методология расчёта

| Параметр | Значение |
|----------|----------|
| **Остаточные SP** | ~340 (12 + 56 + 130 + 80 + 80 + 60) |
| **Емкость команды** | 5-8 ч/нед = ~0.125 FTE |
| **Бенчмарк** | 20 SP/нед = 1.0 FTE → при 0.125 FTE = 2.5 SP/нед |
| **Sprint-эквивалент** | 1 sprint = 8 недель при 1.0 FTE → 64 недель при 0.125 FTE |
| **Пересчёт** | Каждый sprint × 5 = ~10 недель при вашей занятости |

### 4.2 Пересчитанный план

| Фаза | Спринт | SP | Отн. недель | Отн. месяц | Описательный срок |
|------|--------|-----|-------------|------------|-------------------|
| **A** | Sprint 2.1 (remnant) | 12 | ~5 | ~1.5 мес | Gap Remediation |
| **B** | Sprint 2.5 (Design Gate) | 56 | ~22 | ~5.5 мес | Design Approval + Data Attributes |
| **C** | Sprint 3 (Mobile Core) | 130 | ~52 | ~13 мес | 25 экранов (iOS + Android) |
| **D** | Sprint 4 (Offline + AI) | 80 | ~32 | ~8 мес | Offline Cache + GigaChat Prod |
| **E** | Sprint 5 (QA + Security) | 80 | ~32 | ~8 мес | Tests, Security, Perf |
| **F** | Sprint 6 (MVP Release) | 60 | ~24 | ~6 мес | Deploy, Monitoring, App Store |
| **ИТОГО** | **6 фаз** | **~340** | **~165** | **~41 мес** | MVP Release |

### 4.3 Оптимизированный план (с опциями)

**Вариант 1: Solo Part-time (текущий)**
| Фаза | Недели | месяц |
|------|--------|-------|
| Sprint 2.1 + 2.5 (параллельно) | 27 | ~7 мес |
| Sprint 3 (Mobile Core) | 52 | ~13 мес |
| Sprint 4 + 5 (параллельно) | 64 | ~16 мес |
| Sprint 6 (Release) | 24 | ~6 мес |
| **Итого** | **~167** | **~42 мес** |

**Вариант 2: +1 Backend Dev (10ч/нед)**
| Фаза | Недели | месяц |
|------|--------|-------|
| Sprint 2.1 + 2.5 | 18 | ~4.5 мес |
| Sprint 3 (Mobile Core) | 40 | ~10 мес |
| Sprint 4 + 5 | 48 | ~12 мес |
| Sprint 6 | 24 | ~6 мес |
| **Итого** | **~130** | **~33 мес** |

**Вариант 3: +QA Engineer (5ч/нед) + AI/ML (3ч/нед)**
| Фаза | Недели | месяц |
|------|--------|-------|
| Sprint 2.1 + 2.5 | 14 | ~3.5 мес |
| Sprint 3 (Mobile Core) | 36 | ~9 мес |
| Sprint 4 + 5 | 40 | ~10 мес |
| Sprint 6 | 20 | ~5 мес |
| **Итого** | **~110** | **~28 мес** |

---

## 5. Рекомендации

### 5.1 Приоритеты

1. **Sprint 2.5 (Design Gate)** — обязательно, блокирует всё
2. **Sprint 2.1 (Report Designer + Tests)** — 12 SP, быстро завершается
3. **Sprint 3 (Mobile Core)** — самая большая фаза, начинать как можно раньше
4. **Sprint 4-5 (Offline + QA)** — можно частично параллелить

### 5.2 Риск-факторы

| Риск | Вероятность | Impact | Mitigation |
|------|-------------|--------|------------|
| Частичная занятость замедляет всё | 100% | Высокий | Оптимизация через AI agent |
| Отсутствие QA замедляет релиз | 80% | Высокий | AI тест-генерация |
| GigaChat API не готов | 30% | Средний | Mock-first strategy |
| Сложность mobile dev | 60% | Средний | Cross-platform фреймворк |
| Изменение требований | 50% | Средний | Agile, итеративный подход |

### 5.3 Что можно оптимизировать

| Оптимизация | Экономия | Описание |
|-------------|----------|----------|
| **Cross-platform (Flutter/React Native)** | ~30% времени | iOS + Android в одном коде |
| **No-code для Admin Panel** | ~5 SP | Read-only moderation |
| **Mock-first до MVP** | ~8 SP | Отложенная интеграция GigaChat |
| **AI code review** | ~20% времени | Автоматизация ревью |

---

## 6. План проекта — Вариант +2 (УТВЕРЖДЁН 2026-10-19)

### 6.1 Состав команды

| # | Роль | Емкость | Sprint | SP/нед | Заметки |
|---|------|---------|--------|--------|---------|
| 1 | **Human PO / Product Owner** | 5-8 ч/нед (0.15 FTE) | Coordination, Design Approval | 3.0 | Архитектура, продукт, дизайн |
| 2 | **Backend Developer** | 5-8 ч/нед (0.15 FTE) | Sprint 2 → Sprint 3 | 3.0 | Full stack backend |
| 3 | **QA Engineer** | 5-8 ч/нед (0.15 FTE) | Sprint 2.1 → Sprint 5 | 3.0 | Unit + Integration + E2E |

**Итого:** 3 человека × ~3 SP/нед = **~9 SP/нед**

### 6.2 Пересчитанный план

| Фаза | Спринт | SP | Отн. недель | Отн. месяц | Описательный срок |
|------|--------|-----|-------------|------------|-------------------|
| **A** | Sprint 2.1 (remnant) | 12 | ~1.5 | ~0.5 мес | Report Designer + Tests |
| **B** | Sprint 2.5 (Design Gate) | 56 | ~6 | ~1.5 мес | Design Approval + Data Attributes |
| **C** | Sprint 3 (Mobile Core) | 130 | ~14.5 | ~3.5 мес | 25 экранов (iOS + Android) |
| **D** | Sprint 4 (Offline + AI) | 80 | ~9 | ~2.2 мес | Offline Cache + GigaChat Prod |
| **E** | Sprint 5 (QA + Security) | 80 | ~9 | ~2.2 мес | Tests, Security, Perf |
| **F** | Sprint 6 (MVP Release) | 60 | ~6.5 | ~1.5 мес | Deploy, Monitoring, App Store |
| **ИТОГО** | **6 фаз** | **~340** | **~46.5** | **~11.5 мес** | MVP Release |

### 6.3 Параллелизация

| Фаза | Параллельные задачи |
|------|---------------------|
| **A+B (Смешанно)** | QA пишет тесты для backend, Backend делает Report Designer, PO утверждает дизайн |
| **B+C** | Mobile-разработка (25 экранов) параллельно с Data Attributes |
| **C+D** | QA пишет тесты для Mobile, Backend делает Offline Cache, PO подтверждает дизайн |
| **D+E** | QA делает E2E, Security review, Backend делает GigaChat Prod |
| **E+F** | QA делает финальное тестирование, Backend готовит релиз |

### 6.4 Критический путь

```
Sprint 0-1 (COMPLETED)
  → Sprint 2.5 (MANDATORY GATE)
    → Sprint 3 (Mobile Core) — longest phase, 130 SP
      → Sprint 4 (Offline + AI) — starts after Sprint 3 start
        → Sprint 5 (QA + Security) — overlaps with Sprint 4
          → Sprint 6 (MVP Release)
```

---

## 7. Рекомендации

### 7.1 Приоритеты

1. **Sprint 2.5 (Design Gate)** — обязательно, блокирует всё
2. **Sprint 2.1 (Report Designer + Tests)** — 12 SP, быстро завершается
3. **Sprint 3 (Mobile Core)** — самая большая фаза, начинать как можно раньше
4. **Sprint 4-5 (Offline + QA)** — можно частично параллелить

### 7.2 Риск-факторы

| Риск | Вероятность | Impact | Mitigation |
|------|-------------|--------|------------|
| QA не поспевает за разработкой | 70% | Высокий | QA начинает в Sprint 2.1 |
| Дизайн утверждается медленно | 50% | Средний | PO имеет доступ к AI agent |
| Backend перегружен | 60% | Средний | AI agent помогает с тестами |
| GigaChat API не готов | 30% | Средний | Mock-first strategy |
| Изменение требований | 50% | Средний | Agile, итеративный подход |

### 7.3 Что можно оптимизировать

| Оптимизация | Экономия | Описание |
|-------------|----------|----------|
| **Cross-platform (Flutter/React Native)** | ~30% времени | iOS + Android в одном коде |
| **No-code для Admin Panel** | ~5 SP | Read-only moderation |
| **Mock-first до MVP** | ~8 SP | Отложенная интеграция GigaChat |
| **AI code review** | ~20% времени | Автоматизация ревью |

---

**Следующий шаг:** Обсудить с Human PO выбор варианта команды и утверждение пересчитанного плана.

