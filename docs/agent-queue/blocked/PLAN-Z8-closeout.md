---
id: PLAN-Z8
role: Process-Owner
sp: 2
priority: low
depends_on: [PLAN-Z1, PLAN-Z2, PLAN-Z3, PLAN-Z4, PLAN-Z5, PLAN-Z6, PLAN-Z7]
spec: n/a
status: blocked
block_reason: "закрытие трека после Z6/Z7; финализация сессии — остановочная точка RULE-15.2"
attempt: 0
---

# PLAN-Z8 — закрытие трека SDD v2.1.0: реестры, ретро, чекпоинт

## Acceptance criteria

- [ ] DoD плана §A строки 1–7 подтверждены выводом проверок (хаб есть, `dangling(live)=0`, `duplicates=0`, навигаторы в архиве 3/3 sha256, гейт в CI с зондом, без регресса по `validate-spec-metadata` / `audit-rn-native-mentions` / `audit-agent-queue` / `verify-legacy-archive`)
- [ ] `20-scope.md`: G-38 → CLOSED, «Итого» пересчитана (37 gaps, 167 SP); `70-techdebt.md`: TD-22 → CLOSED, остаток пересчитан (12 записей = 27 SP)
- [ ] `30-planning.md` §Трек SDD v2.1.0: статусы зон ✅/с carry-over, закрытие ворот «Done → Retro»
- [ ] задачи `PLAN-Z1…Z7` перемещены в `docs/agent-queue/done/` с `result_commit` и `grade` (гейт 13.3/13.5)
- [ ] finding в `90-retrospective.md` (гейт 90.5: находка → носитель) + строка в `docs/archive/checkpoint-history.md` + буллит ≤2 строк в окне сессий `PROJECT-CHECKPOINT.md`
- [ ] финализация по RULE-3 §3.1: контентные коммиты → anchor → коммит чекпоинта → тег `session-{N}-final`; push — по команде PO

## Ссылки

план §A (DoD), §N, `90-retrospective.md` (гейты 90.4–90.6), RULE-3, RULE-11
