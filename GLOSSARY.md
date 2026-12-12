# Glossary & Terminology — АвтоКулибин

**Дата:** 2026-09-29 · **Ревизия:** 2026-12-12 (ADR-014: RN+Expo)  
**Версия:** 1.1  
**Статус:** Active — пополняется по мере появления новых терминов  

---

## 1. Product Terms (Domain)

| Term | Definition | Context |
|------|-----------|---------|
| **АвтоКулибин** | Название продукта — AI-приложение для автовладельцев | Product name |
| **Диагностика** | AI-анализ неисправности по текстовому описанию симптомов | Core feature |
| **TechCard (Техкарта)** | Технологическая карта ремонта в формате DOCX | Feature |
| **Подборка** | Сохранённый список запчастей для заказа | Feature |
| **ЛК (Личный кабинет)** | Персональный профиль пользователя с историей | User segment |
| **Сегмент с ЛК** | Пользователь с регистрацией, историей, оффлайн | Target user |
| **Сегмент без ЛК** | Анонимный пользователь, оплата за диагностику | Target user |
| **RAG** | Retrieval-Augmented Generation — поиск по KB + генерация | AI technique |
| **KB (База знаний)** | Коллекция автомобильных кейсов для AI | Data source |
| **RAG Search** | Семантический поиск по симптомам в KB | AI feature |
| **Стойка стабилизатора** | Пример автомобильной детали | Domain knowledge |

---

## 2. Technical Terms (Backend)

| Term | Definition | Tech Stack |
|------|-----------|------------|
| **FastAPI** | Python framework для REST API | Python 3.12 |
| **OpenAPI 3.0** | Спецификация API контрактов | API Contract |
| **Pydantic** | Валидация данных, сериализация | Python |
| **SQLAlchemy** | ORM для работы с БД | Python |
| **Alembic** | Миграции БД | Python |
| **PostgreSQL 15** | Основная БД | Database |
| **pgvector** | Расширение для векторного поиска | PostgreSQL |
| **pgcrypto** | Расширение для шифрования | PostgreSQL |
| **PgBouncer** | Пуллинг соединений к БД | Infrastructure |
| **Redis 7** | Кэш + rate limiting | Cache |
| **MinIO** | S3-compatible object storage | Infrastructure |
| **Factory Pattern** | Шаблон для mock → prod переключения | Architecture |
| **Circuit Breaker** | Защита от cascading failure | Architecture |
| **SSE (Server-Sent Events)** | Протокол для streaming AI ответов | Protocol |
| **JWT** | JSON Web Token для авторизации | Auth |
| **argon2id** | Хэширование паролей | Security |
| **pg_basebackup** | Резервное копирование PostgreSQL | Backup |
| **WAL** | Write-Ahead Log для PITR | Backup |
| **PITR** | Point-in-Time Recovery | DR |
| **RTO** | Recovery Time Objective < 1h | DR |
| **RPO** | Recovery Point Objective < 15m | DR |

---

## 3. Technical Terms (Mobile)

### 3.1 Current — React Native + Expo (ADR-014)

| Term | Definition | Platform |
|------|-----------|----------|
| **React Native (RN core)** | Единая мобильная кодовая база iOS+Android (0.7x + TypeScript) | RN |
| **Expo SDK** | Managed-платформа поверх RN: рантайм, API, dev-client | RN |
| **EAS (Expo Application Services)** | Облачные сборки Build/Submit, credentials, Update | RN (cloud) |
| **expo-router** | Файловая навигация (tabs/stack/deep link) | RN |
| **Managed workflow** | Сборки без локального Xcode/Gradle — в облаке EAS | RN |
| **Platform.select** | Ветвление платформенного кода в единой базе | RN |
| **expo-secure-store** | Хранение токенов (вместо Keychain/EncryptedSharedPreferences) | RN |
| **expo-local-authentication** | Биометрия (FaceID/TouchID/BiometricPrompt) | RN |
| **expo-linking** | Deep link: Universal Links / App Links / URI schemes | RN |
| **Dev Client** | Локальная сборка с нативными модулями вне Expo-реестра (эскалация L2) | RN |
| **MVVM / ViewModel** | Паттерн управления состоянием из спеков (хуки + ViewModel) | RN |
| **Deep Linking** | Прямые ссылки на экраны (AASA/assetlinks — на стороне домена) | RN iOS/Android |
| **Pull-to-Refresh** | Обновление списка свайпом (RefreshControl) | RN iOS/Android |

