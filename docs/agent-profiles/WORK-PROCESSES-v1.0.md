> **Перенос (E1, Session 88, 2026-12-14).**
> **Источник:** `Fazy/2-Implementation/2.5-Design-Approval/WORK-PROCESSES-v1.0.md` — ниже следует verbatim-копия без правок содержания.
> **Роль в новой структуре:** Описание процессов (спринт-цикл, ceremony). Действующая норма цикла задачи — `.gigacode/rules/40-workflow.md`; длительность спринта в правилах не зафиксирована и пока берётся только отсюда (см. план §A.2, правка E3).
> **Статус:** live-копия источника остаётся на месте до этапа E7 (DaT) плана `.gigacode/plans/1797234206603-glowing-moon.plan.md`.

# Процессы работы команды — АвтоКулибин

**Дата:** 2026-10-19
**Версия:** 1.0
**Проект:** DTSNSSUM — AI-агент «Автоконсультант АвтоКулибин»

---

## 1. Sprint Process

### 1.1 Цикл спринта

```
Sprint Planning (День 1)
  → Sprint Execution (Дни 2-14)
    → Sprint Review (День 15)
      → Sprint Retrospective (День 16)
        → Sprint Planning (следующего спринта)
```

**Длительность спринта:** 2 недели

### 1.2 Daily Standup (опционально, при необходимости)

| Параметр | Значение |
|----------|----------|
| **Частота** | Ежедневно (если требуется) |
| **Длительность** | 15 минут |
| **Участники** | Вся команда |
| **Формат** | Что сделал? Что делаю? Блоки? |

### 1.3 Sprint Planning (День 1)

| Этап | Участник | Описание |
|------|----------|----------|
| **1.1** | Руководитель проекта | Представляет Sprint Backlog (из SberTrack) |
| **1.2** | Human PO | Утверждает Sprint Goal и Priority |
| **1.3** | Руководитель разработки | Оценивает технические задачи (SP) |
| **1.4** | QA Engineer | Определяет тестовые задачи |
| **1.5** | Вся команда | Согласование Sprint Capacity |
| **1.6** | Руководитель проекта | Фиксирует Sprint Backlog и Definition of Done |

### 1.4 Sprint Review (День 15)

| Этап | Участник | Описание |
|------|----------|----------|
| **2.1** | Руководитель разработки | Демо реализованных задач |
| **2.2** | QA Engineer | Показывает тест-отчёт (coverage, bugs) |
| **2.3** | Human PO | Утверждает/отклоняет результаты |
| **2.4** | Вся команда | Обсуждение feedback |

### 1.5 Sprint Retrospective (День 16)

| Этап | Участник | Описание |
|------|----------|----------|
| **3.1** | Руководитель проекта | Модерирует ретроспективу |
| **3.2** | Вся команда | Discuss: Что было хорошо? Что улучшить? |
| **3.3** | Руководитель проекта | Фиксирует Action Items |
| **3.4** | Human PO | Утверждает Action Items |

---

## 2. Code Review Process

### 2.1流程

```
Developer создаёт PR
  →
Code Review (Руководитель разработки + AI Agent)
  →
CI/CD Pipeline (lint, tests, security)
  →
Merge в main (если все проверки пройдены)
  →
Deploy to Dev (автоматически)
```

### 2.2 Code Review Checklist

| Категория | Критерий | Pass/Fail |
|-----------|----------|-----------|
| **Функциональность** | Реализует требования из SberTrack | ☐ |
| **Тесты** | Покрытие ≥ 80%, новые тесты для новой логики | ☐ |
| **Качество кода** | Coding Standards, читаемость, коммиты | ☐ |
| **Security** | Нет hardcoded secrets, input validation | ☐ |
| **Performance** | Нет O(n²), правильные индексы | ☐ |
| **Документация** | Комментарии, CHANGELOG обновлён | ☐ |
| **API Contract** | Соответствует OpenAPI spec | ☐ |

### 2.3 Time SLA

| Приоритет | Время ревью | Эскалация |
|-----------|-------------|-----------|
| **P0 (Critical)** | < 2 ч | → Human PO |
| **P1 (High)** | < 24 ч | → Руководитель проекта |
| **P2 (Medium)** | < 48 ч | → Следующий спринт |
| **P3 (Low)** | < 72 ч | → Следующий спринт |

---

## 3. Test Process

### 3.1 TDD (Test-Driven Development)

```
1. Написание тестов для новой функциональности
   →
2. Запуск тестов (fail, expected)
   →
3. Написание кода (pass, expected)
   →
4. Refactoring + Coverage Check
   →
5. Merge (если coverage ≥ 80%)
```

### 3.2 Тестовые типы

| Тип | Автор | Когда запускать | Coverage Target |
|-----|-------|-----------------|-----------------|
| **Unit Tests** | Developer | При каждом коммите | ≥ 80% |
| **Integration Tests** | QA Engineer | При каждом PR | ≥ 60% |
| **E2E Tests** | QA Engineer | Перед релизом | ≥ 50% |
| **Security Tests** | Security Officer | Перед релизом | 0 Critical |

