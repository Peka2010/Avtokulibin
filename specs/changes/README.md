# specs/changes — реестр change requests спецификаций

Носитель жизненного цикла из `open-spec.json` (`spec_lifecycle.review`, `spec_lifecycle.deprecation`) и RULE-6. Каталог создан этапом **E4** плана SDD v2.0.0 (2026-12-14): раньше путь был объявлен в конфиге (в том числе в legacy-приложении D РЕГЛАМЕНТа как `changes/CR-TEMPLATE.md`), но отсутствовал.

## Правила

| Пункт | Требование |
|---|---|
| Имя файла | `CR-{NN}-{korotkoe-imya}.md` (RULE-2, RULE-10 — латиница, без пробелов) |
| Шаблон | `CR-TEMPLATE.md` (frontmatter + разделы Context/Decision/Consequences/Migration) |
| Когда заводится | любое изменение approved-спеки: экран, поля, валидация, состояния, API-контракт, data model, платформенный оверрайд |
| RULE-4 | если затрагиваются согласованные экранные формы или сценарии — `impacts_frozen_design: true`, изменение только после утверждения Product Owner |
| Статусы | `draft → review → approved → implemented` (или `rejected`/`deprecated`) |
| Связь с задачами | `related_tasks` (G-/TD-/B-BUG-) — привязка к `20-scope.md`/`60-defects.md`/`70-techdebt.md` и к метрикам (RULE-13) |
| Проверка | перед `approved` — `pwsh -File scripts/validate-spec-metadata.ps1 -SpecsRoot specs` |

## Реестр

| CR | Предмет | Статус | Spec/экран |
|---|---|---|---|
| — | на момент создания каталога открытых change requests нет; исторические изменения зафиксированы в `specs/screens/*/…` (frontmatter `change_log`) и в ADR-014/ADR-017 | — | — |

> Замечание: инвариант RULE-6 (ровно 4 файла на экран) проверяется валидатором; CR не добавляет новых файлов спеков вне этой структуры.
