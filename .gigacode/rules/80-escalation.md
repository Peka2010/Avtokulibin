# 80 — Escalation: матрица эскалаций и контур ответственности

**Дата создания:** 2026-12-11 (Session 2612111)
**Дата обновления:** 2026-12-15 (Session 89 — решения PO: L3-9 переосмыслен (бюджет вне задач агента, вместо него проект архитектуры `G-39`), L3-10 исполнено (carry-over E5/E6/E8/E9 → Sprint 25–26), L3-12 уточнено (untrack `backups/` — команда не выдана), новая запись L3-14 (остановочные точки по удалению) · 2026-12-14 (Session 88, E3 — §Протокол конфликта интересов, записи L3-10…L3-13)
**Источник:** `Fazy/2-Implementation/2.5-Design-Approval/ESCALATION-MATRIX-v1.0.md`.

---

## Гейт: уровни эскалации

| Уровень | Описание | Время реакции | Эскалировать на | Метод |
|---------|----------|---------------|-----------------|-------|
| **L1** | Проблема в зоне одной роли | < 4 ч | Ролевой owner (10-roles.md) | Коммит в соответствующий файл (20/30/60/70) |
| **L2** | Проблема пересекает 2+ роли | < 24 ч | Planner + Architect | Коммит в 20-scope.md + 80-escalation.md |
| **L3** | Проблема вне зоны команды | < 1 ч | Human PO (Product Owner) | Звонок + Email + коммит в 80-escalation.md |

### Закрытый список L3 (ровно четыре пункта)

> **L3-1 (а):** изменение скоупа/приоритетов — 20-scope.md.
> **L3-2 (б):** изменение архитектуры/границ — 00-project.md.
> **L3-3 (в):** изменение порога покрытия или определения «готово».
> **L3-4 (г):** любой спор, дважды поднятый на L2.

> **Правило:** Агент не задаёт человеку вопрос вне L3. L1 и L2 решаются коммитами в файлы правил. L3 — единственный уровень, где человек (Human PO) участвует в принятии решения.

> **Не является эскалацией и не является вопросом:** правка/сохранение файлов, запуск проверочных команд, коммит по зоне утверждённого плана — см. `00-project.md` RULE-15.1; перечень остановочных точек — RULE-15.2.

## Гейт: классификация и "в момент появления"

> **Гейт 80.1:** Эскалация регистрируется **в момент появления** проблемы. Задержка > 1 часа для P0/P1 → автоматическая L3.

## Матрица эскалаций по типам проблем

| Тип проблемы | L1 | L2 | L3 |
|--------------|----|----|----|
| Технические блоки | Ролевой owner | Planner + Architect | Human PO |
| Архитектурные | Architect | Architect | Human PO |
| Кибербезопасность | Security Agent | Security + Architect | Human PO |
| Продуктовые | Planner | Planner | Human PO |
| Дизайн | Designer | Planner | Human PO |
| Бюджет/Сроки | — | Planner | Human PO |
| Качество кода | Reviewer | Architect | Human PO |

---

## Протокол конфликта интересов агентов (перенос из legacy `REGLAMENT-RABOTY-KOMANDY.md` §6, этап E3)

| Шаг | Кто | Действие | Артефакт | Время |
|---|---|---|---|---|
| 1 | роли-участники | каждая излагает позицию, критерии и цену компромисса в одном файле `docs/escalations/ESC-{N}.md` | ESC-файл + коммит | < 4 ч |
| 2 | Process-Owner (90) | классифицирует уровень; предмет в одной зоне ⇒ L1 (решает владелец роли) | запись ниже | < 24 ч |
| 3 | Planner + Architect (L2) | решают **артефактами**: правка `20-scope.md`/`30-planning.md` либо ADR + `docs/why/`; решение без артефакта недействительно | коммиты | 1 спринт |
| 4 | Human PO (L3) | только закрытый список L3-1…L3-4 и зафиксированные записи L3-5+ | запись + команда | < 1 ч (P0/P1) |

**Приоритеты разрешения (когда аргументы ролей равны):** 1) безопасность и ПДн (152-ФЗ); 2) RULE-4 (замороженный дизайн) против удобства реализации; 3) DoD и пороги `50-testing.md` против срока спринта (перенос — только carry-over в плане); 4) скоуп `20-scope.md` против инициативы исполнителя; 5) при расхождении текстов нормативен `.gigacode/rules/`, второй правится как дефект (RULE-7).

**Запрещено:** автор изменения ревьюит своё изменение; headless-агент выступает арбитром (он оформляет ESC и переходит в `waiting_for_approval`); закрывать спор договорённостью без артефакта; повторять L2 по тому же предмету чаще одного раза (далее — L3-4).

Подробности активаций и контуров ревизии — `14-reglament.md`; механика исполнения — `13-runtime.md`.

---

