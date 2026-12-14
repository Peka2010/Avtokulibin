# docs/agent-queue — реестр задач агентов

Носитель очереди headless-агентов: `.gigacode/rules/13-runtime.md` §13.1, решение ADR-019.
Создан этапом **E5-подготовка** (2026-12-14). Реальный запуск джоб — после G-36 (self-hosted runner в cloud.ru) и гейта 0.8 (L3-9).

## Почему не GitVerse Issues

На SaaS gitverse.ru операция создания задачи отвечает **403** (Tasks 2.0 доступны только on-premise) — см. `docs/why/mcp-gitverse.md`. Очередь поэтому живёт в git: она трассируема, версионируема и видна любому агенту без внешних прав.

## Каталоги

| Каталог | Смысл |
|---|---|
| `backlog/` | готовые к исполнению задачи (заполняет **только Planner**, зона 30) |
| `claimed/` | занятия джобой; лок = коммит перемещения |
| `blocked/` | ждут зависимости или approvals (обязателен `block_reason`) |
| `done/` | закрытые (обязательны `result_commit` и `grade`) |

## Формат файла задачи

```yaml
---
id: G-36
role: SRE-Engineer
sp: 5
priority: high          # critical | high | medium | low
depends_on: [G-30]
spec: n/a               # путь к спеке либо n/a для инфраструктурных работ
status: backlog
attempt: 0
---

## Acceptance criteria
- [ ] …
```

## Команды

```
pwsh -File scripts/queue-claim.ps1  -Id G-36 -Role SRE-Engineer -Run <job_id>
pwsh -File scripts/queue-release.ps1 -Id G-36 -Reason "ждёт гейт 0.8 (L3-9)"
pwsh -File scripts/queue-close.ps1   -Id G-36 -Commit <sha> -Grade good -Run <job_id>
pwsh -File scripts/audit-agent-queue.ps1        # проверка целостности (гейты 13.2, 13.3, 13.5)
```

## Правила (из `13-runtime.md`)

1. Headless-агент **не создаёт** задач: всё вне плана — L3-1 (`20-scope.md`).
2. Claim без коммита-лока недействителен; конкурентная джоба отступает.
3. Закрытие возможно только при Grade `excellent`/`good` (гейт 13.3), иначе — `queue-release.ps1` с `block_reason`.
4. Каждая закрытая задача обязана иметь коммит-результат и отчёт в `docs/agent-runs/` (гейт 13.5).
5. Метрики автономности (M12–M14) считаются по содержимому `done/` (`13-runtime.md` §13.7).
