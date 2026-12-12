# diag-mcp-gitverse.ps1 — диагностика MCP-контура gitverse (B-BUG-56)
# Запуск: pwsh -NoProfile -File scripts/diag-mcp-gitverse.ps1
# Секреты не выводятся: печатаются только имена полей/статусы.
param([string]$Step = "all")

function Section($n, $t) { Write-Host ("`n=== Шаг $n : $t ===") -ForegroundColor Cyan }
$cfgPath = Join-Path $env:USERPROFILE ".gigacode\settings.json"

# --- 1. Конфиг валиден (прецедент: settings.json был испорчен 2026-12-04) ---
Section 1 "settings.json: существование и валидность JSON"
if (-not (Test-Path $cfgPath)) {
    Write-Host "FAIL: файл не найден: $cfgPath" -ForegroundColor Red
    exit 1
}
Write-Host "OK: файл найден, LastWrite=$((Get-Item $cfgPath).LastWriteTime)"
try {
    $j = Get-Content $cfgPath -Raw | ConvertFrom-Json
    Write-Host "OK: JSON валиден"
} catch {
    Write-Host "FAIL: JSON битый -> $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "Проверьте бэкапы: $($cfgPath).bak-20261212 / $($cfgPath).corrupted"
    exit 1
}

# --- 2. Сервер gitverse объявлен в mcpServers ---
Section 2 "mcpServers: наличие и описание gitverse"
$servers = $j.mcpServers.PSObject.Properties.Name
if (-not $servers) { Write-Host "FAIL: секция mcpServers пуста/отсутствует" -ForegroundColor Red; exit 1 }
Write-Host ("Серверы в конфиге: " + ($servers -join ", "))
if ($servers -notcontains "gitverse") {
    Write-Host "FAIL: gitverse НЕ объявлен -> причина отсутствия инструмента" -ForegroundColor Red
    exit 1
}
$g = $j.mcpServers.gitverse
Write-Host ("gitverse поля: " + ($g.PSObject.Properties.Name -join ", "))
if ($g.command) { Write-Host ("command: " + $g.command) }
if ($g.args)   { Write-Host ("args:    " + ($g.args -join " ")) }
if ($g.url)    { Write-Host ("url:     " + $g.url) }
if ($g.headers) { Write-Host ("headers (имена): " + ($g.headers.PSObject.Properties.Name -join ", ")) }
# проверка: Authorization — ссылка $secret, а не plaintext
$authVal = if ($g.headers) { $g.headers.Authorization } else { $null }
if ($authVal -like '$secret:*') { Write-Host "OK: Authorization — ссылка на secret-storage" }
elseif ([string]::IsNullOrEmpty($authVal)) { Write-Host "WARN: Authorization не задан" -ForegroundColor Yellow }
else { Write-Host "WARN: Authorization — literal (значение не печатаю)" -ForegroundColor Yellow }
if ($Step -eq "1" -or $Step -eq "2") { exit 0 }

# --- 3. Достижимость gitverse.ru ---
Section 3 "Сеть: gitverse.ru:443 и живой API-эндпоинт"
$tcp = Test-NetConnection gitverse.ru -Port 443 -WarningAction SilentlyContinue
Write-Host ("TCP 443: " + $(if ($tcp.TcpTestSucceeded) { "OK" } else { "FAIL" }))
$resp = Invoke-WebRequest "https://gitverse.ru/api/v4/user" -UseBasicParsing -SkipHttpErrorCheck
Write-Host ("GET /api/v4/user без токена -> HTTP " + $resp.StatusCode + " (ожидаем 401 = эндпоинт жив)")
if ($Step -eq "3") { exit 0 }

# --- 4. Токен валиден (ручной ввод, значение не попадает в лог/историю) ---
if ($Step -notin @("all", "4")) {
    Section 4 "Проверка токена — ПРОПУЩЕН (запустите: pwsh -File scripts/diag-mcp-gitverse.ps1 -Step 4)"
} else {
Write-Host "Вставьте НОВЫЙ personal access token (вводится локально, не в чат):"
$tok = (Read-Host "Token").Trim()
if (-not $tok) { Write-Host "SKIP: пусто" -ForegroundColor Yellow; exit 0 }
foreach ($api in @("https://gitverse.ru/api/v4/user", "https://gitverse.ru/api/v3/user")) {
    $r = Invoke-WebRequest $api -Headers @{ "Authorization" = "Bearer $tok" } -UseBasicParsing -SkipHttpErrorCheck
    if ($r.StatusCode -eq 200) {
        $login = ($r.Content | ConvertFrom-Json).username
        Write-Host "OK: $api -> 200, username=$login" -ForegroundColor Green
        break
    } else {
        Write-Host ("{0} -> HTTP {1}" -f $api, $r.StatusCode)
    }
}
Write-Host "Если 401 на обоих: токен отозван/неверен или нужен заголовок 'PRIVATE-TOKEN:' — попробуйте: "
Write-Host "  Invoke-RestMethod https://gitverse.ru/api/v4/user -Headers @{'PRIVATE-TOKEN'='<токен>'}"
}
if ($Step -eq "4") { exit 0 }

# --- 5. Credential Manager: старая учётка git:https://gitverse.ru ---
Section 5 "Windows Credential Manager"
$cm = cmdkey /list 2>$null | Select-String -Pattern "gitverse"
if ($cm) { Write-Host "НАЙДЕНО (требует обновления/удаления при ротации):"; $cm | ForEach-Object { Write-Host "  $_" } }
else     { Write-Host "OK: записей gitverse нет" }
if ($Step -eq "5") { exit 0 }

# --- 6. Git-доступ к репозиторию (SSH) ---
Section 6 "Git: remote и ls-remote"
$repo = "C:\Users\user\Avtokulibin"
git -C $repo remote -v
git -C $repo ls-remote --heads origin 2>&1 | Select-Object -First 3 | ForEach-Object { Write-Host $_ }
if ($Step -eq "6") { exit 0 }

# --- 7. Secret storage ---
Section 7 "состояние .protected-storage"
$ps = Join-Path $env:USERPROFILE ".gigacode\.protected-storage"
if (Test-Path $ps) {
    Get-ChildItem $ps -Force | Select-Object Name, Length, LastWriteTime | Format-Table -AutoSize
    if (Test-Path (Join-Path $ps "mcp-secrets-v2.bin")) { Write-Host "OK: mcp-secrets-v2.bin присутствует" }
    else { Write-Host "FAIL: mcp-secrets-v2.bin отсутствует -> $secret-ссылка не разрешится" -ForegroundColor Red }
} else { Write-Host "FAIL: каталог не найден" -ForegroundColor Red }

Write-Host "`nДиагностика завершена. Если шаги 1-3 и 7 зелёные, а инструмента нет в чате — проблема в загрузке MCP-сервера клиентом: Reload MCP / перезапуск клиента, затем новая сессия и вызов get_my_user_info."
