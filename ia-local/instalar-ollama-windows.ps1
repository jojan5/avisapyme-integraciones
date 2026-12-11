# Instala Ollama en una PC con Windows y la deja lista para que GPSRastreo SMS la use por la red local.
# Ejecuta en PowerShell COMO ADMINISTRADOR:
#   powershell -ExecutionPolicy Bypass -File .\instalar-ollama-windows.ps1 [-Modelo llama3.2]
param([string] $Modelo = 'llama3.2')

$ErrorActionPreference = 'Stop'

if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) {
    Write-Host '1) Instalando Ollama con winget…'
    winget install --id Ollama.Ollama -e --accept-source-agreements --accept-package-agreements
    $env:Path += ";$env:LOCALAPPDATA\Programs\Ollama"
} else {
    Write-Host '1) Ollama ya está instalado.'
}

Write-Host '2) Permitiendo conexiones desde la red local (OLLAMA_HOST=0.0.0.0)…'
[Environment]::SetEnvironmentVariable('OLLAMA_HOST', '0.0.0.0:11434', 'User')
$env:OLLAMA_HOST = '0.0.0.0:11434'

Write-Host '3) Abriendo el puerto 11434 en el firewall (solo redes privadas)…'
if (-not (Get-NetFirewallRule -DisplayName 'Ollama 11434' -ErrorAction SilentlyContinue)) {
    New-NetFirewallRule -DisplayName 'Ollama 11434' -Direction Inbound -Protocol TCP -LocalPort 11434 `
        -Action Allow -Profile Private | Out-Null
}

Write-Host '4) Reiniciando Ollama para aplicar la configuración…'
Get-Process ollama* -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Process ollama -ArgumentList 'serve' -WindowStyle Hidden
Start-Sleep -Seconds 5

Write-Host "5) Descargando el modelo $Modelo (puede tardar)…"
ollama pull $Modelo

$ip = (Get-NetIPAddress -AddressFamily IPv4 |
    Where-Object { $_.PrefixOrigin -in 'Dhcp', 'Manual' -and $_.IPAddress -notlike '169.*' } |
    Select-Object -First 1).IPAddress

Write-Host ''
Write-Host 'Listo. En la app: Mensajes personalizados con IA → Proveedor → "Ollama en la red local"'
Write-Host "  URL:    http://${ip}:11434/v1/chat/completions"
Write-Host "  Modelo: $Modelo"
Write-Host '  Clave:  (vacía)'
Write-Host 'La PC y el teléfono deben estar en la misma red Wi-Fi.'
