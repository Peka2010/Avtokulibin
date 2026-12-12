# Risk Register — АвтоКулибин (DTSNSSUM)

**Дата:** 2026-09-28
**Версия:** 2.0 (обновлён: mock-first strategy)
**Owner:** PM Agent

> **Moved:** `Fazy/0-Analiz/05-Risk-Register.md` → `05-Risk-Register.md` (root, Session 68)

---

## Стратегия развития (изменено 2026-09-28)

**Mock-first:** Все 78 задач MVP (Sprint 0–5) выполняются полностью на mock.  
Real GigaChat подключается только тогда, когда становится blocking-фактором для дальнейшего развития.

**Что работает на mock:**
- Все API контракты (OpenAPI 3.0) — mock возвращает валидный JSON/YAML/Markdown
- AI промпты и RAG pipeline — mock эмулирует структурированные ответы
- Integration tests — mock имитирует latency (0.5s + jitter)
- Token accounting и cost estimation — mock считает токены и стоимость
- Security testing (anti-injection) — mock возвращает ожидаемые ответы

**Что НЕ работает на mock:**
- Качество AI-ответов (accuracy, relevance) — нужна real модель
- Production latency (p95) — mock latency ≠ реальная сеть
- Production throughput (RPS) — mock не тестирует реальную нагрузку

**Критерий «GigaChat стал blocking»:**
> Реальные ответы модели отличаются от mock-ответов настолько, что app не может предоставлять ценность пользователям (accuracy < порога, latency > SLA, throughput не выдерживает нагрузку).

---

## Методология оценки

| Параметр | Шкала | Описание |
|----------|-------|----------|
| **Вероятность** | H / M / L | High (≥60%), Medium (30-60%), Low (<30%) |
| **Воздействие** | H / M / L | High (блок критического пути), Medium (задержка > 1 спринт), Low (< 1 спринт) |
| **Risk Score** | R = P × I | H×H = Critical, H×M/M×H = High, M×M = Medium, остальное = Low |

---

## Риски Фазы 0-1 (Analysis + Design)

| ID | Риск | Вероятность | Воздействие | Score | Стратегия | Митигация | Owner | Статус |
|----|------|-------------|-------------|-------|-----------|-----------|-------|--------|
| R-01 | GigaChat production endpoint недоступен | L | L | **Low** | Принять | **Decision 2026-09-28:** Mock-first strategy. Разработка на mock до момента, когда real endpoint станет blocking. Connection checklist в `GIGACHAT-API-STATUS.md`. | AI + DevOps | Accepted |
| R-02 | Блок от сетевой команды (NDA, firewall) | L | L | **Low** | Принять | Mock работает без сети. Запросить доступ когда станет blocking. Если навсегда — mock в prod как fallback. | DevOps | Accepted |
| R-03 | 152-ФЗ compliance не пройден на этапе дизайна | M | H | **High** | Митигировать | Security участвует с первого дня. Checklist compliance включён в Design QG. Early review. | Security | Open |
| R-04 | Неясные требования к Admin Panel | M | M | **Medium** | Принять / Митигировать | Для MVP: read-only moderation. Полный scope → Post-MVP. Запросить clarification у PO. | PM | Open |
| R-05 | Гипотеза Г2 (сегмент с ЛК vs без ЛК) не решена | H | M | **High** | Принять | **Decision для MVP:** Фокус на "с ЛК" (основной сегмент). "Без ЛК" → monetization Sprint 5 как optional. | PM + PO | Open |
| R-06 | Метрики NSM (targets) не назначены | M | M | **Medium** | Митигировать | Назначить targets с product owner до Sprint 3. Использовать industry benchmarks как placeholder. | PM | Open |
| R-07 | Пустой бэклог SberTrack | M | M | **Medium** | Митигировать | Ручной бэклог из BRD (45 US, уже создан). Синхронизация с SberTrack когда API доступна. | PM | Open |

---

## Риски Фазы 2 (Implementation)

