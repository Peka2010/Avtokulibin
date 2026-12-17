# 50 — Testing: порог качества и регресс

**Дата создания:** 2026-12-11 (Session 2612111)
**Дата обновления:** 2026-12-17 (Session 91, L3-17 — в §CI-гейты добавлены `secret-scan`, `prod-approval`, `artifact-s3`; `nav-audit` больше не ждёт self-hosted раннер. **Пороги покрытия и DoD НЕ изменялись** — L3-3 не задействован) · 2026-12-15 (Session 89, зона Z4 трека SDD v2.1.0 — в таблицу §CI-гейты добавлен `nav-audit`; пороги покрытия и DoD НЕ изменялись — L3-3 не задействован) · 2026-12-14 (Session 88, E3 — добавлен раздел §CI-гейты; путь баг-трекера исправлен на действующий носитель. Пороги покрытия и DoD НЕ изменялись — L3-3 не задействован)
**Источник:** DEVELOPMENT-PROTOCOL.md (корень, §7 Testing Protocol) как базовый протокол; Quality Gate definitions (Fazy/0-Analiz/07-Quality-Gate-Definition.md, Fazy/1-Design/06-Quality-Gate-Validation.md, Fazy/1-Design/17-Quality-Gate-Validation-Designer.md) как детализация QG-критериев для тестирования.

---

## Порог качества

- **Минимальное покрытие:** ≥ 80% (Backend: pytest-cov; Mobile RN (iOS+Android): **Jest + @testing-library/react-native** (coverage-istanbul), порог прежний — ADR-014; Xcode Coverage/JaCoCo — легаси нативного стека, не применяются).
- **Tester меряет и пишет результат:** после каждого шага 4 (Тестирование) tester запускает coverage-отчёт, фиксирует результат в `60-defects.md` (для fail; исторический `BUG-TRACKER.md` — в `docs/archive/rules-pre-reorg/`) и в коммите указывает coverage %.
- **CI не принимает коммит reviewer ниже порога:** если coverage < 80% — CI gate FAIL, reviewer не мержит.

## Типы тестов

### Юнит-тесты на бизнес-логику (из 60-defects.md)
- Каждый дефект B-BUG-XXX → юнит-тест, проверяющий исправление.
- Бизнес-логика из 60-defects.md (root cause analysis, acceptance criteria) → тест-кейсы.

### Интеграционные тесты на стыках
- **Мобильное ↔ Веб ↔ Бэкенд:** каждый API-контракт (из 00-project.md) → интеграционный тест для RN-клиента (сборки iOS/Android) и Web.
- Конгруэнтные изменения (DEVELOPMENT-PROTOCOL.md §1.4.1, ред. ADR-014) → единая RN-реализация прогоняется на обеих платформах (эмулятор/устройство); E2E — **Maestro** (опция Detox), требует stage-среды (G-32).
- Cross-platform bug testing (§1.4.2) → баг, найденный в RN на iOS, проверяется на Android и наоборот (платформенные оверрайды).

## CI-гейты (что именно блокирует merge, SDD v2.0.0)

Реализация — пайплайны `.gitverse/workflows/` на self-hosted раннере cloud.ru (этап E5, G-36); декларация — `open-spec.json` `ci_integration` с `block_on_failure: true`. Пороги не меняются, меняется носитель проверки: контроль больше не держится на локальной машине (RULE-5, ADR-020).

| Гейт | Проверяет | Порог | Файл/инструмент |
|---|---|---|---|
| `spec-validate` | структура `specs/` 9×4, frontmatter, RN-семантика, openapi | 0 нарушений | `scripts/validate-spec-metadata.ps1`, openapi-валидатор |
| `code-guards` | изменения protected-файлов (RULE-5) без снапшота/обоснования | блок | job step в `backend.yaml`/`web.yaml`/`mobile-rn.yaml` |
| `coverage-backend` | pytest-cov | ≥ 80% | `backend.yaml` |
| `coverage-rn` | Jest + @testing-library/react-native | ≥ 80% | `mobile-rn.yaml` |
| `e2e` | Maestro/Playwright на стыках | pass (нужен stage-контур G-32) | `mobile-rn.yaml`, `web.yaml` |
| `native-audit` | отсутствие легаси-нативных упоминаний в live-артефактах | violations = 0 | `scripts/audit-rn-native-mentions.ps1` |
| `agent-report` | наличие отчёта джобы | файл создан | `docs/agent-runs/` (гейт 13.5) |
| `nav-audit` | целостность указателей и единство карты носителей (RULE-7): dangling в live = 0, `carrier-maps = 1`, хаб содержит обязательные разделы | 0 нарушений; без регресса к `docs/archive/reorg-2026-12/pointers-baseline-2026-12.md` | `scripts/audit-rules-pointers.ps1` (`-Hub -Dup -FailOnLiveDangling -Baseline …`); включение в `spec-validate` — зона Z7 (по L3-17 не ждёт self-hosted раннер: cloud-раннер + pwsh-образ) |
| `secret-scan` | отсутствие значений секретов в дифе и репозитории (gitleaks или эквивалент); `.env` вне индекса | 0 находок, блок merge | новый шаг в `spec-validate.yaml` (L3-17; CI-часть TD-20) |
| `prod-approval` | прод-деплой, миграции prod и `eas submit` — только после ручного одобрения | job не стартует без approve | `.gitverse/workflows/backend-deploy.yaml`, `.gitverse/workflows/release.yaml` (L3-17, остановочные точки RULE-15.2) |
| `artifact-s3` | артефакты джоб (coverage, junit, preview-APK) выгружены в S3 и доступны QA | URL артефакта в отчёте `docs/agent-runs/` | бакет из gap G-41, шаг в пайплайнах (GitVerse не даёт штатного хранения артефактов — решение PO 2026-12-17) |

## Что tester НЕ пишет

- **Дизайн-чеки:** дизайн-валидация (D-QG-1…D-QG-14 из Fazy/1-Design/17-Quality-Gate-Validation-Designer.md) — это зона Designer Agent, не Tester.
- **UI-пиксель-перфект:** проверка соответствия wireframes — Designer Agent (шаг 1 проектирования).
- **Security-аудит:** STRIDE, OWASP, 152-ФЗ — Security Agent (шаг 2 проектирования).

---

**Владелец:** QA Agent (Tester)
**Связанные файлы:** `00-project.md`, `13-runtime.md`, `40-workflow.md`, `60-defects.md`, DEVELOPMENT-PROTOCOL.md (§7), `ADR-INDEX.md` (ADR-014, ADR-018), `docs/why/react-native-mobile-stack.md`