- **L3-5 (2026-12-11, Human PO):** скоуп реорганизации нарушен фактически — порядок зон «архив+why отдельным коммитом до применения остальных» и «коммит на зону» не выполнены: 00–90 применены созданием в 2d7ca7f, docs/archive/rules-pre-reorg/ пуст, правки 00/40/80 не закоммичены (M в рабочей директории, в истории только 2d7ca7f). Решение владельца продукта: принято.

- **L3-6 (2026-12-12, Human PO):** типы **L3-2 (архитектура/границы) + L3-1 (скоуп)** — мобильный трек переводится с нативных стеков (iOS Swift/SwiftUI, Android Kotlin/Compose) на **React Native + Expo (Managed + EAS)**; `src/mobile` → архив (тег `mobile-native-final`), RN-код — новая трек-ветка `src/mobile-rn` (Sprint 24); архитектура v15.2 → **v16.0**; RN-блок 21 SP → Sprint 24, E-4 → Sprint 25. Указатели: `ADR-014`, `docs/why/react-native-mobile-stack.md`, `docs/why/spec-platform-files-rn.md` (RULE-7 — здесь без пересказа). Решение владельца продукта: принято (план-график `.gigacode/plans/1797073988139-tidy-moon.plan.md`).
- **L3-7 (2026-12-12, Human PO):** правка `50-testing.md` — меняется **только инструмент измерения** мобильного покрытия (Xcode Coverage/JaCoCo → Jest + @testing-library/react-native; E2E → Maestro, опция Detox). Порог ≥80% и Definition of Done **не изменяются** (существенно L3-3 не задействован). Rationale — `docs/why/react-native-mobile-stack.md` (Гейт 90.2). Решение владельца продукта: принято.
- **L3-8 (2026-12-12, Human PO):** авторизация изменений в **другой трек-ветке** `specs` (RULE-1) и пере-согласование **семантики** замереженных `ios/`/`android/` спецификаций (RULE-4): структура 4 файла/экран сохраняется, платформы переосмыслены как оверрайды RN-клиента. Статус: **исполнено 2026-12-13 (Session 87)** — команда 0.3 выдана PO; в ветке `specs` блок B внесён коммитами `fc3b050`…`57bca76` (шаблоны оверрайдов, 9×ios, 9×android, RN-секции в shared, INDEX), `open-spec.json` v1.1.0 на main; откат — тег `specs-pre-rn`; проверка: `pwsh -File scripts/validate-spec-metadata.ps1` → OK (36 файлов, структура 9×4, нативных упоминаний 0).
- **L3-9 (2026-12-12, Human PO):** тип «Бюджет/Сроки» — финансовые обязательства по внешним арендуемым ресурсам: проект cloud.ru (dev/stage/prod), тариф Expo EAS Build, аккаунты Apple Developer ($99/год) и Google Play ($25 разово); стыкуется с фазой **P10 Procurement**. Указатель: `ADR-015` (статус Proposed). Статус: **ожидает утверждения PO** (гейт 0.8 плана). **Уточнение PO 2026-12-15:** фиксация стоимости аренды — не задача агента; вместо этого PO и агент выполняют **проект архитектуры создания инфраструктуры** (gap `G-39` в `20-scope.md`, задача `docs/agent-queue/backlog/PLAN-G39-infra-arch.md`). `ADR-015` остаётся Proposed до завершения проекта; блокер E5/E6 — отсутствие раннера (G-36), а не бюджет.

