# DEPLOYMENT-ARCHITECTURE — проект архитектуры развёртывания (G-39)

**Дата:** 2026-12-17 (Session 91) · **Авторы:** Architect (00) + SRE-Engineer (45)
**Статус:** 🟢 **APPROVED — решения Human PO 2026-12-17 (вопросы 1–4, таблица «Решения PO» ниже)**; запись в `80-escalation.md` как L3-17. Раздел 6 исполняется агентом волнами; платные операции и `push` остаются остановочными точками (RULE-15.2)
**Основание:** `80-escalation.md` **L3-17** (решение Human PO 2026-12-17: монорепо, Container Apps, облачные раннеры, `src/* + deploy/`), указание PO 2026-12-17 (сформулированное видение конвейеров — текст сессии, здесь сведён в раздел 1 как вариант), `docs/agent-queue/claimed/PLAN-G39-infra-arch.md` (AC-1…AC-7), `20-scope.md` G-39 (разрыв: проект архитектуры развёртывания), L3-9
**Не дублирует (RULE-7):** карта «среда × стек» остаётся в `infrastructure/ENVIRONMENTS.md`, доступы — в `infrastructure/SECRETS-REGISTRY.md`, границы автономии — в `00-project.md` RULE-15 и `13-runtime.md` §13.8

---

## 1. Сверка двух видений

