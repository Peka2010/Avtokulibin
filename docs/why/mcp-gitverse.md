# WHY: MCP-сервер GitVerse — rationale, конфиг, ротация токена

**Дата:** 2026-12-12 (Session 86)
**Владелец:** Process-Owner (90) + Architect (00)
**Статус:** ✅ подключено и работает; ротация токена завершена 2026-12-12 — `B-BUG-56` VERIFIED (Session 86)
**Правила:** Гейт 90.2 (изменение правила = `rules/` + `why/`), RULE-7 (единственный источник), RULE-5 (бэкап перед правкой), RULE-15 (diff перед применением)

---

## Что подключено

| Параметр | Значение |
|----------|----------|
| Сервер | `gitverse` (hosted, официальный) |
| Транспорт | MCP **Streamable HTTP** — `POST https://mcp.gitverse.ru/`, заголовок `mcp-session-id` |
| Авторизация | `Authorization: Bearer <personal access token>` |
| Инструменты | **68**: `get_repository`, `list_pull_requests`, `pull_request_read`, `issue_read` / `issue_write`, `get_job_logs`, `create_release`, `list_commits` и др. |
| Конфиг | `~/.gigacode/settings.json` -> `mcpServers.gitverse` (файл **вне git**, в коммит не попадает) |
| Бэкап конфига | `~/.gigacode/settings.json.bak-20261212-mcp-gitverse` (снят до правки) |

## Почему так, а не иначе

1. **Hosted вместо npm-пакета.** В npm есть `gitverse-mcp@1.2.1` (MIT, `gitverse.ru/vazotov/gitverse-mcp`), но на машине нет Node.js / Python / uv, то есть stdio-сервер потребовал бы установки рантайма. Хостинг `mcp.gitverse.ru` снимает зависимость от локального рантайма и версионирования пакета (установка Node отменена как ненужная).
2. **`httpUrl`, а не `url`.** Схема конфига подтверждена по классам плагина `gigacode-jetbrains` (`com.sberworks.sberai.mcp.settings.McpServerBean`, `CliMcpSettingsMapper`): поля `command, args, env, cwd, url, httpUrl, headers, timeout`; поле **`command` -> stdio**, **`httpUrl` -> Streamable HTTP (`HttpMcpConfiguration`)**, **`url` -> SSE (`SseMcpConfiguration`)**. Отдельного ключа `type` в **CLI-JSON нет** (его `CliMcpSettingsMapper` не читает); в модели плагина такой enum есть — `mcp.settings.Type = {STDIO, SSE, HTTP}` — но он относится к UI-панели редактирования. Валидатор панели формулирует это как ошибку `'url' parameter not allowed for stdio configuration`.
3. **Транспорт выбран по факту ответа сервера:** `POST /` -> `initialize` 200 (`serverInfo: "GitVerse MCP Server"`); `/mcp`, `/sse`, `/message` -> 404; `GET /` без токена -> 401. SSE-эндпоинта нет, есть единый streamable-эндпоинт.

## Итоговая запись в конфиге

```json
{
  "mcpServers": {
    "gitverse": {
      "httpUrl": "https://mcp.gitverse.ru/",
      "headers": { "Authorization": "$secret:gitverse/Authorization" }
    }
  }
}
```

> Значение секрета **не хранится в JSON**: плагин (`CliMcpProtector` + `PlaintextSecretDetector`) при чтении CLI-настроек вынес токен в
> `~/.gigacode/.protected-storage/mcp-secrets-v2.bin` (шифр + соседний `.key`) и заменил значение ссылкой `$secret:gitverse/Authorization`.
> Формат ключа ссылки: `<serverName>/<fieldName>` (`McpSecretReferences.secretKeyForField`).

## Проверка (полный контур)

| Шаг | Результат |
|-----|-----------|
| `initialize` | 200, `protocolVersion 2025-06-18`, capabilities: `tools.listChanged`, `logging` |
| `tools/list` | 200, 68 инструментов (нужно переиспользование соединения вместе с `mcp-session-id`) |
| `tools/call get_my_user_info` | 200 -> `login: Peka2010`: токен валиден, права подтверждены |
| Аудит копий токена | рабочее дерево репозитория - чисто; логи `~/.gigacode` - чисто; найдено: `.protected-storage` (шифр) и лог чата GIGAIDE |
| Иные хранилища | `git config`: `credential.https://gitverse.ru.helper=wincred`; в **Windows Credential Manager** есть запись `LegacyGeneric:target=git:https://gitverse.ru` (HTTPS-учётка Git) - подлежит обновлению/удалению при ротации |
| Git-доступ | не затронут: `origin = git@gitverse.ru:Peka2010/Avtokulibin.git` (SSH-ключ), ротация HTTP-токена не ломает push/fetch |

