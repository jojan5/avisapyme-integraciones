# Enviar un SMS desde PowerShell (Windows).
#   .\enviar.ps1 -Url http://192.168.1.50:8082 -Clave xxxx -Para +527220000000 -Mensaje "Hola"
param(
    [Parameter(Mandatory)] [string] $Url,
    [Parameter(Mandatory)] [string] $Clave,
    [Parameter(Mandatory)] [string] $Para,
    [Parameter(Mandatory)] [string] $Mensaje,
    [switch] $IA
)

$datos = @{ to = $Para; message = $Mensaje }
if ($IA) { $datos.ai = $true }
$cuerpo = [System.Text.Encoding]::UTF8.GetBytes(($datos | ConvertTo-Json -Compress))

try {
    Invoke-RestMethod -Uri ($Url.TrimEnd('/') + '/') -Method Post -Body $cuerpo `
        -ContentType 'application/json; charset=utf-8' -Headers @{ Authorization = $Clave } | Out-Null
    Write-Host 'SMS en cola.'
} catch {
    $respuesta = $_.Exception.Response
    if ($null -eq $respuesta) {
        Write-Host "Sin conexión con el teléfono: $($_.Exception.Message)"
        exit 1
    }
    $codigo = [int]$respuesta.StatusCode
    $textos = @{ 400 = 'Datos incorrectos'; 401 = 'Clave no válida o desactivada'; 429 = 'Límite alcanzado o cola llena' }
    $texto = if ($textos.ContainsKey($codigo)) { $textos[$codigo] } else { "Error HTTP $codigo" }
    Write-Host "Error: $texto $($_.ErrorDetails.Message)"
    exit 1
}
