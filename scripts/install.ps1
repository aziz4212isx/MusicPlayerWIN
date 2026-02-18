Param(
    [string]$AppName = "COBA_MUSIC",
    [string]$ExePath = "",
    [string]$InstallDir = "",
    [switch]$PerMachine = $false,
    [switch]$Uninstall = $false
)
 
$ErrorActionPreference = "Stop"
 
function Test-Admin {
    try {
        $currentIdentity = [Security.Principal.WindowsIdentity]::GetCurrent()
        $principal = New-Object Security.Principal.WindowsPrincipal($currentIdentity)
        return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    } catch {
        return $false
    }
}
 
function New-Shortcut {
    Param(
        [string]$LinkPath,
        [string]$Target,
        [string]$WorkDir = "",
        [string]$Description = ""
    )
    $wsh = New-Object -ComObject WScript.Shell
    $sc = $wsh.CreateShortcut($LinkPath)
    $sc.TargetPath = $Target
    if ($WorkDir) { $sc.WorkingDirectory = $WorkDir }
    if ($Description) { $sc.Description = $Description }
    $sc.Save()
}
 
$isAdmin = Test-Admin
 
if ($Uninstall) {
    $perMachineStartMenu = Join-Path $env:ProgramData "Microsoft\Windows\Start Menu\Programs\$AppName.lnk"
    $perUserStartMenu = Join-Path $env:APPDATA "Microsoft\Windows\Start Menu\Programs\$AppName.lnk"
    $desktopLink = Join-Path ([Environment]::GetFolderPath("Desktop")) "$AppName.lnk"
    $machineDir = Join-Path $env:ProgramFiles $AppName
    $userDir = Join-Path $env:LOCALAPPDATA $AppName
    foreach ($p in @($perMachineStartMenu, $perUserStartMenu, $desktopLink)) {
        if (Test-Path $p) { Remove-Item -Force $p -ErrorAction SilentlyContinue }
    }
    foreach ($d in @($machineDir, $userDir)) {
        if (Test-Path $d) { Remove-Item -Recurse -Force $d -ErrorAction SilentlyContinue }
    }
    Write-Host "Uninstall selesai. Shortcut dan folder aplikasi telah dihapus."
    exit 0
}
 
if ([string]::IsNullOrWhiteSpace($ExePath)) {
    $ExePath = Join-Path $PSScriptRoot "..\dist\COBA_MUSIC.exe"
}
if (-not (Test-Path $ExePath)) {
    Write-Error "Executable tidak ditemukan: $ExePath"
    exit 1
}
 
if ([string]::IsNullOrWhiteSpace($InstallDir)) {
    if ($PerMachine -and $isAdmin) {
        $InstallDir = Join-Path $env:ProgramFiles $AppName
    } else {
        $InstallDir = Join-Path $env:LOCALAPPDATA $AppName
    }
}
 
New-Item -ItemType Directory -Force -Path $InstallDir | Out-Null
Copy-Item -Force $ExePath (Join-Path $InstallDir "$AppName.exe")
 
if ($PerMachine -and $isAdmin) {
    $startMenu = Join-Path $env:ProgramData "Microsoft\Windows\Start Menu\Programs\$AppName.lnk"
} else {
    $startMenu = Join-Path $env:APPDATA "Microsoft\Windows\Start Menu\Programs\$AppName.lnk"
}
New-Item -ItemType Directory -Force -Path (Split-Path $startMenu) | Out-Null
New-Shortcut -LinkPath $startMenu -Target (Join-Path $InstallDir "$AppName.exe") -WorkDir $InstallDir -Description $AppName
 
$desktop = Join-Path ([Environment]::GetFolderPath("Desktop")) "$AppName.lnk"
New-Shortcut -LinkPath $desktop -Target (Join-Path $InstallDir "$AppName.exe") -WorkDir $InstallDir -Description $AppName
 
Write-Host "Instalasi selesai:"
Write-Host " - Folder: $InstallDir"
Write-Host " - Start Menu: $startMenu"
Write-Host " - Desktop: $desktop"
