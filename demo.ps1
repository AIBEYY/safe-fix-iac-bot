# demo.ps1 - live demo of safe-fix-iac-bot
# Run from the project folder:   .\demo.ps1
# Press Enter to move to the next stage. Nothing is committed or pushed.

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$tf   = "samples\terraform\main.tf"
$out  = "demo-reports"
$json = "$out\results_json.json"
$py   = if (Test-Path ".\.venv\Scripts\python.exe") { ".\.venv\Scripts\python.exe" } else { "python" }
$applied = $false

function Stage($number, $title) {
    Write-Host ""
    Write-Host "==================================================" -ForegroundColor Cyan
    Write-Host " Stage $number : $title" -ForegroundColor Cyan
    Write-Host "==================================================" -ForegroundColor Cyan
    Write-Host ""
}

function Pause-Demo($text = "Press Enter to continue") {
    Write-Host ""
    Read-Host $text | Out-Null
}

# ---------- Safety checks before anything runs ----------
if (-not (Test-Path $tf)) {
    Write-Host "Cannot find $tf. Run this script from the project folder." -ForegroundColor Red
    exit 1
}

$dirty = git status --porcelain --untracked-files=no
if ($dirty) {
    Write-Host "Uncommitted changes found. The demo restores main.tf with git," -ForegroundColor Red
    Write-Host "so commit or stash your work first:" -ForegroundColor Red
    $dirty | ForEach-Object { Write-Host "  $_" }
    exit 1
}

if (-not (Select-String -Path $tf -Pattern "public-read" -Quiet)) {
    Write-Host "The sample is already fixed (no public-read ACL found)." -ForegroundColor Red
    Write-Host "Put it back with:  git restore $tf" -ForegroundColor Red
    exit 1
}

Clear-Host
Write-Host "safe-fix-iac-bot : live demo" -ForegroundColor Green
Write-Host "The bot decides what is safe to fix and what needs a person."
Pause-Demo "Press Enter to start"

try {
    # ---------- Stage 1 ----------
    Stage 1 "The insecure Terraform file"
    Write-Host "Resources in the sample:" -ForegroundColor Yellow
    Select-String -Path $tf -Pattern '^resource' | ForEach-Object { Write-Host ("  " + $_.Line) }
    Write-Host ""
    Write-Host "One of the problems, a public bucket:" -ForegroundColor Yellow
    Select-String -Path $tf -Pattern 'public-read' | ForEach-Object { Write-Host ("  " + $_.Line.Trim()) }
    Pause-Demo

    # ---------- Stage 2 ----------
    Stage 2 "Scan with Checkov"
    & $py -m checkov.main -d samples\terraform -o json --output-file-path $out --soft-fail --quiet | Out-Null
    & $py -m checkov.main -d samples\terraform --compact --quiet | Select-String "Passed checks" | ForEach-Object { Write-Host $_.Line -ForegroundColor Yellow }
    Pause-Demo

    # ---------- Stage 3 ----------
    Stage 3 "Triage: what is safe to fix, and what needs a person"
    $lines = & $py -m bot.triage $json
    foreach ($l in $lines) {
        if ($l -match '^HUMAN-REVIEW') {
            Write-Host $l -ForegroundColor Yellow
            Write-Host "  (each one has a reason in the review report)"
            break
        }
        Write-Host $l
    }
    Pause-Demo

    # ---------- Stage 4 ----------
    Stage 4 "Human review report (what a person must decide)"
    & $py -m bot.report $json "$out\review-report.md" | Out-Null
    Get-Content "$out\review-report.md" -TotalCount 14 | ForEach-Object { Write-Host $_ }
    Write-Host "..."
    Pause-Demo

    # ---------- Stage 5 ----------
    Stage 5 "Fixer dry run: show the diff, change nothing"
    & $py -m bot.fixer $json
    Pause-Demo

    # ---------- Stage 6 ----------
    Stage 6 "Apply the safe fixes and scan again"
    & $py -m bot.fixer $json --apply | Select-String "Changes written" | ForEach-Object { Write-Host $_.Line -ForegroundColor Green }
    $applied = $true
    Write-Host ""
    Write-Host "Scan after the fixes:" -ForegroundColor Yellow
    & $py -m checkov.main -d samples\terraform --compact --quiet | Select-String "Passed checks" | ForEach-Object { Write-Host $_.Line -ForegroundColor Yellow }
    Write-Host ""
    Write-Host "The failed checks left are exactly the ones a person must decide."
    Pause-Demo "Press Enter to restore the sample and finish"
}
finally {
    # ---------- Stage 7: always put the insecure sample back ----------
    if ($applied) {
        git restore $tf
    }
    if (Test-Path $out) {
        Remove-Item $out -Recurse -Force
    }
    Write-Host ""
    Write-Host "Sample restored to its insecure state, so the demo can be run again." -ForegroundColor Green
    git status --short --untracked-files=no
}

Write-Host ""
Write-Host "Next: show the pull request and the LocalStack run on GitHub." -ForegroundColor Green