### 3.2 Legacy (native, archived — ветка `src/mobile`, тег `mobile-native-final`)

| Term | Definition | Platform |
|------|-----------|----------|
| **SwiftUI** | UI framework для iOS | iOS (archived) |
| **NavigationStack** | Навигация iOS 16+ | iOS (archived) |
| **TabView** | Табы в SwiftUI | iOS (archived) |
| **Core Data** | Оффлайн кэш iOS | iOS (archived) |
| **Keychain** | Хранение токенов iOS | iOS (archived) |
| **FaceID/TouchID** | Биометрия iOS (API) | iOS (archived) |
| **Jetpack Compose** | UI framework для Android | Android (archived) |
| **StateFlow** | Реактивный поток данных | Android (archived) |
| **Room DB** | Оффлайн кэш Android | Android (archived) |
| **Hilt** | Dependency injection | Android (archived) |
| **Coroutines** | Асинхронное программирование | Android (archived) |
| **WorkManager** | Фоновые задачи | Android (archived) |
| **BiometricPrompt** | Биометрическая аутентификация (API) | Android (archived) |
| **EncryptedSharedPreferences** | Зашифрованное хранение | Android (archived) |
| **UIKit / CoreData / Combine / Intents (iOS)** | Прочие нативные iOS-механизмы | iOS (archived) |
| **XML layouts / Retrofit / Coil (Android)** | Прочие нативные Android-механизмы | Android (archived) |

---

## 4. Infrastructure Terms

| Term | Definition | Purpose |
|------|-----------|---------|
| **Kubernetes (K8s)** | Оркестрация контейнеров | Infrastructure |
| **Helm** | Package manager для K8s | Deployment |
| **CI/CD** | Continuous Integration/Deployment | Pipeline |
| **GitHub Actions** | CI/CD runner | Pipeline |
| **Docker** | Containerization | Infrastructure |
| **Docker Compose** | Local stack management | Local dev |
| **minikube** | Local K8s cluster | Local dev |
| **YC K8s** | Yandex Cloud Kubernetes | Prod |
| **HPA** | Horizontal Pod Autoscaler | Scaling |
| **PDB** | Pod Disruption Budget | Reliability |
| **Ingress** | External HTTP routing | Networking |
| **cert-manager** | TLS certificate management | Security |
| **HSTS** | HTTP Strict Transport Security | Security |
| **Prometheus** | Metrics collection | Monitoring |
| **Grafana** | Dashboards | Monitoring |
| **Loki** | Log aggregation | Logging |
| **Vault** | Secret management | Security |
| **External Secrets** | Vault + K8s integration | Security |
| **StatefulSet** | K8s для stateful apps | Infrastructure |
| **Deployment** | K8s для stateless apps | Infrastructure |
| **Service** | K8s networking | Infrastructure |
| **NetworkPolicy** | K8s firewall | Security |
| **ConfigMap** | K8s config storage | Infrastructure |
| **Secret** | K8s secrets storage | Security |
| **PVC** | Persistent Volume Claim | Storage |

---

## 5. Security Terms

