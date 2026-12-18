# Реестр секретов и доступов (без значений)

**Дата:** 2026-12-14 · **Обновлено:** 2026-12-17 (Session 91 — блок CI-секретов C-01…C-08 по L3-17; строки 14–15 по ADR-023/L3-18 и неподключённым доменам G-44) · **Владелец:** SRE-Engineer (45) · **Задача:** TD-20
**Правила:** `13-runtime.md` §13.8, RULE-5, `00-project.md` §«Правило смены модели» (секреты в репозиторий не вносятся)

> **ВАЖНО: в этом файле не может быть значений секретов** — только имя, владелец, где хранится значение, способ выпуска и срок ротации. Значения живут в защищённом хранилище клиента/раннера. Прецеденты нарушения: B-BUG-56 (токен в чате), B-BUG-57 (легаси-креденциалы в архиве репозитория).

| # | Доступ | Где значение | Владелец-роль | Способ выпуска | Ротация | Связанные задачи |
|---|---|---|---|---|---|---|
| 1 | GitVerse personal access token (MCP + Публичный API) | `~/.gigacode/.protected-storage/mcp-secrets-v2.bin`; в CI — секрет раннера | Human PO (выпуск) / SRE (использование) | gitverse.ru → Settings → Access tokens, скоупы: Репозитории + Задачи, Чтение/Запись | 90 дней или по инцiденту; процедура — `docs/why/mcp-gitverse.md` | B-BUG-56 (VERIFIED) |
| 2 | SSH-ключ репозитория (remote проекта) | `~/.ssh` (вне репозитория) | Human PO | генерация ключа, публичная часть в GitVerse | при смене машины/подозрении | — |
| 3 | Windows Credential Manager `git:https://gitverse.ru` | учётная запись Windows | Human PO | `cmdkey` / UI | при ротации токена (шаг 2 процедуры) | B-BUG-56 |
| 4 | GigaChat Client ID/Secret (легаси, сервис остановлен 2026-11-30) | значения остались в git-истории и архиве | Human PO (ротация/подтверждение неактуальности) | — (сервис недоступен) | отзыв/архивная отметка | B-BUG-57 (OPEN) |
| 5 | LLM-ключ cloud.ru (замена GigaChat) | секрет раннера + конфиг среды | SRE-Engineer (45) | кабинет cloud.ru после утверждения ADR-015 | 90 дней | ADR-015, G-30, гейт 0.8 (L3-9) |
| 6 | PostgreSQL / Redis / S3 стендов cloud.ru | секреты окружения раннера | SRE-Engineer (45) | кабинет cloud.ru | по стендам: dev/stage/prod | G-30, G-32, G-33 |
| 7 | EAS Access Token (сборки/публикация мобильных) | секрет раннера + EAS credentials | Release-Manager (45) | expo.dev → tokens | 90 дней | G-29, G-31 |
| 8 | Android keystore / alias | EAS credentials (managed) | Release-Manager (45) | `eas credentials -p android` | при смене подписи | G-31, `APP-STORE-ANDROID-PREP.md` |
| 9 | Apple Distribution/Provisioning + App Store Connect API key | EAS credentials | Release-Manager (45) | Apple Developer (закупка — L3-9) | по сроку сертификатов | G-31, `APP-STORE-IOS-PREP.md` |
| 10 | SMS-шлюз, платёжный провайдер (SberPay) | секреты раннера/бэкенда | Implementer (40) + Security (00) | контракты Phase 2.1 Procurement | по контракту | P10 Procurement |
| 11 | JWT signing key backend | секрет среды backend | SRE-Engineer (45) | генерация, хранение в secret-store | 180 дней | `specs/api/01-API-Contract.yaml` |
| 12 | Cloud.ru Evolution: ключ доступа сервисного аккаунта `gigacode-service` (Key ID `68aa****c06e`) для CLI `evo` (Evolution CMCP, официальный инструмент управления облаком); из него же выведены S3-ключи Object Storage (`evo configure s3`, tenant `6546552f-…`) | `%APPDATA%\evo\credentials.yaml` (ACL — только пользователь; значение в чат/репозиторий не вносилось — ввод был интерактивным в терминале PO) | Human PO (выпуск/роли) / SRE-Engineer (использование) | console.cloud.ru → Сервисные аккаунты → Ключи доступа → Создать ключ (либо `evo login`) | срок ключа до 2027-06-14; **решение PO 2026-12-16: роль `platform.project.admin` оставить, роли раздельно позже**; отзыв: удалить ключ в кабинете + `evo configure delete` | G-39/`PLAN-G39`, `infrastructure/CLOUDRU-INVENTORY.md` |
| 13 | Cloud.ru Foundation Models (БЯМ, базовые AI-модели): API-ключ `gigacode-api-key` сервисного аккаунта `gigacode-service` — канал LLM (замена GigaChat)| рабочий файл агента: `%USERPROFILE%\.cloudru\fm-api.key` (ACL только пользователь); ⚠️ **B-BUG-59: значение попало в чат при вводе (`Read-Host` без `-AsSecureString`) — ротируется Human PO; повторный ввод только через `-AsSecureString`** | Human PO (выпуск/ротация) / SRE + Implementer (использование) | console.cloud.ru → Сервисные аккаунты → gigacode-service → Учетные данные доступа → вкладка «API-ключи» → Создать API-ключ (сервис Foundation Models) | активен до 2027-11-25; внеплановая ротация по B-BUG-59; **2026-12-17 health-check (A9): в рабочем файле `fm-api.key` лежало отозванное значение — БЯМ отвечал HTTP 400 `invalid api key secret`; после перезаписи PO (`pwsh -File scripts/cloudru-fm-health.ps1 -WriteKey`, скрытый ввод) повторный прогон — OK, B-BUG-59 → VERIFIED** | B-BUG-59, ADR-005 (фабрика AI-клиентов), ADR-015 (LLM-контур), G-30 (dev-среда), `docs/why/model-choice.md` |

