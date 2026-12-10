[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$PresetPath,

    [string]$ProjectSicarioExe,

    [string]$GameInstallPath
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Resolve-ProjectSicario {
    param([string]$ExplicitPath)

    if ($ExplicitPath) {
        $resolved = Resolve-Path $ExplicitPath -ErrorAction Stop
        if (-not (Test-Path $resolved -PathType Leaf)) {
            throw "ProjectSicario.exe was not found at $resolved."
        }
        return $resolved.Path
    }

    if ($env:PROJECT_SICARIO_EXE) {
        $resolved = Resolve-Path $env:PROJECT_SICARIO_EXE -ErrorAction Stop
        return $resolved.Path
    }

    $candidates = @(
        (Join-Path $PSScriptRoot "project-sicario\ProjectSicario.exe"),
        (Join-Path $PSScriptRoot "ProjectSicario.exe")
    )

    foreach ($candidate in $candidates) {
        if (Test-Path $candidate -PathType Leaf) {
            return (Resolve-Path $candidate).Path
        }
    }

    $command = Get-Command "ProjectSicario.exe" -ErrorAction SilentlyContinue
    if ($command) {
        return $command.Source
    }

    throw "Project Sicario was not found. Run tools\setup_project_sicario.ps1 first."
}

function Resolve-GameInstall {
    param([string]$ExplicitPath)

    if ($ExplicitPath) {
        $resolved = Resolve-Path $ExplicitPath -ErrorAction Stop
        if (-not (Test-Path (Join-Path $resolved.Path "ProjectWingman.exe") -PathType Leaf)) {
            throw "ProjectWingman.exe was not found in $($resolved.Path)."
        }
        return $resolved.Path
    }

    $candidates = @(
        "C:\Program Files (x86)\Steam\steamapps\common\Project Wingman",
        "C:\Program Files\Steam\steamapps\common\Project Wingman",
        "C:\Steam\steamapps\common\Project Wingman",
        "C:\Program Files (x86)\GOG Galaxy\Games\Project Wingman",
        "C:\GOG Games\Project Wingman"
    )

    foreach ($candidate in $candidates) {
        if (Test-Path (Join-Path $candidate "ProjectWingman.exe") -PathType Leaf) {
            return $candidate
        }
    }

    return $null
}

$projectSicarioExe = Resolve-ProjectSicario $ProjectSicarioExe
$resolvedPreset = Resolve-Path $PresetPath -ErrorAction Stop
if ($resolvedPreset.Path -notlike "*.dtp") {
    throw "The preset must be a Project Sicario .dtp file."
}

$gameInstall = Resolve-GameInstall $GameInstallPath
$presetDirectory = Join-Path ([IO.Path]::GetTempPath()) ("ProjectWingmanAP-" + [guid]::NewGuid().ToString("N"))

try {
    New-Item -ItemType Directory -Path $presetDirectory | Out-Null
    Copy-Item -LiteralPath $resolvedPreset.Path -Destination $presetDirectory

    $arguments = @("build", "--run", "--non-interactive")
    if ($gameInstall) {
        $arguments += @("--installPath", $gameInstall)
    }
    $arguments += $presetDirectory

    Write-Host "Building the DTP preset and launching Project Wingman..."
    & $projectSicarioExe @arguments
    if ($LASTEXITCODE -ne 0) {
        throw "Project Sicario exited with code $LASTEXITCODE."
    }
}
finally {
    if (Test-Path $presetDirectory) {
        Remove-Item -Recurse -Force $presetDirectory
    }
}
