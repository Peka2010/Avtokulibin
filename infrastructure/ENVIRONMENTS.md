# ENVIRONMENTS — реестр сред и ресурсов (ADR-015)

**Дата:** 2026-12-12 · **Автор:** SRE-Engineer (45) + Architect (00)
**Статус:** ADR-015 Proposed. По решению PO 2026-12-15 (L3-9) бюджет фиксирует только PO — агент сумм не записывает; техническая часть вынесена в **проект архитектуры развёртывания** (`20-scope.md` G-39, задача `docs/agent-queue/claimed/PLAN-G39-infra-arch.md`). Эта карта — текущий срез «среда × стек» и основа того проекта; её разделы 1–3 остаются действительными.
**Основание:** `ADR-INDEX.md` (ADR-014/015), `20-scope.md` (G-30…G-34), `30-planning.md` §Sprint 23–25. Модель/детали — ссылки, не пересказ (RULE-7).

---

## 1. Матрица «среда × стек»

| Среда | Назначение | Стек / ресурсы | Владелец-роль | Gap | Доступ из Windows-машины |
|-------|-----------|----------------|---------------|:---:|--------------------------|
| **dev** (cloud.ru) | Backend-разработка, интеграционные тесты, TD-14 (токен-лог M8–M10) | PostgreSQL 16 + pgvector, Redis 7, S3 (cloud.ru), LLM cloud.ru (замена GigaChat) | SRE-Engineer (45) | G-30 | SSH/VPN + psql/redis-cli; backend-dev по `PLAN-TRIGGER-01/02` |
| **dev-API для RN** | Мобильная разработка ходит на dev-API бэкенда | RN dev-client / Expo Go | RN-Frontend (40) | G-26…G-28 | LAN/VPN к dev стенду |
| **stage/test** (cloud.ru) | E2E-контур, анонимизированные данные, нагрузочные прогоны | зеркало prod: PG+pgvector, Redis, S3; секреты — stage-контур | SRE (45) + Tester (50) | G-32 | CI-деплой из GitVerse + VPN для прогонов |
| **prod** (cloud.ru) | Промышленная эксплуатация (ПДн в РФ) | HA (ADR-006/008), TLS cert-manager (ADR-009), Prometheus/Grafana, бэкапы (`07-Backup-Strategy.md`), DR (`08-DR-Plan.md`) | SRE-Engineer (45) | G-33 | Только через CI/CD + jump host; прямого доступа нет |
| **CI/CD** (GitVerse) | Линт/тест/сборка backend + web, деплой dev→stage→prod | runners GitVerse CI → registry cloud.ru | SRE (45) | — | push в GitVerse |
| **Mobile build** (EAS) | Сборки/публикация iOS+Android (cloud macOS, Mac не требуется) | Expo EAS Build/Submit, credentials (keystore, APNs) | Release-Manager (45) | G-29/G-31 | `eas build`/`eas submit` CLI с Windows |
| **Локально** (Windows) | Dev-инструменты: RN dev-client, Android emulator, web SPA | Node LTS ≥20, JDK 17, Android Studio, Docker Desktop | RN-Frontend / Web-FE (40) | — | локально |

## 2. Каналы артефактов

| Компонент | Канал |
|-----------|-------|
| Backend / Web | GitVerse CI → сборка образа → registry cloud.ru → deploy (dev/stage/prod) |
| Mobile (RN) | GitVerse CI (линт/Jest) → **EAS cloud** (build/submit) → сторы (App Store / Google Play) |
| Миграции БД | Alembic в составе deploy-backend (dev/stage/prod) |
| Спеки/метрики | main-ветка GitVerse (RULE-7, `.gigacode/`) |

## 3. Комплаенс 152-ФЗ

- ПДн — **только контуры cloud.ru (РФ)**: dev/stage (анонимизированные)/prod.
- В EAS — только бинарники и конфиги **без данных пользователей**.
- Детали: `COMPLIANCE-AUDIT-152FZ.md` (ссылка, не пересказ).

## 4. Финансовый контур (гейт 0.8 / L3-9)

| Статья | Модель | Статус |
|--------|--------|--------|
| Проект cloud.ru (dev/stage/prod) | аренда, тариф по факту заказа | ⏳ ожидает PO |
| Expo EAS Build | подписка (тариф — решение PO) | ⏳ |
| Apple Developer | $99/год | ⏳ |
| Google Play Console | $25 разово | ⏳ |

Стыковка с фазой **P10 Procurement** (`PROJECT-MASTER-PLAN-v1.0.md`, `Fazy/0-Analiz/04-Roadmap.md`).

---

**Владелец:** SRE-Engineer (45)
**Связанные файлы:** `infrastructure/INTEGRATIONS.md`, `ENVIRONMENT-GUIDE.md`, `ADR-INDEX.md`, `70-techdebt.md` (TD-14)
