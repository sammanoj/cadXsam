param(
    [switch]$SkipOllama,
    [switch]$Force
)

$Root = "D:\cadXsam"
$Backend = Join-Path $Root "backend"
$Frontend = Join-Path $Root "frontend"
$OllamaModels = Join-Path $Root "ollama_models"

Write-Host "=== cadXsam setup ===" -ForegroundColor Cyan

# ── Prerequisites ──────────────────────────────────
function Test-Command($cmd) {
    try { Get-Command $cmd -ErrorAction Stop | Out-Null; return $true }
    catch { return $false }
}

$errors = @()
if (-not (Test-Command python)) { $errors += "Python 3.11+ not found in PATH" }
if (-not (Test-Command node))   { $errors += "Node.js 18+ not found in PATH" }
if ($errors.Count -gt 0) {
    $errors | ForEach-Object { Write-Host "  X $_" -ForegroundColor Red }
    exit 1
}

$pyVer = python --version
$nodeVer = node --version
Write-Host "  Python: $pyVer" -ForegroundColor DarkGray
Write-Host "  Node:   $nodeVer" -ForegroundColor DarkGray

# ── Backend dependencies ───────────────────────────
Write-Host "[1/3] Python packages..." -ForegroundColor Yellow
$reqFile = Join-Path $Backend "requirements.txt"
pip install -q -r $reqFile
if ($LASTEXITCODE -ne 0) { Write-Host "  X pip install failed" -ForegroundColor Red; exit 1 }
Write-Host "  OK" -ForegroundColor Green

# ── Frontend dependencies ──────────────────────────
Write-Host "[2/3] Node packages..." -ForegroundColor Yellow
Set-Location $Frontend
npm install --silent 2>$null
if ($LASTEXITCODE -ne 0) { Write-Host "  X npm install failed" -ForegroundColor Red; exit 1 }
Write-Host "  OK" -ForegroundColor Green

# ── Validate CadQuery + worker ────────────────────
Write-Host "[3/3] Testing CadQuery engine..." -ForegroundColor Yellow
$test = python -c "import cadquery as cq; r = cq.Workplane('XY').box(10,10,10); print('OK')" 2>&1
if ($test -eq "OK") {
    Write-Host "  CadQuery OK" -ForegroundColor Green
} else {
    Write-Host "  X CadQuery failed: $test" -ForegroundColor Red
    exit 1
}

# ── Data directories ──────────────────────────────
New-Item -ItemType Directory -Path $OllamaModels -Force | Out-Null
New-Item -ItemType Directory -Path (Join-Path $Backend "projects") -Force | Out-Null

Write-Host ""
Write-Host "=== Setup complete ===" -ForegroundColor Green
Write-Host "  Run: .\start.ps1" -ForegroundColor Cyan