### 3.3 CI/CD Pipeline

| Этап | Описание | Fail Condition |
|------|----------|----------------|
| **Lint** | ruff check, ruff format | Fail |
| **Unit Tests** | pytest --cov=src --cov-fail-under=80 | Fail |
| **SAST** | bandit -r src/ -f sarif | Fail на Critical/High |
| **Integration Tests** | pytest tests/integration/ | Fail |
| **Build** | docker build ./src/backend | Fail |
| **Deploy** | helm upgrade —install autokulibin | Fail |

---

## 4. Deployment Process

### 4.1 Pipeline

```
Merge to main
  →
GitHub Actions Pipeline
  →
Build & Push to GHCR
  →
Deploy to Dev (автоматически)
  →
Manual Approve → Deploy to IFT
  →
Manual Approve → Deploy to Prod (Canary → Full)
```

### 4.2 Deployment Gates

| Этап | Gate | Ответственный | Критерий |
|------|------|---------------|----------|
| **Dev** | ✅ Auto | GitHub Actions | Все проверки CI прошли |
| **IFT** | 🟡 Manual | Human PO | Green for 24h in Dev |
| **Prod** | 🟡 Manual | Human PO | Green for 7d in IFT |

### 4.3 Canary Deployment

| Stage | Traffic | Duration | Criteria |
|-------|---------|----------|----------|
| **Canary 10%** | 10% prod | 1 час | Error rate < 1%, latency p95 < 500ms |
| **Canary 50%** | 50% prod | 2 часа | Error rate < 0.5%, no crashes |
| **Full** | 100% prod | — | All metrics green |

---

## 5. Design Approval Process (Sprint 2.5)

### 5.1流程

```
Дизайн создан (AI Agent + Designer)
  →
Review (Human PO)
  →
Feedback (до 3 итераций)
  →
Final Approval (Human PO)
  →
Implementation (Developers)
```

### 5.2 Design Review Checklist

| Категория | Критерий |
|-----------|----------|
| **UX** | Соответствует User Flow из 14-User-Flows.md |
| **Accessibility** | Минимум 48dp touch targets |
| **Design Tokens** | Соответствует 12-Design-Tokens.md |
| **API Mapping** | Соответствует 01-API-Contract.yaml |
| **States** | Empty/Error/Loading states описаны |

### 5.3 SLA

| Этап | Время |
|------|-------|
| **Первый Review** | ≤ 24 ч после создания дизайна |
| **Feedback итерация** | ≤ 48 ч |
| **Final Approval** | ≤ 72 ч после последней итерации |

---

## 6. Data Model Change Process

### 6.1流程

```
Developer提出ствует изменения
  →
Code Review (Руководитель разработки)
  →
Data Model Impact Assessment
  →
Human PO Approval (если breaking change)
  →
Migration Creation (Alembic)
  →
Apply to Dev
  →
Backward Compatibility Check
  →
Apply to IFT/Prod (при релизе)
```

### 6.2 Breaking Change Checklist

| Категория | Вопрос |
|-----------|--------|
| **API** | Меняется ли API Contract (OpenAPI)? |
| **БД** | Меняется ли Data Model (новые таблицы/поля)? |
| **Клиент** | Нужно ли обновлять Mobile app? |
| **Миграция** | Есть ли downgrade path? |

**Если хотя бы один ответ «ДА» → эскалация на Human PO.**

---

## 7. Security Incident Process

### 7.1流程

```
Обнаружение инцидента
  →
P0 Escalation (Human PO + Руководитель проекта)
  →
Containment (изолировать проблему)
  →
Investigation (Security Officer)
  →
Remediation (fix + тестирование)
  →
Post-Mortem (документирование)
  →
Prevention (предотвращение в будущем)
```

### 7.2 SLA

| Уровень | Время реакции | Время решения |
|---------|---------------|---------------|
| **P0 (Критичный)** | < 1 ч | < 24 ч |
| **P1 (Высокий)** | < 4 ч | < 72 ч |
| **P2 (Средний)** | < 24 ч | < 1 неделя |
| **P3 (Низкий)** | < 72 ч | < 2 недели |

---

## 8. Risk Management Process

### 8.1 Risk Register

| Поле | Описание |
|------|----------|
| **Risk ID** | Уникальный идентификатор (RISK-001) |
| **Описание** | Что может пойти не так? |
| **Вероятность** | Низкая/Средняя/Высокая |
| **Impact** | Низкий/Средний/Высокий/Критический |
| **Mitigation** | Как предотвратить? |
| **Contingency** | Что делать если случилось? |
| **Owner** | Кто отвечает? |

### 8.2 Risk Review Process

| Этап | Частота | Участник |
|------|---------|----------|
| **Risk Identification** | При каждом Sprint Planning | Вся команда |
| **Risk Assessment** | При каждом Sprint Review | Human PO + Руководитель проекта |
| **Risk Mitigation** | Постоянно | Owner риска |
| **Risk Closure** | При решении | Owner риска |

---

## 9. AI Agent Management Process

### 9.1 Agent Coordination