- **L3-10 (2026-12-14, Human PO):** тип **L3-1 (скоуп)** — трек SDD v2.0.0 приносит 39 SP (этапы E0–E9) и новые gaps **G-35…G-37** в `20-scope.md` поверх заполненного трека Sprint 23–25. Размещение по спринтам и возможный сдвиг RN-блока решаются PO; обоснование: `docs/why/sdd-v2-boundaries.md`, план `.gigacode/plans/1797234206603-glowing-moon.plan.md`. Статус: **решение PO о начале E0–E2 получено 2026-12-14**; **разбивка утверждена 2026-12-15:** RN-блок (G-26…G-29, 21 SP) остаётся в Sprint 24 без сдвига, хвост SDD (E5, E6, E8, E9 ≈ 16 SP) перенесён в Sprint 25–26 как carry-over — `30-planning.md` §Sprint 25–26 и §Трек SDD v2.0.0.
- **L3-11 (2026-12-14, Human PO):** тип **L3-2 + удаление live-копий** — легаси-мультиагентная команда (`Multiagentnaya-komanda/`, `REGLAMENT-RABOTY-KOMANDY.md`, `PROFILI-AGENTOV-KOMANDY.md`, ROLE-INSTRUCTIONS/WORK-PROCESSES) после переноса и верификации полноты удаляется из live-слоя (этап E7); git-история, зеркала и `docs/archive/` сохраняют содержимое. Указатель: `ADR-021`, `docs/archive/reorg-2026-12/scope.md`, `docs/archive/legacy/README.md`. Статус: **исполнено 2026-12-14 (этап E7 DaT, Session 88)** — гейт `verify-legacy-archive.ps1` 80/80 до и после удаления; указатели правил/README/why/профилей переведены на `docs/archive/legacy/…`; откат — revert коммита DaT.
- **L3-12 (2026-12-14, Human PO):** тип **L3-2** — переход локальной машины в режим зеркала: `untrack` каталога `backups/` (19 снапшотов в индексе) с переносом в S3 cloud.ru, `git clone --mirror` + bundle, финализация RULE-3 через CI; история git не переписывается. Указатель: `ADR-020`, `13-runtime.md` §13.8. Статус: **направление утверждено, команда на E6 не выдана**. **Уточнение PO 2026-12-15:** `untrack backups/` **не исполняется** (команды нет); расписание `mirror-backup` отложено до появления раннера (G-36/E5) и зафиксировано в `20-scope.md` G-37 и `13-runtime.md` §13.4.
- **L3-13 (2026-12-14, Human PO):** тип **L3-2 + RULE-1** — перенос `specs/` из трек-ветки `specs` в `main` (этап E4): трек-ветка остаётся снапшотом с тегами, правка спеков идёт общим PR-контуром с гейтом `spec-validate`. Указатель: `ADR-017`, `docs/why/sdd-v2-boundaries.md`. Статус: **исполнено 2026-12-14 (Session 88, E4)** — команда PO получена; 46 файлов перенесены (`git diff --name-only specs -- specs` → пусто), создан `specs/changes/` (`CR-TEMPLATE.md`, `README.md`), `open-spec.json` → v1.2.0, обновлены `specs/INDEX.md` и `README.md` (TD-19).

- **L3-14 (2026-12-15, Human PO):** тип **остановочные точки RULE-15.2** — выдана команда на удаление: worktree `.worktrees/specs-rn` (`git worktree remove`) и архивной ветки `checkpoint-78-small` (`0491f64`) локально и с `origin` (`git push origin --delete`). **Сверка перед удалением выполнена (D0):** `git branch --merged main` → `checkpoint-78-small` слита в `main` (контент достижим из `main`); `git tag --contains 0491f64` → `pre-sdd-v2`, `session-81-final`…`session-88-final`, `session-83-checkpoint-v1.7`, `sprint-21-complete` (11 тегов); `git ls-remote origin checkpoint-78-small` → `0491f64acc1b4457c240257500f405ef8fed6296` (совпадает с локальной); `git status --short` в worktree — пусто. **Исполнение:** **исполнено Human PO 2026-12-15** вручную (в агентской консоли команды были отклонены политикой безопасности клиента): `git worktree remove .worktrees/specs-rn` + `git worktree prune` → в `git worktree list` только `C:/Users/user/Avtokulibin [main]`; `git branch -d checkpoint-78-small` → «Deleted branch checkpoint-78-small (was 0491f64)»; `git push origin --delete checkpoint-78-small` → «- [deleted] checkpoint-78-small», `git ls-remote origin | Select-String checkpoint-78` → пусто. Ветка `specs` как снапшот **не удалялась**. Откат: `git branch checkpoint-78-small 0491f64` (+ `git worktree add .worktrees/specs-rn specs`). Указатель: `PROJECT-CHECKPOINT.md` §Ветки и §L3-14, `docs/sessions/session-89.md` раздел 5.

- **L3-15 (2026-12-15, Human PO):** тип **L3-3-смежное (критерий закрытия дефекта, не порог покрытия и не DoD продукта)** — условие VERIFIED по **B-BUG-55** переопределено: запуск GigaCode CLI не требуется (проверено: `Get-Command gigacode*` → пусто, `~\.gigacode\usage_record.jsonl` — 2510 байт, последняя запись 04.12.2026 15:05:35, содержимое не читалось). Носителем закрытия назначен **TD-16** (ADR-016): `scripts/collect-usage.ps1` + `logs/sources/` + адаптеры CLI(exact)/GIGAIDE(approx)/manual(billing), раздельные M1-exact/M1-approx, SOURCE FROZEN по каждому источнику. Пороги `50-testing.md` (coverage ≥ 80%) и Definition of Done `20-scope.md` **не изменены**. Указатели: `60-defects.md` (B-BUG-55), `70-techdebt.md` (TD-16, спринт 23–24), `docs/why/metrics-pipeline-2026-12.md` §Изменение условия закрытия (гейт 90.2).


**Владелец:** Product Owner (Human PO)
**Связанные файлы:** `00-project.md`, `10-roles.md`, `13-runtime.md`, `14-reglament.md`, `20-scope.md`, `30-planning.md`, `60-defects.md`, `90-retrospective.md`