| Term | Definition | Application |
|------|-----------|-------------|
| **STRIDE** | Threat modeling methodology | Security review |
| **IDOR** | Insecure Direct Object Reference | API auth |
| **152-ФЗ** | ФЗ о персональных данных | Compliance |
| **PCI DSS** | Standard for payment data | Compliance |
| **AES-256** | Symmetric encryption algorithm | pgcrypto |
| **HMAC-SHA256** | Webhook signature verification | Payments |
| **Rate Limiting** | Ограничение запросов | Anti-abuse |
| **Token Refresh** | Обновление access token | Auth |
| **Deduplication** | Предотвращение дублирования refresh | Auth |
| **Checksum** | Проверка целостности данных | Security |
| **Salt** | Random value for password hashing | Argon2id |
| **PBKDF2** | Password hashing algorithm (old) | Legacy |
| **argon2id** | Password hashing (OWASP rec) | Current |
| **PII** | Personally Identifiable Information | Data |
| **Disk Encryption** | Shифрование дисков для phone_index | 152-ФЗ |

---

## 6. QA & Testing Terms

| Term | Definition | Tool |
|------|-----------|------|
| **Unit Test** | Тест отдельных функций | pytest, Jest + @testing-library/react-native |
| **Integration Test** | Тест взаимодействия компонентов | pytest, UI tests |
| **E2E Test** | End-to-end тест всего потока | Playwright (web), Maestro (RN) |
| **Smoke Test** | Быстрая проверка основных функций | CI/CD |
| **Regression Test** | Проверка на повторение багов | Test suite |
| **Load Test** | Нагрузочное тестирование | k6, JMeter |
| **Coverage** | Процент покрытого кода тестами | pytest-cov, Jest (coverage-istanbul) |
| **SAST** | Static Application Security Testing | bandit, trivy |
| **Quality Gate** | Критерий приёмки фазы | QG-0 to QG-5 |
| **RICE** | Prioritization framework (Reach, Impact, Confidence, Effort) | Backlog |
| **Gherkin** | BDD syntax for acceptance criteria | User Stories |
| **Acceptance Criteria** | Условия приёмки фичи | User Stories |

---

## 7. Agile & Project Terms

| Term | Definition | Application |
|------|-----------|-------------|
| **Sprint** | 2-недельный цикл разработки | 8 sprints, 684 SP |
| **Backlog** | Список задач проекта | SberTrack |
| **Epic** | Большая фича, декомпозированная на stories | 11 epics |
| **User Story** | Формат требования от лица пользователя | 45 stories |
| **Story Point** | Единица оценки сложности | 684 total |
| **MVP** | Minimum Viable Product | 3 months |
| **Post-MVP** | Features after MVP release | Growth phase |
| **Mock-first** | Разработка с mock до blocking-триггера | AI integration |
| **Quality Gate** | Критерий перехода между фазами | QG-0 to QG-5 |
| **Handoff** | Передача артефактов между фазами | PM → Architect → Dev |
| **Dependency** | Задача, блокирующая другую | Sprint plan |
| **Critical Path** | Последовательность блокирующих задач | Project timeline |
| **Canary Deploy** | Поэтапный релиз (10% → 50% → 100%) | Production |
| **Rollback** | Откат к предыдущей версии | Emergency |

---

## 8. Error Codes (Selected)

| Code | Description | HTTP Status |
|------|-------------|-------------|
| **AUTH_001** | SMS code expired | 401 |
| **AUTH_002** | Invalid SMS code | 401 |
| **AUTH_003** | Account locked (5 failed attempts) | 423 |
| **AUTH_004** | Token expired | 401 |
| **AUTH_005** | Token refresh concurrency conflict | 409 |
| **DIAG_001** | AI timeout (30s) | 504 |
| **DIAG_002** | Invalid diagnosis query | 400 |
| **DIAG_003** | Diagnosis not found | 404 |
| **DIAG_004** | Diagnosis not confirmed | 403 |
| **PARTS_001** | Parts catalog unavailable | 503 |
| **PARTS_002** | Part not found | 404 |
| **PAY_001** | Payment amount mismatch | 400 |
| **PAY_002** | Payment gateway error | 502 |
| **PAY_003** | Payment already processed | 409 |
| **TECH_001** | DOCX generation failed | 500 |
| **TECH_002** | TechCard not found | 404 |
| **RATE_001** | Rate limit exceeded | 429 |
| **CACHE_001** | Redis unavailable (fallback active) | 503 |
| **VALID_001** | Invalid input data | 400 |
| **SYS_001** | Internal server error | 500 |

