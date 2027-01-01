# .\Build.ps1          builds HorizontalCameraRotation.dll for the Workshop
# .\Build.ps1 -Local   builds a test copy and installs it in the game as "Smart Camera Rotation (local)".
#                      It has its own internal name, so the game lists it beside the Workshop version.
param(
    [string]$Managed = 'C:\Program Files (x86)\Steam\steamapps\common\Escape from Duckov\Duckov_Data\Managed',
    [switch]$Local
)

$ErrorActionPreference = 'Stop'
$refs = @('mscorlib', 'System', 'System.Core', 'netstandard', 'UnityEngine', 'UnityEngine.CoreModule',
    'UnityEngine.InputLegacyModule', 'Unity.InputSystem', 'TeamSoda.Duckov.Core', 'ItemStatsSystem',
    'UniTask', 'Cinemachine', 'SodaLocalization', 'Newtonsoft.Json')
$arguments = foreach ($ref in $refs) { '/reference:' + (Join-Path $Managed ($ref + '.dll')) }
$sources = 'ModBehaviour.cs', 'CameraOptions.cs', 'SettingsMenu.cs'
$name = 'HorizontalCameraRotation'
$folder = $PSScriptRoot

if ($Local) {
    if (Get-Process -Name 'Duckov' -ErrorAction SilentlyContinue) { throw 'Close the game first.' }
    $name = 'HorizontalCameraRotationLocal'
    $folder = Join-Path $PSScriptRoot 'local'
    New-Item -ItemType Directory -Force $folder | Out-Null
    foreach ($source in $sources) {
        $text = [IO.File]::ReadAllText((Join-Path $PSScriptRoot $source))
        $text = $text.Replace('namespace HorizontalCameraRotation', "namespace $name").Replace('[Smart Camera Rotation]', '[Smart Camera Rotation (local)]')
        [IO.File]::WriteAllText((Join-Path $folder $source), $text)
    }
    $info = [IO.File]::ReadAllText((Join-Path $PSScriptRoot 'info.ini'))
    $info = $info -replace '(?m)^name = [^\r\n]*', "name = $name" -replace '(?m)^displayName = [^\r\n]*', 'displayName = Smart Camera Rotation (local)'
    [IO.File]::WriteAllText((Join-Path $folder 'info.ini'), $info)
}

Push-Location -LiteralPath $folder
try {
    # The game's Json.NET targets netstandard 2.0 and Duckov ships netstandard 2.1.
    & "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /codepage:65001 `
        /noconfig /nostdlib+ /target:library /optimize+ /warnaserror+ /warnaserror-:1701 `
        "/out:$name.dll" @arguments @sources
    if ($LASTEXITCODE -ne 0) { throw "Build failed ($LASTEXITCODE)" }
} finally {
    Pop-Location
}

if ($Local) {
    $target = Join-Path (Split-Path $Managed) "Mods\$name"
    New-Item -ItemType Directory -Force $target | Out-Null
    Copy-Item -LiteralPath (Join-Path $folder "$name.dll"), (Join-Path $folder 'info.ini'), (Join-Path $PSScriptRoot 'publish\images\preview.png') $target
    Write-Host "Installed in $target"
}
