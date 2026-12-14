---
id: G-37
role: SRE-Engineer
sp: 3
priority: high
depends_on: [G-36]
spec: n/a
status: backlog
attempt: 0
---

# G-37 — режим зеркала: скрипт mirror-sync + S3 вместо локального рабочего дерева

Реализация ADR-020. Требует команды PO на этап E6 (`untrack backups/`, `push --mirror`) — остановочная точка RULE-15.2 / L3-12.

## Acceptance criteria

- [ ] `scripts/mirror-sync.ps1` поддерживает: `-Mirror` (git clone --mirror / fetch), `-Bundle` (git bundle create + verify), `-ToS3` (загрузка снапшотов и bundle), `-Restore` (восстановление из бандла), `-DryRun`
- [ ] `backups/` убран из индекса (`git rm --cached`), `.gitignore` содержит `backups/`; история НЕ переписывается
- [ ] Снапшоты финализации (RULE-3 §3.1 шаг 3) пишутся в S3 и в локальное зеркало
- [ ] Проверено восстановление на чистой машине: `git clone` из зеркала + `git bundle verify` + `git fsck --full`
- [ ] Финализация сессии описана в新模式 в `90-retrospective.md` §Порядок финализации (пункт про зеркало уже добавлен E3)

## Ссылки

`ADR-020`, `13-runtime.md` §13.6 (гейт 13.6 для mirror-backup), `TD-21`, `docs/why/sdd-v2-boundaries.md`
