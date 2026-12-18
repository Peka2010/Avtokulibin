# Session 91 — 2026-12-17 (финализация)

**Ветка:** `main` · **План:** `.gigacode/plans/1797424244730-lucky-island.plan.md` (G-39, проект архитектуры развёртывания)
**Главный итог:** **G-39 закрыт** — целевая архитектура контура утверждена Human PO (**L3-17**), носитель `infrastructure/DEPLOYMENT-ARCHITECTURE.md` (APPROVED); ADR-015 → Accepted условно; B-BUG-59 → VERIFIED (канал БЯМ живой).

## Что сделано

| Зона/шаг | Результат | Коммит |
|---|---|---|
| Указание PO | A7b (бакет + прогон `mirror-sync -ToS3`/`-Restore`) отложен в конец очереди; перенос в плане, L3-12, истории, чекпоинте | `4b0cc61` |
| A9 | создан `scripts/cloudru-fm-health.ps1` (health-check БЯМ, значение ключа не выводится, режим `-WriteKey`); первый прогон NOKEY → после ввода ключа PO — **OK** (генерация `GigaChat/GigaChat-4-708B-A41`, 2154 мс, `finish=stop`) | `2a1195a`, `d5aa4f7` |
| A5 | реестр навыков `skills/README.md` + карточка `skills/cloudru-admin` v1.0.0 (SKILL/passport/tests, тесты Т1–Т4/Т7 подтвер прогонами) | `fed4c80` |
| A6 | `13-runtime.md` §13.8 п.6: платные ресурсы облака — остановочная точка; флаг `-y/--yes` агенту запрещён | `fed4c80` |
| TD-19 | указатели `PLAN-G39` backlog→claimed в 4 live-носителях (moved 34 → 32) | `3577e1f` |
| Зона C, шаг 0 | сверка видения PO с нормой → создан `infrastructure/DEPLOYMENT-ARCHITECTURE.md` | `e2a1cf8` |
| Зона C, решения | L3-17 в `80-escalation.md`: монорепо `src/*`+`deploy/`, `develop`→stage / `main`→prod, Container Apps, облачные раннеры + S3-артефакты | `9bd2cff` |
| Реестры | gaps **G-40…G-42**, снятие блокера G-36, ADR-024/025 + редакции ADR-008/009/015/018, гейты `secret-scan`/`prod-approval`/`artifact-s3`, `12-binding` v1.7.0, §Sprint 25–26 пересобран (E5 8→5 SP, G-33 → Sprint 27), задачи в `docs/agent-queue/backlog/` | `db4ff9e`, `efbc7fd` |
| Интервью 5–11 | один проект cloud.ru с логическим разделением; дизайн доступов A (БД приватно, вход = платформа); бакет `antropych-mirror` (создан PO, класс «Однозонный»); мониторинг Prometheus/Grafana + Sentry; порог авто-откатa SSE > 30 с; секреты — только GitVerse; `mirror-backup` в CI; волна CI → Sprint 25 | `890c7b6`, `47f59c2` |
| Зона D | ADR-015 → Accepted условно (условие — проверка приватного доступа Container Apps, фолбэк §7.2); `20-scope` G-39 → CLOSED (41 = 15/23/3, 197 SP); `PLAN-G39` → `done/` (grade good); отчёт `docs/agent-runs/2026-12-17-PLAN-G39-architec.md` | `6fa692d`, `2ccc8b4`, `29c794d` |
| TD-20 | блок имён CI-секретов `C-01…C-08` в `infrastructure/SECRETS-REGISTRY.md` | `2f07dfd` |
| Гигиена | исправлены вхождения `U+FFFD` (mojibake) в `NAVIGACIYA.md` и `scripts/audit-rn-native-mentions.ps1` | `47f59c2`, `6fa692d` |

**Гейты на финализации:** `nav-audit` dangling=0 / hub=ok / carrier-maps=1 · `audit-agent-queue` violations=0 (16 id) · `validate-spec-metadata` 36 файлов 9×4 OK · `native-audit` violations=0.

## Что доделать в следующей сессии (по порядку)

