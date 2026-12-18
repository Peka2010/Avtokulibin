---
id: G-44
role: SRE-Engineer
sp: 3
priority: high
depends_on: []
spec: n/a
status: backlog
attempt: 0
---

# G-44 — DNS и TLS для купленных, но неподключённых доменов

Основание: указание Human PO 2026-12-17: «учти, что у меня куплены, но не подключены в cloud.ru домены `antropych.ru` и `antropych.online`»; факт: инвентарь 2026-12-16 — `dns list` пуст, зон DNS нет. Связано с **L3-18** (ADR-023: рабочее место тоже получает хост) и ADR-025 (редакция ADR-009 про сертификат платформы/CDN).

## Acceptance criteria

- [ ] Созданы DNS-зоны `antropych.ru` и `antropych.online` в cloud.ru (создание ресурса — по команде PO), записаны в `infrastructure/CLOUDRU-INVENTORY.md`
- [ ] Делегирование настроено у регистратора (NS cloud.ru) — **исполняет только PO**, доступ к кабинету регистратора — строка 15 `infrastructure/SECRETS-REGISTRY.md`; проверено `dig NS` извне
- [ ] Зафиксирована и применена схема имён: `api-dev|stage|prod.antropych.ru` (Container Apps), статика/CDN (web) на `antropych.ru`, второй домен — его назначение решает PO (лендинг/тесты), хост рабочего места `dev-ak.antropych.ru` (G-43)
- [ ] TLS-сертификаты выпущены и привязаны (платформа/CDN), HTTPS обязателен, HSTS включён (ADR-009 в редакции ADR-025)
- [ ] Платёжный callback SberPay привязан к `api-prod.antropych.ru`, sandbox-контур stage — к `api-stage.antropych.ru` (указание PO про webhook на публичный URL)
- [ ] Заведён календарь PO: срок продления доменов и сертификатов (значения доступов в реестр не вносятся)
- [ ] Обновлены `infrastructure/ENVIRONMENTS.md` (колонка доступов) и `infrastructure/INTEGRATIONS.md` (стык SberPay callback)

## Ссылки

`infrastructure/CLOUDRU-INVENTORY.md`, `infrastructure/ENVIRONMENTS.md`, `infrastructure/INTEGRATIONS.md`, `infrastructure/SECRETS-REGISTRY.md` (№15), `ADR-INDEX.md` (ADR-009, ADR-025), `20-scope.md` (G-32, G-33), `docs/agent-queue/backlog/G-43-remote-workstation.md`
