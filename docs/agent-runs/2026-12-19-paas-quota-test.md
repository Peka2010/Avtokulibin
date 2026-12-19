---
date: 2026-12-19
job: paas-quota-test
run_id: "manual-paas-19-12"
role: SRE-Engineer
task: G-30 (проверка доступности PaaS), L3-19
commit: pending
grade: good
tokens_in: 0
tokens_out: 0
duration_min: 8
outcome: success
skills: [cloudru-admin]
---

# Тест доступности PaaS cloud.ru под текущим тарифом (19.12)

**Команда PO:** «Выполняй» (тестовое создание Container App + managed PG, откат = удаление; решение 18.12).

## Результаты (read-only + создание по команде PO)

| Проверка | Результат |
|---|---|
| `evo ca deploy ak-test-app --image nginx:alpine --dry-run` | план сформирован (0.1 vCPU / 256Mi, scale-to-zero) |
| `evo pg create ak-test-pg (1vCPU/2GB, PG16) --dry-run` | план сформирован (~2,47 ₽/час) |
| `evo pg create ak-test-pg … --yes` | **FAILED: `acquire_quota failed` (platform_code 13)** → managed PG блокирован квотой |
| `evo ca deploy … --yes` (nginx:alpine / docker.io / registry-1.docker.io) | **400 «Container image is invalid»** → CA принимает только образы Artifact Registry |
| `evo pg delete c414ee58-… --yes` | 500: кластер в FAILED удаляется только с force-флагом → консоль Cloud.ru / поддержка |

## Вывод

На текущем уровне подписки **PaaS недоступен**: квота на managed-сервисы не выделена (`acquire_quota failed`). Работают только **S3, БЯМ (LLM) и GitVerse CI**. Смена подписки отложена PO до **15.01.2027** (вендор отказал в квоте, внешний VPS отклонён).

## Действие за PO

Удалить FAILED-кластер `ak-test-pg` (id `c414ee58-6f86-4866-aa37-fa88331dacea`) в консоли Cloud.ru или через поддержку (биллинг не начисляется — кластер не создан).

**Напоминание:** при каждой сессии после 15.01.2027 вернуться к решению по подписке (PLAN-TRIGGER-03, `80-escalation.md` L3-19).
