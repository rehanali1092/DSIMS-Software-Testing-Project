param(
    [Parameter(Mandatory = $true)][string]$PythonExe,
    [Parameter(Mandatory = $true)][string[]]$CaseIds
)

# Owner-operated, isolated core cases with before/after state oracles.
# The project owner runs this script. It preserves each case's evidence and uses only
# the exact IDs recorded by the case observer when restoring the synthetic fixture.
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$fixtureTool = Join-Path $root 'testing\fixtures\scripts\manage-fixtures.cjs'
$runner = Join-Path $PSScriptRoot 'black_box_runner.py'
$localFixtures = (Resolve-Path (Join-Path $root 'testing\.local\fixtures')).Path
$target = '127.0.0.1:27018/dsims_csc422_test'
$uri = 'mongodb://127.0.0.1:27018/dsims_csc422_test?directConnection=true&replicaSet=dsims-csc422-local'
$allowedCases = @('TC-62','TC-63','TC-64','TC-65','TC-66','TC-69','TC-70',
    'TC-115','TC-116','TC-117','TC-118','TC-119','TC-120','TC-121','TC-122',
    'TC-123','TC-124','TC-125','TC-126','TC-127','TC-128','TC-129',
    'TC-197','TC-198','TC-199','TC-200','TC-201','TC-202',
    'TC-250','TC-251','TC-252','TC-253','TC-254','TC-255','TC-256','TC-257',
    'TC-258','TC-259','TC-260','TC-261','TC-262','TC-263','TC-264',
    'TC-94','TC-95','TC-96','TC-265','TC-266','TC-267','TC-268','TC-269',
    'TC-270','TC-271','TC-272','TC-273','TC-274','TC-275','TC-276','TC-277','TC-278','TC-279',
    'TC-77','TC-78','TC-79','TC-80','TC-187','TC-188','TC-189','TC-190','TC-191','TC-192')
$feedbackNumbers = @(81..90) + @(110..114) + @(130..140) + @(225..249) + @(280..285)
$allowedCases += @($feedbackNumbers | ForEach-Object { 'TC-' + $_ })
$statusNumbers = @(71..76) + @(106..109) + @(174..186) + @(299..324)
$allowedCases += @($statusNumbers | Where-Object { $_ -ne 177 } | ForEach-Object { 'TC-' + $_ })
$studentDecisionNumbers = @(148..153) + @(165..167) + @(286..287)
$allowedCases += @($studentDecisionNumbers | ForEach-Object { 'TC-' + $_ })
$allowedCases += @('TC-171','TC-172','TC-173')
$allowedCases += @('TC-193','TC-194','TC-196','TC-296')
$allowedCases += @('TC-144','TC-145','TC-146','TC-147','TC-217')
$allowedCases += @('TC-154','TC-155','TC-156','TC-157','TC-158','TC-216')
$allowedCases += @('TC-159','TC-160','TC-203')
if ($CaseIds.Count -lt 1 -or $CaseIds.Count -gt 8 -or
    @($CaseIds | Where-Object { $_ -notin $allowedCases }).Count -or
    @($CaseIds | Select-Object -Unique).Count -ne $CaseIds.Count) {
    throw 'Supply 1–8 distinct approved issue create/edit/delete case IDs per batch.'
}
$runId = 'bb-' + (Get-Date -Format 'yyyyMMdd-HHmmss')
$baselineRevision = (& git -C $root rev-parse HEAD).Trim()
if ($LASTEXITCODE -ne 0) { throw 'Source revision unavailable.' }
if ((& git -C $root status --short -- backend frontend) -ne $null) {
    throw 'Application source worktree changed; stop for review.'
}

function Get-ActiveMarker {
    $raw = & mongosh --quiet --norc $uri --eval "print(JSON.stringify(db.getCollection('ccp_fixture_manifest').findOne({_id:'phase-2.1'},{_id:0,run_id:1,profile:1,reference:1})))"
    if ($LASTEXITCODE -ne 0) { throw 'Could not read the isolated fixture marker.' }
    $marker = $raw | ConvertFrom-Json
    if (-not $marker -or $marker.profile -ne 'core') { throw 'Core fixture is not active.' }
    return $marker
}

function Get-CredentialFile([string]$fixtureRunId) {
    $matches = @(Get-ChildItem -LiteralPath $localFixtures -Filter 'core-credentials-*.json' -File |
        Where-Object { (Get-Content -Raw -LiteralPath $_.FullName | ConvertFrom-Json).run_id -eq $fixtureRunId })
    if ($matches.Count -ne 1) { throw 'Expected exactly one matching local credential file.' }
    return $matches[0].FullName
}