| 14 | SSH-ключ dev-ВМ удалённого рабочего места (ADR-023 (решение: удалённое рабочее место в cloud.ru), задача G-43) | приватная часть — на клиенте PO (`~/.ssh`), публичная — в `authorized_keys` ВМ; в репозиторий не вносится | Human PO (выпуск/отзыв) | генерация ключа PO, добавление на ВМ при её создании | при смене машины или подозрении; отзыв — удаление строки из `authorized_keys` | `G-43`, L3-18, `13-runtime.md` §13.8 |
| 15 | Доступ к кабинету регистратора доменов `antropych.ru`, `antropych.online` (делегирование DNS в cloud.ru) | UI/учётная запись регистратора (значения не фиксируются) | Human PO | выпуск отдельного доступа/ключа DNS у регистратора; зона создаётся в cloud.ru | при смене регистратора/подозрении; срок продления доменов — календарь PO | `G-44` (домены куплены, не подключены), ADR-009/ADR-025 |

## CI-секреты (конвенция имён по решению PO L3-17, 2026-12-17)

Носитель значений — **только раздел «Секреты и переменные» GitVerse** (решение 6 интервью G-39); значения не дублируются в `deploy/`, раннерах и облачном Secret Manager; в реестре — только имена, владелец и срок (без значений, `13-runtime.md` §13.8 п.2).

| # | Имя | Кто выпускает | Потребитель | Примечание |
|---|---|---|---|---|
| C-01 | `CLOUD_RU_PROJECT_ID` | Human PO | `backend-deploy`, `web-deploy`, `mirror-backup` | проект «Антропыч» (`005f8109-…`) — непубличный идентификатор, значение сверяется с `infrastructure/CLOUDRU-INVENTORY.md` |
| C-02 | `CLOUD_RU_REGISTRY` | Human PO | `backend-deploy` (Kaniko `--destination`) | адрес Artifact Registry |
| C-03 | `CLOUD_RU_USERNAME` / `CLOUD_RU_PASSWORD` | Human PO | `backend-deploy` (publish в AR, deploy в Container Apps) | сервисный аккаунт контейнерного реестра; ротация — только PO |
| C-04 | `EXPO_TOKEN` | Human PO (EAS organization, G-31) | `mobile-rn`, `mobile-release`, `mobile-ota` | **заменяет `EAS_ACCESS_TOKEN`** в `.gitverse/workflows/mobile-rn.yaml` — правка в волне CI (Sprint 25) |
| C-05 | `S3_ENDPOINT` / `S3_BUCKET` / `S3_ACCESS_KEY` / `S3_SECRET_KEY` | Human PO (выведены `evo configure s3`, tenant `6546552f-…`) | `mirror-backup.yaml`, шаги артефактов (G-41) | бакет резерва — `antropych-mirror` (создан PO 17.12); класс хранения «Однозонный» по предупреждению облака |
| C-06 | `SBERPAY_*` (ключи, солты, callback-URL) | Human PO (контракт P10 Procurement) | backend dev/stage/prod | stage — **sandbox-ключи** (указание PO 2026-12-17); прод-значения не участвуют в CI до ручного approve |
| C-07 | `DB_URL` (DSN managed PostgreSQL) | Human PO | backend среды, миграции | приватная сеть (дизайн доступов A), в репозиторий не вносится |
| C-08 | `DEPLOY_SSH_KEY` | Human PO | bastion/служебные доступы (только при выборе самохостed-контура) | используется не во всех вариантах волной CI |

Гейт `secret-scan` (gitleaks или эквивалент) — блокирующий шаг в `spec-validate` (`50-testing.md` §CI-гейты); легаси-файл `src/backend/.env` выводится из индекса задачей G-40 (значений секретов в нём нет — строка `GIGACHAT_LOG_TOKENS=true`).

## Правила обращения

1. Значение не вводится в чат, не логируется, не коммитится (включая `.env`, снапшоты `backups/`, `docs/agent-runs/`).
2. Ввод значений — локально владельцем (UI клиента/секрет раннера), не агентом.
3. При попадании значения в репозиторий или чат — немедленно `B-BUG-NN` в `60-defects.md` (RULE-5.2) и ротация (прецеденты B-BUG-56, B-BUG-57).
4. Headless-джоба получает доступ только через секрет раннера, с минимальным scope; список доступов джобы документируется в её отчёте (без значений).
5. Проверка «нет секретов в новых файлах» — шаг CI (TD-20, критерий выше).
