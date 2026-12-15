# Перенос корневых навигаторов в архив — трек SDD v2.1.0, зона Z6

**Дата:** 2026-12-15 (Session 89) · **Основание:** ADR-022, `docs/why/unified-navigation-hub.md`, план `.gigacode/plans/1797319661290-swift-lagoon.plan.md` §C (Z6)
**Команда PO:** выдана 2026-12-15 («выполняй Z6») — остановочная точка RULE-15.2 (перемещение live-файлов)
**Куда:** `docs/archive/legacy/navigators-2026-11/` · **Гейт полноты:** `pwsh -File scripts/verify-legacy-archive.ps1 -Navigators` → `навигаторы: 3/3 sha256 OK, live-копий нет`
**Откат:** `git revert <коммит Z6>` (возвращает файлы в корень; архивные строки `MANIFEST.csv` остаются историей)

Порядок соблюдён: сначала перенос ценности в `NAVIGACIYA.md` (зона Z3) и правки нормы (Z4/Z5), только затем вывод файлов из live.

## 1. `CROSS-REFERENCE.md` (v1.0, 2026-09-29)

| Раздел источника | Куда лёг | Комментарий |
|---|---|---|
| §1 Архитектура и Инфраструктура (тема → API/модель/состояния/интеграция/ADR) | `NAVIGACIYA.md` §4 «Тематические матрицы» | пути переведены на носитель нормы: `specs/api/01-API-Contract.yaml`, `specs/data-model/02…04` (ADR-017) |
| §2 Дизайн и UX (тема → handoff/токены/компоненты/флоу/экраны) | `NAVIGACIYA.md` §4 | колонка «Screen Specs» заменена на экран `specs/screens/{feature}/spec.md` + оверрайды `web/`, `ios/`, `android/` (ADR-014) |
| §3 Планирование и Управление | `NAVIGACIYA.md` §4 (служебный срез Traceability) + §5 (каталог `Fazy/0-Analiz/`) | живые файлы |
| §4 Безопасность (STRIDE, SEC-01…SEC-05) | **не переносится как матрица**: ссылки вели в отсутствующий `security-review-scans/`; в хабе — строки §5 «Юридический контур» и «Инфраструктура» | живые носители: `COMPLIANCE-AUDIT-152FZ.md`, `SECURITY-CLEANUP-REPORT-2026-11-26.md`, `PRIVACY-POLICY.md`, `DPA-TEMPLATE.md`, `05-Risk-Register.md`, ADR-003/009/011 |
| §5 Валидация и Тестирование (v13/QG-1.3/consensus) | `NAVIGACIYA.md` §4 (срез Quality Gates) | живые `Fazy/1-Design/11…18`, `Fazy/0-Analiz/07-Quality-Gate-Definition.md` |
| §6 Команда и Процессы (12 агентов, `Мультиагентная-команда/*`) | **не переносится**: легаси-состояние до ADR-014/ADR-021 | актуальная норма — `.gigacode/rules/10-roles.md` (14 ролей v2.2), профили `docs/agent-profiles/`, архив `docs/archive/legacy/multiagentnaya-komanda/` |
| §7 Миграции и Deployment | `NAVIGACIYA.md` §5 (строки «Инфраструктура», «Архитектура/дизайн») + §4 | `Fazy/1-Design/07-Backup-Strategy.md`, `08-DR-Plan.md`, `infrastructure/` |
| §8 Кросс-ссылки по темам (Auth / AI Diagnosis / Payments) | `NAVIGACIYA.md` §4 (те же темы в единой таблице) | |
| §9 Traceability Matrix Quick Lookup | `NAVIGACIYA.md` §4 (служебный срез) | ссылка на `Fazy/0-Analiz/01-Requirements-Traceability-Matrix.md` |
| §10 Quality Gate Traceability (10/7/91/82) | `NAVIGACIYA.md` §4 | |
| §11 Sprint Task Traceability (0–7 → CF-зависимости) | `NAVIGACIYA.md` §4 + ссылка на `Sprints.md` (§5) | исторический срез ранних спринтов |
| §12 Error Codes Reference | `NAVIGACIYA.md` §4 (служебный срез) | реестр-первоисточник помечен как архивный |

## 2. `PROJECT-INDEX.md` (v1.1, 2026-11-13)