| Агент | Роль | Trigger |
|-------|------|---------|
| **agent-pm** | Project Manager | Coordination, Sprint Planning |
| **agent-architect** | System Architect | Architecture Decisions |
| **agent-security** | Security Expert | Security Reviews |
| **agent-designer** | UX/UI Designer | Design Screens, Tokens |
| **agent-backend** | Backend Developer | Backend Implementation |
| **agent-mobile-ios** | iOS Developer | iOS Screens |
| **agent-mobile-android** | Android Developer | Android Screens |
| **agent-db** | Database Developer | Migrations, Schema |
| **agent-qa** | QA Engineer | Test Generation |
| **agent-ai** | AI/ML Engineer | GigaChat Integration |
| **agent-devops** | DevOps Engineer | CI/CD, Infrastructure |

### 9.2 AI Agent Review

| Этап | Описание |
|------|----------|
| **Task Assignment** | Human PO или Руководитель проекта назначает задачи AI agent |
| **AI Execution** | AI agent выполняет задачу |
| **Code Review** | Руководитель разработки проверяет результат |
| **Approval** | Human PO утверждает результат |
| **Documentation** | Результаты документируются |

### 9.3 Prompt Engineering Standards

| Категория | Правило |
|-----------|---------|
| **Clarity** | Чёткие инструкции, без двусмысленностей |
| **Context** | Указывать контекст (файл, спринт, задачу) |
| **Constraints** | Указывать ограничения (язык, формат, технологии) |
| **Validation** | AI должен валидировать результат перед возвратом |

---

## 10. Documentation Process

### 10.1 Documentation Types

| Тип | Описание | Автор | Где хранится |
|-----|----------|-------|--------------|
| **ARCH** | Architecture Decision Records | Architect | Fazy/1-Design/ |
| **API** | API Contract (OpenAPI) | Architect | Fazy/1-Design/ |
| **DATA** | Data Model Spec | Architect | Fazy/1-Design/ |
| **DESIGN** | Screen Specifications, Design Tokens | Designer | Fazy/1-Design/ |
| **SPRINT** | Sprint Backlog, Status | PM | Sprints.md |
| **CHECKPOINT** | Session Summary, Quality Scores | PM | CHECKPOINT.md |

### 10.2 Documentation Review Process

| Этап | Описание | Время |
|------|----------|-------|
| **Create** | Создание/обновление документа | Непосредственно |
| **Review** | Code Review (для кода) / Arch Review (для арх) | ≤ 48 ч |
| **Approve** | Human PO Approval (для критичных документов) | ≤ 72 ч |
| **Publish** | Обновление в репозитории | Непосредственно |

---

## 11. Release Process

### 11.1 Release Checklist

| Категория | Критерий | Ответственный |
|-----------|----------|---------------|
| **Code** | Все PR merged, Code Review пройдены | Руководитель разработки |
| **Tests** | Coverage ≥ 80%, All tests pass | QA Engineer |
| **Security** | 0 Critical, ≤ 2 High | Security Officer |
| **Docs** | CHANGELOG обновлён, API Docs актуальны | PM |
| **Infra** | Helm charts valid, Deployments green | DevOps |
| **Monitor** | Alerts configured, Dashboards ready | DevOps |

### 11.2 Release Steps

```
1. Create Release Branch (vX.Y.Z)
   →
2. Run Full Test Suite (Unit + Integration + E2E + Security)
   →
3. Build Docker Images & Push to GHCR
   →
4. Deploy to Dev (Canary 10%)
   →
5. Monitor for 1 hour
   →
6. Deploy to IFT (Full)
   →
7. Monitor for 24 hours
   →
8. Deploy to Prod (Canary 10%)
   →
9. Monitor for 1 hour
   →
10. Deploy to Prod (Full)
   →
11. Announce Release (Team + Stakeholders)
```

---

## 12. Post-Mortem Process

### 12.1 Когда проводить

- **P0 Incidents** (Data Breach, Production Down)
- **Missed Milestones** (Задержка релиза > 2 недель)
- **Major Bugs** (Critical bug в production)

### 12.2 Формат

| Этап | Описание |
|------|----------|
| **1. Context** | Что случилось? Когда? Где? |
| **2. Impact** | Кто пострадал? Что сломалось? |
| **3. Root Cause** | Почему произошло? |
| **4. Lessons Learned** | Что мы узнали? |
| **5. Action Items** | Что делаем чтобы предотвратить? |
| **6. Follow-Up** | Когда проверим выполнение? |

---

## 13. Communication Channels

| Канал | Использовать для | Частота |
|-------|-----------------|---------|
| **SberTrack** | Тикеты, задачи, статусы | Постоянно |
| **Email** | Официальные коммуникации, эскалации | По необходимости |
| **Telegram** | Быстрые вопросы, уведомления | Постоянно |
| **Code Review** | Технические обсуждения | При каждом PR |
| **Daily Standup** | Синхронизация команды | Ежедневно (опционально) |

---

**Следующий шаг:** Утвердить процессы работы с Human PO и приступить к реализации Sprint 2.1 remnant.