## Диагностика Session 86 (2026-12-12, pwsh-контур) — результат по слоям

Инструменты: `scripts/diag-mcp-gitverse.ps1` (слои 1-3, 5-7, без вывода секретов), `scripts/diag-mcp-endpoint.ps1` (initialize с токеном, Bearer/raw).

> Запуск из агента: `pwsh -NoProfile -File scripts/diag-mcp-gitverse.ps1 -Step all`. Шаги 4 и 8 требуют ручного ввода токена (`Read-Host`) — при неинтерактивном stdin они печатают SKIP и выполнение продолжается (гард `$canPrompt`, 2026-12-12). В терминале человека эти шаги работают: `-Step 4` (валидация токена), `-Step 8` (хендшейк + `tools/call get_my_user_info`).

| Слой | Проверка | Результат |
|------|----------|-----------|
| `settings.json` | JSON-валидность, LastWrite | ✅ валиден (битый конфиг 04.12 восстановлен) |
| `mcpServers.gitverse` | объявлен, `httpUrl`, Authorization — ссылка `$secret` | ✅ |
| Сеть | TCP 443; `gitverse.ru/api/v4/v6` | ✅ TCP; ⚠️ REST-пути `gitverse.ru/api/*` — ловушка: v4 → 429 (WAF), v3/v6 → 404 (эндпоинтов нет). **API GitVerse для проверок токена не использовать — верный контур только `mcp.gitverse.ru`** |
| Эндпоинт MCP | `POST https://mcp.gitverse.ru/` initialize без токена | ✅ **401** (сервер жив, транспорт верный) |
| Токен | initialize c `Bearer <токен>` / raw | ✅ **Bearer → 200** (`serverInfo: GitVerse MCP Server`); raw → **401** — в поле Authorization префикс `Bearer ` обязателен |
| WinCred | `cmdkey /list` | ✅ запись `git:https://gitverse.ru` **удалена 2026-12-12** — шаг 2 ротации выполнен (проверка: `pwsh -File scripts/diag-mcp-gitverse.ps1 -Step 5` → «записей gitverse нет») |
| Git SSH | `ls-remote origin` | ✅ main = `86283f3` |
| Protected storage | `mcp-secrets-v2.bin` | ✅ присутствует, обновлён 2026-12-12 22:21 |

**Корень «нет инструмента в чате»:** клиент читает MCP-конфиг при старте сессии; токен в storage обновлён после запуска GIGAIDE → перезагрузка клиента/Reload MCP обязательна, проверка `get_my_user_info` — в новой сессии.

## Официальный рецепт (gitverse.ru/docs/ai/mcp) vs схема GigaCode

> Док прямо оговаривает: **«Реальный формат конфигурации зависит от MCP-клиента»** — пример ниже это generic-шаблон, а не схема GigaCode. Разобрана схема плагина `gigacode-26.11.4.jar` (`com.sberworks.sberai.mcp.*`).