| Тема | Видение PO (17.12) | Текущая норма проекта | Расхождение | Рекомендация агента |
|---|---|---|---|---|
| Структура репозитория | **монорепо**: `mobile/`, `backend/`, `web/`, `infra/`; четыре независимых конвейера; триггеры по путям | код живёт в **трек-ветках** `src/backend`, `src/web`, (`src/mobile-rn` с Sprint 24); в `main` — правила, `specs/` (ADR-017), `docs/`; в `main` из кода только `src/backend/.env` (строка `GIGACHAT_LOG_TOKENS=true`) | **принципиальное**: нормы «ветка» против «путь» | **принять монорепо**, сохранив префикс `src/` (он уже вписан в protected-файлы RULE-5 и в карту RULE-7): `src/backend/`, `src/web/`, `src/mobile-rn/`, `deploy/` (роль `infra/` у PO), `infrastructure/` остаётся реестром документов. Миграция — отдельной задачей (раздел 6) |
| Ветвление и среды | `develop` → stage, `main` → prod; прод только по merge человека | `main` = development track; релизные состояния тегами (`session-N-final`, `sprint-21-complete`); `release.yaml` — `workflow_dispatch` | у PO `main` = прод-ветка, у нас в `main` идут правила/доки почти каждую сессию | принять **`develop` → stage, `main` → prod**, но с обязательным `paths:`-фильтром: изменения `docs/**`, `.gigacode/**`, `specs/**` не запускают деплой. Иначе правка правила будет выглядеть как релиз |
| Платформа вычислений | **Container Apps** (по среде), образы в Artifact Registry, деплой `actions/evo-container-app-action@v1` | `ENVIRONMENTS.md`: prod = HA (ADR-006/008), TLS cert-manager (ADR-009) —/kubernetes-лексика; развилка VKS vs ВМ стояла вопросом 1 интервью | ADR-008 (StatefulSet/Sentinel/Cluster) и ADR-009 (Ingress/cert-manager) presuppose Kubernetes | **Container Apps как основной контур MVP**, VKS — опция роста (Redis Cluster, сетевая политика, GPU), а не обязанность. Требует правки ADR-008/009 (L3-2) и проверки SSE (ADR-013) на таймаутах платформы |
| Web | статика: **S3 + CDN** (лучший вариант), либо Nginx на ВМ, либо образ в Container Apps | SPA/PWA в `src/web` (RULE-5 protected), три рабочих варианта не зафиксированы | нет конфликта, носитель не выбран | **S3 + CDN** для статики/PWA (в облаке уже есть бакет-образец `antropych-web` с `index.html`), домен + TLS; Nginx на ВМ — только если понадобится SSR/редиректы |
| CI-раннеры | облачный `ubuntu-latest` для линта/тестов; self-hosted — для сборки Docker-образов, либо Kaniko на облачном | ADR-018, `13-runtime.md` §13.9, gap G-36: **self-hosted runner cloud.ru**, и он же блокер E5/Z7 | у PO self-hosted перестаёт быть обязательным условием старта | **самое ценное в предложении PO: снимает блокер E5.** Схема: облачные раннеры = тесты/линт/Kaniko-сборка; self-hosted (G-36) — только там, где нужен доступ внутрь VPC (managed-БД в приватной сети, `mirror-sync` в S3). G-36 → из «блокера» в «оптимизацию» (правка `20-scope.md`, `30-planning.md`, `13-runtime.md` §13.4/§13.9) |
| Артефакты CI | у GitVerse исторически нет своего хранения артефактов → выгрузка в S3 отдельным шагом | `13-runtime.md` §13.6: «тяжёлые артефакты — только artifacts джобы»; рабочие файлы уже зовут `actions/upload-artifact@v4` | риск: шаг может не существовать в GitVerse | **S3 как artifact store** (APK для QA, coverage, junit) + отдельный бакет `avtokulibin-artifacts`; `upload-artifact` оставить только если фактический прогон подтвердит наличие действия (приложение 2) |
| Секреты | раздел «Секреты и переменные» GitVerse: `CLOUD_RU_REGISTRY`, `CLOUD_RU_USERNAME`, `CLOUD_RU_PASSWORD`, `CLOUD_RU_PROJECT_ID`, `EXPO_TOKEN`, ключи SberPay, SSH деплоя, DSN PostgreSQL | TD-20 (`SECRETS-REGISTRY.md` без значений), `13-runtime.md` §13.8 п.2; в `mobile-rn.yaml` секрет назван `EAS_ACCESS_TOKEN` | имя секрета расходится; в `main` лежит `.env` | принять GitVerse как носитель значений; **единая конвенция имён + обязательный `secret-scan` (gitleaks) блокирующим шагом**; `src/backend/.env` вывести из индекса, оставить `.env.example` (уже в `docs/archive/legacy/…`) |
| Мобильный контур | EAS-профили development/preview/production, `EXPO_TOKEN`, `--no-wait`, OTA (`eas update`), каналы на stage-API, submit в RuStore/Google Play/TestFlight | ADR-014, `eas.json`-профили, G-26…G-29; сторы в норме: App Store + Google Play | RuStore и OTA-контур в норме не описаны | принять полностью; добавить в AC: **OTA-контур (`eas update`, каналы)** и **RuStore** как площадку; пред-релизный гейт — preview-APK в S3 для QA |
| Платежи | stage с **sandbox-ключами Сбера**, callback на публичный URL, идемпотентность вебхуков | G-21 (разрыв enum способа оплаты), ADR-012 (`amount_snapshot`), e2e на stage (G-32) | требование не было зафиксировано как критерий | принять как **AC контура stage**: sandbox-ключи, идемпотентный webhook, повторная доставка как штатный сценарий в тестах |
| Роли агентов и гейты | аналитик/разработчик/тестировщик/ревьюер; coverage-порог в CI; secret-scanning; прод — только merge человека | `10-roles.md` v2.2 (14 ролей), гейты `50-testing.md`, правило «автор ≠ ревьюер», остановочные точки RULE-15.2 | терминология (4 роли у PO против 14 в контракте) | норма ролей остаётся; **добавляется гейт `secret-scan` и явная пометка «prod-deploy = approval человека»** в `50-testing.md` §CI-гейты |
| Наблюдаемость | Prometheus/Grafana для backend, Sentry для mobile+backend, дашборд ошибок платёжных вебхуков | G-33 «мониторинг» одной строкой; `05-Risk-Register.md` | объём не был определён | принять как AC G-33 + отдельная задача на дашборды (метрики ошибок вебхуков = обязательный дашборд) |

**Итог сверки:** предложений PO и текущая норма сходятся в целях (агентная разработка, один CI-контур, cloud.ru как носитель данных, EAS для бинарников) и расходятся в трёх несущих решениях: **монорепо вместо трек-веток**, **Container Apps вместо k8s-лексики ADR-006/008/009**, **облачные раннеры вместо обязательного self-hosted на старте**. Все три агент считает улучшениями: они убирают блокировку E5 (G-36), убирают класс ошибок ветки/носителя (RULE-1, worktree-эпизоды B-BUG-58/L3-14) и сокращают число платформ, которые надо уметь эксплуатировать.

