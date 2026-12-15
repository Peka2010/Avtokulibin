# Session 89 — 2026-12-15

**Тема:** ревизия индексации и навигации по информации проекта → трек SDD v2.1.0; фиксация решений PO по открытому долгу.
**Ветка:** `main` · **Чекпоинт на входе:** v2.7 (Session 88 FINAL) · **Метрики:** SOURCE FROZEN (см. §4)

---

## 1. Аудит индексации и навигации (read-only)

Метод: `read_file` + `glob` + `git ls-files` / `git ls-tree -r <branch>` / `git branch -a` (без правок). Проверены все пути-кандидаты трёх корневых навигаторов и актуальных указателей.

| Носитель | Версия / дата | Вывод |
|---|---|---|
| `CROSS-REFERENCE.md` | v1.0, 2026-09-29 | единственный тематический индекс «тема → секции» живых `Fazy/1-Design/*` (32 файла) и `Fazy/0-Analiz/*` (9 путей) + Epic↔BRD↔US↔Sprint + QG (10/7/91/82) + Error codes; §6 ведёт в удалённый на E7 `Мультиагентная-команда/`; 0 ссылок на `specs/screens/*` (ADR-014/017); «12 Agents» против 14 ролей v2.2 |
| `PROJECT-INDEX.md` | v1.1, 2026-11-13 | каталог 20+ живых корневых артефактов и **File Move Log (Session 68)** больше нигде не собраны; ложные: ветка `track/development`, `DEV-CHECKPOINT.md`, `MKTG-CHECKPOINT.md`, `GIGACODE.md`, `BUG-TRACKER.md`, `TECHNICAL-DEBT-BACKLOG.md`, `TOKEN-LOGS.md`, `TOKEN-METRICS-HISTORY.md`, `Consensus-Fix-List-v13.md.bak`, `src/web/tests/README.md` (в трек-ветке путь `web/tests/README.md`), «13 specs, 5 categories», `MKTG/ESCALATION-MATRIX.md`, `MKTG/TEAM-ARCHITECTURE.md` и 8 ссылок на deliverables; 0 ссылок на `PROJECT-CHECKPOINT.md` |
| `PROJECT-CONTEXT-HUB.md` | v1.2, 2026-10-22 | ценность — метод частотности (HIGH/MEDIUM/LOW) и матрица «роль → уровень»; ложные пути: `CHECKPOINT.md`, `PROJECT-CONTEXT.md`, `ESCALATION-MATRIX-v1.0.md` в `Fazy/2-…`, `ROLE-INSTRUCTIONS`/`WORK-PROCESSES`, `security-review-scans/`, `source-documents/`, `архив/`, `pipeline.yml`, `network-policies`, `gateways/`, `DESIGN-REVIEW-PROTOTYPE-v3.0.html`; хвост с путём чужой macOS-машины; предписывает правку файла, противоречащую RULE-11 |

Находки сверх навигаторов:

1. Висячая строка **внутри нормы**: `00-project.md` RULE-7 «Roadmap | `ROADMAP-18-MONTH.md`» — файла нет ни в `main`, ни в трек-ветках; реальные носители `Fazy/0-Analiz/04-Roadmap.md`, `Fazy/2-Implementation/ROADMAP-WEB-VERSION.md`. В перечне TD-19 отсутствовала.
2. `README.md` (обновлён 2026-12-14) частично устарел: висячая `PROJECT-CONTEXT.md.bak`, блок «Current Sprint Summary (Session 76)», «Gaps Fixed 19/24 (79%)», «TD 11 SP Legacy + 29 SP Preventive».
3. Машинного контроля целостности индексов нет: `scripts/` — 14 скриптов, `audit-rules-pointers.ps1` отсутствует, хотя на него ссылаются `framework.md` §Проверка п.2 и `14-reglament.md` §14.5 (плановый носитель TD-19 / E9).
4. Плановые носители (не дефекты): `docs/agent-runs/`, `docs/escalations/`, `skills/`-реестр, `scripts/collect-usage.ps1` (TD-16).
5. Норма навигации дублируется в 6 носителях (3 навигатора + README + RULE-7 + framework.md) → нарушение RULE-7.