| ID | Риск | Вероятность | Воздействие | Score | Стратегия | Митигация | Owner | Статус |
|----|------|-------------|-------------|-------|-----------|-----------|-------|--------|
| R-08 | Качество AI ответов ниже порога (≥85%) | M | H | **High** | Митигировать | RAG tuning, prompt iteration цикл. Fallback: "требует СТО" при low confidence. Real GigaChat → валидация качества. | AI | Open |
| R-09 | Рассинхрон iOS/Android с API | M | M | **Medium** | Митигировать | OpenAPI contract first. Mock server для parallel development. Architect validates contracts. | Architect | Open |
| R-10 | PostgreSQL/pgvector производительность | L | H | **Medium** | Мониторить | Load testing на Sprint 2. Indexing strategy на Sprint 0. Scaling plan. | DB | Open |
| R-11 | Покрытие тестов < 80% | M | M | **Medium** | Митигировать | CI/CD gate на coverage. QA начинает тесты параллельно с разработкой. | QA + DevOps | Open |
| R-12 | Рассинхрон дизайна и реализации (iOS vs Android) | M | M | **Medium** | Митигировать | Design tokens как single source of truth. Designer code review для экранов. | Designer | Open |
| R-13 | Документация отстает от кода | M | L | **Low** | Мониторить | Documentation as part of Definition of Done. | Backend + Designer | Open |
| R-27 | **NEW:** Mock-ответы не отражают реальное поведение GigaChat | M | H | **High** | Митигировать | **Стратегия:** Mock-ответы структурированы на основе реальных API контрактов. Когда GigaChat подключается → валидация: если mock ≈ real → ok. Если нет → итерация. Mock + eval framework (TASK-056). | AI | Open |

---

## Риски Фазы 3-4 (AI + Validation)

| ID | Риск | Вероятность | Воздействие | Score | Стратегия | Митигация | Owner | Статус |
|----|------|-------------|-------------|-------|-----------|-----------|-------|--------|
| R-14 | Prompt injection обходит guardrails | M | H | **High** | Митигировать | Anti-injection на Sprint 2 (ранний старт). Stress-test на Sprint 4. Multiple defense layers. | AI | Open |
| R-15 | RAG возвращает нерелевантные результаты | M | M | **Medium** | Митигировать | Eval framework на Sprint 2. KB expansion на Sprint 4. Regular re-indexing. | AI | Open |
| R-16 | Платёжный флоу не проходит PCI DSS | L | H | **Medium** | Митигировать | Security review на Sprint 3. PCI DSS checklist с начала. External audit на Sprint 5. | Security | Open |
| R-17 | BusTester находит критические gap'и | M | M | **Medium** | Принять / Митигировать | Continuous validation: BusTester reviews specs на Sprint 0-1. Gap analysis каждые 2 спринта. | BusTester | Open |
| R-18 | QA не успевает все тесты за спринт | M | L | **Low** | Митигировать | Automated API tests from Sprint 1. Priority: critical path > edge cases. | QA | Open |
| R-28 | **NEW:** Mock в prod — пользователи видят mock-ответы | L | M | **Low** | Митигировать | **Стратегия:** Mock используется для разработки. Перед production → переключение. Если blocking до релиза → использовать mock как interim solution (с уведомлением пользователей). | AI + DevOps | Open |

---

## Риски Фазы 5 (Release)

