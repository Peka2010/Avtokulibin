---
date: 2026-12-17
job: PLAN-G39
run_id: ""
role: Architect
task: G-39
commit: 47f59c2
grade: good
tokens_in: 0        # N/A: источник IDE заморожен (B-BUG-55, RULE-13); привязка задач — logs/session-task-registry.csv
tokens_out: 0
duration_min: 95
outcome: success    # успех: проект архитектуры утверждён PO, gap закрыт условно
skills: [cloudru-admin]
session: 91
---

# Отчёт: PLAN-G39 — проект архитектуры развёртывания (G-39)

Исполнитель: IDE-агент (GigaCode) в ролях Architect (00) + SRE-Engineer (45) + Process-Owner (90); решения — Human PO. Носитель результата: `infrastructure/DEPLOYMENT-ARCHITECTURE.md` (APPROVED).

## Ход

1. **Зона A (инструментальный контур cloud.ru)** — A1–A4 и A7a/A10 закрыты в Session 90; в Session 91 закрыты A5 (реестр навыков `skills/` + карточка `cloudru-admin` v1.0.0: SKILL/passport/tests), A6 (границы облака — `13-runtime.md` §13.8 п.6) и A9 (health-check БЯМ).
2. **Зона B** — RULE-16 (дешифровка идентификаторов, L3-16), закрыта в Session 90.
3. **Зона C** — шаг 0 (сверка видений PO с нормой) + интервью по вопросам 1–11; ответы PO зафиксированы как **L3-17** в `80-escalation.md`.
4. **Зона D** — закрытие: ADR-015 → Accepted условно, `G-39` → CLOSED (`20-scope.md`), `PLAN-G39` → `done/` этим отчётом и скриптом `queue-close.ps1`.

## Решения PO (извлечение)

| Тема | Решение |
|---|---|
| Структура | монорепо в `main`: `src/backend/`, `src/web/`, `src/mobile-rn/`, `deploy/`; CI-фильтры по путям (ADR-024) |
| Ветвление | `develop` → stage, `main` → prod; прод только по ручному одобрению |
| Платформа | Container Apps + managed PG16/pgvector + managed Redis + S3/CDN + Artifact Registry (ADR-025); VKS — опция роста |
| Топология | один проект cloud.ru («Антропыч») с логическим разделением `ak-<env>-*` |
| Доступы | дизайн A: БД без публичных адресов, наружу — только `api-<env>` и web через CDN; bastion для человека |
| Раннеры | облачные (`ubuntu-latest`) для тестов/линта/Kaniko; self-hosted (G-36) позже — доступ внутрь VPC |
| Секреты | только «Секреты и переменные» GitVerse; гейт `secret-scan`; значения не в репозитории |
| Артефакты и резерв | S3 как хранилище артефактов CI (G-41); `mirror-backup` в CI; бакет `antropych-mirror` создан PO 17.12, класс хранения «Однозонный» |
| Наблюдаемость | Prometheus/Grafana + Sentry; обязательный дашборд ошибок платёжных вебхуков |
| Откат | автоматический порог: деградация диагностики SSE > 30 с |
| Сроки | волна CI и миграция G-40 — Sprint 25 |

## Проверки

- `pwsh -File scripts/audit-rules-pointers.ps1 -Hub -Dup -FailOnLiveDangling -Baseline docs/archive/reorg-2026-12/pointers-baseline-2026-12.md` → dangling=0, hub=ok, carrier-maps=1;
- `pwsh -File scripts/audit-agent-queue.ps1` → violations=0;
- `pwsh -File scripts/validate-spec-metadata.ps1` → 36 файлов, 9×4, OK;
- `pwsh -File scripts/cloudru-fm-health.ps1` → exit 0 (генерация `GigaChat/GigaChat-4-708B-A41`, 2154 мс, `finish=stop`) → B-BUG-59 VERIFIED.

## Коммиты волны

`4b0cc61` (отсрочка A7b), `2a1195a` (A9 инструмент + вердикт), `fed4c80` (A5/A6), `3577e1f` (TD-19 указатели), `e2a1cf8`/`9bd2cff` (шаг 0 и L3-17), `db4ff9e` (реестры: G-40…G-42, ADR-024/025, гейты), `efbc7fd`, `890c7b6`, `d5aa4f7` (B-BUG-59 VERIFIED), `47f59c2` (ответы интервью, топология/доступы/бакет/мониторинг/откат).

## Передано в другие разрывы и условия закрытия

- **G-30** (dev-среда): машинная проверка приватного доступа Container Apps к подсетям managed PG/Redis — предусловие создания ресурсов; при непроходе — фолбэк §7.2 и пересмотр ADR-015 (новый L3-2).
- **G-33** (prod): объём наблюдаемости (Prometheus/Grafana + Sentry, дашборд ошибок вебхуков) и порог откатa SSE > 30 с.
- **G-40 / G-41** (Sprint 25): миграция в монорепо и S3-контур артефактов CI.
- **A7b** (по указанию PO — последним): прогон `scripts/mirror-sync.ps1 -ToS3` / `-Restore` в `antropych-mirror`.

## Findings (для ретро, гейт 90.5)

1. Предпосылка «три проекта cloud.ru» была перенесена из тезиса PO в документ без сверки с инвентарём — потребовался переспрос; класс «непроверенная предпосылка в носителе нормы» → фиксировать источники предпосылок ссылкой на фактический замер.
2. Ввод секрета через `Read-Host` без `-AsSecureString` (B-BUG-59) и падение `Set-Acl` из-за `SeSecurityPrivilege` — процедуры ввода секретов теперь идут только через `-WriteKey` со best-effort ACL.
3. Каталог `/models` БЯМ отдаётся без ключа → health-check первого наброса считал его подтверждением доступа; исправлено (проверка доступа = генерация).