---

## 2. Рекомендуемая архитектура (конфигурация «как я это понимаю»)

### 2.1 Репозиторий (монорепо, `main` как мастер)

```
main
├── src/backend/        # FastAPI, Dockerfile, alembic/         (трек-ветка → каталог)
├── src/web/            # SPA/PWA (static)                      (трек-ветка → каталог)
├── src/mobile-rn/      # React Native + Expo, eas.json         (была веткой по ADR-014)
├── deploy/             # docker-compose, манифесты сред, скрипты rollout/rollback
├── specs/              # норма contract-first (носитель main, ADR-017)
├── infrastructure/     # ENVIRONMENTS, INTEGRATIONS, SECRETS-REGISTRY, CLOUDRU-INVENTORY
├── .gitverse/workflows/  # пайплайны (GitHub Actions-формат)
└── .gigacode/, docs/, scripts/, skills/, logs/
```

Прайс-фильтры: каждый конвейер реагирует только на свой префикс (`paths: ["src/backend/**", ".gitverse/workflows/backend*.yaml"]` и т. п.), поэтому четыре конвейера не мешают друг другу — как и предлагает PO. Процессный контур (`spec-validate`, `nav-audit`, `metrics`) остаётся пятым и реагирует на `specs/**`, `.gigacode/**`, `docs/**`.

### 2.2 Ветвление, среды, промоушен

| Ветка | Значение | Что происходит в CI |
|---|---|---|
| `feature/*` | работа агента | PR → `backend-ci`/`mobile-ci`/`spec-validate` по путям, `secret-scan`, coverage ≥ 80% |
| `develop` | интеграция | merge → образ в AR → **dev/stage** (Container Apps), миграции stage автоматически, preview-APK в S3, web → S3 stage |
| `main` | релизное состояние | merge + **ручное одобрение PO** → миграции prod → **prod** Container Apps; `eas build/submit --profile production`; теги `v*` |

**Топология и доступы — решения PO от 2026-12-17 (вопросы 5а и 5б).** Проект **один** («Антропыч», `005f8109-a7b1-455b-8134-8c51498e1d5c`), среды разделяются **логически**: именование `ak-<dev|stage|prod>-*`, отдельные подсети и группы безопасности на среду, общий Artifact Registry. Дизайн доступов **A — «БД приватно, вход = платформа»**: управляемые PostgreSQL и Redis без публичных адресов; наружу видны ровно две точки — `api-<env>.<домен>` (Container Apps) и web через CDN/S3; платёжные вебхуки идут на `api-prod`; человек попадает к БД через bastion или сессию `evo`, в prod — только через джобу; интеграционные тесты в CI используют локальный `services: postgres`, живые БД не трогают. Следствия: изоляция ПДн держится правами и сетевыми политиками, а не границами проектов (отразить при закрытии G-33 в `COMPLIANCE-AUDIT-152FZ.md`); перед созданием ресурсов обязателен машинный прогон — поддерживает ли Container Apps выход в приватную подсеть (фолбэк — §7.2). Прежняя формулировка «три проекта» была перенесена из тезиса PO без сверки с фактом инвентаря и отменена решением 5а.

### 2.3 Вычислительный и данных слой

