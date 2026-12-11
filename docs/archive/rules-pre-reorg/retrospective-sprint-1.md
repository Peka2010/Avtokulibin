# Ретроспектива Sprint 1 — АвтоКулибин

**Дата:** 2026-09-29
**Спринт:** Sprint 1 (Auth + Users + Mobile Foundation)
**Участники:** Backend Agent, iOS Agent, Android Agent, DevOps Agent
**Результат:** 22/24 tasks (92%), 55 findings найдено, 49 — в контроле команды

---

## 📊 Итоги Sprint 1

| Метрика | Значение |
|---------|----------|
| Выполнено задач | 22/24 (92%) |
| Найдено findings | 55 (Backend: 21, Mobile: 20, Infra: 14) |
| P0 BLOCKING | 8 (Backend: 3, Mobile: 3, Infra: 2) |
| P1 HIGH | 19 (Backend: 7, Mobile: 7, Infra: 5) |
| P2 MEDIUM | 18 (Backend: 7, Mobile: 7, Infra: 4) |
| P3 LOW | 10 (Backend: 4, Mobile: 3, Infra: 3) |
| **В контроле команды** | **49/55 (89%)** |
| Вне контроля (архитектура/процессы) | 6/55 (11%) |

---

## 🔍 Круги влияния

### Circle of Control (команда может решить сейчас)

| # | Проблема | Кто | Severity | Sprint |
|---|----------|-----|----------|--------|
| 1 | JWT secret hardcoded default | Backend | P0 | **2 (priority 1)** |
| 2 | Redis DB lock TTL mismatch (300s vs 1800s) | Backend | P0 | **2 (priority 1)** |
| 3 | TokenRefresher P0 crash (iOS double-resume) | iOS | P0 | **2 (priority 1)** |
| 4 | TokenRefresher P0 race (Android SharedFlow gap) | Android | P0 | **2 (priority 1)** |
| 5 | TokenRevoked never thrown | Android | P0 | **2 (priority 1)** |
| 6 | Backend can't start (missing secret key) | DevOps | P0 | **2 (priority 1)** |
| 7 | Backend can't start (missing ServiceAccount) | DevOps | P0 | **2 (priority 1)** |
| 8 | Rate limiting fail-open on Redis down | Backend | P1 | **2** |
| 9 | Token refresh SETNX without rotation | Backend | P1 | **2** |
| 10 | Password complexity not enforced | Backend | P1 | **2** |
| 11 | Deep link patterns (both platforms) | iOS+Android | P1 | **2** |
| 12 | CI SARIF format mismatch | DevOps | P1 | **2** |
| 13 | IFT/prod values Go template syntax error | DevOps | P1 | **2** |
| 14 | Accessibility labels missing | iOS+Android | P2 | **2** |
| 15 | Session cleanup batch locking | Backend | P2 | **2** |

### Circle of Concern (архитектура/процессы, решение в Sprint 2+)

| # | Проблема | Причина | Sprint |
|---|----------|---------|--------|
| 1 | Vault интеграция Sprint 6+ → hardcoded секреты | Sprint 0 architectural decision | Sprint 2+ (migration plan) |
| 2 | Open registration abuse risk | Auth architecture gap | Sprint 3 |
| 3 | No audit log table | Missing Sprint 1 schema | Sprint 3 |
| 4 | No platform-specific deep link spec | Missing Sprint 1 documentation | Sprint 2 (document) |
| 5 | No token refresh reference impl | Shared architecture gap | Sprint 2 (create) |
| 6 | No Helm template CI gate | Pipeline architecture | **2 (priority 2)** |

---

## 🎯 Root Cause Analysis — Sprint 1

### RC-1: Redis как best-effort cache вместо correctness primitive (Backend)
**Найденные проблемы:** BACKEND-003, BACKEND-004, BACKEND-006, BACKEND-007, BACKEND-015
**Описание:** Redis state (locks, counters, TTLs) treated as disposable. TTL mismatch, fail-open rate limiter, non-atomic TOCTOU patterns.
**Масштаб:** 5 из 21 finding (24% Backend issues)
**Решение:** Все Redis state — атомарные операции, fail-closed fallback, единый источник TTL

### RC-2: Security defense-in-depth не применялась (Backend)
**Найденные проблемы:** BACKEND-001, BACKEND-002, BACKEND-009, BACKEND-010
**Описание:** Happy-path first, security last. Hardcoded secrets, open registration, timing attacks, no password policy.
**Масштаб:** 4 из 21 finding (19% Backend issues)
**Решение:** Security checklist для PR, fail-closed defaults, vault migration plan

