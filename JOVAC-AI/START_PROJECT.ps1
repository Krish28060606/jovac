$ErrorActionPreference = "Stop"
Set-Location -LiteralPath $PSScriptRoot
if (-not (Get-Command python -ErrorAction SilentlyContinue)) { throw "Python 3 is required." }
if (-not (Test-Path ".venv\Scripts\python.exe")) {
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw "Virtual environment creation failed." }
}
$py = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
& $py -c "import flask, flask_cors, requests, pytest, tree_sitter, tree_sitter_java, tree_sitter_c, tree_sitter_cpp, tree_sitter_javascript"
if ($LASTEXITCODE -ne 0) {
    & $py -m pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) { throw "Dependency installation failed. Check your internet connection." }
}
& $py -c "from backend.parsers.treesitter_parser import grammar; [grammar(x) for x in ('java','c','cpp','javascript')]"
if ($LASTEXITCODE -ne 0) { throw "Language parser startup check failed." }
& $py -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw "Startup regression tests failed. See the errors above." }

$port = 5001
while ($port -le 5010) {
    $listener = New-Object System.Net.Sockets.TcpListener -ArgumentList ([System.Net.IPAddress]::Loopback), $port
    try { $listener.Start(); $listener.Stop(); break } catch { $port++ }
}
if ($port -gt 5010) { throw "No free local port between 5001 and 5010." }
$url = "http://127.0.0.1:$port/"
Write-Host "JOVAC Studio V3: $url" -ForegroundColor Green
$ollama = Get-Command ollama -ErrorAction SilentlyContinue
if (-not $ollama) { throw "Install Ollama and make sure ollama is available on PATH." }
try { $tags = Invoke-RestMethod -Uri "http://127.0.0.1:11434/api/tags" -TimeoutSec 3 } catch {
    Start-Process -FilePath $ollama.Source -ArgumentList "serve" -WindowStyle Minimized
    Start-Sleep -Seconds 4
    $tags = Invoke-RestMethod -Uri "http://127.0.0.1:11434/api/tags" -TimeoutSec 5
}
if ("qwen2.5-coder:3b" -notin @($tags.models | ForEach-Object {$_.name})) {
    & $ollama.Source pull qwen2.5-coder:3b
    if ($LASTEXITCODE -ne 0) { throw "Model download failed." }
}
$env:MODEL_NAME = "qwen2.5-coder:3b"
$env:OLLAMA_BASE_URL = "http://127.0.0.1:11434"
$browserJob = Start-Job -ArgumentList $url -ScriptBlock {
    param($appUrl)
    for ($i=0;$i -lt 30;$i++) {
        try {
            $null = Invoke-WebRequest -UseBasicParsing -Uri $appUrl -TimeoutSec 1
            Start-Process $appUrl
            break
        } catch { Start-Sleep -Seconds 1 }
    }
}
try {
    & $py -m flask --app run:app run --host 127.0.0.1 --port $port
} finally {
    Remove-Job -Job $browserJob -Force -ErrorAction SilentlyContinue
}
