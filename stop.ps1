$Root = "D:\cadXsam"
$PidDir = Join-Path $Root ".pids"

if (Test-Path $PidDir) {
    Get-ChildItem $PidDir | ForEach-Object {
        $p = Get-Content $_.FullName -ErrorAction SilentlyContinue
        if ($p) { Stop-Process -Id $p -Force -ErrorAction SilentlyContinue }
    }
    Remove-Item $PidDir -Recurse -Force
    Write-Host "Servers stopped" -ForegroundColor Green
} else {
    Write-Host "No PIDs to kill" -ForegroundColor Yellow
}
