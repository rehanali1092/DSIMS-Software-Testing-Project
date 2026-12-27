param(
  [Parameter(Mandatory = $true)][string]$RunId,
  [switch]$Execute
)
$ErrorActionPreference = 'Stop'
if (-not $Execute) { throw 'Pass -Execute only when you have authorized the local test run.' }
if ($RunId -notmatch '^[A-Za-z0-9_-]{3,60}$') { throw 'Use a unique simple RunId.' }
$testingRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$repoRoot = (Resolve-Path -LiteralPath (Join-Path $testingRoot '..')).Path
$runDir = Join-Path $PSScriptRoot "results/$RunId"
if (Test-Path -LiteralPath $runDir) { throw "Run directory already exists: $runDir" }
$jest = Join-Path $testingRoot '.local/tools/javascript/node_modules/jest/bin/jest.js'
$python = Join-Path $testingRoot '.local/venv/Scripts/python.exe'
if (-not (Test-Path -LiteralPath $jest)) { throw 'Local Jest installation is missing.' }
if (-not (Test-Path -LiteralPath $python)) { throw 'Local Python environment is missing.' }
New-Item -ItemType Directory -Path $runDir | Out-Null
$sourceRevision = git -C $repoRoot rev-parse HEAD
$sourceRevision | Set-Content -LiteralPath (Join-Path $runDir 'source-revision.txt')
$sourceWorktree = @(git -C $repoRoot status --short -- backend frontend)
Set-Content -LiteralPath (Join-Path $runDir 'source-worktree.txt') -Value ($sourceWorktree -join [Environment]::NewLine)
$env:DSIMS_WB_RUN_ID = $RunId
try {
  & node $jest --config (Join-Path $PSScriptRoot 'jest.config.cjs') --runInBand --coverage --json --outputFile (Join-Path $runDir 'jest-results.json')
  $jestExit = $LASTEXITCODE
  if (Test-Path -LiteralPath (Join-Path $runDir 'coverage/coverage-final.json')) {
    & $python -X utf8 (Join-Path $PSScriptRoot 'capture_whitebox.py') --run-id $RunId
  }
  if ($jestExit -ne 0) { throw "Jest reported failing cases (exit code $jestExit); inspect the actual results and coverage in $runDir" }
} finally {
  Remove-Item Env:DSIMS_WB_RUN_ID -ErrorAction SilentlyContinue
}
