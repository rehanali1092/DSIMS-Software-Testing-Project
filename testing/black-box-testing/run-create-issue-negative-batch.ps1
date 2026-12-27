param(
    [Parameter(Mandatory = $true)][string]$PythonExe,
    [Parameter(Mandatory = $true)][string[]]$CaseIds
)

# Owner-operated local negative createIssue batch. Continue across genuine
# Pass/Fail/Blocked verdicts only while the guarded issue/notification state
# stays unchanged. A 429 stops the batch because it exercises no case logic.
$ErrorActionPreference = 'Stop'
$allowed = @('TC-21','TC-102','TC-103','TC-218','TC-219','TC-220','TC-221')
if ($CaseIds.Count -lt 1 -or $CaseIds.Count -gt 10 -or
    @($CaseIds | Where-Object { $_ -notin $allowed }).Count -or
    @($CaseIds | Select-Object -Unique).Count -ne $CaseIds.Count) {
    throw 'Supply distinct approved negative createIssue case IDs.'
}
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$localFixtures = (Resolve-Path (Join-Path $root 'testing\.local\fixtures')).Path
$uri = 'mongodb://127.0.0.1:27018/dsims_csc422_test?directConnection=true&replicaSet=dsims-csc422-local'
$markerJson = & mongosh --quiet --norc $uri --eval "print(JSON.stringify(db.getCollection('ccp_fixture_manifest').findOne({_id:'phase-2.1'},{_id:0,run_id:1,profile:1,reference:1})))"
if ($LASTEXITCODE -ne 0) { throw 'Could not read isolated fixture marker.' }
$marker = $markerJson | ConvertFrom-Json
if (-not $marker -or $marker.profile -ne 'core') { throw 'Core fixture is not active.' }
$matches = @(Get-ChildItem -LiteralPath $localFixtures -Filter 'core-credentials-*.json' -File |
    Where-Object { (Get-Content -Raw -LiteralPath $_.FullName | ConvertFrom-Json).run_id -eq $marker.run_id })
if ($matches.Count -ne 1) { throw 'Expected exactly one matching local credential file.' }
$credentialFile = $matches[0].FullName
$revision = (& git -C $root rev-parse HEAD).Trim()
if ($LASTEXITCODE -ne 0 -or (& git -C $root status --short -- backend frontend)) {
    throw 'Application source baseline is unavailable or changed.'
}
$runId = 'bb-' + (Get-Date -Format 'yyyyMMdd-HHmmss')
foreach ($id in $CaseIds) {
    & $PythonExe -X utf8 (Join-Path $PSScriptRoot 'black_box_runner.py') --case $id `
        --run --ack-setup --profile core --credential-file $credentialFile --run-id $runId
    $caseExit = $LASTEXITCODE
    $evidencePath = Join-Path $PSScriptRoot "results\$runId\$id\api-evidence.json"
    if (-not (Test-Path -LiteralPath $evidencePath)) { throw "$id produced no complete evidence." }
    $record = Get-Content -Raw -LiteralPath $evidencePath | ConvertFrom-Json
    $state = $record.state_observation
    if ($record.case_id -ne $id -or $record.fixture_run_id -ne $marker.run_id -or
        $record.source_revision -ne $revision -or $record.profile -ne 'core' -or
        -not $state -or $state.observation_error -or $state.existing_records_changed -or
        @($state.created_issue_ids).Count -or @($state.created_notification_ids).Count) {
        throw "$id changed state or evidence is incomplete; stop and inspect."
    }
    if ($record.http_status -eq 429) { throw "$id was rate-limited; restart the isolated backend before continuing." }
    if ($caseExit -notin @(0,1,2)) { throw "$id runner exited unexpectedly ($caseExit)." }
}
Write-Host "Batch complete: $runId. Read Black-Box-Test-Results.csv for actual verdicts."