1. **Проверка условия ADR-015 (блокёр подтверждения архитектуры):** машинный тест приватного доступа Container Apps к подсетям managed PG/Redis в cloud.ru. Если не подтверждается — включить фолбэк `infrastructure/DEPLOYMENT-ARCHITECTURE.md` §7.2 (peer/шлюз или ВМ; временный публичный адрес БД = дефект P2 до prod) и вынести пересмотр как новый L3-2. Носитель AC — `G-30` (dev-среда).
2. **Волна CI (Sprint 25, решено PO):** `G-40` (миграция кода в монорепо + ветвление `develop`/`main` + перенос триггеров на `paths:` + вывод `src/backend/.env` из индекса — операции с файлами требуют команды PO), `G-41` (S3-артефакты CI), новые пайплайны `backend-deploy.yaml`, `mobile-ota.yaml`, шаг `secret-scan` в `spec-validate`; замена `EAS_ACCESS_TOKEN` → `EXPO_TOKEN`.
3. **SDD v2.1.0:** `Z7` (CI-гейт `nav-audit` в `spec-validate` — больше не ждёт G-36) и `Z8` (закрытие трека, реестры, ретро).
4. **TD-16** (живой учёт токенов: `scripts/collect-usage.ps1`, `logs/sources/`, раздельные M1-exact/M1-approx) — носитель закрытия B-BUG-55 (L3-15).
5. **RN-блок Sprint 24:** `G-31` (EAS organization + аккаунты сторов) открывает `G-26…G-29`; добавить `G-42` (OTA `eas update` + RuStore) в критерии релизного контура.
6. **Наблюдаемость (решение PO — Prometheus/Grafana + Sentry):** составить задачи в `G-33` (prod) с обязательным дашбордом ошибок платёжных вебхуков и порогом авто-откатa «деградация диагностики SSE > 30 с».
7. **A7b — последним (указание PO 2026-12-17):** прогон `scripts/mirror-sync.ps1 -ToS3` / `-Restore` в бакет `antropych-mirror` (класс хранения «Однозонный» по предупреждению облака); `untrack backups/` (L3-12) — команда не выдана.
8. **Мелочи процесса:** выбор эталонной модели БЯМ остаётся за PO (`docs/why/model-choice.md`, шаги 2–4); роли сервисных аккаунтов cloud.ru — раздельно позже (решение PO 16.12).

## Метрики (RULE-13)

Источник токенов IDE по-прежнему заморожен (B-BUG-55, закрытие идёт по TD-16): M1 = 27 505 226, C1 = 178 783,97 ₽ без изменений; потребление S91 = **N/A (data loss)**. Привязка задач Session 91: `PLAN-G39`, `G-39`, `G-37`, `G-40…G-42`, `B-BUG-59`, `L3-17`, `TD-19`, `TD-20` — строка в `logs/session-task-registry.csv` (SP: 5 по закрытому G-39 + 11 новых gaps в плане).

## Продолжение после первой финализации (2026-12-18)

Первая финализация — тег `session-91-final` @ `94e17f5`. По команде PO «работай» сессия продолжилась.