| ID | Риск | Вероятность | Воздействие | Score | Стратегия | Митигация | Owner | Статус |
|----|------|-------------|-------------|-------|-----------|-----------|-------|--------|
| R-19 | App Store rejection | L | M | **Low** | Митигировать | Pre-submission review. Apple Developer Program с начала. Guidelines compliance. | Designer + iOS | Open |
| R-20 | Google Play rejection | L | M | **Low** | Митигировать | Play Console setup с Sprint 0. Content policy review. Permission audit. | Designer + Android | Open |
| R-21 | Production incident после деплоя | M | H | **High** | Митигировать | Canary deploy (10% → full). Rollback script prepared. Monitoring + alerting from Sprint 0. | DevOps | Open |
| R-22 | SLA не выполняется (latency) | M | M | **Medium** | Митигировать | Performance benchmarks с Sprint 2. Load testing с Sprint 4. Caching strategy. | Backend + DB | Open |
| R-29 | **GigaChat latency выше, чем mock (SLA breach)** ⬆️ | M | H | **High** | Митигировать | **Upgraded 2026-11-05:** Diagnosis is the core product feature. B-006: GigaChat credentials not provisioned (SberCloud). Mock latency = 0.5-2s. Mitigation: Monitor real latency at Sprint 8 connection. If > 3s → streaming response, caching, CDN. If > 10s → caching + queue. | AI + DevOps | **HIGH (2026-11-05)** |
| R-30 | **GigaChat throughput не выдерживает load** | M | H | **High** | Митигировать | **Стратегия:** Mock не тестирует throughput. При подключении → load test. Если bottleneck → rate limiting, caching, queue. | DevOps + AI | Open |

---

## Риски уровня команды / процессов

| ID | Риск | Вероятность | Воздействие | Score | Стратегия | Митигация | Owner | Статус |
|----|------|-------------|-------------|-------|-----------|-----------|-------|--------|
| R-23 | Конфликт между агентами (Architect vs Backend) | M | M | **Medium** | Принять | Conflict protocol в регламенте. Escalation path: Agent → PM → Human. | PM | Open |
| R-24 | Overload агентов P0 (всегда active) | M | M | **Medium** | Митигировать | Balance workload. P1 agents поддерживают P0 при возможности. | PM | Open |
| R-25 | Потеря контекста (LLM context window) | M | L | **Low** | Митигировать | Checkpointers (SQLite → PostgreSQL). State saved every sprint. | DevOps + AI | Open |
| R-26 | Scope creep (Community/Video/Voice в MVP) | H | M | **High** | Защитить | Чёткий MVP scope в Epic. All new features → Post-MVP backlog. | PM | Open |
| R-31 | **Команда привыкает к mock и забывает о production** ⬆️ | M | H | **High** | Митигировать | **Upgraded 2026-11-05:** Sprint 3-6 помечены "COMPLETE", но Sprint 3 только 64% complete. iOS BillingViewModel mock-success, CollectionsView MockCollection. Android App.kt 498 lines, 10+ placeholders. FAKE-REGISTRY: 28 mock, 0 replaced. Mitigation: Track mock replacement rate per sprint. AI agent делает review каждые 2 спринта. | AI | **HIGH (2026-11-05)** |
| R-32 | **NEW (2026-11-05):** Mobile Sprint 3 only 64% complete (Plans say 100%, reality 64%) | L | M | **Medium** | Митигировать | **Fact:** Sprint 3 plan says all 20 screens complete, but S3-05 (Parts Flow) and S3-06 (TechCard+Billing+Profile) still PLANNED. iOS has 47 Swift files but CollectionsView uses MockCollection, BillingViewModel mock-success. Android has 52 Kotlin files but CollectionsScreen is stub, App.kt 498 lines with 10+ placeholders. Mitigation: Sprint 9 Web (W-04/05/06) covers the gap. | PM + QA | **NEW** |
| R-33 | **NEW (2026-11-05):** Web Prototype connects to mock data (not real API) | M | M | **Medium** | Митигировать | **Fact:** Session 40 created index.html SPA with 12 screens, but all use in-memory mock data. No real API calls. Mitigation: Sprint 7 W-01 (Auth API, 5 SP), W-02 (Garage API, 5 SP), W-03 (Diagnosis SSE, 8 SP) connect to real backend. | Frontend | **NEW** |
| R-34 | **NEW (2026-11-05):** Helm charts never tested on SberCloud | H | H | **High** | Митигировать | **Fact:** Infrastructure deployed to Docker Compose only. SberCloud K8s not validated. Helm charts exist but no actual deployment. Mitigation: Sprint 13 dry-run on staging K8s. Validate DNS, TLS, NetworkPolicies. | DevOps | **NEW** |
| R-35 | **NEW (2026-11-05):** Mock-first strategy created false confidence in completion | M | H | **High** | Митигировать | **Fact:** FAKE-REGISTRY.md Replacement Log is empty — 0 of 28 mocks replaced since 2026-10-29. Sprint 5.2 "COMPLETE" but 17 of 20 deferred tasks still mock/stub. Sprint 6 "COMPLETE" but Pre-Release Checklist is NO-GO. Mitigation: Track mock replacement rate per sprint. | PM + AI | **NEW** |
| R-36 | **NEW (2026-11-05):** App Store accounts creation takes 2-4 weeks | H | M | **Medium** | Митигировать | **B-004:** Apple Developer ($99/yr) and Google Play ($25 one-time) not registered. Mitigation: Register immediately if budget approved. | PM | **NEW** |
| R-37 | **NEW (2026-11-05):** Sberbank Acquiring approval for sandbox takes 2-6 weeks | M | H | **Medium** | Митигировать | **B-003:** Payment gateway integration blocked. Mitigation: Submit application early. Alternative: YooKassa sandbox as fallback. | PM + Backend | **NEW** |