| Раздел источника | Куда лёг | Комментарий |
|---|---|---|
| Branch Navigation (`track/development`, `DEV-CHECKPOINT.md`, `MKTG-CHECKPOINT.md`) | **не переносится**: ветки и чекпоинты не существуют, модель двух чекпоинтов противоречит RULE-11 | в хабе — §6 «Ветки и носители исполнения» по фактическому `git branch -a` |
| Quick Navigation / Governance & Rules | `NAVIGACIYA.md` §1, §2, §5 | пути актуализированы на `.gigacode/rules/*` |
| Requirements & Planning, Quality & Tracking, Technical Debt & Retrospectives, Release & Compliance | `NAVIGACIYA.md` §3 (частотность) + §5 (каталог) | 20+ корневых артефактов сверены с `git ls-files` |
| Phase Directories (`Fazy/0-Analiz`, `Fazy/1-Design`, `Fazy/2-Implementation`) | `NAVIGACIYA.md` §5 (строка «Архитектура/дизайн (детали)») и §9 («Что НЕ читать как норму») | исходный список был неполным (18 из 32 файлов `Fazy/1-Design/`) — в хабе указан факт и статус live-ref |
| Agent & Team Documentation | не переносится (легаси-пути) → `docs/archive/legacy/multiagentnaya-komanda/`, `docs/agent-profiles/` | ADR-021 |
| Specs & Tests | `NAVIGACIYA.md` §3 (MEDIUM) + §8 («чем проверяется») | счётчик «13 specs» не перенесён: факт — 36 спеков + 4 шаблона (`specs/INDEX.md`) |
| MKTG Track (quick access, фазы 3.0/3.1/3.2/3.6) | `NAVIGACIYA.md` §5 (строка «Маркетинг») | перенесены только существующие 7 файлов; 8 ссылок на deliverables и два несуществующих файла (`ESCALATION-MATRIX.md`, `TEAM-ARCHITECTURE.md`) не перенесены |
| **File Move Log (Session 68)** | `NAVIGACIYA.md` §7 (реестр переносов) | единственный реестр ноябрьских переносов — сохранён |
| Manual testing (`manual-testing/2026-11-13/`) | `NAVIGACIYA.md` §5 (LOW/каталог) | 4 отчёта существуют |

## 3. `PROJECT-CONTEXT-HUB.md` (v1.2, 2026-10-22)

| Раздел источника | Куда лёг | Комментарий |
|---|---|---|
| Уровень 1 HIGH / Уровень 2 MEDIUM / Уровень 3 LOW | `NAVIGACIYA.md` §3 | метод сохранён, пути актуализированы |
| «ПРАВИЛО АКТУАЛИЗАЦИИ КОНТЕКСТА (MANDATORY)» | **не переносится**: предписывало правку `CHECKPOINT.md` (файла нет) и правку README/Хаба на каждой саммаризации — конфликт RULE-11 и RULE-7 | порядок финализации — RULE-3 §3.1 / RULE-11, владелец Process-Owner (90) |
| Ролевой доступ и навигация (9 ролей) | `NAVIGACIYA.md` §3 (матрица «роль → куда смотреть») | расширено до 14 ролей v2.2 с указанием исполнителя (IDE / headless CI) |
| Архивирование и версионирование | не переносится | версионирование — `.gigacode/framework.md` (§Версионирование) и RULE-11 |
| «Как использовать» (5 шагов) | `NAVIGACIYA.md` §1 «Старт здесь» | |
| Указатели на `security-review-scans/`, `source-documents/`, `архив/`, `pipeline.yml`, `network-policies`, `gateways/`, `DESIGN-REVIEW-PROTOTYPE-v3.0.html` | не переносится (не существуют) | требования — в каталогах `Biznes-trebovaniya_*`, `Sistemnye-trebovaniya-*`, `Kontekst-Namereniya-*`, `*_Stranitsy.pdf`, `Izmeneniya-v2/v3-*`; инфраструктура — `infrastructure/ENVIRONMENTS.md`, `INTEGRATIONS.md`, `SECRETS-REGISTRY.md` |
| «Хранится в: `/Users/16699948/Documents/…`» | удалено | путь чужой macOS-машины, не относится к репозиторию |

## 4. Итог сверки

- Уникальная ценность трёх навигаторов размещена в `NAVIGACIYA.md` (§1–§9); ни один живой блок не потерян.
- Не перенесено сознательно: ложные счётчики («13 specs», «12 Agents»), несуществующие пути и ветки, правило правки несуществующего чекпоинта, путь чужой машины — всё это дефекты, а не содержательная ценность (фиксация: `docs/sessions/session-89.md` раздел 1, находки 1–5).
- После перемещения указатели в live-носителях переведены на `docs/archive/legacy/navigators-2026-11/…`; проверка целостности: `pwsh -File scripts/audit-rules-pointers.ps1 -Hub -Dup -FailOnLiveDangling` → `dangling=0`, `carrier-maps=1`.
