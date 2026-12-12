# Requirements Traceability Matrix — АвтоКулибин (DTSNSSUM)

**Дата:** 2026-12-12 (ред. V3: RN-миграция ADR-014)
**Версия:** 2.1 (RN overlay semantics; v2.0 — spec file links, G-17)
**Статус:** Active — все BRD → spec файлы связаны
**Аддендум V3 (изменения стека клиентов):** `Izmeneniya-v3-k-BT-…` / `Izmeneniya-v3-k-ST-…` (шифры требований не изменены)

---

## Методология

Каждый Requirement → User Story → Task → Test Case → Spec File.
Матрица обеспечивает полную прослеживаемость от бизнес-требований до спецификаций и тестов.

---

## BRD → Epic Map

| ID | Требование | Epic | Фаза | Приоритет | Статус | **Spec File** |
|----|-----------|------|------|-----------|--------|:-------------:|
| BRD-01 | AI-диагностика по текстовому описанию | EP-01: AI Diagnosis | Тема 1 | P0 | ⬜ | `specs/screens/diagnosis/spec.md` |
| BRD-02 | Подбор запасных частей и аналогов с артикулами | EP-02: Parts Catalog | Тема 1 | P0 | ⬜ | `specs/screens/parts/spec.md` |
| BRD-03 | Формирование технологической карты в DOCX | EP-03: Tech Cards | Тема 1 | P0 | ⬜ | `specs/screens/techcards/spec.md` |
| BRD-04 | Личный кабинет с историей ремонтов | EP-04: Personal Account | Тема 1 | P0 | ⬜ | `specs/screens/garage/spec.md`, `specs/screens/profile/spec.md` |
| BRD-05 | Авторизация: телефон+СМС / пароль / биометрия / сторонние | EP-05: Auth System | Тема 1 | P0 | ⬜ | `specs/screens/auth/spec.md` |
| BRD-06 | Накопление и классификация базы знаний | EP-06: Knowledge Base | Тема 1-2 | P1 | ⬜ | `specs/data-model/02-Data-Model.md` |
| BRD-07 | Монетизация для пользователей без ЛК | EP-07: Monetization | Тема 2 | P1 | ⬜ | `specs/screens/billing/spec.md` |
| BRD-08 | Оплата через сторонние платёжные сервисы | EP-07: Monetization | Тема 2 | P1 | ⬜ | `specs/screens/billing/spec.md` |
| BRD-09 | Централ. сервер в ЦОД для прав доступа, БД, биллинга | EP-08: Infrastructure | Тема 1 | P0 | ⬜ | `specs/data-model/04-Integration-Specs.md` |
| BRD-10 | Поддержка iOS и Android (смартфоны, планшеты) | EP-09: Mobile Apps | Тема 1 | P0 | ⬜ | `specs/screens/*/spec.md` (shared, RN-реализация) + `specs/screens/*/ios/spec.md`, `…/android/spec.md` — **платформенные оверрайды RN** (ADR-014) |
| BRD-11 | Сохранение подборок деталей для заказа в онлайн-магазинах | EP-10: Shop Integration | Тема 2 | P2 | ⬜ | `specs/screens/collections/spec.md` (Tech Debt) |
| BRD-12 | Админ-панель: управление правами, контентом | EP-11: Admin Panel | Тема 1-2 | P2 | ⬜ | `specs/data-model/02-Data-Model.md` |

---

## Epic → User Stories Map

### EP-01: AI Diagnosis

| US | Story | Epic | BRD | Sprint | Приоритет | **Spec File** |
|----|-------|------|-----|--------|-----------|:-------------:|
| US-01-01 | Как владелец авто, я хочу описать проблему текстом, чтобы получить диагностику | EP-01 | BRD-01 | Sprint 3 | P0 | `specs/screens/diagnosis/spec.md` |
| US-01-02 | Как владелец авто, я хочу получить список возможных причин с вероятностями | EP-01 | BRD-01 | Sprint 3 | P0 | `specs/screens/diagnosis/spec.md` |
| US-01-03 | Как владелец авто, я хочу получить уточняющие вопросы от AI, если информации недостаточно | EP-01 | BRD-01 | Sprint 3 | P1 | `specs/screens/diagnosis/spec.md` |
| US-01-04 | Как владелец авто, я хочу видеть уровень уверенности диагностики (confidence score) | EP-01 | BRD-01 | Sprint 4 | P1 | `specs/screens/diagnosis/spec.md` |
| US-01-05 | Как владелец авто, я хочу получить рекомендацию «обратиться в СТО» при confidence < 0.7 | EP-01 | BRD-01 | Sprint 4 | P1 | `specs/screens/diagnosis/spec.md` |
| US-01-06 | Как владелец авто, я хочу историю всех диагоназов по каждому автомобилю | EP-01 | BRD-04, BRD-10 | Sprint 4 | P0 | `specs/screens/diagnosis/spec.md` |

