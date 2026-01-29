# PowerShell script to stop Flask server
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "Stopping Thermal Model API Server" -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host ""

# Find process using port 5000
$process = Get-NetTCPConnection -LocalPort 5000 -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique

if ($process) {
    Write-Host "Found Flask server process: PID $process" -ForegroundColor Yellow
    Stop-Process -Id $process -Force
    Write-Host "Server stopped successfully." -ForegroundColor Green
} else {
    Write-Host "No server found running on port 5000." -ForegroundColor Red
}

Write-Host ""
