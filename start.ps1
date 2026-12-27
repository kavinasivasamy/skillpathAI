# SkillPath AI — Start Backend & Frontend Together
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$portableNode = Join-Path $root ".tools\node-v22.14.0-win-x64"
if (Test-Path $portableNode) {
    $env:PATH = "$portableNode;$env:PATH"
}

Write-Host "Starting SkillPath AI Backend on http://localhost:8000 ..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$root\backend'; python -m uvicorn app.main:app --reload --port 8000"

Write-Host "Starting SkillPath AI Frontend on http://localhost:5173 ..." -ForegroundColor Magenta
Start-Process powershell -ArgumentList "-NoExit", "-Command", "`$env:PATH='$env:PATH'; Set-Location '$root\frontend'; npm run dev"

Write-Host "SkillPath AI is launching! Open http://localhost:5173 in your browser." -ForegroundColor Green
