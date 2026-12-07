# stop_seaweed.ps1 - Detiene SeaweedFS
$existing = Get-Process -Name "weed" -ErrorAction SilentlyContinue
if ($existing) {
    $existing | Stop-Process -Force
    Write-Host "[OK] SeaweedFS detenido ($($existing.Count) procesos)" -ForegroundColor Green
} else {
    Write-Host "[SKIP] SeaweedFS no está corriendo" -ForegroundColor Yellow
}