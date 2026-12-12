# Resource Allocation Matrix — АвтоКулибин (DTSNSSUM)

**Дата:** 2026-09-28  
**Версия:** 2.0 (mock-first strategy)

---

## Распределение агентов по спринтам

| Agent | Sprint 0 | Sprint 1 | Sprint 2 | Sprint 3 | Sprint 4 | Sprint 5 | Sprint 6 |
|-------|----------|----------|----------|----------|----------|----------|----------|
| **PM** | ● | ● | ● | ● | ● | ● | ● |
| **Architect** | ● | ● | ○ | ○ | ○ | - | ○ |
| **Security** | ○ | ○ | ○ | ○ | ○ | ● | ● |
| **Designer** | ● | ○ | ○ | ● | ○ | ○ | ○ |
| **Backend** | ● | ● | ● | ● | ○ | ● | ○ |
| **DB** | ● | ● | ● | ○ | ○ | - | ○ |
| **iOS** | - | ● | ● | ● | ● | ● | ○ |
| **Android** | - | ● | ● | ● | ● | ● | ○ |
| **DevOps** | ● | ○ | ○ | ○ | ○ | - | ● |
| **AI** | - | - | ● | ● | ● | ● | ● |
| **QA** | - | ● | ● | ● | ● | - | ● |
| **BusTester** | - | - | - | - | - | - | ● |

**Легенда:** ● = primary, ○ = secondary/support, - = not active

---

## Agent Utilization by Phase

| Phase | Active Agents | Key Dependencies |
|-------|--------------|------------------|
| Sprint 0 (Foundation) | DevOps, DB, Backend, Designer | PM provides sprint backlog |
| Sprint 1 (Auth + Users) | Backend, DB, iOS, Android, QA | Sprint 0 outputs |
| Sprint 2 (Diagnosis) | Backend, iOS, Android, AI, DB, QA | Sprint 1 outputs + Architect API contract |
| Sprint 3 (Parts + Cards) | Backend, iOS, Android, Designer, QA, AI | Sprint 2 diagnosis API |
| Sprint 4 (Offline + KB) | iOS, Android, Backend, AI, QA | Sprint 3 tech cards |
| Sprint 5 (Monetization) | Backend, iOS, Android, Security, AI | Sprint 4 + Billing design |
| Sprint 6 (Release) | All | All previous phases + GigaChat validation |

---

## External Dependencies (mock-first)

| Dependency | Owner | Status | Deadline | Blocker для |
|------------|-------|--------|----------|-------------|
| ~~GigaChat production endpoint~~ | ~~Network Team~~ | ~~⏳ Deferred~~ | **Sprint 6** | ~~AI~~ | **GigaChat validation (TASK-074)** |
| SMS Gateway credentials | Security | ⏳ Pending | Sprint 0 | Auth flow |
| Payment Gateway API docs | Finance Team | ⏳ Pending | Sprint 5 | Billing |
| Apple Developer Account | PM/PO | ⏳ Setup needed | Sprint 6 | iOS release |
| Google Play Developer Account | PM/PO | ⏳ Setup needed | Sprint 6 | Android release |
| K8s cluster access | Infra Team | ⏳ Pending | Sprint 0 | DevOps |
| SberTrack MCP integration | Platform Team | ⏳ Planned | Sprint 3+ | PM sync |

**Изменено 2026-09-28:** GigaChat production endpoint перенесён из Sprint 3 в Sprint 6. Разработка полностью на mock.

---

## Budget Estimate (mock-first)

| Item | Monthly Cost | Notes |
|------|-------------|-------|
| **GigaChat API (до Sprint 6: 0)** | **0 RUB** | **Mock используется. Экономия ~500K/мес до Sprint 6** |
| K8s cluster (3 nodes) | ~100K RUB | DevOps Agent profile |
| Vector DB (pgvector on PG) | Included in PG | DB Agent profile |
| SMS Gateway | ~20K RUB | Backend (SMS integration) |
| Payment Gateway fees | % per transaction | Billing Agent |
| App Store Developer Program | $99/year | Apple |
| Google Play Developer Account | $25 one-time | Google |
| **Total Monthly (Sprint 0-5, excl. payments)** | **~120K RUB** | **Было ~620K, экономия ~500K/мес** |
| **Total Monthly (Sprint 6+, excl. payments)** | **~620K RUB** | GigaChat API подключается |

### Cost Impact Summary

| Metric | Было | Стало | Изменение |
|--------|------|-------|-----------|
| Monthly cost (Sprint 0-5) | 620K RUB | 120K RUB | **-500K/мес (×5.2x экономия)** |
| Monthly cost (Sprint 6+) | 620K RUB | 620K RUB | 0 |
| Total MVP cost (7 спринтов ≈ 3.5 мес) | 2.17M RUB | 0.42M RUB + GigaChat | **-80% экономия до MVP** |
| GigaChat API start | Sprint 0 | Sprint 6 | Отложен на 6 спринтов |

---

## GigaChat Production: Connection Plan (Sprint 6)

> Запускается ТОЛЬКО когда real GigaChat станет blocking-фактором или при готовности к production.

### Checklist

| # | Шаг | Owner | Status |
|---|-----|-------|--------|
| 1 | Запросить internal endpoint у сетевой команды | DevOps | ⬜ |
| 2 | Протестировать доступ: `curl -v https://<endpoint>` | DevOps | ⬜ |
| 3 | Обновить `.env`: `GIGACHAT_INTERNAL_ENDPOINT` | DevOps | ⬜ |
| 4 | Обновить `clients/gigachat_client.py` | AI | ⬜ |
| 5 | Запустить test: `scripts/test_gigachat.py --test` | AI | ⬜ |
| 6 | Eval real vs mock (TASK-075) | AI | ⬜ |
| 7 | Fix gaps (TASK-076) | AI | ⬜ |
| 8 | Production deploy | DevOps | ⬜ |

### Fallback: если GigaChat недоступен к Sprint 6

| Сценарий | Действие |
|----------|----------|
| Mock ≈ Real (quality OK) | Production deploy с mock |
| Mock ≠ Real, но можно итерировать | Итерация промптов (1-2 спринта) |
| GigaChat навсегда недоступен | Mock в prod (с уведомлением пользователей) |

---

## Арендуемые ресурсы как статья ресурсной модели (ADR-015, 2026-12-12)

| Ресурс | Роль-владелец | Спринты | Тип затрат | Статус |
|--------|---------------|---------|-----------|--------|
| cloud.ru dev/stage/prod (PG+pgvector, Redis, S3, LLM) | SRE-Engineer (45) | 23–25 | OPEX, аренда | ⏳ гейт 0.8 (L3-9) |
| Expo EAS Build/Submit | Release-Manager (45) | 24+ | OPEX, подписка | ⏳ |
| Apple Developer (USD 99/год) / Google Play (USD 25 разово) | Release-Manager (45) | 24 | OPEX | ⏳ |
| GitVerse CI (repo + runners) | SRE (45) | текущие | уже используется | ✅ |

Реестр и стыки: `infrastructure/ENVIRONMENTS.md` / `INTEGRATIONS.md`. Сроки и бюджет — фаза P10 Procurement; превышение — L3 (бюджет/сроки).