| Ресурс | Решение | Примечание |
|---|---|---|
| Backend runtime | Container Apps, 1 контейнер на среду, порт из разрешённого списка (8080/8443 — данные PO) | обязательная проверка SSE `ADR-013` (длительные соединения, heartbeat 15 с, `proxy-read-timeout`) до первого деплоя |
| Web | статика в S3 + CDN, инвалидация кеша шагом деплоя | PWA: HTTPS + корректный scope service worker; домены `antropych.ru`/`antropych.online` куплены, подключение — G-44 |
| Рабочее место агента | dev-ВМ в cloud.ru, IDE-бэкенд через JetBrains Gateway (ADR-023) | пины образа совпадают с будущим самохостed-раннером (G-36); SSH-ключ — доступ №14 |
| Images | Kaniko на облачном раннере → Artifact Registry (бесплатный tier AR уточнить у PO) | без docker-daemon на раннере |
| PostgreSQL | managed PG 16 + pgvector, отдельная база на среду, приватная сеть | Alembic — отдельный шаг **до** переключения трафика; prod — только ручной запуск |
| Redis | managed Redis вместо Sentinel/Cluster на MVP | правка ADR-008 (L3-2) |
| TLS | сертификат платформы/CDN; cert-manager только в ветке VKS | правка ADR-009 (L3-2); сертификаты выпускаются после подключения DNS (G-44) |
| Секреты раннера | значения — в «Секреты и переменные» GitVerse; в реестре только имена | gitleaks блокирует PR |
| LLM | БЯМ cloud.ru (`foundation-models.api.cloud.ru/v1`), фабрика клиентов ADR-005 | health-check `scripts/cloudru-fm-health.ps1`; ключ — доступ №13 |
| Mobile build | Expo EAS cloud (Mac не нужен), профили development/preview/production | `EXPO_TOKEN`; OTA `eas update` по каналам |
| Наблюдаемость | Prometheus/Grafana + Sentry (решение PO 2026-12-17, вариант A) | дашборд ошибок платёжных вебхуков обязателен; входит в AC G-33 |
| Резерв | git-зеркало + bundle → S3, `mirror-backup.yaml` | бакет и расписание — отложены PO (A7b), исполняется последним |

### 2.4 Набор пайплайнов (целевой)

| Файл | Триггер | Раннер | Гейты выхода | Статус |
|---|---|---|---|---|
| `spec-validate.yaml` | push/PR в `main` по `specs/**`, `.gigacode/**` | cloud | структура 9×4, openapi, `nav-audit`, **`secret-scan` (новый)** | есть, расширяется |
| `backend-ci.yaml` | push/PR, `paths: src/backend/**` | cloud | ruff, pytest + coverage ≥ 80% (service `postgres:16`), `alembic upgrade head` на чистой БД | есть как `backend.yaml` (ветка → путь) |
| `backend-deploy.yaml` | merge в `develop`/`main` + ручной approve для prod | cloud (Kaniko) | образ в AR → Container Apps среды, миграции, health-probe, откат по previous revision | новый |
| `mobile-ci.yaml` | push/PR, `paths: src/mobile-rn/**` | cloud | eslint, tsc, Jest/RNTL ≥ 80%, expo-doctor | есть как `mobile-rn.yaml` (частично) |
| `mobile-release.yaml` | merge в `main`, `workflow_dispatch` | cloud | `eas build --profile production --non-interactive --no-wait`, `eas submit`, preview-APK → S3 | есть как часть `release.yaml` |
| `mobile-ota.yaml` | merge в `develop` (JS-only изменения) | cloud | `eas update --branch <channel>` | новый (по указанию PO) |
| `web-deploy.yaml` | merge, `paths: src/web/**` | cloud | `s3 sync` + инвалидация CDN + проверка index/asset-cache | есть как `web.yaml` (нужен деплой-шаг) |
| `metrics.yaml`, `mirror-backup.yaml` | schedule / dispatch | cloud → self-hosted (после G-36) | отчёт, целостность бандла | есть |
| `react.yaml` | — | — | легаси RN-эксперимента | удалить по команде PO (RULE-15.2) |

### 2.5 Сквозной релизный процесс (принят как основной)

задача очереди → аналитика/спека (`specs/`) → код агента + PR → CI (линт, тесты, coverage, secret-scan, миграции) → ревью (автор ≠ ревьюер) → merge в `develop` → stage (backend+web+preview-APK в S3) → интеграционные и sandbox-платёжные прогоны → **одобрение PO** → merge в `main` → prod + `eas build/submit` → мониторинг и откат при деградации → ретро/чекпоинт (RULE-3).

---

## 3. Порядок запуска (AC-3) и откат