| Пункт документации | GigaCode (GIGAIDE 2026.1, плагин 26.11.4) | Применимо |
|---|---|:--:|
| корень `"servers"` | `mcpServers` (`McpServersBean`, `CliMcpSettingsMapper`) | ❌ |
| `"type": "http"` | enum `mcp.settings.Type = {STDIO, SSE, HTTP}` существует, но это модель **UI-панели**; CLI-маппер ключ `type` не читает — транспорт выводится из наличия поля | ❌ (лишнее) |
| `"url": "https://mcp.gitverse.ru"` | `url` → SSE (`SseMcpConfiguration`); Streamable HTTP → `httpUrl`; у GitVerse MCP SSE-путей нет (`/sse`, `/mcp`, `/message` → 404) | ❌ |
| `Bearer ${input:gitverse_token}` + секция `inputs` (`promptString`) | подстановка `${input:…}` не реализована (в `mcp/cli/*` нет `promptString`/`inputs`); единственный резолвер — `CliMcpSecretResolver`, префикс `$secret:` (regex `\$secret:([A-Za-z0-9_./-]+)`) | ❌ |
| `export GITVERSE_TOKEN` → `Bearer $GITVERSE_TOKEN` | поля `command/args/env/cwd` есть (`McpServerBeanLike`), но `env` — окружение **дочернего stdio-процесса**; для HTTP-сервера процесса нет, `${VAR}`/`$VAR` в заголовках не раскрываются | ❌ |
| `headers` + обязательный префикс `Bearer ` | совпадает (empirically: `Bearer` → 200, raw → 401) | ✅ |
| «клиент с поддержкой удалённых MCP-серверов по HTTP **и пользовательских HTTP-заголовков**» | выполнено: `httpUrl` + `headers` | ✅ |
| «Незаполненный `Authorization: Bearer ...` → 401» | подтверждено: анонимный `initialize` → **401** (штатный ответ, не симптом) | ✅ |

**Вывод:** рабочий конфиг (`mcpServers` + `httpUrl` + `$secret:`) менять не нужно; дословное копирование рецепта сломало бы транспорт (SSE) и авторизацию (литерал `${input:...}` в заголовке → 401).

## Требования к токену (из документации)

> **GitVerse MCP использует тот же токен авторизации, что и Публичный API** (раздел «Начало работы»). Проверка `gitverse.ru/api/v4/user` легитимна как вторичная — при корректном заголовке; зафиксированные 429 (WAF) / 404 (v3, v6) делают её ненадёжной, главный контур — `mcp.gitverse.ru`.

- **Скоупы:** при выпуске токена отмечаются сущности (Репозитории, Задачи, …); для read-only достаточно Чтения, для создания/изменения — Запись. Набор операций = права пользователя, которому принадлежит токен.
- **Однократный показ:** значение выдаётся один раз — отсюда требование вводить его локально (`Read-Host -AsSecureString`), а не через чат (`B-BUG-56`).
- **Симптомы:** `tools/call` → **403** при валидном токене = не отмечена сущность; **401** = токен отозван/неверен. Различение — шаг 8 `scripts/diag-mcp-gitverse.ps1`.
- **Число инструментов:** док (апрель 2026) заявляет **61**, наш `tools/list` вернул **68** — сервер обновился после редакции, список перечитывать из `tools/list`.

## Ручной хендшейк (контур проверки)

```
POST /   initialize                     -> 200 + заголовок Mcp-Session-Id
POST /   notifications/initialized      (тот же Mcp-Session-Id)
POST /   tools/list                     -> result.tools[]
POST /   tools/call get_my_user_info    -> result.content[0].text = JSON-строка {"Result":{"login":...}}
```

Полезная нагрузка `tools/call` лежит в `result.content[0].text` как **JSON-строка** (нужен двойной парсинг). Реализация — `scripts/diag-mcp-gitverse.ps1 -Step 8`.

## Корень «инструментов нет в чате» — флаг IDE (Session 86)

| Файл | Что содержит | Состояние |
|---|---|---|
| `~/.gigacode/settings.json` (CLI) | объявление сервера, `httpUrl`, `$secret:`-ссылка | ✅ корректен (bak2 21:58 == текущий 22:21 по структуре) |
| `%APPDATA%\GIGAIDE\GIGAIDE-2026.1\options\gigacode.mcp.xml` (IDE, **истинный для чата**) | `HttpMcpConfiguration` с адресом/headers и **`enabled=false`** | ❌ сервер выключен |

`CliMcpSyncService` (каждые 60 с, `userEditing=false`) импортирует сервер из CLI-конфига, **сохраняя IDE-флаг `enabled`**: `runSync: existing=[gitverse] serverNames=[gitverse] userEditing=false cliRemoved=[]`. Поэтому смена токена, правка `settings.json` и рестарты клиента не дают инструментов — перечитывается тот же `enabled=false`.

**Лечение:** toggle в UI `Settings → Tools → GigaCode → MCP Servers → gitverse → Enabled → Apply` (правка XML напрямую не надёжна: IDE держит состояние в памяти и перезаписывает файл при выходе), затем **новая сессия чата** — список инструментов фиксируется при старте сессии.