$marker = Get-ActiveMarker
$reference = $marker.reference
$initialResetOutput = & node $fixtureTool reset core $reference $target
if ($LASTEXITCODE -ne 0) { throw 'Initial guarded core reset failed; inspect fixture before this batch.' }
$initialReset = ($initialResetOutput -join "`n") | ConvertFrom-Json
if ($initialReset.action -ne 'reset' -or $initialReset.profile -ne 'core' -or
    $initialReset.reference -ne $reference) { throw 'Unexpected initial reset result.' }
$marker = Get-ActiveMarker
$credentialFile = Get-CredentialFile $marker.run_id
foreach ($id in $CaseIds) {
    if ((& git -C $root rev-parse HEAD).Trim() -ne $baselineRevision) {
        throw 'Source revision changed during batch.'
    }
    $marker = Get-ActiveMarker
    if ($marker.reference -ne $reference) { throw 'Fixture reference changed during batch.' }
    if ($credentialFile -ne (Get-CredentialFile $marker.run_id)) {
        throw 'Active credential file changed unexpectedly.'
    }
    & node $fixtureTool verify core $reference | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "Core verification failed before $id." }

    & $PythonExe -X utf8 $runner --case $id --run --ack-setup --profile core `
        --credential-file $credentialFile --run-id $runId
    $caseExit = $LASTEXITCODE
    $evidencePath = Join-Path $PSScriptRoot "results\$runId\$id\api-evidence.json"
    if (-not (Test-Path -LiteralPath $evidencePath)) { throw "$id produced no complete evidence; inspect the fixture." }
    $evidence = Get-Content -Raw -LiteralPath $evidencePath | ConvertFrom-Json
    if ($evidence.case_id -ne $id -or $evidence.fixture_run_id -ne $marker.run_id -or
        $evidence.source_revision -ne $baselineRevision -or $evidence.profile -ne 'core' -or
        -not $evidence.state_observation -or $evidence.state_observation.observation_error) {
        throw "$id evidence is incomplete or mismatched; inspect before restoring."
    }
    $allowlist = $evidence.state_observation.cleanup_allowlist
    if ($allowlist) {
        $resolvedAllowlist = (Resolve-Path -LiteralPath $allowlist).Path
        if (-not $resolvedAllowlist.StartsWith($localFixtures + [IO.Path]::DirectorySeparatorChar,
                [StringComparison]::OrdinalIgnoreCase)) {
            throw "$id cleanup allowlist is outside the private fixture folder."
        }
        $cleanup = Get-Content -Raw -LiteralPath $resolvedAllowlist | ConvertFrom-Json
        $listedIssues = @($cleanup.records.issues | Sort-Object)
        $listedNotices = @($cleanup.records.notifications | Sort-Object)
        $listedFeedback = @($cleanup.records.feedbacks | Sort-Object)
        $actualIssues = @($evidence.state_observation.created_issue_ids | Sort-Object)
        $actualNotices = @($evidence.state_observation.created_notification_ids | Sort-Object)
        $actualFeedback = @($evidence.state_observation.created_feedback_ids | Sort-Object)
        if ($cleanup.run_id -ne $marker.run_id -or
            ($listedIssues -join ',') -ne ($actualIssues -join ',') -or
            ($listedNotices -join ',') -ne ($actualNotices -join ',') -or
            ($listedFeedback -join ',') -ne ($actualFeedback -join ',')) {
            throw "$id cleanup IDs do not match the evidence."
        }
        $resetOutput = & node $fixtureTool reset core $reference $target $resolvedAllowlist
    } else {
        if ($evidence.state_observation.created_issue_ids -or
            $evidence.state_observation.created_notification_ids -or
            $evidence.state_observation.created_feedback_ids) {
            throw "$id created records without an exact cleanup allowlist."
        }
        $resetOutput = & node $fixtureTool reset core $reference $target
    }
    if ($LASTEXITCODE -ne 0) { throw "Guarded core reset failed after $id; stop." }
    $reset = ($resetOutput -join "`n") | ConvertFrom-Json
    if ($reset.action -ne 'reset' -or $reset.profile -ne 'core' -or
        $reset.reference -ne $reference -or -not $reset.credentialFile) {
        throw "Unexpected reset result after $id."
    }
    $marker = Get-ActiveMarker
    $credentialFile = Get-CredentialFile $marker.run_id
    & node $fixtureTool verify core $reference | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "Core verification failed after $id; stop." }
    Write-Host "$id recorded $($evidence.status); fixture restored."
    if ($caseExit -notin @(0,1,2)) { throw "$id runner exited unexpectedly ($caseExit)." }
}
Write-Host "Batch complete: $runId. Read Black-Box-Test-Results.csv for actual verdicts."