| Шаг | Действие | Точка проверки | Откат |
|---|---|---|---|
| 0 | **dev-ВМ удалённого рабочего места (G-43, ADR-023) + DNS-зоны и делегирование `antropych.ru` / `antropych.online` (G-44)** | вход по SSH с ключа PO, `whoami`/пины тулчейнов (`13-runtime.md` §13.9), `dig`/DNS проверяет зону, плагин GigaCode работает в remote-бэкенде и учёт токенов пишется | удалить ВМ и зону (платные операции — команда PO); DNS откатывается делегированием на прежние NS |
| 1 | сеть: подсети `ak-dev-*` / `ak-stage-*` / `ak-prod-*` в AZ-1/2/3 одного проекта, SG по средам (только `app → db`), bastion; приватные endpoints БД | `evo vpc/subnet/sg list`, проверка доступности PG из контейнера Container Apps | удаление созданных подсетей/SG (админ-операция — по команде PO) |
| 2 | managed PostgreSQL 16 + pgvector на среду + `alembic upgrade head` | миграция проходит, `pgvector` extension виден | snapshot/`downgrade -1` |
| 3 | managed Redis | `PING` из контейнера | отключить (деградация in-memory, ADR-008) |
| 4 | Artifact Registry + первый Kaniko-образ backend | pull образа раннером Container Apps | удалить тег |
| 5 | Container Apps dev + health-probe + SSE-проверка (ADR-013) | `/healthz` 200, стриминг чанков доходит до клиента | previous revision |
| 6 | S3: бакет статики, **`antropych-mirror`** (резерв и артефакты CI, создан PO 2026-12-17) + CDN для web; загрузка снапшотов — класс хранения **«Однозонный»** (предупреждение Evolution Object Storage об ограничениях при загрузке) | `s3 sync`, GET через CDN, `bucket list`, пробный `mirror-sync -ToS3`/`-Restore` | удалить объекты (бакет — по команде PO) |
| 7 | `deploy`-контур prod: manual approval, миграции, blue/green по revision | чек-лист релиза, дашборд ошибок | rollback на предыдущую ревизию Container App |
| 8 | self-hosted раннер в VPC (G-36) — после того как облачные раннеры закрыли E5 | прогон `spec-validate` + `backend` на новом раннере (`13-runtime.md` §13.9) | вернуть jobs на облачный раннер |

Правило: каждый шаг — отдельная задача очереди с критериями; создание платных ресурсов исполняется только по команде PO (`13-runtime.md` §13.8 п.6, зона A6).

## 4. Границы автономии в этом контуре

| Операция | Кто |
|---|---|
| линт/тесты/сборка/публикация артефактов, PR, отчёты | агент (L1, RULE-15.1) |
| деплой dev/stage из CI после зелёных гейтов | агент, по merge |
| **деплой prod, миграции prod, `eas submit` в сторы** | **только по команде/одобрению PO** (RULE-15.2) |
| создание/изменение/удаление платных облачных ресурсов, выпуск ключей, бакетов, тарифов | **только PO** (`13-runtime.md` §13.8 п.6, L3-9) |
| выпуск/ввод значений секретов | только PO (регламент B-BUG-56/59) |
| `push`, теги, удаление веток/файлов | PO (RULE-15.2) |

## 5. SLA и чем мерить (AC-7)

Целевые времена `13-runtime.md` §13.4 сохраняются (`spec-validate` ≤ 10 мин, `backend` ≤ 25, `web` ≤ 15, `mobile-rn` ≤ 45 без очереди EAS); источник измерения — длительность jobs GitVerse + поле `duration_min` в `docs/agent-runs/`. Дополнительные цели PO: время merge(`develop`) → готовый stage-стенд ≤ 15 мин; время `eas build` (вне очереди облака) ≤ 20 мин; время rollback ≤ 5 мин (переключение revision). Превышение ≥ 2 прогонов подряд ⇒ эскалация L2 (гейт 13.4).

## 6. Что меняется в реестрах после утверждения PO (исполняется только после «утверждаю»)

