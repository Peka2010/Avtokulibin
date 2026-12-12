# v16.0 Mobile Architecture Change — Official Approval Record

**Проект:** DTSNSSUM (АвтоКулибин)
**Изменение:** ADR-014 (React Native + Expo Managed + EAS), ADR-015 (гибридная инфраструктура cloud.ru/EAS/GitVerse) — Proposed
**Триггер:** L3-6 / L3-7 / L3-8 / L3-9 (`.gigacode/rules/80-escalation.md`, 2026-12-12)
**Раунд валидации:** `Fazy/1-Design/10-CrossFunctional-Validation.md` §11 (v16.0)
**Запись создана:** 2026-12-12 (Session 84). Исторический `APPROVAL-RECORD.md` (Sprint 2.5, v12-era) не изменяется.

---

## ✅ Решение Human PO

> **"ARCHITECTURE v16.0 MOBILE: APPROVED"**
>
> Дата: 2026-12-12 · Гейт 0.7 плана Session 84 закрыт (команда «утверждаю»)

---

## Gate Criteria — impact-обход

| # | Критерий | Статус |
|---|----------|--------|
| 1 | API-контракт и SSE-протокол (ADR-013) не изменены | ✅ PASS (V1 Architect) |
| 2 | UI-логика и замерыженные сценарии (RULE-4) не изменены; пере-согласование — только implementation-секции платформенных файлов | ✅ PASS (V2 Designer), блок specs — по команде 0.3 |
| 3 | Security posture: secure-store, deep link URI-schemes без изменений, EAS без ПДн, 152-ФЗ (cloud.ru) | ✅ PASS (V3 Security) |
| 4 | Качество: coverage ≥80% (порог не менялся), инструмент Jest+RNTL; E2E Maestro после G-32 | ✅ PASS с зависимостью (V4 Tester) |
| 5 | Сборочно-релизный контур (EAS/GitVerse/cloud.ru) и бюджет аренды | 🟡 PENDING гейт 0.8 (V5 SRE / L3-9) |
| 6 | Нагрузочный контур (k6/Locust) независим от смены клиента | ✅ PASS (V6 Performance) |

**GATE RESULT: ✅ APPROVED 2026-12-12 (критерий 5 — отдельный гейт 0.8: ADR-015/L3-9, не блокирует зоны 2–4)**

---

## Scope изменения (что валидировано)

- Платформы: iOS Swift/SwiftUI + Android Kotlin/Compose → **React Native + Expo (единая кодовая база `src/mobile-rn`)**
- `src/mobile` → архив (тег `mobile-native-final`), ветка не удаляется
- Спецификации: структура RULE-6 (4 файла/экран) сохранена, `ios/`/`android/` = оверрайды RN (why: `docs/why/spec-platform-files-rn.md`)
- Роли (RULE-14): AGENT-IOs-006 / AGENT-ANDROID-007 → Retired; RN-Frontend / AGENT-RN-018
- Тестирование (`50-testing.md`): инструменты измерения — Jest/RNTL + Maestro, порог прежний
- Скоуп: gaps G-26…G-34; RN-блок — Sprint 24, инфраструктурный трек — Sprint 23–25 (P10 Procurement)
- Архитектура: v15.2 → v16.0 (`07-Architecture-Change-Log-v16.0.md` — зона 5 плана)

---

## Next Step (после подписи PO)

**Зона 2 плана Session 84** — правила проекта: `00-project.md §Границы`, `10-roles.md v2.1` + `AGENT-RN-018`, `12-binding.md`, `20-scope.md` (G-26…G-34), `30-planning.md` (трек 23–25), `50-testing.md`.

---

**Document version:** 1.0
**Created:** 2026-12-12
**Approved by:** ✅ Human PO, 2026-12-12
**Status:** ✅ APPROVED (гейт 0.7 закрыт)