### RC-3: TokenRefresher — shared architectural risk (iOS + Android)
**Найденные проблемы:** MOBILE-001, MOBILE-002, MOBILE-003
**Описание:** P0 race conditions на обеих платформах. Один общий компонент с неопределённым поведением при concurrent refresh.
**Масштаб:** 3 P0 из 3 Mobile P0 (100%)
**Решение:** Reference implementation от Architect, cross-platform review

### RC-4: Design token verification не проводилась (iOS + Android)
**Найденные проблемы:** MOBILE-008, MOBILE-009, MOBILE-016, MOBILE-017
**Описание:** Design tokens транскрибированы из memory без проверки spec. Неправильные инициализаторы, размеры, shapes.
**Масштаб:** 4 finding, оба平台的
**Решение:** Side-by-side token verification перед merge

### RC-5: Helm chart template validation отсутствует (DevOps)
**Найденные проблемы:** INFRA-001, INFRA-002, INFRA-004, PIPE-001, PIPE-002
**Описание:** Helm templates deploy без `helm template` dry-run. Nond-existent secret keys, wrong Go template syntax, missing ServiceAccount.
**Масштаб:** 5 из 14 findings (36% Infra issues)
**Решение:** `helm template --strict` в CI before merge

### RC-6: Accessibility ignored by both platforms (iOS + Android)
**Найденные проблемы:** MOBILE-011 (both)
**Описание:** Ни одна accessibility label не добавлена. Protocol требует, Sprint 1 acceptance criteria не включила.
**Масштаб:** 1 finding но affects all interactive elements
**Решение:** Accessibility как blocking acceptance criterion для всех UI tasks

---

## 📋 NEW Sprint 2 Tasks (из Retrospective)

### Priority 1: Blocking P0 Issues (must fix before new feature work)

| # | Task | Tags | Source | Description |
|---|------|------|--------|-------------|
| **2.0-01** | Fix JWT secret — move to env var | `[P0]` `[SEC]` | BACKEND-001 | Replace hardcoded `JWT_SECRET` default with env-var-only (no default). Validate at startup. |
| **2.0-02** | Fix Redis TTL mismatch | `[P0]` `[SEC]` | BACKEND-003 | Align `PHONE_LOCK_TTL` (Redis) with `PHONE_LOCK_DURATION_MINUTES` (DB). Use single source. |
| **2.0-03** | Fix iOS TokenRefresher crash | `[P0]` `[MOB]` | MOBILE-001 | Guard continuation against double-resume. Remove unnecessary NSLock. |
| **2.0-04** | Fix Android TokenRefresher race | `[P0]` `[MOB]` | MOBILE-002 | Use `synchronized` block for TOCTOU. Fix `replay = 1` on SharedFlow. |
| **2.0-05** | Wire TokenRevoked error | `[P0]` `[MOB]` | MOBILE-003 | TokenRevoked must be thrown when refresh returns 401. |
| **2.0-06** | Fix missing secret key `database-url-pgbouncer` | `[P0]` `[INFRA]` | INFRA-001 | Add key to Secret template. Backend cannot start without it. |
| **2.0-07** | Create ServiceAccount template | `[P0]` `[INFRA]` | INFRA-002 | Add `templates/serviceaccount.yaml`. |
| **2.0-08** | Add `helm template` CI gate | `[P0]` `[INFRA]` | PIPE-002 | Run `helm template --strict` before merge. Prevents P0 infra from reaching main. |

### Priority 2: High Severity Issues

