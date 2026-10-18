param(
    [string]$Method = 'tools/list',
    [string]$ToolName,
    [string]$ArgumentsJson = '{}',
    [string]$ArgumentsFile
)
$ErrorActionPreference = 'Stop'
$headers = @{Accept='application/json, text/event-stream'}
$init = @{jsonrpc='2.0';id=0;method='initialize';params=@{protocolVersion='2025-11-25';capabilities=@{};clientInfo=@{name='ChumBell-development';version='1.0'}}}
$initialized = Invoke-WebRequest -Uri 'http://127.0.0.1:8000/mcp' -Method Post -ContentType 'application/json' -Headers $headers -Body ($init | ConvertTo-Json -Depth 20 -Compress) -TimeoutSec 30
if ($initialized.Headers['Mcp-Session-Id']) { $headers['Mcp-Session-Id'] = [string]$initialized.Headers['Mcp-Session-Id'][0] }
$headers['MCP-Protocol-Version']='2025-11-25'
$notification = @{jsonrpc='2.0';method='notifications/initialized'}
$null = Invoke-WebRequest -Uri 'http://127.0.0.1:8000/mcp' -Method Post -ContentType 'application/json' -Headers $headers -Body ($notification | ConvertTo-Json -Compress) -TimeoutSec 30
$rpc = @{jsonrpc='2.0'; id=1; method=$Method}
if ($ToolName) {
    $argsObject = if ($ArgumentsFile) { Get-Content -LiteralPath $ArgumentsFile -Raw | ConvertFrom-Json -AsHashtable } else { $ArgumentsJson | ConvertFrom-Json -AsHashtable }
    $rpc.params = @{name=$ToolName; arguments=$argsObject}
}
$response = Invoke-WebRequest -Uri 'http://127.0.0.1:8000/mcp' -Method Post -ContentType 'application/json' -Headers $headers -Body ($rpc | ConvertTo-Json -Depth 100 -Compress) -TimeoutSec 60
if ($ToolName -eq 'capture_image') {
    $capture = $response.Content | ConvertFrom-Json -AsHashtable
    $capture.result.content = @($capture.result.content | Where-Object { $_.type -eq 'text' })
    $capture | ConvertTo-Json -Depth 100 -Compress
} else {
    $response.Content
}
