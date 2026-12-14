---
id: G-36
role: SRE-Engineer
sp: 5
priority: high
depends_on: [G-30]
spec: n/a
status: backlog
attempt: 0
---

# G-36 — self-hosted runner в cloud.ru

Зависит от гейта 0.8 (L3-9: бюджет cloud.ru). До подтверждения — задача остаётся в `blocked/` с `block_reason`.

## Acceptance criteria

- [ ] Runner зарегистрирован в GitVerse Actions, метка `[self-hosted, cloudru]` видна в списке раннеров
- [ ] Образ с git, pwsh 7, node 20, python 3.12; версии зафиксированы (пины)
- [ ] `spec-validate` проходит на runner из чистого clone `main`
- [ ] Пайплайны переключены с `ubuntu-latest` на метку раннера (коммит в `.gitverse/workflows/`)
- [ ] Проверено отсутствие выхода за пределы рабочего репозитория; логи джоб сохраняются как артефакты
- [ ] Запускать вручную: `pwsh -File scripts/audit-agent-queue.ps1` и `pwsh -File scripts/validate-spec-metadata.ps1 -SpecsRoot specs` — оба зелёные

## Ссылки

`ADR-018`, `ADR-015`, `13-runtime.md` §13.9, `infrastructure/ENVIRONMENTS.md`, `infrastructure/INTEGRATIONS.md`