## 2. Трек SDD v2.1.0 (план и реестры)

План-график: `.gigacode/plans/1797319661290-swift-lagoon.plan.md` (зоны Z1–Z8, 19 SP: ядро Z1–Z5 = 13 SP → Sprint 26, хвост Z6–Z8 = 6 SP → Sprint 27; хаб `NAVIGACIYA.md`; валидатор `scripts/audit-rules-pointers.ps1` + CI-гейт `nav-audit`; перенос навигаторов в `docs/archive/legacy/navigators-2026-11/`).

Решения PO, зафиксированные в реестрах: один хаб + валидатор с CI-гейтом; навигаторы — сначала перенос ценности, затем архивирование; оформление одновременно как gap `G-38` и `TD-22`; приоритет — после закрытого долга.

Стыковка с TD-19: валидатор создаётся один раз в TD-22 (Z2), TD-19 сводится к правкам текстов по его отчёту (SP 2 → 1).

## 3. Решения PO по открытому долгу (исполнено в этой сессии)

| Пункт | Решение | Запись |
|---|---|---|
| B-BUG-57 | отзыв/ротация легаси-креденциалов подтверждена PO | `60-defects.md`: OPEN → **VERIFIED** (2026-12-15); `70-techdebt.md` TD-20 — снята зависимость; значения не извлекались |
| L3-9 (гейт 0.8) | бюджет фиксирует только PO, агент сумм не пишет; вместо него — совместный проект архитектуры развёртывания | `20-scope.md` — новый gap **G-39** (5 SP) + `docs/agent-queue/backlog/PLAN-G39-infra-arch.md`; `ADR-INDEX.md` ADR-015 остаётся Proposed; `infrastructure/ENVIRONMENTS.md` — статус |
| L3-10 | RN-блок остаётся в Sprint 24 (21 SP), хвост SDD (E5, E6, E8, E9 ≈ 16 SP) → Sprint 25–26 | `30-planning.md` — §Sprint 25–26 (carry-over) + строки §Трек SDD v2.0.0; `80-escalation.md` L3-10 |
| L3-12 | `untrack backups/` — команда **не выдана**; расписание `mirror-backup` отложено до G-36 | `20-scope.md` G-37, `70-techdebt.md` TD-21, `80-escalation.md` L3-12 |
| L3-14 (новая запись) | выдана команда на удаление `.worktrees/specs-rn` и ветки `checkpoint-78-small` (локально + origin) | см. §5 — исполнение заблокировано политикой клиента |
| B-BUG-55, G-31 | не подтверждены; по B-BUG-55 условие закрытия переопределено (см. раздел 6, L3-15) | статусы сохранены (RESOLVED / PENDING) |

Счётчики сверены скриптом: `git grep -c -E "^\| G-[0-9]+ \|"` → 37 строк gaps (14 CLOSED, 21 PENDING, 2 IN PROGRESS, 167 SP); `pwsh -File scripts/audit-agent-queue.ps1` → OK, 5 задач с Id.

Коммиты сессии: `74c7fce` (план трека + задача PLAN-G39), `817f72c` (записи решений PO в 20/30/60/70/80, ADR-INDEX, ENVIRONMENTS).

## 4. Метрики (RULE-13)

`scripts/parse-gigacode-to-csv.ps1` → **WARNING SOURCE FROZEN**: новейшая запись `usage_record.jsonl` — 2026-12-04, возраст 10,8 дня; CSV — 2 строки. `scripts/calculate-token-metrics.ps1` → M1 = 27 505 226, M2 = 13 752 613, M3 = N/A (tagged tokens 0), M4: Process-Owner = 25 881 973 токенов, M6 = 13 752 613 (unique tasks 0 — ID в сообщениях коммитов рабочей волны не размечены), M7 = 611 185,74, C1 = 178 783,97 ₽. Токены S89 = **N/A (data loss)**; `logs/token-consumption.csv` не изменился → коммита `chore(metrics)` нет by design.

## 5. Остановочные точки (L3-14): исполнено Human PO вручную

