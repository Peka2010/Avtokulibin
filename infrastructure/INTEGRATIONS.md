# INTEGRATIONS — матрица стыковки разнородных арендуемых ресурсов (ADR-015)

**Дата:** 2026-12-12 · **Автор:** SRE-Engineer (45) + Security
**Основание:** gap **G-34** (`20-scope.md`), Sprint 23–24. Реестр сред — `ENVIRONMENTS.md` (ссылка, RULE-7).

## Модель стыков

`Windows-машина ↔ GitVerse ↔ cloud.ru ↔ EAS ↔ сторы` + LLM-контур cloud.ru.

| # | Стык | Интеграция через | Кто подтверждает | Артефакт-подтверждение |
|---|------|------------------|-----------------|------------------------|
| I-1 | GitVerse CI → cloud.ru (registry/deploy) | Токен-авторизация cloud.ru в секретах CI; docker push + kubeconfig | SRE + Security | Job CI зелёный + деплой dev (критерий G-30/G-32) |
| I-2 | Windows ↔ стенды cloud.ru | VPN/SSH (модель доступа — решение SRE в G-30) | SRE | Рабочая сессия psql/redis-cli к dev |
| I-3 | Windows ↔ EAS | `eas-cli` (npm), `eas login`; проект-linked | Release-Manager | `eas build --profile development` успешно (AC G-31) |
| I-4 | EAS ↔ Google Play | Service account key (keystore в EAS credentials) | Release-Manager | `eas submit -p android` → closed track |
| I-5 | EAS ↔ App Store | App Store Connect API key + сертификаты в EAS | Release-Manager | `eas submit -p ios` → TestFlight internal |
| I-6 | cloud.ru LLM ↔ Backend | ADR-005 factory (смена провайдера GigaChat → cloud.ru LLM без изменения интерфейса) | Architect + Implementer | Интеграционный тест diagnosis через dev-стенд |
| I-7 | Секреты | Единое реестр-хранилище (выбор — ADR-015): rotation policy, доступ по ролям; **не в коде/PDF** (00-project, §Права) | Security | Аудит секретов перед stage (G-32) |
| I-8 | Windows ↔ панель управления cloud.ru (инвентарь/проектирование) | официальный CLI `evo` v1.9.2 (Evolution CMCP, Cloud.ru), профиль `agent`, ключ сервисного аккаунта `gigacode-service` (строка 12 SECRETS-REGISTRY); MCP-режим `evo mcp --read-only` — опция | SRE + Human PO (роли/отзыв) | `evo whoami`/`evo doctor` exit 0 (2026-12-16) + инвентарь `infrastructure/CLOUDRU-INVENTORY.md` |

## Правила

1. Каждый стык I-N закрывается артефактом-подтверждением до использования среды в работах спринта.
2. Секреты стыков живут только в хранилище I-7; в репозиторий коммитится только описание доступа (кто/как), не значения.
3. Срыв контракта cloud.ru → эскалация L3 (бюджет/сроки, `80-escalation.md`); блокирует G-30 → Sprint 23–24.

---

**Владелец:** SRE-Engineer (45)
**Связанные файлы:** `infrastructure/ENVIRONMENTS.md`, `05-Risk-Register.md` (R-36…R-40)
