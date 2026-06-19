# install.ps1 - Windows PowerShell installer for pred / predict-type
#
# Usage:
#   iwr https://... | iex
#   or
#   .\scripts\install.ps1
#
# What it does:
#   - Copies the pred + predict-type scripts into a user bin directory
#   - Adds the directory to your user PATH (current session + permanent)
#   - Prints instructions for Git Bash / WSL users
#   - Supports both PowerShell and Git Bash environments

param(
    [switch]$System,          # Try to install system-wide (rarely needed)
    [string]$InstallDir = ""
)

$ErrorActionPreference = "Stop"

$RepoRoot = Split-Path -Parent $PSScriptRoot | Split-Path -Parent
$BinDir = Join-Path $RepoRoot "bin"

if (-not (Test-Path $BinDir)) {
    Write-Error "Could not find bin/ directory next to install.ps1"
}

if (-not $InstallDir) {
    if ($System) {
        # Rare: system location
        $InstallDir = "$env:ProgramFiles\pred"
    } else {
        # User local bin (standard)
        $InstallDir = "$env:USERPROFILE\.local\bin"
    }
}

# Create install dir
New-Item -ItemType Directory -Force -Path $InstallDir | Out-Null

Write-Host "Installing pred / predict-type to $InstallDir ..." -ForegroundColor Cyan

foreach ($name in @("pred", "predict-type")) {
    $src = Join-Path $BinDir $name
    $dst = Join-Path $InstallDir $name

    if (Test-Path $dst) {
        $bak = "$dst.bak.$(Get-Date -Format 'yyyyMMddHHmmss')"
        Copy-Item $dst $bak -Force
        Write-Host "  Backed up existing $name to $bak"
    }

    Copy-Item $src $dst -Force
    Write-Host "  Installed $name"
}

# Make sure scripts are executable (Windows doesn't care much, but for Git Bash)
# No chmod needed on Windows for .py files launched via python

# Add to PATH for current session
if (-not ($env:PATH -split ';' | Where-Object { $_ -eq $InstallDir })) {
    $env:PATH = "$InstallDir;$env:PATH"
}

# Add to user PATH permanently (if not already there)
$CurrentUserPath = [Environment]::GetEnvironmentVariable("PATH", "User")
if (-not ($CurrentUserPath -split ';' | Where-Object { $_ -eq $InstallDir })) {
    [Environment]::SetEnvironmentVariable(
        "PATH",
        "$InstallDir;$CurrentUserPath",
        "User"
    )
    Write-Host "Added $InstallDir to your permanent user PATH." -ForegroundColor Green
}

Write-Host ""
Write-Host "✅ Installation complete!" -ForegroundColor Green
Write-Host ""
Write-Host "You may need to restart your terminal (or PowerShell) for PATH changes."
Write-Host ""
Write-Host "Try it now:"
Write-Host "  pred --version"
Write-Host "  pred `"git co`""
Write-Host "  pred --top `"python -m pip install`""
Write-Host ""
Write-Host "Notes:"
Write-Host "  • The tool auto-detects PowerShell history on Windows."
Write-Host "  • If you also use Git Bash, the same binary works there too."
Write-Host "  • For best results run inside Windows Terminal + PowerShell 7+ or Git Bash."
Write-Host ""
Write-Host "To also get great fuzzy history search (like Ctrl-R):"
Write-Host "  winget install fzf"
Write-Host "  # then use Ctrl-R in many shells"
Write-Host ""
Write-Host "Full documentation: https://github.com/YOUR_USERNAME/predict-type"