$ErrorActionPreference='Stop'
$repo=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
$fixture=Join-Path ([IO.Path]::GetTempPath()) ('ecuador-studio-pause-'+[guid]::NewGuid())
$scriptFolder=Join-Path $fixture 'production/video_studio'
$state=Join-Path $fixture '_local/video-studio'
New-Item -ItemType Directory -Path $scriptFolder,$state -Force | Out-Null
Copy-Item -LiteralPath (Join-Path $repo 'production/video_studio/launch.ps1') -Destination (Join-Path $scriptFolder 'launch.ps1')
$marker=Join-Path $state 'PAUSADO.json'
'{"status":"paused"}' | Set-Content -LiteralPath $marker -Encoding utf8
$global:studioPauseRequests=0
function Invoke-WebRequest { $global:studioPauseRequests++; return [pscustomobject]@{StatusCode=200} }
$launcher=Join-Path $scriptFolder 'launch.ps1'
try{
 $output=(& $launcher -NoBrowser | Out-String)
 if($output -notmatch 'pausados' -or $global:studioPauseRequests -ne 0 -or -not(Test-Path -LiteralPath $marker)){throw 'La pausa debe impedir red, instalación y arranque, y conservar el marcador.'}
 Write-Output 'OK: pausa sin efectos secundarios.'
 & $launcher -NoBrowser -Resume | Out-Null
 if((Test-Path -LiteralPath $marker) -or $global:studioPauseRequests -ne 1){throw 'Solo Resume explícito debe retirar el marcador y recuperar el flujo normal.'}
 Write-Output 'OK: reanudación explícita.'
 & $launcher -NoBrowser | Out-Null
 if($global:studioPauseRequests -ne 2){throw 'Sin marcador debe conservarse el comportamiento anterior.'}
 Write-Output 'OK: arranque normal sin marcador.'
}finally{
 # Exact fixture allocated by this test; never remove a workspace directory.
 $safe=[IO.Path]::GetFullPath($fixture)
 $temp=[IO.Path]::GetFullPath([IO.Path]::GetTempPath())
 if($safe.StartsWith($temp,[StringComparison]::OrdinalIgnoreCase) -and [IO.Path]::GetFileName($safe) -like 'ecuador-studio-pause-*') {Remove-Item -LiteralPath $safe -Recurse -Force}
 Remove-Variable studioPauseRequests -Scope Global -ErrorAction SilentlyContinue
}
