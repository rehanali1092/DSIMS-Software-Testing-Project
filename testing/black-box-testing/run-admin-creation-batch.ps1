param(
    [Parameter(Mandatory = $true)][string]$PythonExe,
    [Parameter(Mandatory = $true)][string[]]$CaseIds
)

# Owner-operated createAdmin cases on the guarded local core fixture only.
$ErrorActionPreference = 'Stop'
$allowed = @('TC-36','TC-37','TC-38','TC-39','TC-40','TC-41','TC-210','TC-211','TC-212',
    'TC-222','TC-223','TC-224','TC-288','TC-289','TC-290','TC-291','TC-292','TC-293','TC-294','TC-295')
if ($CaseIds.Count -lt 1 -or @($CaseIds | Where-Object { $_ -notin $allowed }).Count -or
    @($CaseIds | Select-Object -Unique).Count -ne $CaseIds.Count) {
    throw 'Supply distinct approved createAdmin case IDs.'
}
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$fixtureTool = Join-Path $root 'testing\fixtures\scripts\manage-fixtures.cjs'
$runner = Join-Path $PSScriptRoot 'black_box_runner.py'
$privateDir = (Resolve-Path (Join-Path $root 'testing\.local\fixtures')).Path
$target = '127.0.0.1:27018/dsims_csc422_test'
$uri = 'mongodb://127.0.0.1:27018/dsims_csc422_test?directConnection=true&replicaSet=dsims-csc422-local'
$runId = 'bb-' + (Get-Date -Format 'yyyyMMdd-HHmmss')
$revision = (& git -C $root rev-parse HEAD).Trim()
if ($LASTEXITCODE -ne 0 -or (& git -C $root status --short -- backend frontend)) {
    throw 'Application source revision unavailable or changed.'
}
function Get-Marker {
    $raw = & mongosh --quiet --norc $uri --eval "print(JSON.stringify(db.getCollection('ccp_fixture_manifest').findOne({_id:'phase-2.1'},{_id:0,run_id:1,profile:1,reference:1})))"
    if ($LASTEXITCODE -ne 0) { throw 'Could not read dedicated fixture marker.' }
    $marker = $raw | ConvertFrom-Json
    if (-not $marker -or $marker.profile -ne 'core') { throw 'Core fixture is not active.' }
    return $marker
}
function Get-Credentials([string]$fixtureRunId) {
    $matches = @(Get-ChildItem -LiteralPath $privateDir -Filter 'core-credentials-*.json' -File |
        Where-Object { (Get-Content -Raw -LiteralPath $_.FullName | ConvertFrom-Json).run_id -eq $fixtureRunId })
    if ($matches.Count -ne 1) { throw 'Matching credential file is unavailable.' }
    return $matches[0].FullName
}
$marker = Get-Marker
$reference = $marker.reference
$resetOutput = & node $fixtureTool reset core $reference $target
if ($LASTEXITCODE -ne 0 -or (($resetOutput -join "`n") | ConvertFrom-Json).action -ne 'reset') {
    throw 'Initial guarded reset failed; inspect fixture.'
}
foreach ($id in $CaseIds) {
    $marker = Get-Marker
    if ($marker.reference -ne $reference -or (& git -C $root rev-parse HEAD).Trim() -ne $revision) {
        throw 'Fixture reference or source revision changed.'
    }
    $credentialFile = Get-Credentials $marker.run_id
    & node $fixtureTool verify core $reference | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "Core verification failed before $id." }
    & $PythonExe -X utf8 $runner --case $id --run --ack-setup --profile core `
        --credential-file $credentialFile --run-id $runId
    $caseExit = $LASTEXITCODE
    $evidencePath = Join-Path $PSScriptRoot "results\$runId\$id\api-evidence.json"
    if (-not (Test-Path -LiteralPath $evidencePath)) { throw "$id produced no complete evidence." }
    $record = Get-Content -Raw -LiteralPath $evidencePath | ConvertFrom-Json
    $state = $record.state_observation
    if ($record.case_id -ne $id -or $record.fixture_run_id -ne $marker.run_id -or
        $record.source_revision -ne $revision -or -not $state -or $state.observation_error -or
        $state.existing_records_changed) {
        throw "$id evidence incomplete or existing data changed; inspect before reset."
    }
    $adminIds = @($state.created_admin_ids | Sort-Object)
    $noticeIds = @($state.created_notification_ids | Sort-Object)
    if ($adminIds.Count -or $noticeIds.Count) {
        $allowlist = (Resolve-Path -LiteralPath $state.cleanup_allowlist).Path
        if (-not $allowlist.StartsWith($privateDir + [IO.Path]::DirectorySeparatorChar,
                [StringComparison]::OrdinalIgnoreCase)) { throw "$id cleanup path escaped private folder." }
        $cleanup = Get-Content -Raw -LiteralPath $allowlist | ConvertFrom-Json
        if ($cleanup.run_id -ne $marker.run_id -or
            (@($cleanup.records.admins | Sort-Object) -join ',') -ne ($adminIds -join ',') -or
            (@($cleanup.records.notifications | Sort-Object) -join ',') -ne ($noticeIds -join ',')) {
            throw "$id cleanup IDs do not match evidence."
        }
        $resetOutput = & node $fixtureTool reset core $reference $target $allowlist
    } else {
        $resetOutput = & node $fixtureTool reset core $reference $target
    }
    if ($LASTEXITCODE -ne 0 -or (($resetOutput -join "`n") | ConvertFrom-Json).action -ne 'reset') {
        throw "Guarded reset failed after $id."
    }
    & node $fixtureTool verify core $reference | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "Core verification failed after $id." }
    Write-Host "$id recorded $($record.status); fixture restored."
    if ($caseExit -notin @(0,1,2)) { throw "$id runner exited unexpectedly ($caseExit)." }
}
Write-Host "Batch complete: $runId. Read Black-Box-Test-Results.csv for actual verdicts."