Сверка перед удалением выполнена и подтверждает безопасность: `git branch --merged main` → `checkpoint-78-small` слита в `main`; `git tag --contains 0491f64` → 11 тегов (`pre-sdd-v2`, `session-81…88-final`, `session-83-checkpoint-v1.7`, `sprint-21-complete`); `git ls-remote origin checkpoint-78-small` → `0491f64acc1b4457c240257500f405ef8fed6296`; `git status --short` в `.worktrees/specs-rn` → пусто.

Команды `git worktree remove .worktrees/specs-rn` и `git branch -D checkpoint-78-small` **были отклонены политикой безопасности клиента GigaCode** (агентская консоль), как и их комбинации. Выполнено PO в терминале 2026-12-15, фактический вывод:

```
git worktree remove .worktrees/specs-rn
git branch -D checkpoint-78-small
git push origin --delete checkpoint-78-small
```

Ветка `specs` (снапшот с тегами) не удалялась.

**Результат и запись в носители:** `git worktree list` → только `C:/Users/user/Avtokulibin [main]`; `git branch --list checkpoint-78-small` → пусто; `git ls-remote origin | Select-String checkpoint-78` → пусто. Факт внесён: `PROJECT-CHECKPOINT.md` **v2.8** (строка L3-14, §Трековые ветки, §Рабочее дерево, anchor `5dfb4ff`, окно сессий 85–89), `80-escalation.md` L3-14 → «исполнено», `docs/archive/checkpoint-history.md` (Session 89, п.7). Откат: `git branch checkpoint-78-small 0491f64` + `git worktree add .worktrees/specs-rn specs`.

## 6. B-BUG-55: проверка источника CLI и переопределение условия (L3-15)

Запрос PO — «что значит ждать первую CLI-сессию». Условие было зафиксировано в `60-defects.md` («строка появится при первом закрытом окне CLI-сессии») и в `docs/why/metrics-pipeline-2026-12.md` §Проверка. Проверка выполнимости (только метаданные, содержимое `~/.gigacode/*` не читалось, значения не извлекались):

| Проверка | Результат |
|---|---|
| `Get-Command gigacode*` | пусто — CLI не представлен в PATH (альтернативные имена тоже) |
| `C:\Users\user\.gigacode\usage_record.jsonl` | существует, 2510 байт, `LastWriteTime = 04.12.2026 15:05:35` — совпадает с выводом парсера («новейшая запись 2026-12-04») |
| `C:\Users\user\.gigacode\.install-dir` | датирован 02.12.2026 — CLI ставился, но с 04.12 не запускался |
| `logs/` | есть `token-consumption.csv` (2 строки), `session-task-*.csv`, `pricing.csv`; **нет** `scripts/collect-usage.ps1` и каталога `logs/sources/` (TD-16 не начат) |

**Решение Human PO:** CLI не используется → B-BUG-55 закрывается **не** по живой строке jsonl, а по исполнению **TD-16** (слой адаптеров: CLI = exact, GIGAIDE = approx, manual = billing; раздельные M1-exact / M1-approx; SOURCE FROZEN по каждому источнику). Зафиксировано: `60-defects.md` (Статус + новое «Проверка закрытия»), `70-techdebt.md` TD-16 (приоритет повышен, спринт 23–24), `docs/why/metrics-pipeline-2026-12.md` §Изменение условия закрытия (гейт 90.2), `80-escalation.md` **L3-15**. Пороги `50-testing.md` и DoD не менялись — L3-3 не задействован.

---

## 7. Открытое к следующему входу