| # | Task | Tags | Source | Description |
|---|------|------|--------|-------------|
| **2.0-09** | Rate limiting fail-closed | `[P1]` `[SEC]` | BACKEND-006, BACKEND-007 | Fail-closed on Redis down. In-memory fallback or deny request. |
| **2.0-10** | Token refresh rotation | `[P1]` `[MVP]` | BACKEND-008 | When lock acquired, rotate refresh token (revoke old, issue new). |
| **2.0-11** | Password complexity validation | `[P1]` `[SEC]` | BACKEND-010 | Enforce uppercase, lowercase, digit, min 8 chars. |
| **2.0-12** | Timing-safe token comparison | `[P1]` `[SEC]` | BACKEND-009 | Use `hmac.compare_digest` for hash comparisons. |
| **2.0-13** | Session cleanup batching | `[P1]` `[MVP]` | BACKEND-015 | 1000-row batches with sleep between iterations. |
| **2.0-14** | Deep link navigation spec | `[P1]` `[MOB]` | MOBILE-004, MOBILE-005 | Document and fix deep link patterns per platform. |
| **2.0-15** | CI SARIF format fix | `[P1]` `[INFRA]` | CI-001 | Bandit output `--format sarif`, upload correct file. |
| **2.0-16** | Fix IFT/prod values Go template | `[P1]` `[INFRA]` | INFRA-004 | `.Values.chart.appVersion` → `.Chart.AppVersion`. |
| **2.0-17** | Add accessibility labels | `[P2]` `[MOB]` | MOBILE-011 | All interactive elements need accessibility support. |
| **2.0-18** | Validate secrets — add DATABASE_URL | `[P2]` `[SEC]` | CONFIG-001 | Extend `_validate_secrets` to DATABASE_URL. |
| **2.0-19** | NetworkPolicy template | `[P3]` `[INFRA]` | INFRA-008 | Create template for `networkPolicies.enabled`. |

---

## 📋 Technical Debt from Sprint 1 (moved to Sprint 2)

### Deferred from Sprint 1

| # | Task | Original Sprint | Priority | Description |
|---|------|-----------------|----------|-------------|
| **TD-01** | Cars CRUD (Backend) | Sprint 1.4 | P1 | Create, list, update, delete with ownership check + VIN encryption |
| **TD-02** | Unit tests for auth | Sprint 1.10 | P1 | Coverage ≥ 80%, failure-path tests included |
| **TD-03** | Phone masking fix | Sprint 1 (finding) | P2 | Mask area code, show only last 2-4 digits |
| **TD-04** | Open registration gate | Sprint 1 (finding) | P2 | Feature flag or admin approval for new accounts |
| **TD-05** | All-sessions logout | Sprint 1 (finding) | P2 | Revoke all refresh tokens on logout |
| **TD-06** | Display_name validation | Sprint 1 (finding) | P2 | Strip HTML, reject injection vectors |
| **TD-07** | Modulo bias fix | Sprint 1 (finding) | P3 | Use `secrets.randbelow(1000000)` instead of `%` |
| **TD-08** | Audit logging | Sprint 1 (finding) | P3 | Structured audit event system |
| **TD-09** | MinIO replicas fix | Sprint 1 (finding) | P2 | Set default replicas=1 for single-node |
| **TD-10** | MinIO health probes | Sprint 0 (finding) | P2 | Already fixed in Sprint 1 |
| **TD-11** | Dev fallback secrets hardened | Sprint 1 (finding) | P2 | Add WARNING comments, secrets references |
| **TD-12** | M012 deduplicate function | Sprint 1 (finding) | P2 | Already fixed in Sprint 1 |

### Retrospective-Driven Technical Debt

| # | Task | Source | Priority | Description |
|---|------|--------|----------|-------------|
| **RD-01** | Create token refresh reference implementation | RC-3 | P1 | Architect to produce Swift + Kotlin ref impl for TokenRefresher |
| **RD-02** | Document platform-specific deep link patterns | RC-4 | P2 | Architect to publish TabView/NavHost patterns |
| **RD-03** | Cross-platform design token verification process | RC-4 | P2 | Create verification checklist for design tokens |
| **RD-04** | Security checklist for PR template | RC-2 | P2 | Add auth-specific checklist to PR template |
| **RD-05** | Values JSON schema for Helm chart | RC-5 | P2 | Add values.schema.json to catch structural issues at lint time |
| **RD-06** | Secrets scaffold/fixture for CI | RC-5 | P2 | `test-secrets.yaml` for CI helm template |
| **RD-07** | Shared constants module (TTLs, limits) | RC-1 | P2 | Single config for all security constants |

---

## 📊 Sprint 2 Updated Plan (with Retro Tasks)

| Sprint | SP | MVP | Mobile | Infra | Security | Status |
|--------|----|-----|--------|-------|----------|--------|
| 0 | 89 | 2 | — | 9 | 2 | ✅ Done |
| **1** | **155** | **4** | **3** | **10** | **4** | **✅ Done (22/24)** |
| **2 (updated)** | **100 → 120** | **4** | **5** | **1** | **—** | **P1 tasks + Retro + Tech Debt** |

