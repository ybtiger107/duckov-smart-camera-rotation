param([string]$Managed = 'C:\Program Files (x86)\Steam\steamapps\common\Escape from Duckov\Duckov_Data\Managed')

$ErrorActionPreference = 'Stop'
$refs = @('mscorlib', 'System', 'System.Core', 'netstandard', 'UnityEngine', 'UnityEngine.CoreModule',
    'UnityEngine.InputLegacyModule', 'Unity.InputSystem', 'TeamSoda.Duckov.Core', 'ItemStatsSystem',
    'UniTask', 'Cinemachine', 'SodaLocalization', 'Newtonsoft.Json')
$arguments = foreach ($ref in $refs) { '/reference:' + (Join-Path $Managed ($ref + '.dll')) }
Push-Location -LiteralPath $PSScriptRoot
try {
    # The game's Json.NET targets netstandard 2.0 and Duckov ships netstandard 2.1.
    & "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /codepage:65001 `
        /noconfig /nostdlib+ /target:library /optimize+ /warnaserror+ /warnaserror-:1701 `
        /out:HorizontalCameraRotation.dll @arguments ModBehaviour.cs CameraOptions.cs SettingsMenu.cs
    if ($LASTEXITCODE -ne 0) { throw "Build failed ($LASTEXITCODE)" }
} finally {
    Pop-Location
}
