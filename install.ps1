# AIConnect for Figma - one-command bootstrap (Windows)
#
# Run from anywhere (after cloning this repo):
#   powershell -ExecutionPolicy Bypass -File .\install.ps1
#
# Or straight from the web (no clone needed) - paste ONE line in PowerShell:
#   irm https://raw.githubusercontent.com/rachelrownlrq-tech/figma-mcp-portable/main/install.ps1 | iex
#
# It downloads the repo zip if needed, then runs install.py.

$ErrorActionPreference = 'Stop'
$RepoUrl = 'https://github.com/rachelrownlrq-tech/figma-mcp-portable'
$Branch = 'main'
$client = 'auto'

# parse optional -Client argument
for ($i = 0; $i -lt $args.Count; $i++) {
    if ($args[$i] -eq '-Client' -and ($i + 1) -lt $args.Count) { $client = $args[$i + 1] }
}

Write-Host "== AIConnect for Figma - bootstrap ==" -ForegroundColor Cyan

# Locate a working python (python > py > python3)
$py = $null
foreach ($cand in @('python', 'py', 'python3')) {
    $cmd = Get-Command $cand -ErrorAction SilentlyContinue
    if ($cmd) { $py = $cmd.Source; break }
}
if (-not $py) {
    Write-Error "Python not found. Install Python 3 (https://python.org) with 'Add to PATH', then retry."; exit 1
}
Write-Host "Python: $py"

# Find repo root: this script's folder if install.py exists, else download.
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$installer = Join-Path $here 'install.py'
if (-not (Test-Path $installer)) {
    # Running from web / standalone: download repo zip into a temp + user dir.
    $dest = Join-Path $env:USERPROFILE 'figma-mcp-portable'
    Write-Host "Downloading repo to $dest ..."
    Remove-Item -Recurse -Force $dest -ErrorAction SilentlyContinue
    Invoke-WebRequest -Uri "$RepoUrl/archive/refs/heads/$Branch.zip" -OutFile "$env:TEMP\figma-mcp-portable.zip"
    Expand-Archive -Path "$env:TEMP\figma-mcp-portable.zip" -DestinationPath $env:TEMP -Force
    $extracted = Get-ChildItem -Directory $env:TEMP -Filter "REPO-$Branch" | Select-Object -First 1
    if (-not $extracted) {
        # archive folder name is usually <repo>-main
        $extracted = Get-ChildItem -Directory $env:TEMP | Where-Object { $_.Name -like 'figma-mcp-portable*' } | Select-Object -First 1
    }
    Copy-Item -Recurse -Force $extracted.FullName $dest
    $installer = Join-Path $dest 'install.py'
}

& $py $installer --client $client