## Процедура ротации токена (локально)

1. **gitverse.ru -> Settings -> Access tokens:** отозвать старый токен, выпустить новый с минимальными scope (чтение/запись репозитория и задач, без admin-скупов).
2. **Windows Credential Manager** (обязательно, иначе Git/клиенты будут ходить отозванной учёткой - `401` при HTTPS-операциях):

   ```powershell
   cmdkey /list | Select-String gitverse          # найти запись git:https://gitverse.ru
   cmdkey /delete:git:https://gitverse.ru          # удалить старую; при следующем HTTPS-запросе ввести новый токен
   ```

   Репозиторий проекта использует SSH (`git@gitverse.ru:...`), поэтому push/fetch от ротации не ломаются - шаг нужен для HTTPS-сценариев (API-проверки, клон по https, CI-тулзы).
3. **Заменить значение в GigaCode, вариант UI (предпочтительно):** `Settings -> Tools -> GigaCode -> MCP Servers -> gitverse -> Authorization -> Bearer <новый> -> Apply -> Reload`. Плагин перезапишет запись `gitverse/Authorization` в защищённом хранилище.
4. **Вариант без UI** (токен не попадает ни в чат, ни в историю команд - ввод скрыт):

   ```powershell
   $cfg = "$env:USERPROFILE\.gigacode\settings.json"
   Copy-Item $cfg "$cfg.bak-rotate-$(Get-Date -Format 'yyyyMMdd-HHmm')" -Force
   $sec = Read-Host 'Новый GitVerse token' -AsSecureString
   $tok = [Net.NetworkCredential]::new('', $sec).Password
   $j = Get-Content $cfg -Raw | ConvertFrom-Json
   if (-not $j.mcpServers.gitverse) { throw 'gitverse не найден в mcpServers' }
   $j.mcpServers.gitverse.headers.Authorization = "Bearer $tok"
   ($j | ConvertTo-Json -Depth 8) | Set-Content $cfg -Encoding utf8 -NoNewline
   $tok = $null
   'записано - выполнить Reload MCP в GigaCode'
   ```

   Plaintext-значение при следующем чтении снова мигрирует в `.protected-storage`, ссылка восстановится автоматически.
5. **Перезагрузить клиент** (или Reload MCP): конфиг читается при старте сессии.
6. **Верифицировать:** `mcp__gitverse__get_my_user_info` должен вернуть `Peka2010`; отдельно убедиться, что **старый** токен отвечает `401` (факт отзыва).
7. **Закрыть `B-BUG-56`** в `.gigacode/rules/60-defects.md` (статус -> VERIFIED на финализации сессии).

> Лог чата `agent-chats/c68520df-....json` (историческая копия старого токена) не редактируется: обесценивание токена на сервере делает его
> безопасным, а вымарывание сообщений разрушает аудит-трейл сессии (см. практику фиксации дефектов в 60-defects).

## Известные ограничения

- **`mcp-session-id` привязан к соединению:** `tools/list` с session-id из другого соединения возвращал `404 Invalid session ID`. При балансировке без sticky-сессий возможны единичные ошибки, лечатся повторным вызовом или переподключением клиента.
- **`issues_create` на SaaS gitverse.ru отдаёт 403** (задокументировано в описании пакета; Tasks 2.0 полноценно доступны только on-premise). Для задач использовать трекер GitVerse вручную либо Sbertrack-контур.
- Версия сервера в `initialize`: `dev`, контракт может меняться; при `listChanged` клиент перезапрашивает список инструментов.
- **IDE-флаг `enabled` переживает рестарты** (`gigacode.mcp.xml` в `%APPDATA%`); синк из CLI его не сбрасывает — первый пункт диагностики при «нет инструмента в чате».
- **REST `gitverse.ru/api/*` — вторичный контур:** v4 отдаёт 429 (WAF), v3/v6 — 404; скоупы токена через него не проверяются, только через `tools/call` (403).

**Связанные файлы:** `.gigacode/rules/60-defects.md` (B-BUG-56), `.gigacode/rules/00-project.md` (RULE-5, RULE-7, RULE-15), `PROJECT-CHECKPOINT.md`, `docs/archive/checkpoint-history.md`