| Шаг | Результат | Коммит |
|---|---|---|
| Указание PO: агент на сервере, без гонки трафика и без локальной CPU | разобраны варианты исполнения (GitVerse CI, self-hosted runner, GigaCode CLI на ВМ, IDE-бэкенд на ВМ) | — |
| **L3-18 / ADR-023 Accepted** | выбран **вариант A: JetBrains Gateway / Remote Development по SSH** на dev-ВМ cloud.ru; отклонены CLI-агент и «временная ВМ без записей в реестрах»; заведены **G-43** (рабочее место, 5 SP) и **G-44** (DNS/TLS, 3 SP), доступы №14–15 в `SECRETS-REGISTRY.md` | `8edaa5a` |
| Учёт доменов | PO сообщил: `antropych.ru` и `antropych.online` **куплены, но не подключены** к cloud.ru (инвентарь: DNS-зон нет) → G-44, схема `api-<env>.antropych.ru` | `8edaa5a` |
| Диагностика квот (по запросу PO) | машинно: `vm list`/`disk list`/`vpc fips`/`backup list`/`ca list`/`k8s list`/`pg list`/`redis list` — **пусто**; `org quotas` → HTTP 403 `dont have permissions to customers`; `billing balance` требует `CLOUDRU_AGREEMENT_ID`; `vm create --dry-run` → «квота: не проверена (ключ проекта)» и цена `gen-4-16` + 80 ГБ + floating IP = **6 807,60 ₽/мес** (9,46 ₽/час); consumption 01.12–17.12 = 2 370 ₽ | `8990839` |
| Снимок карточки ВМ (18.12) | «Суммарный объем дискового пространства превышает квоту на проект. **Остаток по квоте — 0 ГБ**» и «Исчерпана квота на вычислительные ресурсы: количество vCPU, объем RAM» → **лимиты выставлены в ноль, а не израсходованы**; переключение Dedicated→Shared/Balanced закрыто **уровнем подписки**; **заявка на увеличение отклонена support-ом** | `9b40050` |
| **L3-19** (ожидает решения PO) | зафиксированы последствия: **G-43, G-36 и опция VKS отложены**; E5/волна CI не затронуты (облачные раннеры L3-17); PaaS-путь (Container Apps + managed PG) требует теста | `c613b41` |
| Ответы PO на вопросы 1–4 (18.12) | тариф — **не решено**; **тест Container App + PostgreSQL разрешён** (откат = удаление), исполнение по команде «старт»; работа агента — **на паузе**; домены — **оба**, основной `antropych.ru` | `20bf5da` |
| Маркетплейс (ответ на вопрос PO) | `evo marketplace list`: готовые образы **Grafana, Prometheus, Grafana-Loki, Zabbix Server/Proxy, Elasticsearch, Kibana** + k8s-аддон `prometheus-node-exporter`; развёртывание `evo vm create <имя> --image prometheus-ubuntu-22.04` — но каждая такая ВМ ест те же недоступные квоты | `8990839` |

## Задачи следующего входа (обновлённый список)

1. **Тест PaaS-пути** (разрешён PO, ждёт «старт»): создать 1 Container App и 1 managed PostgreSQL, проверить доступ извне и из CI, затем удалить; результат — в `docs/agent-runs/` и `CLOUDRU-INVENTORY.md`.
2. **Решение PO по тарифу (L3-19)**: менять уровень подписки (разблокирует ВМ → G-43, G-36, VKS) или жить на PaaS + облачных CI-раннерах.
3. **DNS и TLS (G-44)**: зоны `antropych.ru` и `antropych.online`, делегирование у регистратора (��олько PO), схема имён, сертификаты.
4. **Волна CI (Sprint 25)**: G-40 (миграция в монорепо, `paths:`, вывод `src/backend/.env` из индекса), G-41 (артефакты в S3), `backend-deploy.yaml`, `mobile-ota.yaml`, `secret-scan`, `EXPO_TOKEN`.
5. **SDD v2.1.0**: Z7 (гейт `nav-audit` в `spec-validate`), Z8 (закрытие трека); **TD-16** (живой учёт токенов — закрывает B-BUG-55; без него учёт S91 снова N/A); `G-31` → RN-блок `G-26…G-29`.
6. **A7b — последним:** прогон `mirror-sync -ToS3`/`-Restore` в `antropych-mirror` (класс «Однозонный»).

## Метрики финализации (RULE-13)

Прогон 2026-12-18: **SOURCE FROZEN** (источник `usage_record.jsonl` — последний запись 2026-12-04 15:05, **14,1 дня**) → M1 = 27 505 226, C1 = 178 783,97 ₽ без изменений, `logs/token-consumption.csv` не изменился → коммита `chore(metrics)` нет by design; потребление S91 = **N/A (data loss)**; привязка задач — строки `2026-12-17` и `2026-12-18` в `logs/session-task-registry.csv`. Живой учёт — **TD-16** (M1-exact/M1-approx, адаптеры `logs/sources/`).

**Владелец:** Process-Owner (90) · **Связанные файлы:** `PROJECT-CHECKPOINT.md`, `docs/archive/checkpoint-history.md`, `infrastructure/DEPLOYMENT-ARCHITECTURE.md`, `infrastructure/CLOUDRU-INVENTORY.md`, `docs/agent-runs/2026-12-17-PLAN-G39-architec.md`, `.gigacode/plans/1797424244730-lucky-island.plan.md`
