# Quality Gate Definitions — АвтоКулибин (DTSNSSUM)

**Дата:** 2026-09-28  
**Версия:** 1.0

---

## General Rules

1. **Phase N+1 НЕ начинается**, пока Quality Gate фазы N не вернёт `excellent` или `good`.
2. **FAIL** → retry node (максимум 2 retry). После 2 fails → escalate to PM → Human.
3. **NEEDS_REVISION** → retry node (без лимита, но PM логирует паттерн).
4. **Human-in-the-loop** на каждом QG для P0 агентов.

---

## Quality Gate by Phase

### Phase 0 → Phase 1 (PM → Architect)

| #   | Критерий | Проверка | Pass |
|-----|----------|----------|------|
| QG-0.1 | Sprint backlog не пустой | len(backlog) ≥ 3 | ✓ |
| QG-0.2 | Каждая задача имеет title | title != "" | ✓ |
| QG-0.3 | Каждая задача имеет assigned_to | assigned_to в допустимом списке | ✓ |
| QG-0.4 | Каждая задача имеет priority | priority ∈ {critical, high, medium, low} | ✓ |
| QG-0.5 | Каждая задача имеет acceptance_criteria | len(acceptance_criteria) ≥ 1 | ✓ |
| QG-0.6 | Задачи ≤ 8 hours (≤ 8 sp) | estimated_sprint_points ≤ 8 | ✓ |
| QG-0.7 | Нет циклических зависимостей | topological sort valid | ✓ |
| QG-0.8 | Blockers = 0 или все эскалированы | len(blockers) == 0 | ✓ |
| QG-0.9 | Requirements Traceability Matrix создана | RTM document exists | ✓ |
| QG-0.10 | User Stories с Gherkin AC | Stories документ exists | ✓ |

**Grade thresholds:**
- `excellent`: все 10 критериев passed
- `good`: 8-9 критериев passed
- `needs_revision`: 5-7 passed → retry
- `failed`: < 5 passed

---

### Phase 1 → Phase 2 (Architect + Security + Designer → Backend + DB + RN-Frontend)

| #   | Agent | Критерий | Pass |
|-----|-------|----------|------|
| QG-1.1 | Architect | API contract valid (openapi-spec-validator) | ✓ |
| QG-1.2 | Architect | ERD coverage ≥ 95% entities | ✓ |
| QG-1.3 | Architect | Data model JSON Schema exists | ✓ |
| QG-1.4 | Security | 0 critical vulns (STRIDE) | ✓ |
| QG-1.5 | Security | 0 high vulns (STRIDE) | ✓ |
| QG-1.6 | Security | 152-ФЗ compliance check done | ✓ |
| QG-1.7 | Security | Security requirements passed to Backend | ✓ |
| QG-1.8 | Designer | All MVP screens specified | ✓ |
| QG-1.9 | Designer | Design tokens JSON exists | ✓ |
| QG-1.10 | Designer | WCAG 2.1 AA compliance | ✓ |

**Grade thresholds:**
- `excellent`: все 10 passed
- `good`: 8-9 passed
- `needs_revision`: 6-7 passed → retry
- `failed`: < 6 passed

---

### Phase 2 → Phase 3 (Implementation → AI)

| #   | Agent | Критерий | Pass |
|-----|-------|----------|------|
| QG-2.1 | Backend | Code not empty (all modules scaffolded) | ✓ |
| QG-2.2 | Backend | Unit tests exist for all modules | ✓ |
| QG-2.3 | Backend | Auth (JWT) implemented and tested | ✓ |
| QG-2.4 | Backend | Integration tests exist | ✓ |
| QG-2.5 | DB | CREATE TABLE statements exist | ✓ |
| QG-2.6 | DB | Migrations reversible (up/down) | ✓ |
| QG-2.7 | DB | pgvector extension configured | ✓ |
| QG-2.8 | Mobile RN | RN-экраны (expo-router) существуют для всех MVP-экранов | ✓ |
| QG-2.9 | Mobile RN | api-client + SSE-парсер поверх fetch реализованы (ADR-013) | ✓ |
| QG-2.10 | Mobile RN (iOS) | Jest + @testing-library/react-native существуют, coverage ≥ 80% | ✓ |
| QG-2.11 | Mobile RN | Платформенные оверрайды ios/ реализованы (Platform.select) | ✓ |
| QG-2.12 | Mobile RN | Retry/backoff и обработка ошибок сети реализованы | ✓ |
| QG-2.13 | Mobile RN (Android) | Jest-тесты существуют; EAS dev-сборка устанавливается | ✓ |
| QG-2.14 | DevOps | Helm charts exist (deployment, service, ingress) | ✓ |
| QG-2.15 | DevOps | CI/CD pipeline exists and green | ✓ |
| QG-2.16 | DevOps | Monitoring (Prometheus) configured | ✓ |