| Носитель | Изменение | Уровень |
|---|---|---|
| `20-scope.md` | новые gaps: **G-40** (миграция кода из трек-веток в монорепо + switching ветвления на `develop`/`main`), **G-41** (S3-контур артефактов CI: бакет, `artifact-s3` шаг, APK для QA), **G-42** (OTA-контур EAS Update + RuStore как площадка); G-36 теряет статус «блокер E5»; AC G-29/G-32/G-33 пополняются (RuStore, sandbox-платежи, Sentry/Grafana) | L3-1 |
| `ADR-INDEX.md` | **ADR-024 (новый)** «Монорепо + path-filtered CI вместо трек-веток»; **ADR-025 (новый)** «Container Apps как контур исполнения MVP»; ADR-008/ADR-009 — редакция под managed-сервисы; ADR-015 Proposed → Accepted; ADR-018 — смягчение (облачные раннеры + self-hosted внутри VPC) | L3-2 |
| `.gigacode/rules/00-project.md` | RULE-1 (Branch Scope) → «Scope: paths в монорепо», RULE-5 protected-пути → `src/backend/**`, `src/web/**`, `src/mobile-rn/**`, `.gitverse/workflows/**`, `deploy/**`; карта RULE-7 дополняется | L3-2 |
| `.gigacode/rules/50-testing.md` | гейт `secret-scan` (gitleaks) и `prod-approval`; артефакты CI — S3 | L3-3 не задействован (порог ≥ 80% не меняется) |
| `.gitverse/workflows/*.yaml` | перевод `branches: ['src/backend']` → `paths:`, добавление `backend-deploy`, `mobile-ota`, `web-deploy`, `secret-scan`; удаление `react.yaml` (по команде) | L1 |
| `30-planning.md` | Sprint 25–26 пересобирается: E5 больше не ждёт G-36 | L2 |
| индекс git | `src/backend/.env` → вне индекса, остаётся `.env.example` | L1 (по команде PO, т. к. удаление из индекса) |

## 7. Решения PO (фиксация 2026-12-17)

| # | Вопрос | Решение PO | Что влечёт |
|---|---|---|---|
| 1 | Именование каталогов в монорепо | **`src/*` + `deploy/`**: `src/backend/`, `src/web/`, `src/mobile-rn/`, `deploy/` (роль `infra/`); `infrastructure/` остаётся реестром документов | RULE-5 protected-пути и карта RULE-7 сохраняются; `deploy/**` и `.gitverse/workflows/**` добавляются в protected |
| 2 | Модель ветвления | **`develop` → stage, `main` → prod** с ручным одобрением прод-деплоя и `paths:`-фильтрами (docs/правила/спеки деплой не запускают) | новые gaps G-40 (миграция) и правка RULE-1 (Branch Scope → scope по путям); `src/backend`/`src/web`/`specs` становятся снапшотами |
| 3 | Вычислительный контур | **Container Apps как основной контур MVP** + managed PG16/pgvector + managed Redis + S3/CDN; VKS — опция роста | ADR-025 (новый), редакция ADR-008/ADR-009; обязательная проверка SSE (ADR-013) и списка портов до первого деплоя |
| 4 | Раннеры и артефакты | **облачные раннеры** (тесты/линт/Kaniko) + S3 как хранилище артефактов CI; self-hosted (G-36) — позже, для доступа внутрь VPC; бакеты артефактов и зеркала — разные | E5 и Z7 теряют блокер G-36; ADR-018 редакцируется; новый gap G-41 (S3-артефакты); A7b (бакет зеркала) остаётся отложенным |

Ответы PO не меняют: порога coverage ≥ 80% и DoD (`50-testing.md`, `20-scope.md`), замереженного дизайна (RULE-4), границ секретов (`13-runtime.md` §13.8) и порядка финализации (RULE-3).

### 7.1 Продолжение интервью (вопросы 5–8, 2026-12-17)

