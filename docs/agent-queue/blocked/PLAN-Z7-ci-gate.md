---
id: PLAN-Z7
role: SRE-Engineer
sp: 2
priority: medium
depends_on: [PLAN-Z2, PLAN-Z5, G-36]
spec: n/a
status: blocked
block_reason: "нет self-hosted раннера (G-36 вводится проектом архитектуры G-39); до E5 пайплайны декларативны"
attempt: 0
---

# PLAN-Z7 — блокирующий CI-гейт `nav-audit`

Переносит контроль целостности индексов с локальной машины в пайплайн (RULE-5 Level 1, ADR-020).

## Acceptance criteria

- [ ] шаг `nav-audit` в `.gitverse/workflows/spec-validate.yaml`: `pwsh -File scripts/audit-rules-pointers.ps1 -FailOnLiveDangling -Baseline docs/archive/reorg-2026-12/pointers-baseline-2026-12.md`
- [ ] `open-spec.json` → `ci_integration.nav_audit` с `block_on_failure: true` (версия spec-яруса пересматривается, если меняется схема конфига)
- [ ] отчёт джобы в `docs/agent-runs/{YYYY-MM-DD}-spec-validate-{run}.md` (гейт 13.5) и строка в `logs/token-consumption.csv` с `source=CI-Agent` (M11, §13.7)
- [ ] зонд: коммит с заведомо битой ссылкой в live-носителе → job failure; откат зонда → job success
- [ ] SLA `spec-validate` ≤ 10 мин (§13.4); превышение 2 прогонов подряд ⇒ L2

## Ссылки

план §C (Z7), `50-testing.md` §CI-гейты, `13-runtime.md` §13.4–13.6, `docs/agent-queue/blocked/PLAN-Z2-pointer-validator.md`
