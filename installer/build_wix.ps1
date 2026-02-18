Param(
  [string]$Name = "COBA_MUSIC"
)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$wxs = Join-Path $root "product.wxs"
$dist = Join-Path $root "dist"
$obj = Join-Path $root "obj"
New-Item -ItemType Directory -Force -Path $dist | Out-Null
New-Item -ItemType Directory -Force -Path $obj | Out-Null
function BuildWithWix4 {
  $wix = Get-Command wix -ErrorAction SilentlyContinue
  if ($wix) {
    & $wix.Path build $wxs -o (Join-Path $dist "$Name.msi")
    return $true
  }
  return $false
}
function BuildWithWix3 {
  $candidatesCandle = @(
    "C:\Program Files (x86)\WiX Toolset v3.11\bin\candle.exe",
    "C:\Program Files (x86)\WiX Toolset v3.14\bin\candle.exe"
  )
  $candidatesLight = @(
    "C:\Program Files (x86)\WiX Toolset v3.11\bin\light.exe",
    "C:\Program Files (x86)\WiX Toolset v3.14\bin\light.exe"
  )
  $candle = $candidatesCandle | Where-Object { Test-Path $_ } | Select-Object -First 1
  $light = $candidatesLight | Where-Object { Test-Path $_ } | Select-Object -First 1
  if (-not $candle -or -not $light) { return $false }
  & $candle $wxs -o (Join-Path $obj "product.wixobj")
  & $light (Join-Path $obj "product.wixobj") -o (Join-Path $dist "$Name.msi")
  return $true
}
if (BuildWithWix4) { exit 0 }
if (BuildWithWix3) { exit 0 }
Write-Error "WiX Toolset not found. Install WiX and rerun."