**Grade thresholds:**
- `excellent`: все 16 passed
- `good`: 13-15 passed
- `needs_revision`: 9-12 passed → retry
- `failed`: < 9 passed

---

### Phase 3 → Phase 4 (AI → QA + BusTester)

| #   | Agent | Критерий | Pass |
|-----|-------|----------|------|
| QG-3.1 | AI | diagnostic_prompt not empty | ✓ |
| QG-3.2 | AI | KB schema designed | ✓ |
| QG-3.3 | AI | RAG pipeline returns relevant results | ✓ |
| QG-3.4 | AI | Anti-injection guardrails stress-tested | ✓ |
| QG-3.5 | AI | GigaChat production connected (or mock confirmed) | ✓ |
| QG-3.6 | AI | 5 domain agents coordinated via Diagnostician | ✓ |

**Grade thresholds:**
- `excellent`: все 6 passed
- `good`: 5 passed
- `needs_revision`: 3-4 passed → retry
- `failed`: < 3 passed

---

### Phase 4 → Completed (QA + BusTester → Release)

| #   | Agent | Критерий | Pass |
|-----|-------|----------|------|
| QG-4.1 | QA | All test cases pass (≥ 95% pass rate) | ✓ |
| QG-4.2 | QA | API coverage ≥ 80% | ✓ |
| QG-4.3 | QA | Unit coverage ≥ 80% | ✓ |
| QG-4.4 | QA | Critical/high bugs = 0 | ✓ |
| QG-4.5 | BusTester | All BRD requirements validated | ✓ |
| QG-4.6 | BusTester | Gherkin scenarios exist for all MVP stories | ✓ |
| QG-4.7 | BusTester | Gap analysis: coverage ≥ 95% | ✓ |
| QG-4.8 | BusTester | E2E acceptance passed | ✓ |

**Grade thresholds:**
- `excellent`: все 8 passed
- `good`: 7 passed
- `needs_revision`: 5-6 passed → retry
- `failed`: < 5 passed

---

### Final Gate (All Phases)

| #   | Критерий | Pass |
|-----|----------|------|
| FG-1 | pm_quality ∈ {excellent, good} | ✓ |
| FG-2 | architect_quality ∈ {excellent, good} | ✓ |
| FG-3 | security_quality ∈ {excellent, good} | ✓ |
| FG-4 | designer_quality ∈ {excellent, good} | ✓ |
| FG-5 | backend_quality ∈ {excellent, good} | ✓ |
| FG-6 | db_quality ∈ {excellent, good} | ✓ |
| FG-7 | ios_quality ∈ {excellent, good} | ✓ |
| FG-8 | android_quality ∈ {excellent, good} | ✓ |

> **Ред. v16.0 (ADR-014):** ios_quality / android_quality = качество сборки единого RN-приложения на соответствующей платформе (EAS-сборки), не отдельных нативных клиентов. Имена полей сохранены для совместимости скоринга.
| FG-9 | devops_quality ∈ {excellent, good} | ✓ |
| FG-10 | ai_quality ∈ {excellent, good} | ✓ |
| FG-11 | bustester_quality ∈ {excellent, good} | ✓ |
| FG-12 | Все outputs non-null | ✓ |
| FG-13 | Zero critical/high bugs | ✓ |

**Release Decision:**
- `approved`: все 13 passed → deploy to prod
- `needs_revision`: 10-12 passed → fix remaining, re-QG
- `failed`: < 10 passed → BLOCK release, escalate to Human
