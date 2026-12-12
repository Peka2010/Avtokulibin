# diag-mcp-endpoint.ps1 — проверка живости и авторизации MCP-эндпоинта gitverse (mcp.gitverse.ru)
# Запуск: .\scripts\diag-mcp-endpoint.ps1   (токен вводится локально, в вывод не попадает)
$tok = Read-Host "Token"
if (-not $tok) { Write-Host "SKIP: пусто"; exit 0 }
$body = '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"diag","version":"1.0"}}}'
foreach ($mode in @("Bearer", "raw")) {
    $auth = if ($mode -eq "Bearer") { "Bearer $tok" } else { $tok }
    Write-Host ("`n=== режим: $mode ===")
    try {
        $r = Invoke-WebRequest "https://mcp.gitverse.ru/" -Method POST -Headers @{
            "Authorization" = $auth
            "Accept"        = "application/json, text/event-stream"
        } -ContentType "application/json" -Body $body -UseBasicParsing -SkipHttpErrorCheck -TimeoutSec 30
        Write-Host ("HTTP " + $r.StatusCode)
        $txt = $r.Content
        if ($txt) { Write-Host ($txt.Substring(0, [Math]::Min(600, $txt.Length))) }
    } catch {
        Write-Host ("ERROR: " + $_.Exception.Message) -ForegroundColor Red
    }
}
