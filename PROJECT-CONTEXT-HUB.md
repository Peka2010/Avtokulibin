# 📚 Хаб Проектного Контекста — АвтоКулибин (DTSNSSUM)

> ⚠️ **Статус 2026-12-15 (ревизия индексации, трек SDD v2.1.0):** устаревший навигатор. «ПРАВИЛО АКТУАЛИЗАЦИИ» предписывает править `CHECKPOINT.md` — такого файла нет, действует RULE-11 (`PROJECT-CHECKPOINT.md`); пути `PROJECT-CONTEXT.md`, `Fazy/2-…/2.5-Design-Approval/ESCALATION-MATRIX-v1.0.md`, `ROLE-INSTRUCTIONS-v1.0.md`, `WORK-PROCESSES-v1.0.md`, `Мультиагентная-команда/`, каталоги `security-review-scans/`, `source-documents/`, `архив/`, файлы `pipeline.yml`, `network-policies`, `gateways/`, `DESIGN-REVIEW-PROTOTYPE-v3.0.html` отсутствуют (реальные носители — `docs/agent-profiles/`, `docs/archive/**`, `infrastructure/`, каталоги требований в корне). Метод частотности и ролевая матрица переносятся в `NAVIGACIYA.md` (зона Z3, 14 ролей v2.2), файл выводится из live зоной Z6.

**Дата создания:** 2026-10-19
**Дата ревизии:** 2026-10-22
**Версия:** 1.2
**Статус:** ✅ Актуализирован
**Цель:** Оптимизация работы специалистов команды за счёт структурирования артефактов по частоте использования

---

## ⚠️ ПРАВИЛО АКТУАЛИЗАЦИИ КОНТЕКСТА (MANDATORY)

**Каждый раз при запросе саммаризации сессии (подведения итогов сессии) ИИ-агент и Human PO обязаны:**

1. **Провести ревизию** всех артефактов контекста проекта (проверить статусы, актуальность путей, наличие новых файлов)
2. **Актуализировать** `CHECKPOINT.md`, `Sprints.md` и этот Хаб (переместить завершённые задачи/артефакты, обновить уровни частоты, при необходимости)
3. **Документировать** изменения в сессионном логе и обновить версию этого файла
4. **Зафиксировать** дату ревизии в заголовке документа

> *Этот процесс встроен в контекст проекта и активируется автоматически при каждом запросе на саммаризацию сессии. Нарушение правила ведёт к деградации контекста и потере оперативности команды.*

---

## 📊 Уровень 1: HIGH FREQUENCY (Ежедневно / В ходе сессии)

Файлы, к которым специалисты обращаются постоянно: статус спринта, что делать дальше, текущие блоки, команды и роли.

| Файл | Описание | Для кого |
|------|----------|----------|
| `CHECKPOINT.md` | Текущий статус сессии, что сделано, что дальше, метрики | Вся команда, PM |
| `Sprints.md` | Бэклог спринта, задачи, приоритеты, статусы | PM, Devs, QA |
| `PROJECT-CONTEXT-HUB.md` | Этот файл — навигатор по всем артефактам | Вся команда |
| `Fazy/2-Implementation/2.5-Design-Approval/ESCALATION-MATRIX-v1.0.md` | Кого эскалировать при проблемах, SLA, контуры | PM, Tech Lead, QA |
| `Fazy/2-Implementation/2.5-Design-Approval/ROLE-INSTRUCTIONS-v1.0.md` | Обязанности, KPI, компетенции каждого специалиста | Команда, HR/Onboarding |
| `Fazy/2-Implementation/2.5-Design-Approval/WORK-PROCESSES-v1.0.md` | Как работают спринты, код-ревью, деплой, тесты | Tech Lead, QA, Devs |

**Паттерн использования:** Открываются в начале каждой рабочей сессии или при возникновении вопроса «что делать дальше?» / «кто за это отвечает?» / «как принято делать?».

---

## 📊 Уровень 2: MEDIUM FREQUENCY (Еженедельно / При планировании спринта)

Файлы, нужные при планировании, архитектурных обсуждениях, дизайне и техническом ревью.

| Файл/Директория | Описание | Для кого |
|-----------------|----------|----------|
| `PROJECT-CONTEXT.md` | Общее видение, стек, статус архитектуры, открытые вопросы | PM, Architect, Tech Lead |
| `Fazy/1-Design/01-API-Contract.yaml` | OpenAPI 3.0 контракт (39 endpoints) | Backend, Mobile, QA, Architect |
| `Fazy/1-Design/02-Data-Model.md` | ERD, DDL, индексы, триггеры, миграции | Backend, DB Dev, Architect |
| `Fazy/1-Design/03-State-Machines.md` | 6 машин состояний, 46 переходов | Backend, Architect |
| `Fazy/1-Design/09-Designer-Handoff.md` | Спецификации экранов, компоненты, токены | Designer, Mobile, Backend |
| `Мультиагентная-команда/` | Роли агентов, протоколы взаимодействия, реестр кодов | PM, Architect, AI/ML |
| `infrastructure/` | Helm, CI/CD, K8s манифесты, NetworkPolicies | DevOps, Architect, Backend |

**Паттерн использования:** Открываются при старте спринта, при реализации новых фич, при код-ревью или дизайне.

---

