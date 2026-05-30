[CmdletBinding()]
param(
    [switch]$NoFrontend,
    [switch]$NoBackend,
    [switch]$NoOpen
)

$Root = "D:\cadXsam"
$Backend = Join-Path $Root "backend"
$Frontend = Join-Path $Root "frontend"
$PidDir = Join-Path $Root ".pids"

# Kill old PIDs
if (Test-Path $PidDir) {
    Get-ChildItem $PidDir | ForEach-Object {
        $p = Get-Content $_.FullName -ErrorAction SilentlyContinue
        if ($p) { Stop-Process -Id $p -Force -ErrorAction SilentlyContinue }
    }
    Remove-Item $PidDir -Recurse -Force
}
New-Item -ItemType Directory -Path $PidDir -Force | Out-Null

Write-Host ">>> cadXsam starting..." -ForegroundColor Cyan

if (-not $NoBackend) {
    $logB = Join-Path $Root "backend.log"
    $env:OLLAMA_MODELS = "D:\cadXsam\ollama_models"
    $pB = Start-Process -NoNewWindow -PassThru -FilePath "uvicorn" -ArgumentList "app.main:app --host 0.0.0.0 --port 8000" -WorkingDirectory $Backend -RedirectStandardOutput $logB -RedirectStandardError $logB
    $pB.Id | Out-File (Join-Path $PidDir "backend.pid")
    Write-Host "  Backend  -> http://localhost:8000 (pid $($pB.Id))" -ForegroundColor Yellow
}

if (-not $NoFrontend) {
    $logF = Join-Path $Root "frontend.log"
    $pF = Start-Process -NoNewWindow -PassThru -FilePath "npx" -ArgumentList "vite --host" -WorkingDirectory $Frontend -RedirectStandardOutput $logF -RedirectStandardError $logF
    $pF.Id | Out-File (Join-Path $PidDir "frontend.pid")
    Write-Host "  Frontend -> http://localhost:5173 (pid $($pF.Id))" -ForegroundColor Yellow
}

if (-not $NoOpen) { Start-Sleep 6; Start-Process "http://localhost:5173" }

Write-Host ""
Write-Host "  Press any key to stop all" -ForegroundColor DarkGray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

Write-Host ">>> Stopping..." -ForegroundColor Cyan
Get-ChildItem $PidDir | ForEach-Object {
    $p = Get-Content $_.FullName -ErrorAction SilentlyContinue
    if ($p) { Stop-Process -Id $p -Force -ErrorAction SilentlyContinue }
}
Remove-Item $PidDir -Recurse -Force
