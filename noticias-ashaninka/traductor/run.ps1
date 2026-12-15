# Arranca el servicio BiTAM es->cni en 127.0.0.1:8100 (un solo worker: el modelo ocupa ~3 GB).
# Uso (desde noticias-ashaninka/traductor):  .\run.ps1   [-Puerto 8100] [-Device auto|cuda|cpu] [-Escucha 100.x.y.z]
# -Escucha (o $env:BITAM_HOST): dirección de escucha, por defecto 127.0.0.1. Para el servidor en la nube,
# la IP de Tailscale de este PC; NUNCA 0.0.0.0 en una red pública (el servicio no tiene autenticación).
param(
    [int]$Puerto = 8100,
    [string]$Device = "auto",
    [string]$Escucha = $(if ($env:BITAM_HOST) { $env:BITAM_HOST } else { "127.0.0.1" })
)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
if (-not $env:BITAM_MODELS_DIR) {
    $env:BITAM_MODELS_DIR = (Resolve-Path "..\..\..\bitam_modelos_entrega\modelos").Path
}
$env:BITAM_DEVICE = $Device
Write-Host "Modelos: $env:BITAM_MODELS_DIR | dispositivo: $Device | http://${Escucha}:$Puerto"
uv run uvicorn servidor:app --host $Escucha --port $Puerto --workers 1