### EP-02: Parts Catalog

| US | Story | Epic | BRD | Sprint | Приоритет | **Spec File** |
|----|-------|------|-----|--------|-----------|:-------------:|
| US-02-01 | Как владелец авто, я хочу подобрать запчасти по марке/модели/году | EP-02 | BRD-02 | Sprint 5 | P0 | `specs/screens/parts/spec.md` |
| US-02-02 | Как владелец авто, я хочу получить оригинальные артикулы запчастей | EP-02 | BRD-02 | Sprint 5 | P0 | `specs/screens/parts/spec.md` |
| US-02-03 | Как владелец авто, я хочу получить аналоги запчастей с ценами | EP-02 | BRD-02 | Sprint 5 | P1 | `specs/screens/parts/spec.md` |
| US-02-04 | Как владелец авто, я хочу сохранить подборку запчастей в ЛК | EP-02 | BRD-02, BRD-10 | Sprint 5 | P0 | `specs/screens/collections/spec.md` |
| US-02-05 | Как владелец авто, я хочу перейти в онлайн-магазин из подборки | EP-02 | BRD-11 | Sprint 8 | P2 | `specs/screens/collections/spec.md` |

### EP-03: Tech Cards

| US | Story | Epic | BRD | Sprint | Приоритет |
|----|-------|------|-----|--------|-----------|
| US-03-01 | Как владелец авто, я хочу получить технологическую карту ремонта в DOCX | EP-03 | BRD-03 | Sprint 5 | P0 |
| US-03-02 | Как владелец авто, я хочу скачать техкарту на устройство | EP-03 | BRD-03 | Sprint 5 | P0 |
| US-03-03 | Как владелец авто, я хочу поделиться техкартой (email, мессенджер) | EP-03 | BRD-03 | Sprint 6 | P1 |
| US-03-04 | Как владелец авто, я хочу видеть историю всех техкарт | EP-03 | BRD-04 | Sprint 6 | P1 |

### EP-04: Personal Account

| US | Story | Epic | BRD | Sprint | Приоритет |
|----|-------|------|-----|--------|-----------|
| US-04-01 | Как пользователь, я хочу зарегистрироваться через телефон+СМС | EP-04 | BRD-04, BRD-05 | Sprint 2 | P0 |
| US-04-02 | Как пользователь, я хочу добавить автомобиль (марка, модель, год, VIN) | EP-04 | BRD-04 | Sprint 2 | P0 |
| US-04-03 | Как владелец ЛК, я хочу видеть список своих автомобилей | EP-04 | BRD-04 | Sprint 2 | P0 |
| US-04-04 | Как владелец ЛК, я хочу видеть историю ремонтов по каждому авто | EP-04 | BRD-04 | Sprint 3 | P0 |
| US-04-05 | Как владелец ЛК, я хочу авторизоваться через биометрию | EP-04 | BRD-05 | Sprint 3 | P1 |
| US-04-06 | Как владелец ЛК, я хочу авторизоваться через сторонние аккаунты (Google, Apple ID) | EP-04 | BRD-05 | Sprint 6 | P2 |

### EP-05: Auth System

| US | Story | Epic | BRD | Sprint | Приоритет |
|----|-------|------|-----|--------|-----------|
| US-05-01 | Как система, я хочу валидировать номер телефона по формату E.164 | EP-05 | BRD-05 | Sprint 1 | P0 |
| US-05-02 | Как система, я хочу отправлять СМС с кодом подтверждения | EP-05 | BRD-05 | Sprint 1 | P0 |
| US-05-03 | Как система, я хочу поддерживать пароли с политикой сложности | EP-05 | BRD-05 | Sprint 1 | P0 |
| US-05-04 | Как система, я хочу блокировать аккаунт после 5 неудачных попыток | EP-05 | BRD-05 | Sprint 1 | P0 |
| US-05-05 | Как система, я хочу поддерживать JWT токены с refresh mechanism | EP-05 | BRD-05 | Sprint 1 | P0 |

### EP-06: Knowledge Base

