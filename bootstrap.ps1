param(
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"
$RepositoryRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location -LiteralPath $RepositoryRoot

function Show-Step([string]$Message) {
    Write-Host "[StoryForge] $Message"
}

Show-Step "Check Python 3.12 and create isolated .venv"
Show-Step "Check Node.js and install pnpm dependencies"
Show-Step "Install and validate bundled FFmpeg through imageio-ffmpeg"
Show-Step "Run storyforge doctor"

if ($DryRun) {
    Show-Step "Dry run complete; no files were changed"
    exit 0
}

$PythonCommand = Get-Command python -ErrorAction SilentlyContinue
if (-not $PythonCommand) {
    throw "Python 3.12+ was not found. Install it from https://www.python.org/downloads/windows/"
}

$PythonVersion = & $PythonCommand.Source -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')"
if ([version]$PythonVersion -lt [version]"3.12") {
    throw "Python 3.12+ is required; detected $PythonVersion"
}

if (-not (Test-Path -LiteralPath ".venv\Scripts\python.exe")) {
    & $PythonCommand.Source -m venv .venv
}
& ".venv\Scripts\python.exe" -m pip install --upgrade pip
& ".venv\Scripts\python.exe" -m pip install -e ".[dev]"

$NodeCommand = Get-Command node -ErrorAction SilentlyContinue
if (-not $NodeCommand) {
    throw "Node.js 20+ was not found. Install the current LTS release from https://nodejs.org/"
}

$PnpmCommand = Get-Command pnpm -ErrorAction SilentlyContinue
if (-not $PnpmCommand) {
    $CorepackCommand = Get-Command corepack -ErrorAction SilentlyContinue
    if (-not $CorepackCommand) {
        throw "pnpm/corepack was not found. Install pnpm 10 and run bootstrap.ps1 again."
    }
    & $CorepackCommand.Source enable
    & $CorepackCommand.Source prepare pnpm@10.15.1 --activate
    $PnpmCommand = Get-Command pnpm -ErrorAction Stop
}

& $PnpmCommand.Source install --frozen-lockfile
& $PnpmCommand.Source web:build
& ".venv\Scripts\storyforge.exe" doctor

Show-Step "Ready. Start with .\start.ps1"
