# start_seaweed.ps1 - Arranca SeaweedFS en background con logs
$dataDir = "E:\02_proyectos\django-rhetorica\.seaweed-data"
$weedExe = "E:\tools\seaweedfs\weed.exe"
$logFile = Join-Path $dataDir "weed.log"
$errFile = Join-Path $dataDir "weed.err.log"

New-Item -ItemType Directory -Path $dataDir -Force | Out-Null

# Matar instancia previa si existe
$existing = Get-Process -Name "weed" -ErrorAction SilentlyContinue
if ($existing) {
    Write-Host "Deteniendo instancia previa..." -ForegroundColor Yellow
    $existing | Stop-Process -Force
    Start-Sleep -Seconds 1
}

# Arrancar en background
$proc = Start-Process -FilePath $weedExe `
    -ArgumentList "server", "-dir=$dataDir", "-s3", "-s3.port=8333" `
    -RedirectStandardOutput $logFile `
    -RedirectStandardError $errFile `
    -WindowStyle Hidden `
    -PassThru

Write-Host "[OK] SeaweedFS arrancado (PID: $($proc.Id))" -ForegroundColor Green
Write-Host "     Logs: $logFile" -ForegroundColor Cyan
Write-Host "     S3:   http://127.0.0.1:8333" -ForegroundColor Cyan
Start-Sleep -Seconds 4

# Verificar
$test = Test-NetConnection -ComputerName 127.0.0.1 -Port 8333 -WarningAction SilentlyContinue
if ($test.TcpTestSucceeded) {
    Write-Host "[OK] Puerto 8333 escuchando" -ForegroundColor Green
} else {
    Write-Host "[!] Puerto 8333 NO responde. Revisa logs:" -ForegroundColor Red
    Get-Content $logFile -Tail 20
}