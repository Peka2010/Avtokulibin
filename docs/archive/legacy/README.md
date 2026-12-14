# LEGACY: чем заменена мультиагентная команда 2026-09…11

**Дата:** 2026-12-14 · **Этап:** E7-подготовка плана SDD v2.0.0 · **Решение:** ADR-021, L3-11
**Манифест переноса:** `MANIFEST.csv` (source, target, bytes, sha256, copied_at, commit) — 80 файлов
**Проверка:** `pwsh -File scripts/verify-legacy-archive.ps1` → обязан вернуть 0 до удаления live-копий

> Каталог создан как **копия** (live-файлы на месте). Удаление live-копий — отдельный шаг E7 по команде PO: удаление файлов и веток входит в остановочные точки RULE-15.2.

## Что здесь лежит

| Путь | Источник | Зачем сохранено |
|---|---|---|
| `multiagentnaya-komanda/` (64 файла) | `Multiagentnaya-komanda/**` | python-прототип продуктовой команды: `main.py`, `agents/*.py` (15, включая ios_agent.py, android_agent.py), `orchestrator/` (LangGraph StateGraph, checkpointers), `clients/gigachat*.py`, `config/`, `tests/`, helm-чарт, Dockerfile, requirements |
| `multiagentnaya-komanda/REGLAMENT-RABOTY-KOMANDY.md` | тот же файл | дублируется в `docs/archive/rules-pre-reorg/` — там его целевое место как «архив правил до реорганизации» |
| `bak/` (12 файлов) | корневые `*.bak` | артефакт-аудит 2026-10-30, миграционные baseline/playbook, PROJECT-CONTEXT, PROJECT-PLAN v6.0/v7.0, Consensus-Fix-List-v13 |
| `TOKEN-LOGS.md`, `TOKEN-METRICS-HISTORY.md`, `TOKEN-METRICS-SESSION-81.md` | корень | исторические срезы метрик; действующий носитель — `TOKEN-METRICS.md` + `logs/*.csv` (RULE-7) |

## Чем заменено (карта «было → стало»)

| Предмет легаси | Действующий носитель (2026-12-14) |
|---|---|
| роли 12 агентов разработки | `.gigacode/rules/10-roles.md` v2.2 (14 ролей, исполнители IDE/CI) |
| профили и системные промпты | `docs/agent-profiles/AGENT-*-001…018.md` (перенос E1, `c06f5c2`) |
| регламенты процессов (§4), форматы (§7) | `13-runtime.md` §13.1–13.5 |
| протокол конфликтов (§6) | `14-reglament.md` §14.4 + `80-escalation.md` §Протокол конфликта |
| статусы агентов, Quality Grade, приори��еты-SLA (Приложения A/B/C) | `13-runtime.md` §13.2–13.4 |
| критерии перехода фаз (§8) | `30-planning.md` §Ворота спринта |
| Приложение D (Open-Spec) | RULE-6 в `00-project.md` + `open-spec.json` v1.2.0 |
| продуктовые агенты (5) | `docs/agent-profiles/MULTIAGENTNAYa-SISTEMA-PRODUKTA.md` |
| GigaChat-клиенты и статус API | историческая справка для ADR-015 (миграция LLM на cloud.ru) |
| LangGraph-оркестрация как процесс | не используется: рантайм = IDE-агент + headless-джобы (ADR-018) |

## Чек-лист удаления live-копий (только после команды PO)

- [ ] `pwsh -File scripts/verify-legacy-archive.ps1` → 0 расхождений
- [ ] `git ls-files -- Multiagentnaya-komanda | Measure-Object -Line` = 64 = строк манифеста для этого префикса
- [ ] профили в `docs/agent-profiles/` = 18 (сверка `docs/archive/reorg-2026-12/scope.md` §5)
- [ ] спеки в `main` = 46 путей, `pwsh -File scripts/validate-spec-metadata.ps1 -SpecsRoot specs` → OK
- [ ] счётчики правил обновлены после удаления (`20-scope.md` «Итого», `70-techdebt.md` TD-19)
- [ ] `pwsh -File scripts/audit-rn-native-mentions.ps1` → violations 0 (легаси-тексты остаются в архиве, он исключён из аудита)
- [ ] коммит `chore(legacy): E7 DaT — перенесено и проверено` + запись в `docs/archive/checkpoint-history.md`
- [ ] откат в случае необходимости: `git revert` коммита удаления (файлы также сохранены в `docs/archive/legacy/`, в истории и в зеркале/S3)
