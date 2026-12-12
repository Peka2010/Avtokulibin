# WHY: MCP-сервер GitVerse — rationale, конфиг, ротация токена

**Дата:** 2026-12-12 (Session 86)
**Владелец:** Process-Owner (90) + Architect (00)
**Статус:** подключено; токен ожидает ротации (`B-BUG-56`)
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
2. **`httpUrl`, а не `url`.** Схема конфига подтверждена по классам плагина `gigacode-jetbrains` (`com.sberworks.sberai.mcp.settings.McpServerBean`, `CliMcpSettingsMapper`): поля `command, args, env, cwd, url, httpUrl, headers, timeout`; поле **`command` -> stdio**, **`httpUrl` -> Streamable HTTP (`HttpMcpConfiguration`)**, **`url` -> SSE (`SseMcpConfiguration`)**. Отдельного ключа `type` в JSON нет: транспорт выводится из наличия поля. Валидатор панели формулирует это как ошибку `'url' parameter not allowed for stdio configuration`.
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

| Слой | Проверка | Результат |
|------|----------|-----------|
| `settings.json` | JSON-валидность, LastWrite | ✅ валиден (битый конфиг 04.12 восстановлен) |
| `mcpServers.gitverse` | объявлен, `httpUrl`, Authorization — ссылка `$secret` | ✅ |
| Сеть | TCP 443; `gitverse.ru/api/v4/v6` | ✅ TCP; ⚠️ REST-пути `gitverse.ru/api/*` — ловушка: v4 → 429 (WAF), v3/v6 → 404 (эндпоинтов нет). **API GitVerse для проверок токена не использовать — верный контур только `mcp.gitverse.ru`** |
| Эндпоинт MCP | `POST https://mcp.gitverse.ru/` initialize без токена | ✅ **401** (сервер жив, транспорт верный) |
| Токен | initialize c `Bearer <токен>` / raw | ✅ **Bearer → 200** (`serverInfo: GitVerse MCP Server`); raw → **401** — в поле Authorization префикс `Bearer ` обязателен |
| WinCred | `cmdkey /list` | ❌ запись `git:https://gitverse.ru` всё ещё есть → шаг 2 ротации не выполнен |
| Git SSH | `ls-remote origin` | ✅ main = `86283f3` |
| Protected storage | `mcp-secrets-v2.bin` | ✅ присутствует, обновлён 2026-12-12 22:21 |

**Корень «нет инструмента в чате»:** клиент читает MCP-конфиг при старте сессии; токен в storage обновлён после запуска GIGAIDE → перезагрузка клиента/Reload MCP обязательна, проверка `get_my_user_info` — в новой сессии.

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

**Связанные файлы:** `.gigacode/rules/60-defects.md` (B-BUG-56), `.gigacode/rules/00-project.md` (RULE-5, RULE-7, RULE-15), `PROJECT-CHECKPOINT.md`, `docs/archive/checkpoint-history.md`
