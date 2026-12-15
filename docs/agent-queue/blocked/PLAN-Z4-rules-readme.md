---
id: PLAN-Z4
role: Process-Owner
sp: 3
priority: high
depends_on: [PLAN-Z3]
spec: n/a
status: blocked
block_reason: "правка `.gigacode/rules/**` — остановочная точка RULE-15.2 (команда PO на трек); ждать Z3"
attempt: 0
---

# PLAN-Z4 — правки нормы и входа (RULE-7, framework, binding, 50-testing, README)

## Acceptance criteria

- [ ] `00-project.md` RULE-7: добавлена строка «Хаб навигации | `NAVIGACIYA.md` | Process-Owner (90)»; исправлена висячая строка «Roadmap | `ROADMAP-18-MONTH.md`» → `Fazy/0-Analiz/04-Roadmap.md` + `Fazy/2-Implementation/ROADMAP-WEB-VERSION.md`; добавлена строка архива навигаторов; таблица не содержит дублей (RULE-7)
- [ ] `.gigacode/framework.md`: `NAVIGACIYA.md` и `scripts/audit-rules-pointers.ps1` переведены из «плановых носителей» в действующие; ярус `autokulibin-sdd/process` → **2.1.0** (новое правило/носитель = `x.(y+1).z`)
- [ ] `12-binding.md`: строки «Навигация и индексы» и «Гейт `nav-audit`» сверены с фактом (RULE-BIND-01/04), версия → 1.5.0 (снимок Z1) → финальная
- [ ] `50-testing.md`: в таблице §CI-гейты добавлена строка `nav-audit` (проверяет: целостность указателей и отсутствие дублей нормы; порог — 0 dangling в live; файл `scripts/audit-rules-pointers.ps1`). Пороги покрытия и DoD **не меняются** (L3-3 не задействован)
- [ ] `README.md`: Quick Links — хаб первой строкой; удалены блок «Current Sprint Summary (Session 76)», «Gaps Fixed 19/24 (79%)», «TD 11 SP Legacy + 29 SP Preventive» и висячая ссылка `PROJECT-CONTEXT.md.bak`; счётчики не дублируют чекпоинт (RULE-7/RULE-11)
- [ ] `pwsh -File scripts/audit-rules-pointers.ps1 -Dup` → `duplicate-carrier-rows = 0`

## Ссылки

план §C (Z4), §B.2, гейт 90.2 (`docs/why/unified-navigation-hub.md` = PLAN-Z5)