---

## 🔄 Процесс ретроспективы (регулярный)

**Запуск:** После завершения каждого спринта (до начала следующего).

### Шаги:

1. **Code Review** — 4 агента-валидатора (Backend, iOS, Android, DevOps) проводят ревью всех артефактов спринта
2. **Root Cause Analysis** — Каждый агент определяет топ-3 корневые причины найденных проблем
3. **Circle Mapping** — Проблемы классифицируются: Circle of Control (можно решить сейчас) vs Circle of Concern (архитектура/процессы)
4. **Retro Findings** — Все проблемы из Control круга → задачи для следующего спринта
5. **Tech Debt Migration** — Deferred tasks из текущего спринта + Retro findings → бэклог следующего спринта
6. **Priority Assignment** — См. правила приоритизации ниже
7. **Documentation** — Обновить Sprints.md и CHECKPOINT.md

### Правила приоритизации Sprint N+1:

1. **Высший приоритет:** Blocking P0 / Critical issues из Sprint N
2. **Второй приоритет:** Sprint N+1 задачи (из плана)
3. **Третий приоритет:** Blocking / Critical issues, обнаруженные в ходе Sprint N
4. **Четвёртый приоритет:** Оставшиеся Technical Debt из Sprint N
5. **Низший приоритет:** Low severity / cosmetic issues

### Правила включения в бэклог:

| Тип задачи | Критерий включения |
|------------|-------------------|
| P0 BLOCKING | Обязательно. Не решено в текущем спринте. |
| P1 HIGH | Обязательно если: блокирует новый функционал или создаёт security risk. |
| P2 MEDIUM | По усмотрению. Если можно решить без блокировки других задач — в Sprint N+2. |
| P3 LOW | Не включать без явного решения Product Owner. |
| Tech Debt | Включать если: накопилось > 5 задач → приоритизировать по влиянию. |

### Правила исключения из бэклога:

| Тип задачи | Когда исключать |
|------------|----------------|
| P0 BLOCKING | Только если исправлено в текущем спринте. |
| P1 HIGH | Если больше не актуально (архитектура изменилась). |
| P2/P3 | По решению команды на планировании Sprint N+1. |

---

## 📝 Action Items из ретроспективы

| # | Action | Owner | Deadline |
|---|--------|-------|----------|
| 1 | Create Sprint 2 backlog с Retro tasks | Architect | Now |
| 2 | Publish TokenRefresher reference impl | Architect | Sprint 2 start |
| 3 | Create PR template с Security checklist | DevOps | Sprint 2 |
| 4 | Create Helm values.json schema | DevOps | Sprint 2 |
| 5 | Design token verification process | iOS + Android | Sprint 2 start |
| 6 | Accessibility requirements as blocking criterion | PM | Для Sprint 2+ |

---

## 📈 Метрики качества Sprint 1

| Метрика | Значение | Цель | Статус |
|---------|----------|------|--------|
| Tasks completed | 22/24 (92%) | ≥ 80% | ✅ |
| Findings per task | 55/22 = 2.5 | < 1.5 | ⚠️ |
| P0 findings | 8 | 0 | ❌ |
| P1 findings | 19 | ≤ 10 | ⚠️ |
| Technical debt carried | 12 | ≤ 5 | ⚠️ |
| Retro-driven tasks added | 19 | N/A | ✅ |

**Ключевой вывод:** Высокий ratio findings/tasks (2.5x) и 8 P0 findings указывают на системные process-проблемы:
- Отсутствие предварительного code review перед merge
- Нет автоматических CI-gate для инфраструктурных изменений
- Design token verification не был частью acceptance criteria
- Accessibility не включён как blocking criterion
- Redis patterns не были изучены перед реализацией

---

## 🎓 Key Takeaways

1. **Redis state — не кеш, а авторитетный источник** — все counter/lock/TTL операции должны быть атомарными и fail-closed
2. **TokenRefresher — shared architectural risk** — требует reference implementation от Architect
3. **Helm chart без `helm template` CI gate — игра в рулетку** — каждый P0 infra finding мог быть пойман за секунды
4. **Design tokens без verification = угадывание** — side-by-side проверка spec обязательна
5. **Accessibility не опционаен** — должен быть blocking criterion в каждом UI-related sprint
6. **"Temporary" security debt должна быть tracked** — никаких "исправим потом" без задачи в бэклоге