Полный реестр: [`REESTR-KODOV-OShIBOK.md`](Мультиагентная-команда/REESTR-KODOV-OShIBOK.md)

---

## 9. Acronyms

| Acronym | Full Form | Meaning |
|---------|-----------|---------|
| **API** | Application Programming Interface | Interface для клиентов |
| **AI** | Artificial Intelligence | AI-агент для диагностики |
| **KB** | Knowledge Base | База знаний для RAG |
| **RAG** | Retrieval-Augmented Generation | Поиск + генерация |
| **LLM** | Large Language Model | GigaChat |
| **DI** | Dependency Injection | Hilt (Android) |
| **DI** | Direct Object Reference | IDOR vulnerability |
| **PII** | Personally Identifiable Information | Персональные данные |
| **BRD** | Business Requirements Document | Бизнес-требования |
| **STR** | System Requirements Document | Системные требования |
| **ERT** | Requirements Traceability Matrix | Матрица прослеживаемости |
| **SP** | Story Points | Оценка сложности |
| **RICE** | Reach, Impact, Confidence, Effort | Фреймворк приоритизации |
| **QG** | Quality Gate | Критерий приёмки |
| **CI/CD** | Continuous Integration/Deployment | Автоматизация |
| **SAST** | Static Application Security Testing | Статический анализ безопасности |
| **PDB** | Pod Disruption Budget | Защита от disruptions |
| **HPA** | Horizontal Pod Autoscaler | Автоматическое масштабирование |
| **PVC** | Persistent Volume Claim | Хранение данных |
| **CRUD** | Create, Read, Update, Delete | Операции с данными |
| **MVP** | Minimum Viable Product | Минимальная версия |
| **SLA** | Service Level Agreement | Уровень сервиса |
| **KPI** | Key Performance Indicator | Ключевой показатель |
| **DAU/MAU** | Daily/Monthly Active Users | Активность пользователей |
| **SBE** | Single Board Computer | (не используется) |
| **SBP** | Faster Payments System | Российская система быстрых платежей |
| **DOCX** | Microsoft Word document | Формат техкарт |
| **VIN** | Vehicle Identification Number | Идентификационный номер авто |
| **TLS** | Transport Layer Security | Шифрование каналов |
| **HSTS** | HTTP Strict Transport Security | Принудительный HTTPS |
| **JWT** | JSON Web Token | Авторизация |
| **OAuth** | Open Authentication | Сторонняя авторизация |
| **ECDSA** | Elliptic Curve DSA | Алгоритм подписи |
| **AES** | Advanced Encryption Standard | Шифрование |
| **IVFFlat** | Inverted File with Flat Quantization | pgvector index type |
| **HNSW** | Hierarchical Navigable Small World | pgvector index type |
| **PITR** | Point-in-Time Recovery | Восстановление БД |
| **RTO** | Recovery Time Objective | Целевое время восстановления |
| **RPO** | Recovery Point Objective | Целевая точка восстановления |

---

## 10. File Naming Conventions

| Type | Convention | Example |
|------|-----------|---------|
| **Documents** | `PascalCase-Description.md` | `Requirements-Traceability-Matrix.md` |
| **Code Files** | `snake_case.py` | `encryption_service.py` |
| **iOS Files** | `PascalCase.swift` | `TokenRefresher.swift` |
| **Android Files** | `PascalCase.kt` | `TokenRefresher.kt` |
| **Tests** | `test_<snake_case>.py` | `test_auth_module.py` |
| **Migrations** | `NNN_description.py` | `M011_diagnosis_state_enforcement.py` |
| **Templates** | `snake_case.yaml` | `backend-deployment.yaml` |
| **Configs** | `snake_case.env` | `.env.example` |

---

**Document version:** 1.1 (ревизия ADR-014)  
**Last updated:** 2026-12-12  
**Total terms:** 150+  
**Next review:** When new technology/domain term appears
