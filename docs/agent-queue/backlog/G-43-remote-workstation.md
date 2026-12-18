---
id: G-43
role: SRE-Engineer
sp: 5
priority: high
depends_on: []
spec: n/a
status: backlog
attempt: 0
---

# G-43 — Удалённое рабочее место агента в cloud.ru (ADR-023, вариант A)

Основание: указание Human PO 2026-12-17 («Мой выбор решения = A. JetBrains Gateway / Remote Development по SSH»; вариант «временная ВМ без изменений в реестрах» отклонён) → **L3-18**, `ADR-INDEX.md` (ADR-023 Accepted), `infrastructure/DEPLOYMENT-ARCHITECTURE.md` §2.3/§7.1/§3 шаг 0.

Цель: интерактивный агент GigaCode, рабочее дерево репозитория, тулчейны, сборка и тесты исполняются на dev-ВМ в cloud.ru; локальная машина — тонкий клиент (экран+клавиатура) и зеркало резерва (ADR-020). Отклонённая альтернатива: GigaCode CLI на ВМ (CLI отсутствует в PATH — L3-15).

## Acceptance criteria

- [ ] Класс ВМ, бюджет и срок согласованы Human PO (L3-9); **создание ВМ исполняет PO или по его явной команде** (`13-runtime.md` §13.8 п.6)
- [ ] ВМ в приватной подсети проекта «Антропыч», вход только по SSH-ключу (доступ №14 `infrastructure/SECRETS-REGISTRY.md`), через bastion или allowlist IP PO; открытые порты — никаких, кроме SSH
- [ ] Пины тулчейнов как у будущего self-hosted раннера (`13-runtime.md` §13.9): git, pwsh 7, Node LTS, Python 3.12; единый образ/скрипт подготовки с G-36
- [ ] **Машинно подтверждено:** плагин GigaCode работает в IDE-бэкенде на ВМ (правка файлов, запуск команд, MCP GitVerse), а учёт токенов пишется — иначе заводится дефект по классу B-BUG-55 (метрики не собираются в новом контуре)
- [ ] Репозиторий клонирован на ВМ из зеркала (`C:\mirror\*.bundle` / S3 `antropych-mirror`), git-remote SSH; локальная копия переведена в режим только-зеркала
- [ ] Секреты перенесены на ВМ (evo-профиль `agent`, `~/.cloudru/fm-api.key`, конфиг GigaCode), значения не проходят через чат и не коммитятся
- [ ] Резерв ВМ: состояние (не ПДн) восстанавливаемо — снапшот/скрипт подготовки зафиксирован в `deploy/`
- [ ] `infrastructure/ENVIRONMENTS.md` и `ADR-020` уточнены: носитель рабочего дерева — ВМ; локальная машина — терминал подключения
- [ ] Домен хоста согласован с G-44 (схема `dev-ak.<домен>`), доступ по SSH — только по ключу

## Ссылки

`ADR-INDEX.md` (ADR-020, ADR-023), `80-escalation.md` (L3-18, L3-9, L3-15), `infrastructure/DEPLOYMENT-ARCHITECTURE.md`, `infrastructure/ENVIRONMENTS.md`, `infrastructure/SECRETS-REGISTRY.md` (№14), `13-runtime.md` §13.8/§13.9, `20-scope.md` (G-36 — общий образ, G-44 — DNS)