| US | Story | Epic | BRD | Sprint | Приоритет |
|----|-------|------|-----|--------|-----------|
| US-06-01 | Как AI-агент, я хочу искать кейсы в базе знаний по семантическому сходству | EP-06 | BRD-06 | Sprint 4 | P0 |
| US-06-02 | Как админ, я хочу добавлять новые кейсы в базу знаний | EP-06 | BRD-06 | Sprint 7 | P1 |
| US-06-03 | Как система, я хочу классифицировать кейсы по марке/модели/проблеме | EP-06 | BRD-06 | Sprint 7 | P1 |

### EP-07: Monetization

| US | Story | Epic | BRD | Sprint | Приоритет |
|----|-------|------|-----|--------|-----------|
| US-07-01 | Как пользователь без ЛК, я хочу оплатить диагностику через SBP/карту | EP-07 | BRD-07, BRD-08 | Sprint 8 | P1 |
| US-07-02 | Как система, я хочу выставить счёт пользователю без ЛК перед диагностикой | EP-07 | BRD-07 | Sprint 8 | P1 |
| US-07-03 | Как пользователь без ЛК, я хочу получить результат диагностики после оплаты | EP-07 | BRD-07 | Sprint 8 | P1 |
| US-07-04 | Как система, я хочу хранить транзакции платежей | EP-07 | BRD-08 | Sprint 8 | P1 |

### EP-08: Infrastructure

| US | Story | Epic | BRD | Sprint | Приоритет |
|----|-------|------|-----|--------|-----------|
| US-08-01 | Как DevOps, я хочу развернуть приложение в K8s через Helm | EP-08 | BRD-09 | Sprint 1 | P0 |
| US-08-02 | Как DevOps, яwant настроить CI/CD pipeline (lint → test → security → build → deploy) | EP-08 | BRD-09 | Sprint 1 | P0 |
| US-08-03 | Как DevOps, яwant настроить мониторинг (Prometheus + Grafana) | EP-08 | BRD-09 | Sprint 1 | P0 |
| US-08-04 | Как система, яwant хранить данные в PostgreSQL в ЦОД | EP-08 | BRD-09 | Sprint 2 | P0 |
| US-08-05 | Как AI-агент, яwant использовать pgvector для семантического поиска | EP-08 | BRD-06 | Sprint 4 | P0 |

### EP-09: Mobile Apps

> **Ред. V3 (ADR-014):** US-09-xx реализуются в единой RN-кодовой базе `src/mobile-rn` (Expo); ios/android-спеки = платформенные оверрайды RN-клиента. Шифры и формулировки stories не изменены. Подробности — `Izmeneniya-v3-k-BT-AI-agent-AvtoKulibin-DTSNSSUM.md`.

| US | Story | Epic | BRD | Sprint | Приоритет |
|----|-------|------|-----|--------|-----------|
| US-09-01 | Как пользователь iOS, яwant использовать AI-диагностику в приложении | EP-09 | BRD-10 | Sprint 6 | P0 |
| US-09-02 | Как пользователь Android, яwant использовать AI-диагностику в приложении | EP-09 | BRD-10 | Sprint 6 | P0 |
| US-09-03 | Как пользователь, яwant работать оффлайн с сохранением в Local DB | EP-09 | BRD-10 | Sprint 7 | P1 |
| US-09-04 | Как пользователь iOS, яwant авторизоваться через FaceID/TouchID | EP-09 | BRD-05 | Sprint 6 | P1 |
| US-09-05 | Как пользователь, яwant использовать приложение на планшете (responsive) | EP-09 | BRD-10 | Sprint 6 | P1 |

---

## Traceability Summary

| Metric | Value |
|--------|-------|
| BRD items | 12 |
| Epics | 11 |
| User Stories | 45 |
| Estimated Tasks (at 1.5x US) | ~67 |
| Max tasks per sprint (8h) | ~15 |
| Estimated Sprints (2 weeks) | 10 |

---

## Assumptions & Gaps

| # | Gap | Impact | Mitigation | Owner |
|---|-----|--------|-----------|-------|
| 1 | Empty metrics (NSM targets not set) | High | Assign targets with product owner | PM |
| 2 | SberTrack backlog export needed | Medium | Manual backlog population from BRD | PM |
| 3 | Hypothesis Г2 (prioritize с ЛК vs без ЛК) unresolved | High | Default: MVP фокус на "с ЛК", "без ЛК" → post-MVP | PM + PO |
| 4 | "Admin Panel" requirements unclear | Medium | Request clarification from product owner | PM |
| 5 | GigaChat production endpoint pending | High | Mock client for dev; parallel request to infra team | AI + DevOps |
| 6 | Competitor data minimal | Low | Supplement with market research | PM |
| 7 | Content Admin role access level TBD | Low | Default: read-only for knowledge base moderation | Security |