- **Z1 ✅** (`8661db5`, `e78a487`, `5dfb4ff`): трек в `30-planning.md` (§Трек SDD v2.1.0), `PROJECT-MASTER-PLAN-v1.0.md` (E-6 + Sprint 26 + правило 4 в §5), `20-scope.md` G-38/G-39 + пересчёт «Итого» (38 / 186 SP), `70-techdebt.md` TD-22 + TD-19→1 SP, `12-binding.md` v1.5.0, `README.md`, `13-runtime.md` §13.1 (префикс `PLAN-Z`), 8 файлов очереди.
- **Z2 ✅** (`b05a2e1`, `58ffbf8`): `scripts/audit-rules-pointers.ps1` (категории ok/planned/track/moved/shortref/external/dangling; флаги `-Hub`, `-Dup`, `-Baseline`, `-FailOnLiveDangling`), smoke-зонд дал exit 2 на битой ссылке, baseline `docs/archive/reorg-2026-12/pointers-baseline-2026-12.md` (dangling=3).
- **Z3 ✅** (`449b97c`, `dcf1b19`): создан хаб `NAVIGACIYA.md` (9 разделов, перенос ценности трёх навигаторов, матрица на 14 ролей, тематические матрицы переведены на `specs/`); прогон: `hub=ok`, `carrier-maps=1`, `ok=441 planned=71 moved=31 shortref=70 dangling=3`.
- **B-BUG-58 (новый, P2)**: после удаления worktree (L3-14) `scripts/validate-spec-metadata.ps1` и `scripts/convert-specs-to-rn-overlay.ps1` падали на просроченном default `-SpecsRoot …\.worktrees\specs-rn\specs`; исправлено на `specs` в `main` (ADR-017), проверка: 36 файлов / 9×4 → OK.
- **Z4 ✅** (`b9505cc`): RULE-7 пополнилась хабом и контролем, закрыт висячий Roadmap, «Архитектура» переведена на `specs/api/`; `framework.md` → ярус **process 2.1.0**; `50-testing.md` → гейт `nav-audit`; `README.md` освобождён от дублей состояния (RULE-7/RULE-11); гейт `-Hub -Dup -FailOnLiveDangling -Baseline` → **dangling=0, hub=ok, carrier-maps=1, exit 0**.
- **Z5 ✅** (Session 89): `docs/why/unified-navigation-hub.md` (проблема/решение/отклонённое/цена и откат) + **ADR-022** в `ADR-INDEX.md`; попутно устранено собственное противоречие индекса (шаг «создать файл ADR-NNN…» против конвенции «только секция в индексе»), счётчики: Document version 1.3, Total ADRs 22.
- Прецедент работы гейта: формулировка ADR-022 сама создала висячий указатель (упоминание несуществующего корневого чекпоинта) — `-FailOnLiveDangling` поймал его на том же прогоне, текст переформулирован, dangling снова 0.
- **Z6 ✅** (команда PO «выполняй Z6», 2026-12-15): навигаторы выведены из live — `git mv` в `docs/archive/legacy/navigators-2026-11/`; потабличная сверка переноса в `docs/archive/reorg-2026-12/navigators-move.md`; `docs/archive/legacy/MANIFEST.csv` +3 строки (всего 83); в `scripts/verify-legacy-archive.ps1` добавлен режим `-Navigators` → **3/3 sha256 OK, live-копий нет**, `-PostDat` → **83/83**; указатели переведены в `README.md`, `NAVIGACIYA.md`, RULE-7 и G-38 (🟡 Частично; «Итого» 14/21/3); гейт `-Hub -Dup` → `dangling=0`, `hub=ok`, `carrier-maps=1`.
- Остаток трека: **Z7** (гейт `nav-audit` в `spec-validate` — после G-36/G-39), **Z8** (закрытие реестров, ретро, чекпоинт).
- L3-14: **исполнено 2026-12-15** (см. раздел 5) — из открытого снято.
- B-BUG-55 → VERIFIED **по TD-16** (решение PO 2026-12-15, L3-15): нужен `scripts/collect-usage.ps1` + `logs/sources/` + растущий M1-approx; ретро-восстановления S80–S89 нет. Далее: G-31 → G-26…G-29 (Sprint 24), E5/E6 (после G-36 в рамках G-39).

---

## 8. Закрытие сессии (финализация 2026-12-15)

**Выполнено за сессию:** трек SDD v2.1.0 зоны **Z1–Z6** (15 SP) + решения PO по долгу (L3-9 переосмыслен → G-39; L3-10 carry-over; L3-12 частично; L3-14 исполнено; L3-15), B-BUG-57 VERIFIED, B-BUG-58 зарегистрирован и исправлен.

