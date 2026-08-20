param(
    [int]$Port = 8765
)

$ErrorActionPreference = "Stop"
$RepositoryRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location -LiteralPath $RepositoryRoot

if (-not (Test-Path -LiteralPath ".venv\Scripts\storyforge.exe")) {
    throw "StoryForge is not bootstrapped. Run .\bootstrap.ps1 first."
}

& ".venv\Scripts\storyforge.exe" serve --host 127.0.0.1 --port $Port
