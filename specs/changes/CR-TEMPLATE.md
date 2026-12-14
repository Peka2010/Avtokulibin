---
cr: CR-000
title: "<короткое имя изменения>"
type: change-request            # change-request | deprecation
status: draft                   # draft | review | approved | implemented | rejected
target_spec: specs/screens/<feature>/spec.md
author_role: Architect (00)     # роль-инициатор по 10-roles.md
created: 2026-YY-MM
approved_by: ""
approved_date: ""
related_tasks: []               # G-NN / TD-NN / B-BUG-NN
related_adr: []                 # ADR-NNN
impacts_frozen_design: false    # true ⇒ обязательна процедура RULE-4 (согласование PO)
---

# CR-{n}: <название>

> Носитель жизненного цикла спецификаций: `open-spec.json` → `spec_lifecycle.review.step_3`, `spec_lifecycle.deprecation.step_1`. Каталог создан этапом E4 (2026-12-14) — ранее путь `changes/` был объявлен в конфиге, но не существовал.

## 1. Причина (Context)

Что изменилось в требованиях, платформе или интеграциях, и почему текущая редакция спеки недостаточна. Ссылки: `20-scope.md` (gap), `60-defects.md` (дефект), бизнес/системные требования.

## 2. Что меняется (Decision)

| Сетка | Было | Станет | Класс |
|---|---|---|---|
| <поле/экран/эндпоинт> | <текущее поведение/значение> | <новое> | <spec / api / data-model / oверрайд ios / android / web> |

Затронутые файлы спеков (ровно 4 файла на экран, RULE-6):

- [ ] `specs/screens/<feature>/spec.md`
- [ ] `specs/screens/<feature>/web/spec.md`
- [ ] `specs/screens/<feature>/ios/spec.md`
- [ ] `specs/screens/<feature>/android/spec.md`
- [ ] `specs/api/01-API-Contract.yaml`
- [ ] `specs/data-model/*`

## 3. Влияние (Consequences)

- **RULE-4 (замороженный дизайн):** если меняются согласованные экранные формы/сценарии — `impacts_frozen_design: true`, требуется утверждение Product Owner до правки спеки.
- **Платформы (ADR-014):** различия реализуются через оверрайды `ios/`/`android/` и `Platform.select`, отдельной нативной реализации нет.
- **Тесты:** какие кейцы `50-testing.md` добавляются/меняются; покрытие ≥ 80% сохраняется.
- **Клиенты:** конгруэнтность — обновление RN-клиента и Web SPA в одной волне.

## 4. Миграция

Шаги перехода для существующих данных/экранов; обратный путь (откат) — ссылка на тег или revert-коммит.

## 5. Проверка принятия

```
pwsh -File scripts/validate-spec-metadata.ps1 -SpecsRoot specs
pwsh -File scripts/audit-rn-native-mentions.ps1
```

Порядок статусов: `draft` → `review` (Architect/Designer + PO) → `approved` (заморозка по RULE-4) → `implemented` (после тестов) → при замене спеки — `deprecated` с миграционной заметкой.
