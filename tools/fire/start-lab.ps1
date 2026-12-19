[CmdletBinding()]
param([switch]$CheckOnly)
$ErrorActionPreference='Stop'
$root=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../..'))
$url='http://127.0.0.1:8543/incendios.html'
if(-not $CheckOnly){
    $listener=Get-NetTCPConnection -LocalPort 8543 -State Listen -ErrorAction SilentlyContinue
    if($listener){
        try{
            $page=Invoke-WebRequest -UseBasicParsing -Uri $url -TimeoutSec 3
        }catch{throw 'El puerto 8543 esta ocupado. No se ha cerrado ningun proceso.'}
        if($page.StatusCode -eq 200 -and $page.Content -match 'id="world-map"'){
            Write-Host 'Ecuador Vivo ya esta abierto. No se iniciara otro servidor.'
            Write-Host $url
            return
        }
        throw 'El puerto 8543 pertenece a otro servicio. No se ha cerrado ningun proceso.'
    }
}
$python=Join-Path $root '_local/fire-engine/runtime312/python/python.exe'
if(-not(Test-Path -LiteralPath $python)){
    throw 'Primero ejecuta tools/fire/setup-engine.ps1'
}
& $python -I (Join-Path $root 'scripts/fire_engine.py') --verify
if($LASTEXITCODE){throw 'No se superó la reproducción numérica de referencia'}
$serverPython=Join-Path $root '_local/video-studio/.venv/Scripts/python.exe'
if(-not(Test-Path -LiteralPath $serverPython)){
    throw 'El visor espacial requiere el entorno geográfico de Studio (rasterio, pyproj, numpy).'
}
& $serverPython -c 'import rasterio, pyproj, numpy'
if($LASTEXITCODE){throw 'El entorno geografico no esta completo. No se ha instalado ni cambiado nada.'}
if(-not(Get-Command wsl.exe -ErrorAction SilentlyContinue)){throw 'WSL no esta disponible.'}
& wsl.exe -d Ubuntu -u root -- /opt/ecuador-vivo/forefire/bin/python -c 'import pyforefire'
if($LASTEXITCODE){throw 'ForeFire no esta disponible en Ubuntu. Revisa la instalacion existente de WSL.'}
if($CheckOnly){
    Write-Host 'Requisitos comprobados. No se inicio el servidor ni se hizo una simulacion.'
    return
}
Write-Host 'Abre esta direccion en Edge:'
Write-Host $url
Write-Host 'Mantiene esta ventana abierta. Para detener, espera a que termine el calculo y pulsa Ctrl+C.'
& $serverPython (Join-Path $root 'scripts/fire_server.py')
if($LASTEXITCODE){throw 'El servidor local termino con error. Revisa el mensaje anterior.'}
