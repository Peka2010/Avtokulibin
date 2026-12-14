# Реестр переносимого — реорганизация SDD v2.0.0 (этап E0, пре-флайт)

**Дата:** 2026-12-14 · **Сессия:** 88 · **Ветка:** `main`
**План:** `.gigacode/plans/1797234206603-glowing-moon.plan.md` (§C, §D, §G.1)
**Снимок до начала:** тег `pre-sdd-v2` → `fda8e54` (HEAD на момент E0)
**Назначение:** единственный чек-лист «что переносим и чем доказываем полноту». Live-копии на этом этапе НЕ удаляются — удаление только на E7 после сверки (§G.1).

## 1. Точные счётчики состояния (зафиксированы до переноса)

| Объект | Факт | Как получено |
|---|---|---|
| Правила проекта | 11 файлов (00, 10, 12, 20, 30, 40, 50, 60, 70, 80, 90) | `.gigacode/rules/` |
| Профили агентов в `docs/agent-profiles/` | **8 файлов**: профили 013–018 (6) + ROLE-ANALYSIS v2.0, v2.1 | `list_directory` |
| Профили, на которые ссылается `10-roles.md` | 001–018 (18), включая отсутствующие 001–012 | `10-roles.md` §Ссылки |
| `Multiagentnaya-komanda/PROFILI-AGENTOV-KOMANDY.md` | 813 строк; 17 секций `##`; профили §1–§12 на строках 36, 114, 188, 260, 328, 398, 453, 506, 547, 608, 668, 710; служебные секции: «О документе» (9), «Общие конвенции» (23), «Сводная матрица зависимостей» (750), «Приоритетная реализация» (771), «Итоги согласования» (799) | `git grep -n '^## '` |
| `Multiagentnaya-komanda/MULTIAGENTNAYa-SISTEMA-PRODUKTA.md` | 359 строк (5 продуктовых агентов) | `git grep -c ""` |
| `Fazy/2-…/WORK-PROCESSES-v1.0.md` | 440 строк | `git grep -c ""` |
| `Fazy/2-…/ROLE-INSTRUCTIONS-v1.0.md` | 364 строки | `git grep -c ""` |
| `Multiagentnaya-komanda/` всего | 66 трекаемых файлов (15 `agents/*.py`, 3 `orchestrator/`, 3 `clients/`, 5 `config/`, 10 `infrastructure/helm/`, 6 `scripts/`, 3 `tests/`, 14 документов, `.env.example`, `Dockerfile`, `requirements.txt`, `.dockerignore`, `.github/workflows/ci-cd.yml`) | `git ls-files` |
| Спецификации (ветка `specs`) | 46 путей: `INDEX.md`, `api/` ×1, `data-model/` ×3, `screens/` 9×4 = 36, шаблоны ×4, `scripts/validate-spec-metadata.py` ×1 | `git ls-tree -r specs` |
| `open-spec.json` (main) | версия **1.1.0** (`e8d2d58`, 2026-12-13) | файл |
| Gaps | 33 строк: 14 CLOSED / 19 PENDING | `20-scope.md` |
| Tech Debt | открыто 9 (21 SP), закрыто 8 | `70-techdebt.md` |
| Дефекты в 60-defects | B-BUG-54 VERIFIED, 55 RESOLVED, 56 VERIFIED (3 записи) | `60-defects.md` |
| Трек-ветки | 7: `main`, `specs`, `src/backend`, `src/web`, `src/mobile`, `checkpoint-78-small`, `track/marketing-investor` | `git branch -a` |
| Теги | 11 после E0 (session-81/82/83/84/85/86/87-final, session-83-checkpoint-v1.7, mobile-native-final, sprint-21-complete, specs-pre-rn) + **`pre-sdd-v2`** | `git tag -l` |
| `backups/` | 19 каталогов в индексе, сотни файлов, включая `pre-commit-2026-11-27T13-14/.tmp_demo/*.png` (240+), `__pycache__/*.pyc`, а также `.gigacode/settings.json` и `settings.json.orig` | `git ls-files -- backups` |
| `*.bak` | 12 файлов (`ARTIFACT-AUDIT-REPORT-2026-10-30`, `Consensus-Fix-List-v13`, `MIGRATION-*` ×6, `PROJECT-CONTEXT`, `PROJECT-PLAN-v6.0/v7.0`) | `git ls-files -- "*.bak"` |
| `changes/` | **не существует** (ни в main, ни в ветке specs) | `git ls-tree -r specs -- changes` |

## 2. Маршруты переноса (E1 → E4), статус «копия, оригинал на месте»

