# Isolated optional numerical engine. No system installer, PATH changes, WSL or Studio changes.
[CmdletBinding()]
param()
$ErrorActionPreference='Stop'
$root=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../..'))
$base=Join-Path $root '_local/fire-engine'
$downloads=Join-Path $base 'downloads'
$runtime=Join-Path $base 'runtime312'
$site=Join-Path $base 'site'
New-Item -ItemType Directory -Force -Path $downloads,$runtime,$site | Out-Null
$runtimeName='cpython-3.12.15+20261013-x86_64-pc-windows-msvc-install_only.tar.gz'
$runtimeUrl='https://github.com/astral-sh/python-build-standalone/releases/download/20261013/cpython-3.12.15%2B20261013-x86_64-pc-windows-msvc-install_only.tar.gz'
$runtimeHash='bbc902d4d187ac4914915bf538196a064b49109a33a104965b5164ced5b80a1e'
$wheelName='pyrothermel-0.1.4-cp312-cp312-win_amd64.whl'
$wheelUrl='https://files.pythonhosted.org/packages/06/79/3a90f52dbf53a8a2415d918433a5578cf8a24e8b33bc3b71b46fa778c0ee/pyrothermel-0.1.4-cp312-cp312-win_amd64.whl'
$wheelHash='1105fb6b53e55f42d62b54b375feac4c9e11dafdfc96e6d252c4b61ebc2e0e6b'
foreach($item in @(@($runtimeName,$runtimeUrl,$runtimeHash),@($wheelName,$wheelUrl,$wheelHash))){
    $target=Join-Path $downloads $item[0]
    if(-not(Test-Path -LiteralPath $target)){Invoke-WebRequest -Uri $item[1] -OutFile $target -TimeoutSec 180}
    if((Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash.ToLowerInvariant() -ne $item[2]){throw 'Downloaded artifact hash mismatch'}
}
if(-not(Test-Path -LiteralPath (Join-Path $runtime 'python/python.exe'))){
    & tar -xzf (Join-Path $downloads $runtimeName) -C $runtime
    if($LASTEXITCODE){throw 'Runtime extraction failed'}
}
if(-not(Test-Path -LiteralPath (Join-Path $site 'pyrothermel/__init__.py'))){
    & tar -xf (Join-Path $downloads $wheelName) -C $site
    if($LASTEXITCODE){throw 'Wheel extraction failed'}
}
& (Join-Path $runtime 'python/python.exe') -I -c "import sys; sys.path.insert(0,sys.argv[1]); import pyrothermel; print('Isolated Pyrothermel imported successfully')" $site
if($LASTEXITCODE){throw 'Engine import failed'}
Write-Host 'Optional engine ready. Scientific validation is a separate step; not a forecast.'
