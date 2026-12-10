[CmdletBinding()]
param(
    [switch]$User
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$python = Get-Command py -ErrorAction SilentlyContinue
if ($python) {
    $arguments = @("-3", "-m", "pip", "install")
} else {
    $python = Get-Command python -ErrorAction SilentlyContinue
    if (-not $python) {
        throw "Python 3 was not found."
    }
    $arguments = @("-m", "pip", "install")
}

if ($User) {
    $arguments += "--user"
}
$arguments += "-r"
$arguments += (Join-Path $PSScriptRoot "requirements.txt")

& $python.Source @arguments
if ($LASTEXITCODE -ne 0) {
    throw "Python dependency installation failed."
}