---

## Risk Register Summary (Updated 2026-11-05)

| Score | Count | Risks |
|-------|-------|-------|
| **Critical** | 0 | — |
| **High** | 8 | R-03, R-05, R-08, R-14, R-21, R-27, R-29⬆️, R-30, R-31⬆️, R-34, R-35 |
| **Medium** | 16 | R-04, R-06, R-07, R-09, R-10, R-11, R-12, R-15, R-16, R-17, R-22, R-28, R-32, R-33, R-36, R-37 |
| **Low** | 6 | R-01, R-02, R-13, R-18, R-25, R-26 |

**Total Risks:** 38 (+7 new from Session 40 analysis, 2 upgraded R-29/R-31)
**Critical + High:** 8 (was 6: R-29 and R-31 upgraded)
**Medium:** 16 (was 14: +6 new)
**Low:** 6 (was 8)

---

## Changes Log (2026-11-05 Session 40 Analysis)

| Дата | Action | Details |
|------|--------|---------|
| 2026-11-05 | **UPGRADED** | R-29: M×M=Medium → M×H=High (GigaChat latency — core product feature) |
| 2026-11-05 | **UPGRADED** | R-31: M×M=Medium → M×H=High (Mock-first false confidence — 28 mocks, 0 replaced) |
| 2026-11-05 | **NEW** | R-32: Mobile Sprint 3 only 64% complete (Plans say 100%, reality 64%) |
| 2026-11-05 | **NEW** | R-33: Web Prototype connects to mock data (not real API) |
| 2026-11-05 | **NEW** | R-34: Helm charts never tested on SberCloud (H×H=High) |
| 2026-11-05 | **NEW** | R-35: Mock-first strategy created false confidence in completion (M×H=High) |
| 2026-11-05 | **NEW** | R-36: App Store accounts creation takes 2-4 weeks (H×M=Medium) |
| 2026-11-05 | **NEW** | R-37: Sberbank Acquiring approval for sandbox takes 2-6 weeks (M×H=Medium) |

---

## Mock-First: Gating Criteria

### Когда Mock перестает быть достаточным (GigaChat становится blocking)

| Триггер | Как проверить | Действие |
|---------|--------------|----------|
| 1. AI accuracy < порога | Eval framework (TASK-056): ≥85% accuracy | Подключить GigaChat, итерация промптов |
| 2. Real latency > SLA | Production benchmark при подключении | Streaming + caching |
| 3. Throughput не выдерживает | Load test с real endpoint | Rate limiting, queue, scaling |
| 4. Real tokens ≠ mock tokens | Compare token counts | Update cost estimation |
| 5. Пользователи жалуются на качество | App analytics, feedback | Prompt tuning, KB expansion |

### Когда Mock достаточен

