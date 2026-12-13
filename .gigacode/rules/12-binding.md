# 12 — Binding: Rule-to-Artifact Mapping

**Дата создания:** 2026-12-11 (Session 2612111)
**Версия:** 1.3.0 (Session 87, 2026-12-13 — RULE-15.1/15.2: автономия агента + остановочные точки) · 1.2.0 · 1.1.0 (Session 84, ADR-014)
**Статус:** ✅ ACTIVE

---

## Цель

Каждое правило проекта (`.gigacode/rules/`) должно иметь чёткую привязку к артефактам проекта и ролям, которые за них отвечают. Это обеспечивает:
- **Traceability:** каждое правило ↔ артефакт + роль
- **Accountability:** каждая роль ↔ набор правил
- **Auditability:** контроль каждую пятницу

---

## Матрица Rule ↔ Artifact ↔ Role

### Project Rules (00-project.md)

| Правило | Артефакт | Зона ответственности | Роль |
|---------|----------|----------------------|------|
| RULE-1 | Branch scope | `.gigacode/rules/`, `src/`, `backups/` | Architect (чтение), Implementer (запись) |
| RULE-2 | Filename convention | Все файлы проекта | Все роли |
| RULE-3 | PROJECT-CHECKPOINT.md, checkpoint-history | Корень проекта; `docs/archive/checkpoint-history.md`, `docs/sessions/` | Process-Owner (90) |
| RULE-4 | Screen specs, UI prototypes | `specs/screens/` | Designer (10) |
| RULE-5 | Protected files | `src/web/`, `src/backend/`, `specs/` | Implementer (40), Reviewer (40) |
| RULE-5.2 | 60-defects.md | Корень проекта | Tester (50) |
| RULE-6 | specs/ directory | `specs/api/`, `specs/data-model/`, `specs/screens/` (ios/android = RN-оверрайды, ADR-014) | Architect (00), Designer (10), RN-Frontend (40) |
| RULE-7 | Single source of truth | `.gigacode/rules/`, `PROJECT-CHECKPOINT.md` | Все роли |
| RULE-8 | Sprint capacity | `30-planning.md`, `70-techdebt.md` | Planner (30), TechDebt-Owner (70) |
| RULE-9 | Archive search | `backups/`, `.git/` | Все роли |
| RULE-10 | Naming convention | Все файлы проекта | Все роли |
| RULE-11 | PROJECT-CHECKPOINT.md (состояние+окно v2.0) | Корень проекта; архив истории `docs/archive/checkpoint-history.md` | Process-Owner (90) |
| RULE-12 | (этот файл) | `.gigacode/rules/` | Process-Owner (90) |
| RULE-13 | TOKEN-METRICS.md, logs/ | `scripts/`, `logs/` | Process-Owner (90) |
| RULE-14 | Agent contracts | `docs/agent-profiles/` (вкл. AGENT-RN-018), `10-roles.md` | Process-Owner (90), Architect (00) |
| RULE-15.1 (автономия) | правки файлов, команды, коммиты по зонам плана | `docs/why/commit-autonomy-l1.md`, `40-workflow.md` | Все роли |
| RULE-15.2 (остановка) | L3, push/удаление, финализация | `80-escalation.md`, RULE-3 §3.1 | Process-Owner (90), Human PO |
| RULE-15.3 (уровень клиента) | диалоги сохранения/команд в GigaCode-клиенте | `docs/why/commit-autonomy-l1.md` | Human PO (настройки IDE) |

### Role Contracts (10-roles.md)

| Роль | Правила | Зона |
|------|---------|------|
| Planner (30) | RULE-1, RULE-8, RULE-30 | `20-scope.md`, `30-planning.md` |
| Architect (00) | RULE-1, RULE-6, RULE-14 | `00-project.md`, `specs/` |
| Web-Frontend (40) | RULE-2, RULE-5, RULE-10 | `src/web/` |
| RN-Frontend (40) | RULE-2, RULE-5, RULE-6, RULE-10 | `src/mobile-rn/` (создаётся, Sprint 24) |
| Implementer (40) | RULE-1, RULE-2, RULE-5, RULE-10 | `src/backend/` |
| Tester (50) | RULE-5.2, RULE-50 | `60-defects.md`, `50-testing.md` |
| Reviewer (40) | RULE-1, RULE-5 | `DEVELOPMENT-PROTOCOL.md` |
| Defect-Owner (60) | RULE-5.2, RULE-60 | `60-defects.md` |
| TechDebt-Owner (70) | RULE-8, RULE-70 | `70-techdebt.md` |
| SRE-Engineer (45) | RULE-5, RULE-10 | `infrastructure/`, `scripts/` |
| Data-Engineer (45) | RULE-2, RULE-10 | `src/backend/alembic/` |
| Release-Manager (45) | RULE-5, RULE-10 | `backups/` |
| Performance-Engineer (50) | RULE-5 | `scripts/` |
| Process-Owner (90) | RULE-3, RULE-11, RULE-12, RULE-13, RULE-14 | Все правила |

---

## Контроль каждую пятницу

**Ответственный:** Process-Owner (90)
**Триггер:** каждый пятничный день
**Действия:**

1. Проверить что каждое правило из `.gigacode/rules/` имеет привязку к артефакту
2. Проверить что каждая роль из `10-roles.md` имеет набор правил
3. Проверить что нет "висячих" правил (без артефакта)
4. Проверить что нет "висящих" артефактов (без правила)
5. Обновить `ROLE-ANALYSIS-v2.0.md` если есть изменения

**Результат:** запись в `90-retrospective.md` (метрика Rule-Artifact Compliance).

---

## Правила

- **RULE-BIND-01:** Каждое правило должно иметь хотя бы один артефакт и одну роль.
- **RULE-BIND-02:** Каждая роль должна иметь хотя бы одно правило.
- **RULE-BIND-03:** Артефакт может иметь несколько правил.
- **RULE-BIND-04:** Изменение правила → обновление этой матрицы в том же коммите.
- **RULE-BIND-05:** Контроль каждую пятницу — обязательный.

---

**Владелец:** Process-Owner (90)
**Связанные файлы:** `00-project.md`, `10-roles.md`, `90-retrospective.md`, `docs/agent-profiles/ROLE-ANALYSIS-v2.0.md`
