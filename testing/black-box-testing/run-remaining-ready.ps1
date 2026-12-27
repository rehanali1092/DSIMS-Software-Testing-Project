param(
    [string]$PythonExe
)

# Owner-operated one-command batch for remaining cases with a complete
# guarded mutation oracle. Unsupported cases stay
# Not Executed/Pending in the 324-case index; they are never invented as Pass.
# A case failure or a recoverable setup error is recorded and the next case
# runs after a guarded reset. Unsafe fixture recovery stops the batch.
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
if (-not $PythonExe) { $PythonExe = Join-Path $root 'testing\.local\venv\Scripts\python.exe' }
$pythonPath = (Resolve-Path -LiteralPath $PythonExe).Path
$builder = Join-Path $PSScriptRoot 'build_case_status.py'
$indexPath = Join-Path $PSScriptRoot 'Black-Box-Case-Status.csv'
$issueBatch = Join-Path $PSScriptRoot 'run-create-issue-batch.ps1'
$fixtureTool = Join-Path $root 'testing\fixtures\scripts\manage-fixtures.cjs'
$target = '127.0.0.1:27018/dsims_csc422_test'
$uri = 'mongodb://127.0.0.1:27018/dsims_csc422_test?directConnection=true&replicaSet=dsims-csc422-local'
$runId = 'master-' + (Get-Date -Format 'yyyyMMdd-HHmmss')
$outputDir = Join-Path $PSScriptRoot "results\$runId"
New-Item -ItemType Directory -Path $outputDir -ErrorAction Stop | Out-Null

function Get-Marker {
    $raw = & mongosh --quiet --norc $uri --eval "print(JSON.stringify(db.getCollection('ccp_fixture_manifest').findOne({_id:'phase-2.1'},{_id:0,run_id:1,profile:1,reference:1})))"
    if ($LASTEXITCODE -ne 0) { throw 'Dedicated fixture marker is unavailable.' }
    $marker = $raw | ConvertFrom-Json
    if (-not $marker -or $marker.profile -ne 'core') { throw 'Isolated core profile must be active.' }
    return $marker
}

$sourceRevision = (& git -C $root rev-parse HEAD).Trim()
if ($LASTEXITCODE -ne 0 -or (& git -C $root status --short -- backend frontend)) {
    throw 'Application source revision is unavailable or changed.'
}
$initialMarker = Get-Marker
$reference = $initialMarker.reference
& $pythonPath -X utf8 $builder
if ($LASTEXITCODE -ne 0) { throw 'Could not build the 324-case status index.' }
$index = @(Import-Csv -LiteralPath $indexPath)
if ($index.Count -ne 324) { throw 'Approved case index is incomplete.' }

$readyFunctions = @('updateOwnIssue()', 'adminEditIssue()', 'reopenIssue()', 'deleteOwnIssue()', 'submitFeedback()', 'updateIssueStatus()', 'approveStudent()', 'rejectStudent()', 'assignIssueToAdmin()', 'updateAdminStatus()', 'reviewFeedback()', 'superAdminDeleteIssue()', 'markAsRead()', 'markAllAsRead()')
$controlledTimeCases = @('TC-141','TC-142','TC-143','TC-207','TC-208','TC-209')
$controlledRecordCases = @('TC-177','TC-195')
$open = @($index | Where-Object { $_.'Final Status' -in @('Not Executed', 'Blocked') })
$ready = @($open | Where-Object { $_.Function -in $readyFunctions -and $_.'Case ID' -notin $controlledTimeCases -and $_.'Case ID' -notin $controlledRecordCases } |
    Sort-Object { [int]($_.'Case ID' -replace '^TC-', '') })