| Состояние | Mock OK | Примечание (2026-11-05) |
|-----------|:-------:|------------------------|
| Sprint 0-1 (Infra + Auth) | ✅ | Mock не нужен |
| Sprint 2 (Diagnosis foundation) | ✅ | Mock для API contracts |
| Sprint 3 (Parts + Tech Cards) | ✅ | **⚠️ Plans say 100%, reality 64%**. Mock data в Collections/Billing |
| Sprint 4 (Offline + KB) | ✅ | Mock для KB/RAG |
| Sprint 5 (Monetization) | ✅ | Mock для billing |
| Sprint 6 (MVP Release) | ✅ | Mock для all endpoints |
| Session 39-40 (Mobile + Web) | ✅ | **Web Prototype: all 12 screens use mock data** (B-005) |
| **Sprint 7+ (Web Production)** | **⬜** | **W-01/W-02/W-03: Switch to real API** |
| **Sprint 8+ (GigaChat Production)** | **⬜** | **M-01: Switch from F-001/F-002 to GigaChat** |
| **Sprint 8+ (SMS Production)** | **⬜** | **M-02: Switch from F-007 to real provider** |
| **Sprint 9+ (Payment Production)** | **⬜** | **M-04: Switch from F-008/F-009 to Sberbank** |

### Mock Replacement Rate Tracking (NEW 2026-11-05)

| Спринт | Mock objects replaced | Target | Actual | Status |
|--------|----------------------|:------:|:------:|:------:|
| Sprint 0-6 | 0 / 28 | — | 0 | ✅ Mock-first strategy |
| Sprint 7 | 0 / 28 | 0 | 0 | ✅ (coverage focus) |
| Sprint 8 | 2 / 28 | ≥ 2 | — | ⬜ M-01 (GigaChat) + M-02 (SMS) |
| Sprint 9 | 4 / 28 | ≥ 2 | — | ⬜ M-04 (Payment) + M-05 (Report Designer) |
| Sprint 10 | 6 / 28 | ≥ 2 | — | ⬜ M-08 (AI) + M-09 (KB) |
| Sprint 11+ | 8+ / 28 | ≥ 2 | — | ⬜ M-11, M-12, M-13, M-14 |

---

## Риски: гибрид-инфраструктура + RN (ADR-014/015, 2026-12-12)

| ID | Риск | Вероятность | Воздействие | Score | Стратегия | Митигация | Owner | Статус |
|----|------|-------------|-------------|-------|-----------|-----------|-------|--------|
| R-36 | Vendor lock cloud.ru / EAS | M | M | **Medium** | Митигировать | Абстракции: ADR-005 factory (LLM), S3-совместимость, EAS-eject путь; контракты с exit-условиями | SRE + Architect | Open |
| R-37 | Задержка контракта аренды cloud.ru → блокировка Sprint 23–24 | M | H | **High** | Митигировать | Заказ на P10 Procurement заранее; L3-эскалация сроков (80-escalation); fallback: локальный docker-контур dev | SRE + PO | Open |
| R-38 | Стоимость EAS растёт с числом сборок | L | M | **Low** | Мониторить | Build profiles (dev только при изменении нативных модулей), квоты, учёт в TOKEN-METRICS/C-контуре | Release-Manager | Open |
| R-39 | Разрыв доступа Windows ↔ стенды (VPN/SSH) | M | M | **Medium** | Митигировать | Матрица стыков I-1…I-7 (infrastructure/INTEGRATIONS.md), второй канал доступа, мониторинг | SRE | Open |
| R-40 | Нативные модули вне реестра Expo | M | M | **Medium** | Митигировать | expo-modules-политика: только реестр; иначе dev-client + эскалация L2 (AGENT-RN-018) | RN-Frontend | Open |
| R-41 | Mac-зависимость iOS-сборок | H | H | — | Закрыт | **Mitigated (ADR-014/015):** iOS-сборки — EAS cloud, Mac в команде не требуется | SRE + Release-Manager | **Mitigated 2026-12-12** |

> Сводка счётчиков (раздел «Матрица рисков») пересчитана на финализации сессии.