| # | Источник | Назначение | Этап | Статус |
|---|---|---|---|:--:|
| 1 | `PROFILI-AGENTOV-KOMANDY.md` §1–§12 | `docs/agent-profiles/AGENT-PM-001.md`, `AGENT-ARCHITECT-002.md`, `AGENT-SECURITY-003.md`, `AGENT-DESIGNER-004.md`, `AGENT-BACKEND-005.md`, `AGENT-IOs-006.md` (Retired), `AGENT-ANDROID-007.md` (Retired), `AGENT-DB-008.md`, `AGENT-QA-009.md`, `AGENT-AI-010.md`, `AGENT-DEVOPS-011.md`, `AGENT-BUSTESTER-012.md` | E1 | ✅ `c06f5c2` (E1) |
| 2 | `PROFILI…` «Общие конвенции» + «Сводная матрица зависимостей» + «Приоритетная реализация» + «Итоги согласования» | `docs/agent-profiles/AGENT-CONVENTIONS.md` | E1 | ✅ `c06f5c2` (E1: `AGENT-CONVENTIONS.md`, `AGENT-SUMMARY-MATRIX.md`) |
| 3 | `Multiagentnaya-komanda/MULTIAGENTNAYa-SISTEMA-PRODUKTA.md` | `docs/agent-profiles/MULTIAGENTNAYa-SISTEMA-PRODUKTA.md` (закрывает висячую ссылку RULE-7/RULE-14) | E1 | ✅ `c06f5c2` (E1) |
| 4 | `Fazy/2-…/WORK-PROCESSES-v1.0.md` | `docs/agent-profiles/WORK-PROCESSES-v1.0.md` | E1 | ✅ `c06f5c2` (E1) |
| 5 | `Fazy/2-…/ROLE-INSTRUCTIONS-v1.0.md` | `docs/agent-profiles/ROLE-INSTRUCTIONS-v1.0.md` | E1 | ✅ `c06f5c2` (E1) |
| 6 | `REGLAMENT-RABOTY-KOMANDY.md` §6 протокол конфликтов | текст в `.gigacode/rules/14-reglament.md` (конфликт интересов) + `80-escalation.md` (E3) | E2 | ✅ `19d4331` + `1aae100` (`14-reglament.md` §14.4, `80-escalation.md`) |
| 7 | `REGLAMENT…` §4, §7, Приложения A/B/C | контракты/статусы/Grade/SLA в `13-runtime.md` | E2 | ✅ `19d4331` (`13-runtime.md` §13.2–13.5) |
| 8 | `REGLAMENT…` §8 критерии фаз | `30-planning.md` §Ворота спринта | E3 | ✅ `1aae100` (`30-planning.md` §Ворота спринта) |
| 9 | Ветка `specs` (46 путей) | `specs/` в `main` | E4 | ✅ E4 исполнено 2026-12-14 (команда PO): 46 путей в main, `git diff --name-only specs -- specs` пусто, `specs/changes/`, `open-spec.json` v1.2.0 |
| 10 | `Multiagentnaya-komanda/REESTR-OShIBOK.md`, `REESTR-KODOV-OShIBOK.md` | `docs/archive/legacy/multiagentnaya-komanda/…` (в составе полного каталога) | E7 | 🟡 копия + MANIFEST, `verify-legacy-archive.ps1` → 80/80 (2026-12-14) |
| 11 | python-код (`main.py`, `agents/`, `orchestrator/`, `clients/`, `config/`, `tests/`, `scripts/`, helm, Dockerfile, requirements) | `docs/archive/legacy/multiagentnaya-komanda/` (64 файла) | E7 | 🟡 подготовлено: копирование + хеши в `MANIFEST.csv`; удаление live — по команде PO (L3-11) |
| 12 | `backups/` (19 каталогов) | вне git: S3 cloud.ru + `C:\mirror\` | E6 | 🟡 подготовлено: `scripts/mirror-sync.ps1` проверен (bundle→verify→restore); сам untrack — команда PO (L3-12) |

## 3. Что перенос НЕ затрагивает

- `docs/archive/checkpoint-history.md`, `docs/sessions/*` — append-only, остаются как есть;
- история git, теги `session-*-final`, `mobile-native-final`, `sprint-21-complete`, `specs-pre-rn` — не переписываются;
- `Fazy/1-Design/*`, `Fazy/0-Analiz/*` — live-ref, ссылки из правил сохраняются;
- `Baza-znaniĭ-produkta/` — не переименовывается (исключение RULE-10 фиксируется в E3);
- трек-ветки `src/backend`, `src/web`, `src/mobile` — не трогаются (RULE-1).

## 4. Дефекты, открытые на E0

| ID | Предмет | Статус |
|---|---|---|
| B-BUG-57 | В `docs/archive/rules-pre-reorg/GIGACODE.md` найдены строки вида Client ID/Secret GigaChat; в `backups/` закоммичены `.gigacode/settings.json` и `settings.json.orig` (содержимое не раскрывается, проверяется на наличие ключей). Фиксация секрета в репозитории противоречит политике «секреты не коммитятся». | OPEN (регистрация на E0; ротация — за PO; маскировка файла и зачистка истории отклонены решением PO от 2026-12-14) |

## 5. Проверка полноты (критерии выхода E7)

```
pwsh -File scripts/verify-legacy-archive.ps1       # 80/80 — гейт перед удалением live-копий (ADR-021)
pwsh -File scripts/validate-spec-metadata.ps1 -SpecsRoot specs   # 36 файлов, структура 9×4
pwsh -File scripts/audit-agent-queue.ps1          # целостность реестра задач
pwsh -File scripts/audit-rules-pointers.ps1       # 0 dangling (создаётся на E9, TD-19)
git ls-files -- docs/agent-profiles | Measure-Object -Line   # 18 профилей + служебные
git ls-files -- Multiagentnaya-komanda | Measure-Object -Line  # 64 = строк манифеста для префикса
git diff --name-only specs -- specs               # пусто: спеки синхронизированы с веткой
git fsck --full
```

Сверка ведётся по этому файлу: если позиция не закрыта, E7 (удаление live-копий) не выполняется.
