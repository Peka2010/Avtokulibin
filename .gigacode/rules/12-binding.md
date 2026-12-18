# 12 — Binding: Rule-to-Artifact Mapping

**Дата создания:** 2026-12-11 (Session 2612111)
**Версия:** 1.8.0 (Session 91, 2026-12-17 — **L3-18 / ADR-023**: удалённое рабочее место на dev-ВМ, разрывы G-43/G-44, доступы №14–15) · 1.7.0 (Session 91, 2026-12-17 — **L3-17**: архитектура контура исполнения, носитель `infrastructure/DEPLOYMENT-ARCHITECTURE.md` (APPROVED); редакция RULE-1 (монорепо + фильтры CI по путям); гейты `secret-scan`, `prod-approval`, `artifact-s3`; gaps G-40…G-42; ADR-024/ADR-025) · 1.6.0 (Session 90, 2026-12-16 — RULE-16 «дешифровка идентификаторов» (L3-16), rationale `docs/why/identifier-decoding.md`; process-ярус 2.2.0) · 1.5.0 (Session 89, 2026-12-15 — трек SDD v2.1.0: навигация и индексы (`NAVIGACIYA.md`, `scripts/audit-rules-pointers.ps1`, гейт `nav-audit`; TD-22 / G-38) · 1.4.0 (Session 88, 2026-12-14 — этап E3: ярусы `13-runtime.md`/`14-reglament.md`, спеки в `main`, зеркалирование вместо локального рабочего дерева) · 1.3.0 (Session 87, RULE-15.1/15.2) · 1.2.0 · 1.1.0 (Session 84, ADR-014)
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
| RULE-1 (редакция L3-17) | Branch scope → scope по путям в монорепо | `src/backend/`, `src/web/`, `src/mobile-rn/`, `deploy/`, `.gitverse/workflows/` | Architect (00), Implementer (40), SRE-Engineer (45) |
| Архитектура контура (L3-17) | носитель проекта развёртывания + следствие для реестров | `infrastructure/DEPLOYMENT-ARCHITECTURE.md`, `ADR-INDEX.md` (ADR-024/025), `20-scope.md` (G-40…G-42) | Architect (00), SRE-Engineer (45) |
| Удалённое рабочее место (L3-18) | ADR-023 Accepted: агент и рабочее дерево на dev-ВМ cloud.ru, локальная машина — тонкий клиент | `ADR-INDEX.md` (ADR-023), `20-scope.md` (G-43, G-44), `infrastructure/SECRETS-REGISTRY.md` (№14–15), `13-runtime.md` §13.9 | SRE-Engineer (45), Human PO |
| Гейты `secret-scan`, `prod-approval`, `artifact-s3` | 50-testing §CI-гейты, TD-20, RULE-5 (секреты вне индекса) | `.gitverse/workflows/spec-validate.yaml`, `.gitverse/workflows/backend-deploy.yaml`, S3-бакет артефактов (G-41) | SRE-Engineer (45), Tester (50), Security (00) |
| RULE-2 | Filename convention | Все файлы проекта | Все роли |
| RULE-3 | PROJECT-CHECKPOINT.md, checkpoint-history | Корень проекта; `docs/archive/checkpoint-history.md`, `docs/sessions/` | Process-Owner (90) |
| RULE-4 | Screen specs, UI prototypes | `specs/screens/` | Designer (10) |
| RULE-5 | Protected files + снапшоты | `src/web/`, `src/backend/`, `specs/` (в `main` после E4), `.gitverse/workflows/`, S3/зеркало | Implementer (40), Reviewer (40), SRE-Engineer (45) |
| RULE-5.2 | 60-defects.md | Корень проекта | Tester (50) |
| RULE-6 | specs/ directory | `specs/api/`, `specs/data-model/`, `specs/screens/` (носитель — `main`, ADR-017; ios/android = RN-оверрайды, ADR-014), `open-spec.json` | Architect (00), Designer (10), RN-Frontend (40) |
| RULE-7 | Single source of truth | `.gigacode/rules/`, `PROJECT-CHECKPOINT.md` | Все роли |
| RULE-8 | Sprint capacity | `30-planning.md`, `70-techdebt.md` | Planner (30), TechDebt-Owner (70) |
| RULE-9 | Archive search | `backups/`, `.git/` | Все роли |
| RULE-10 | Naming convention | Все файлы проекта | Все роли |
| RULE-11 | PROJECT-CHECKPOINT.md (состояние+окно v2.0) | Корень проекта; архив истории `docs/archive/checkpoint-history.md` | Process-Owner (90) |
| RULE-12 | (этот файл) | `.gigacode/rules/` | Process-Owner (90) |
| RULE-13 | TOKEN-METRICS.md, logs/ | `scripts/`, `logs/`, `logs/sources/`, `scripts/collect-usage.ps1` (TD-16) | Process-Owner (90), SRE-Engineer (45) |
| Runtime (`13-runtime.md`) | реестр задач, статусы, Quality Grade, SLA, границы автономии headless, раннеры | `docs/agent-queue/`, `docs/agent-runs/`, `.gitverse/workflows/`, `logs/token-consumption.csv`, `infrastructure/SECRETS-REGISTRY.md` | SRE-Engineer (45), Process-Owner (90) |
| Reglament (`14-reglament.md`) | активации ролей, навыки, протокол конфликта, контуры ревизии | `10-roles.md`, `docs/escalations/ESC-{N}.md`, `skills/`, `90-retrospective.md`, `docs/agent-runs/` | Process-Owner (90), Planner (30) |
| Манифест фреймворка | ярусы и версии `autokulibin-sdd` | `.gigacode/framework.md`, `ADR-INDEX.md` (ADR-017…ADR-021) | Process-Owner (90), Architect (00) |
| Навигация и индексы (трек SDD v2.1.0) | RULE-7 (единственная карта носителей) + хаб как точка входа | `NAVIGACIYA.md`, `README.md`, `specs/INDEX.md`, `ADR-INDEX.md`, `docs/archive/legacy/navigators-2026-11/`, `scripts/audit-rules-pointers.ps1` | Process-Owner (90), Architect (00) |
| Гейт `nav-audit` | Runtime (`13-runtime.md` §13.4–13.6), гейт 50-testing | `.gitverse/workflows/spec-validate.yaml`, `open-spec.json` (`ci_integration.nav_audit`), `docs/agent-runs/` | SRE-Engineer (45), Tester (50) |
| RULE-14 | Agent contracts | `docs/agent-profiles/` (вкл. AGENT-RN-018), `10-roles.md` | Process-Owner (90), Architect (00) |
| RULE-15.1 (автономия) | правки файлов, команды, коммиты по зонам плана | `docs/why/commit-autonomy-l1.md`, `40-workflow.md` | Все роли |
| RULE-15.2 (остановка) | L3, push/удаление, финализация | `80-escalation.md`, RULE-3 §3.1 | Process-Owner (90), Human PO |
| RULE-15.3 (уровень клиента) | диалоги сохранения/команд в GigaCode-клиенте | `docs/why/commit-autonomy-l1.md` | Human PO (настройки IDE) |
| RULE-16 (дешифровка) | идентификаторы реестров с пояснением смысла при первом упоминании (ответы PO, отчёты, документы) | `docs/why/identifier-decoding.md`, `NAVIGACIYA.md`, реестры `20/60/70/80`, `ADR-INDEX.md`, `docs/agent-queue/` | Все роли; контроль Process-Owner (90) |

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
| SRE-Engineer (45) | RULE-5, RULE-10, Runtime, Reglament | `infrastructure/`, `scripts/`, `.gitverse/workflows/` |
| Data-Engineer (45) | RULE-2, RULE-10 | `src/backend/alembic/` |
| Release-Manager (45) | RULE-5, RULE-10 | `backups/` |
| Performance-Engineer (50) | RULE-5 | `scripts/` |
| Process-Owner (90) | RULE-3, RULE-11, RULE-12, RULE-13, RULE-14, RULE-16 | Все правила |

---

## Контроль каждую пятницу

**Ответственный:** Process-Owner (90)
**Триггер:** каждый пятничный день
**Действия:**

1. Проверить что каждое правило из `.gigacode/rules/` имеет привязку к артефакту
2. Проверить что каждая роль из `10-roles.md` имеет набор правил
3. Проверить что нет "висячих" правил (без артефакта)
4. Проверить что нет "висящих" артефактов (без правила)
5. Обновить `docs/agent-profiles/ROLE-ANALYSIS-v2.1.md` если есть изменения (v2.0 — история)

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
**Связанные файлы:** `00-project.md`, `10-roles.md`, `13-runtime.md`, `14-reglament.md`, `90-retrospective.md`, `.gigacode/framework.md`, `docs/agent-profiles/ROLE-ANALYSIS-v2.1.md`
