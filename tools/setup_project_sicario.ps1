[CmdletBinding()]
param(
    [string]$TargetDir = (Join-Path $PSScriptRoot "project-sicario")
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$releaseUrl = "https://github.com/agc93/project-sicario/releases/latest/download/sicario-merger-win-x64.zip"
$tempZip = Join-Path ([IO.Path]::GetTempPath()) "sicario-merger-win-x64.zip"
$scriptRoot = [IO.Path]::GetFullPath($PSScriptRoot)
$resolvedTarget = [IO.Path]::GetFullPath($TargetDir)
$scriptRootPrefix = $scriptRoot.TrimEnd([IO.Path]::DirectorySeparatorChar, [IO.Path]::AltDirectorySeparatorChar) +
    [IO.Path]::DirectorySeparatorChar

if (-not $resolvedTarget.StartsWith($scriptRootPrefix, [StringComparison]::OrdinalIgnoreCase) -or
    $resolvedTarget -eq $scriptRoot) {
    throw "TargetDir must be a directory beneath $scriptRoot."
}

Write-Host "Downloading Project Sicario from $releaseUrl"
Invoke-WebRequest -Uri $releaseUrl -OutFile $tempZip -UseBasicParsing

if (Test-Path $resolvedTarget) {
    Remove-Item -Recurse -Force $resolvedTarget
}
New-Item -ItemType Directory -Path $resolvedTarget | Out-Null
Expand-Archive -LiteralPath $tempZip -DestinationPath $resolvedTarget -Force

$projectSicarioExe = Join-Path $resolvedTarget "ProjectSicario.exe"
if (-not (Test-Path $projectSicarioExe -PathType Leaf)) {
    throw "Project Sicario download did not contain ProjectSicario.exe."
}

Write-Host "Project Sicario installed at $projectSicarioExe"
