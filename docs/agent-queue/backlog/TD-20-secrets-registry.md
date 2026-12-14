---
id: TD-20
role: SRE-Engineer
sp: 2
priority: medium
depends_on: [G-36]
spec: n/a
status: backlog
block_reason: "повторная проверка механики после фикса скрипта"
claimed_by: "SRE-Engineer"
claimed_at: "2026-12-14 16:02"
run_id: "retest"
attempt: 1
---

# TD-20 — реестр секретов и доступов, регламент ротации, проверка секретов в CI

Закрывает системную причину B-BUG-56 и B-BUG-57: секреты оказывались в чате, в конфигурации и в архивных снапшотах, потому что не было единого реестра и контроля.

## Acceptance criteria

- [ ] `infrastructure/SECRETS-REGISTRY.md` populated: имя, владелец-роль, где значение, способ выпуска, срок ротации,linked задачи (без самих значений)
- [ ] Регламент ротации: 90 дней или по инциденту; инструкция — ссылка на `docs/why/mcp-gitverse.md` §Процедура ротации (RULE-7)
- [ ] В CI (`spec-validate` или отдельный шаг) добавлена проверка: новые файлы не содержат паттернов токенов/ключей
- [ ] Проверено, что значения не попадают ни в логи джоб, ни в `docs/agent-runs/`

## Ссылки

`B-BUG-56`, `B-BUG-57`, `docs/why/legacy-credentials.md`, `13-runtime.md` §13.8