| # | Вопрос | Решение PO | Статус фиксации |
|---|---|---|---|
| 5 | Сетевой контур и изоляция в облаке | **отвечен 2026-12-17: 5а — один проект с логическим разделением; 5б — дизайн A (БД приватно, вход только через платформу)** | зафиксировано в §2.2 и §3; проверка приватного доступа Container Apps — предусловие шага 1, фолбэк — §7.2 |
| 6 | Носитель секретов CI и сред | **только «Секреты и переменные» GitVerse** | принята конвенция имён (`CLOUD_RU_REGISTRY`, `CLOUD_RU_USERNAME`, `CLOUD_RU_PASSWORD`, `CLOUD_RU_PROJECT_ID`, `EXPO_TOKEN` вместо нынешнего `EAS_ACCESS_TOKEN`, `S3_*`, `SBERPAY_*`, `DB_URL`); значения не дублируются в раннерах и облачном Secret Manager; `infrastructure/SECRETS-REGISTRY.md` ведёт имена/владецев/сроки без значений (TD-20) |
| 7 | Резервный контур (AC-6) | **`mirror-backup` исполняется сразу в CI на облачном раннере**, не на локальной машине | следует: нужен S3-бакет зеркала и секреты `S3_*` → частично затрагивает отсрочку **A7b** (указание PO от 2026-12-17); подтверждение бакета и расписания — переспрос; носитель шага меняется в G-37/TD-21 после ответа на вопрос 5 |
| 8 | Волна CI (новые пайплайны, `paths:`, `secret-scan`) | **отложена до открытия Sprint 25** | в Sprint 24 изменения `.gitverse/workflows/` не вносятся; `backend-deploy.yaml`, `mobile-ota.yaml` и миграция G-40 — объём Sprint 25 (задачи в `docs/agent-queue/backlog/`) |
| 9 | Бакет резервного контура | **`antropych-mirror`** — создан PO 2026-12-17 (вариант `avtokulibin-mirror` отклонён) | предупреждение облака: при загрузке возможны ограничения, рекомендуется класс **«Однозонный»**; учтено в §3 шаг 6 и `infrastructure/CLOUDRU-INVENTORY.md`; секреты `S3_*` — в GitVerse (решение 6) |
| 10 | Порог автоматического отката релиза | **деградация диагностики: SSE > 30 с** | идёт в AC G-33 и в манифесты `deploy/` (метрика времени стрима + алерт); 5xx и ошибки вебхуков — кандидаты на добавление, решает PO |
| 11 | Наблюдаемость | **вариант A: Prometheus/Grafana + Sentry** | метрики и алерты облака + ошибки/трейсы backend и RN; обязательный дашборд ошибок платёжных вебхуков; ручки стоимости: retention логов (дни), кардинальность лейблов, sample rate Sentry; объём входит в G-33 |
| 12 | Где исполняется интерактивный агент (выбор между A/B/пробной ВМ) | **A: JetBrains Gateway / Remote Development по SSH — IDE-бэкенд и плагин GigaCode на dev-ВМ в cloud.ru**; отклонены: GigaCode CLI на ВМ и «временный тест без изменений в реестрах» | записано как **L3-18** (`80-escalation.md`), **ADR-023 → Accepted**; разрыв **G-43** (5 SP, Sprint 25); доступ SSH — строка 14 `SECRETS-REGISTRY`; локальная машина перестаёт быть носителем рабочего дерева (уточнение ADR-020) |
| 13 | Домены | **`antropych.ru` и `antropych.online` куплены PO, но НЕ подключены к cloud.ru** (инвентарь: DNS-зон нет); **18.12 — используются оба, основной `antropych.ru`** | разрыв **G-44** (3 SP): DNS-зона, делегирование у регистратора (доступ — строка 15 `SECRETS-REGISTRY`, только PO), схема имён `api-<env>.antropych.ru` / статика-CDN / хост рабочего места, TLS (редакция ADR-009 в ADR-025); платёжный callback Сбера привязывается к `api-prod.antropych.ru` |

### 7.2 Фолбэк, если приватный доступ Container Apps не подтвердится

1. PG/Redis остаются приватными, доступ backend к ним — через peer-подключение/шлюз либо backend переезжает на ВМ в той же подсети;
2. временный шаг — публичный адрес управляемой БД с allowlist по IP выхода платформы, оформляется как **дефект/долг P2** с обязательным закрытием до prod;
3. переход на VKS (ADR-025 как опция роста) рассматривается только после проверки пунктов 1–2 — это отдельное решение L3-2.

## 8. План волн (после фиксации ответов интервью)

0. **закрыть вопросы 5–7 (топология cloud.ru, сеть, бакет зеркала)** — без них сеть/AR/секреты не фиксируются;
1. реестры: gaps G-40…G-42 в `20-scope.md`, ADR-024/025 в `ADR-INDEX.md`, гейты `secret-scan`/`prod-approval` в `50-testing.md`, записи L3-17 и `12-binding.md`;
2. очередь: задачи `PLAN-G40`, `PLAN-G41`, `PLAN-G42` в `docs/agent-queue/backlog/`;
3. волна CI — **по решению PO от 2026-12-17 (вопрос 8) отложена до открытия Sprint 25**: перевод пайплайнов на `paths:`, новые `backend-deploy.yaml`/`mobile-ota.yaml`, шаг `secret-scan`; платные ресурсы не создаются (только манифесты в `deploy/`);
4. интервью AC продолжается: сетевой контур и изоляция (вопрос 5), подтверждение бакета/расписания `mirror-backup` в CI (следствие вопроса 7), дашборды и порог отката (AC-7). Решения 6/7/8 зафиксированы в §7.1.

