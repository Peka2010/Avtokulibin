# LEGACY: чем заменена мультиагентная команда 2026-09…11

**Дата:** 2026-12-14 · **Этап:** E7-подготовка плана SDD v2.0.0 · **Решение:** ADR-021, L3-11
**Манифест переноса:** `MANIFEST.csv` (source, target, bytes, sha256, copied_at, commit) — 80 файлов
**Проверка:** `pwsh -File scripts/verify-legacy-archive.ps1` → обязан вернуть 0 до удаления live-копий

> **Статус: DaT выполнен 2026-12-14** по команде PO (L3-11, этап E7). Live-копии `Multiagentnaya-komanda/`, корневые `*.bak`, `TOKEN-LOGS.md`, `TOKEN-METRICS-HISTORY.md`, `TOKEN-METRICS-SESSION-81.md`, `Fazy/2-…/WORK-PROCESSES-v1.0.md` и `ROLE-INSTRUCTIONS-v1.0.md` удалены из рабочего дерева; содержимое сохранено здесь, в git-истории (коммиты до удаления, тег `pre-sdd-v2`) и в зеркале/S3 после E6.
> Целевая структура архива выпрямлена: `docs/archive/legacy/multiagentnaya-komanda/<путь внутри каталога>` (без двойного уровня), `MANIFEST.csv` обновлён, сверка хешей: `pwsh -File scripts/verify-legacy-archive.ps1 -PostDat` → 80/80.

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

## Чек-лист удаления live-копий — выполнен 2026-12-14

- [x] `pwsh -File scripts/verify-legacy-archive.ps1` → 80/80 совпадений перед удалением
- [x] `git ls-files -- Multiagentnaya-komanda` → пусто; 64 файла в архиве
- [x] профили в `docs/agent-profiles/` = 18 (сверка `docs/archive/reorg-2026-12/scope.md` §5)
- [x] спеки в `main` = 46 путей, `validate-spec-metadata.ps1 -SpecsRoot specs` → OK (36, 9×4)
- [x] указатели правил, README, why и профилей переведены на `docs/archive/legacy/…`
- [x] `pwsh -File scripts/audit-rn-native-mentions.ps1` → violations 0
- [x] `pwsh -File scripts/verify-legacy-archive.ps1 -PostDat` → 80/80 (архив не повреждён)
- [ ] записи в `20-scope.md`/`70-techdebt.md` и `docs/archive/checkpoint-history.md` — на финализации сессии
- [x] откат при необходимости: `git revert` коммита DaT (или извлечение из `docs/archive/legacy/` — хеши подтверждены манифестом)

### Инцидент при удалении (зафиксирован гейтом)

Первая команда `git rm -- *.bak` совпала не только с корневыми файлами, но и с только что созданными копиями `docs/archive/legacy/bak/*.bak` (pathspec `*.bak` в git матчит на любой глубине). Расхождение поймал `-PostDat` (12 файлов «нет архивной копии»), копии восстановлены из коммита `0b35902`, повторная сверка — 80/80. Вывод зафиксирован в `13-runtime.md` §13.8 как правило: удаление по pathspec допускается только с явным префиксом пути (например `git rm -- :/foo.md` или `:!docs/**`).