## 📊 Уровень 3: LOW FREQUENCY (Ежемесячно / При релизах / Справочно)

Детальные спецификации, исторические документы, исходные требования, логи аудита. Нужны при глубоком анализе, миграциях, расследованиях или подготовке релиза.

| Файл/Директория | Описание | Для кого |
|-----------------|----------|----------|
| `Fazy/0-Analiz/` | Требования, User Stories, Roadmap, Risk Register, Resource Allocation | PM, Architect |
| `Fazy/1-Design/14-User-Flows.md` | PlantUML потоки пользователей | Designer, Product |
| `Fazy/1-Design/15-Screen-Specifications.md` | ASCII wireframes, API mapping | Designer, Mobile |
| `Fazy/1-Design/16-Empty-Error-Loading-States.md` | 19 состояний UI | Designer, QA |
| `security-review-scans/` | STRIDE, OWASP результаты, патчи | Security Officer |
| `source-documents/` | Исходные PDF/HTML ТЗ | PM, Architect |
| `src/backend/`, `src/mobile/` | Исходный код | Devs, QA |
| `Fazy/2-Implementation/2.5-Design-Approval/` | Прототипы v3.0, фидбэк-история, анализ v4.0 | Designer, PM |

**Паттерн использования:** Открываются при глубоком ревью архитектуры, подготовке к релизу, расследовании инцидентов или обучении новых членов команды.

---

## 👥 Ролевой доступ и навигация

| Роль | Уровень 1 | Уровень 2 | Уровень 3 | Ключевые артефакты |
|------|-----------|-----------|-----------|-------------------|
| **Human PO / Заказчик** | ✅ | ✅ | ✅ | `CHECKPOINT`, `Sprints`, `PROJECT-CONTEXT`, `ESCALATION-MATRIX`, `ROLE-INSTRUCTIONS` |
| **Руководитель проекта** | ✅ | ✅ | ⬜ | `CHECKPOINT`, `Sprints`, `WORK-PROCESSES`, `Мультиагентная-команда` |
| **Backend Developer** | ✅ | ✅ | ✅ | `API Contract`, `Data Model`, `State Machines`, `infrastructure`, `src/backend` |
| **Mobile Developer** | ✅ | ✅ | ✅ | `Designer Handoff`, `Screen Specs`, `Design Tokens`, `src/mobile` |
| **QA Engineer** | ✅ | ✅ | ✅ | `Sprints`, `API Contract`, `Empty/Error/Loading States`, `src/backend/tests` |
| **AI/ML Engineer** | ✅ | ✅ | ⬜ | `WORK-PROCESSES`, `04-Integration-Specs`, `gateways/` |
| **DevOps Engineer** | ✅ | ✅ | ✅ | `infrastructure`, `05-System-Architecture`, `pipeline.yml`, `network-policies` |
| **Кибербезопасность** | ✅ | ✅ | ✅ | `ESCALATION-MATRIX`, `security-review-scans`, `STRIDE`, `02-Data-Model` |

---

## 📦 Архивирование и версионирование

### Правила управления артефактами

| Тип изменения | Действие | Пример |
|---------------|----------|--------|
| **Завершённая задача/спринт** | Статус → `✅ COMPLETED`, перенос в раздел «Завершено» | `Sprints.md`, `CHECKPOINT.md` |
| **Обновлённая архитектура** | Создаётся новый ADR, старый помечается `[OBSOLETE]` | `Fazy/1-Design/` |
| **Обновлённый дизайн** | Версионирование файлов `v1.0 → v2.0 → v3.0` | `DESIGN-REVIEW-PROTOTYPE-v3.0.html` |
| **Новый процесс/правило** | Добавляется в `WORK-PROCESSES.md`, дублируется в Хаб | `Fazy/2-Implementation/2.5-Design-Approval/ESCALATION-MATRIX-v1.0.md` |
| **Устаревший документ** | Перемещается в `архив/` или помечается `⚠️ DEPRECATED` | `Fazy/1-Design/` (если заменён) |

### Версионирование
- Все файлы с историей версий хранят `**Версия:** X.Y` в шапке
- При изменении структуры контекста — обновляется `PROJECT-CONTEXT-HUB.md` (версия + дата)
- Саммаризация сессии всегда включает обновление версии Хаба

---

## 🚀 Как использовать

1. **Начало сессии:** Откройте `CHECKPOINT.md` → `Sprints.md` → `PROJECT-CONTEXT-HUB.md`
2. **Вопрос по архитектуре:** Перейдите в `Fazy/1-Design/` → выберите нужный спецификатор (API, Data, State)
3. **Вопрос по дизайну:** `Fazy/1-Design/09-Designer-Handoff.md` + `DESIGN-REVIEW-PROTOTYPE-v3.0.html`
4. **Проблема/блок:** Откройте `Fazy/2-Implementation/2.5-Design-Approval/ESCALATION-MATRIX-v1.0.md` → найдите уровень эскалации
5. **Набор команды / онбординг:** `Fazy/2-Implementation/2.5-Design-Approval/ROLE-INSTRUCTIONS-v1.0.md` + `PROJECT-CONTEXT-HUB.md`

---

**Следующая ревизия:** При следующей саммаризации сессии  
**Хранится в:** `/Users/16699948/Documents/Рабочая/Автокулибин/PROJECT-CONTEXT-HUB.md`