---

## Приложение 1. Проверено фактическими прогонами

- `evo iam service-accounts --profile agent` → 14 SA, наш `gigacode-service` (`2ca80fc8-…`) — 2026-12-17;
- read-only инвентарь 2026-12-16 (`infrastructure/CLOUDRU-INVENTORY.md`): ВМ/K8s/БД/AR/CaaS/DNS пусты, VPC 1, подсеть 1 (AZ-3), бакеты `antropych-web`/`antropych-apk`, расход 46 дней ≈ 2 370 ₽;
- health-check БЯМ `scripts/cloudru-fm-health.ps1` → exit 4 NOKEY (HTTP 400 `invalid api key secret`), каталог 107 моделей читается без ключа — 2026-12-17;
- содержимое `.gitverse/workflows/` (8 файлов) — триггеры по трек-веткам, `runs-on: ubuntu-latest` с пометкой «switch после G-36», шаги `actions/upload-artifact@v4`, секреты `EAS_ACCESS_TOKEN`, `S3_*`;
- `main` из кода содержит только `src/backend/.env` (`GIGACHAT_LOG_TOKENS=true`, не секрет).

## Приложение 3. Топология проектов cloud.ru (закрыто решением 5а от 2026-12-17)

**Итог: один проект с логическим разделением сред.** Разбор ниже оставлен для трассировки решения (он и породил вопрос 5).

Отправная точка — формулировка PO от 2026-12-17: «в cloud.ru это три проекта/среды с отдельными Container Apps и базами». Факт на 2026-12-16 (`infrastructure/CLOUDRU-INVENTORY.md`): проект **один** — «Антропыч» (`005f8109-a7b1-455b-8134-8c51498e1d5c`), в нём нет ни ВМ, ни кластеров, ни БД; Object Storage — тенантный (`6546552f-…`), бакеты `antropych-web`, `antropych-apk` (+ `antropych-mirror` с 17.12). «Три проекта» означали бы **создание двух новых проектов IAM** (dev/stage/prod), а не переименование существующего.

| Модель | Плюсы | Минусы / что добавляется |
|---|---|---|
| **три проекта** (dev/stage/prod) | жёсткая изоляция квот, биллинга и IAM; ПДн физически только в prod-проекте (152-ФЗ); случайный деплой из dev в prod невозможен на уровне прав | Artifact Registry проектно-скоупед → нужен кросс-проектный доступ для образов (либо дублирование реестра); сеть, SG и DNS заводятся трижды; CI требует трёх наборов переменных окружения; больше шагов на старте |
| **один проект, разделение подсетями/группами и именами сред** | один AR, один контур сети, минимум настройки, быстрый старт E5 | изоляция только логическая (имя + IAM-роли), выше риск перекрёстного влияния и ошибок доступа; биллинг смешан |
| **гибрид: dev+stage в одном, prod отдельным** | прод изолирован (ПДн, биллинг, доступ), интеграционная среда дешёвая общими ресурсами | два контура доступа; правила деплоя различаются по средам (усложнение пайплайнов) |

Ответ на вопрос 5 (сетевой контур) даётся **после** выбора топологии: набор подсетей, SG и точек входа зависит от числа проектов.

## Приложение 2. Не проверено (данные PO, требуют первого прогона)

1. наличие действия `actions/evo-container-app-action@v1` и его актуальные аргументы;
2. поддержка `actions/upload-artifact@v4` / `services:` (postgres-контейнер) на облачных раннерах GitVerse;
3. список портов Container Apps и политика кастомных доменов/TLS;
4. лимиты длительных SSE-соединений в Container Apps (критично для ADR-013);
5. лимиты и цена AR/Object Storage (₽ — только PO, L3-9);
6. наличие gitleaks в раннере/образе или необходимость альтернативы.

**Владелец:** Architect (00) + SRE-Engineer (45) · **Утверждение:** Human PO
**Связанные файлы:** `infrastructure/ENVIRONMENTS.md`, `infrastructure/SECRETS-REGISTRY.md`, `ADR-INDEX.md` (ADR-005/008/009/013/015/018/020), `.gigacode/rules/13-runtime.md`, `.gigacode/plans/1797424244730-lucky-island.plan.md`
