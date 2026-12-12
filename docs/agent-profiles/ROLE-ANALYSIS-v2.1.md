# ROLE-ANALYSIS v2.1 — Delta: переход мобильного трека на RN+Expo (ADR-014)

**Дата:** 2026-12-12 (Session 84)
**Предыдущая версия:** `ROLE-ANALYSIS-v2.0.md` (сохранена как история)
**Основание:** ADR-014, L3-6/L3-7/L3-8, процедура RULE-14
**Статус:** ✅ ACTIVE (v16.0 архитектуры)

---

## 1. Delta состава ролей и агентов

| Изменение | Сущность | Статус | Обоснование |
|-----------|----------|--------|-------------|
| Retired | AGENT-IOs-006 (Swift/SwiftUI) | Профиль сохранён как история | Единая RN-кодовая база |
| Retired | AGENT-ANDROID-007 (Kotlin/Compose) | Профиль сохранён как история | То же |
| Added | **RN-Frontend** (P0, зона 40) / **AGENT-RN-018** | Активация Sprint 24 | `AGENT-RN-018.md` |

Итог: функциональные роли **13 → 14**; агенты разработки **17 активных → 18 активных** (+2 retired); всего агентов **28**.

## 2. Обновлённый mapping (мобильный контур)

| Роль | Агент | Техстек | Зона |
|------|-------|---------|------|
| RN-Frontend | Agent-RN-Frontend (018) | RN 0.7x, TypeScript, Expo Managed, EAS, Jest/RNTL, Maestro | Единая кодовая база `src/mobile-rn` для iOS+Android |
| Release-Manager | Agent-Release-Manager (016) | EAS Submit, TestFlight/Play | Публикация RN-артефактов (ранее — Fastlane/Xcode; перенастройка в G-29/G-31) |
| Tester | Agent-QA (009) | Maestro (+ Playwright web) | E2E на RN↔backend стыках после G-32 |
| SRE-Engineer | Agent-SRE-Engineer (015) | cloud.ru, GitVerse CI, EAS интеграция | Инфраструктурный трек G-30…G-34 (ADR-015) |

## 3. Impact на процесс (покрытие закрываемых задач)

- **Конгруэнтность (§1.4.1)** — роль-налог снята: одна реализация вместо двух; платформенные различия — оверрайды `ios/`/`android/` (RULE-6 ред. ADR-014).
- **Cross-platform bug testing (§1.4.2)** — сохранена: Tester проверяет баг на обеих платформах рантайма RN.
- **Coverage-гейт (`50-testing.md`)** — порог ≥80% неизменен, инструмент Jest/RNTL (L3-7).
- **Риски покрытия:** узкие места нативных модулей вне реестра Expo → политика AGENT-RN-018 (пункт 5 промпта), эскалация L2 при необходимости кастом-модуля; EAS vendor lock → риск в `05-Risk-Register.md`.

## 4. Открытые вопросы по контрактам (на ретроспективе Sprint 24)

1. Нужно ли уточнение профиля Release-Manager (016) под EAS Submit вместо Fastlane — решить по факту G-31.
2. После стабилизации RN-трека — рассмотреть слияние профилей Web-Frontend/RN-Frontend при переходе web на React (вне скоупа, только по решению PO).

---

**Владелец:** Architect (00) + Process-Owner (90)
**Связанные файлы:** `10-roles.md` (v2.1), `docs/agent-profiles/AGENT-RN-018.md`, `ADR-INDEX.md` (ADR-014/015), `12-binding.md` (v1.1.0)