**Коммиты:** `74c7fce`, `817f72c`, `e136d2d`, `8661db5`, `e78a487`, `5dfb4ff` → запушено `82ddcd7`; далее `b05a2e1`, `58ffbf8` → `69fc94e`; `dcf1b19`, `449b97c` → `9cfc6e9`; `b9505cc`, `eee6702`, `9cfc6e9`; `480c0d6`, `c02abaa` + коммиты финализации.

**Метрики (RULE-13):** `SOURCE FROZEN` — возраст источника **11,1 дня** (новейшая запись `usage_record.jsonl` 04.12 15:05); M1 = 27 505 226, M2 = 13 752 613, M4: Process-Owner = 25 881 973, M6 = 13 752 613 (unique tasks 0), M7 = 611 185,74, C1 = 178 783,97 ₽; токены S89 = **N/A (data loss)**; `logs/token-consumption.csv` не изменился → коммита `chore(metrics)` нет by design; привязка задач — строка S89 в `logs/session-task-registry.csv` (SP=15). Закрытие перенесено на TD-16 (L3-15).

**Зелёные гейты на финали:** `audit-rules-pointers.ps1 -Hub -Dup -FailOnLiveDangling -Baseline …` → `dangling=0`, `hub=ok`, `carrier-maps=1`, exit 0; `verify-legacy-archive.ps1 -Navigators` → 3/3, `-PostDat` → 83/83; `validate-spec-metadata.ps1` → 36 / 9×4 OK; `audit-rn-native-mentions.ps1` → violations 0; `audit-agent-queue.ps1` → OK (13 задач).

### Задачи на завтра (2026-12-16)

| # | Задача | Носитель | Что делать |
|---|---|---|---|
| 1 | **G-39 / PLAN-G39** — проект архитектуры развёртывания инфраструктуры | `docs/agent-queue/backlog/PLAN-G39-infra-arch.md`, `20-scope.md` G-39, `infrastructure/ENVIRONMENTS.md` | начать с PO: топология dev/stage/prod, требования к self-hosted раннеру, сетевой контур, порядок запуска и откат; бюджет не считает агент |
| 2 | **Z7** — блокирующий `nav-audit` | `docs/agent-queue/blocked/PLAN-Z7-ci-gate.md` | исполняется после G-36 (шаг в `spec-validate.yaml` + `open-spec.json` + отчёт в `docs/agent-runs/`); локально гейт уже рабочий |
| 3 | **Z8** — закрытие трека SDD v2.1.0 | `docs/agent-queue/blocked/PLAN-Z8-closeout.md` | G-38/TD-22 → CLOSED, finding в `90-retrospective.md` (гейт 90.5), пересчёт «Итого» |
| 4 | **TD-19** — текстовые правки по отчёту валидатора | `docs/agent-queue/backlog/TD-19-rules-pointers.md` (1 SP, `depends_on: [PLAN-Z2]` — выполнен) | разобрать `moved=32` и `shortref=73` из `docs/archive/reorg-2026-12/pointers-baseline-2026-12.md` (крупнейшие источники: `ADR-INDEX.md`, `.gigacode/framework.md`, `specs/INDEX.md`, `10-roles.md`) |
| 5 | **TD-16** — адаптеры учёта токенов | `70-techdebt.md` (3 SP, приоритет повышен, спринт 23–24) | `scripts/collect-usage.ps1` + `logs/sources/`; носитель закрытия B-BUG-55 (L3-15) |
| 6 | **G-31 → G-26…G-29** | `20-scope.md`, `30-planning.md` Sprint 24 | EAS organization и аккаунты сторов открывает PO; затем старт RN-блока |
| 7 | **L3-12** — `untrack backups/` | `80-escalation.md` L3-12, G-37, TD-21 | команда PO не выдана; расписание `mirror-backup` — после G-36 |
| 8 | пуш тегов финализации | RULE-3 §3.1 п.7 | `git push origin main --follow-tags` (выполняется в этой финализации) |

Решение PO «заверши сессию» принято в 2026-12-15; чекпоинт v2.9, тег `session-89-final`.