$skipped = [System.Collections.Generic.List[object]]::new()
foreach ($row in $open) {
    if ($row.Function -notin $readyFunctions -or $row.'Case ID' -in $controlledTimeCases -or $row.'Case ID' -in $controlledRecordCases) {
        $reason = if ($row.'Case ID' -in $controlledTimeCases -or $row.'Case ID' -in @('TC-204','TC-205','TC-206')) {
            'Exact token or handling-time boundary needs a controlled clock and dedicated fixture.'
        } elseif ($row.'Case ID' -eq 'TC-195') {
            'Last-active-super-admin guard cannot be isolated by the pinned route; procedure needs review.'
        } elseif ($row.'Case ID' -in $controlledRecordCases) {
            'Controlled issue ID is not present in the approved core fixture.'
        } elseif ($row.'Case ID' -eq 'TC-168') {
            'Browser duplicate-submission setup was inconclusive; dedicated procedure requires repair.'
        } elseif ($row.'Case ID' -eq 'TC-169') {
            'Two sequential UI submissions need a dedicated procedure and per-attempt oracle.'
        } elseif ($row.'Case ID' -in @('TC-47','TC-48','TC-297','TC-298')) {
            'Expired, logged-out or pre-suspension JWT needs a dedicated local session procedure.'
        } elseif ($row.'Case ID' -in @('TC-91','TC-92','TC-93','TC-161','TC-162','TC-163','TC-164')) {
            'Password-reset case needs a fresh local token, account-state oracle and guarded reset.'
        } else {
            'No complete guarded setup and Pass/Fail oracle is available in this batch.'
        }
        $skipped.Add([pscustomobject]@{ 'Case ID'=$row.'Case ID'; Status=$row.'Final Status'; Reason=$reason })
    }
}
$pending = @($index | Where-Object { $_.'Final Status' -eq 'Pending' })
foreach ($row in $pending) {
    $skipped.Add([pscustomobject]@{ 'Case ID'=$row.'Case ID'; Status='Pending'; Reason='Approved API replay identity/procedure is unresolved.' })
}

Write-Host "Source $sourceRevision; $($ready.Count) supported remaining cases; $($skipped.Count) not executable by this batch."
foreach ($row in $ready) {
    $id = $row.'Case ID'
    if ((& git -C $root rev-parse HEAD).Trim() -ne $sourceRevision) { throw 'Source revision changed during batch.' }
    $marker = Get-Marker
    if ($marker.reference -ne $reference) { throw 'Fixture reference changed during batch.' }
    try {
        & $issueBatch -PythonExe $pythonPath -CaseIds @($id)
        if ($LASTEXITCODE -notin @(0, $null)) { throw "Issue batch returned code $LASTEXITCODE" }
    } catch {
        Write-Warning "$id did not complete. Attempting guarded recovery before next case."
        $marker = Get-Marker
        if ($marker.reference -ne $reference) { throw 'Fixture reference changed; batch stopped.' }
        $resetOutput = & node $fixtureTool reset core $reference $target
        if ($LASTEXITCODE -ne 0) { throw "Guarded recovery failed after $id; batch stopped. Inspect local fixture and evidence." }
        $reset = ($resetOutput -join "`n") | ConvertFrom-Json
        if ($reset.action -ne 'reset' -or $reset.profile -ne 'core' -or $reset.reference -ne $reference) {
            throw "Unexpected recovery result after $id; batch stopped."
        }
        & node $fixtureTool verify core $reference | Out-Null
        if ($LASTEXITCODE -ne 0) { throw "Core verification failed after $id; batch stopped." }
        $skipped.Add([pscustomobject]@{ 'Case ID'=$id; Status='Interrupted'; Reason='Case command did not complete; guarded fixture recovery succeeded. Use the final case index and per-case evidence for its actual status.' })
    }
}

& $pythonPath -X utf8 $builder
if ($LASTEXITCODE -ne 0) { throw 'Could not refresh final 324-case status index.' }
$skipsPath = Join-Path $outputDir 'unexecuted-and-pending.csv'
$skipped | Export-Csv -LiteralPath $skipsPath -NoTypeInformation -Encoding utf8
Write-Host "Batch complete. Latest statuses: $indexPath"
Write-Host "Unsupported/pending case reasons: $skipsPath"
Import-Csv -LiteralPath $indexPath | Group-Object 'Final Status' | Sort-Object Name |
    ForEach-Object { Write-Host "$($_.Name): $($_.Count)" }
