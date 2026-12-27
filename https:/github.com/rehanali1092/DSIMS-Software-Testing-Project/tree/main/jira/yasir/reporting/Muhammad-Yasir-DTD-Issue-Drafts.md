# DTD Phase 1 · Muhammad Yasir’s issue drafts

Reporter to verify in Jira is Muhammad Yasir. Intended assignee is Rehan Ali.
Issue types and priority values are proposed pending DTD field verification.
The CSV is a local tracking register. Jira keys and URLs require live verification.

## [INC-002] Submitted issue moves to Under Review without self-assignment

Proposed type · Bug

Labels · DSIMS, CSC422, INC-002, api-testing

### 1. Incident ID

INC-002

### 2. Module

Complaint lifecycle

### 3. Evidence classification

API-confirmed incident

### 4. Environment

Local Express/Node.js API and synthetic MongoDB fixture. Tested revision 22bb9da6d4b90c398989d33385b854019c8e219e. Fixture core.

- TC-174 · bb-20261227-161123 · 2026-12-27T11:11:29.419447+00:00

### 5. Requirement and test case references

FR-L02, FR-L03, FR-L07, DR-03 | TC-174, WI-19. | SR-05, DE-01, SC-06.

### 6. Preconditions

Restore the core fixture and confirm the case-specific role, issue state and assignment in the linked incident.

### 7. Steps to reproduce or review

1. Load the case fixture and record the relevant issue and notification state.
2. Use the request in the linked sanitized case record.
3. Compare the response and recorded state against the expected result.

Recorded requests

- TC-174 · `PATCH /issues/a5d501050000000000000001/status`

### 8. Expected result and acceptance criteria

Only authorized self-assignment may change Submitted to Under Review; invalid direct status change leaves state unchanged.

### 9. Actual result

HTTP 200, status submitted→under_review, history 1→2 and notification 8→9.

### 10. Impact

An issue can enter review before it has an owner.

### 11. Severity and priority

High / P1

### 12. Supporting evidence

- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/incidents/INC-002-TC-174.md
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-161123/TC-174/api-evidence.json
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/white-box-testing/results/wb-20261227-150039/jest-results.json
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-161123/TC-174/api-response.png

The response PNGs render captured API records.

### 13. Resolution and retest status

Resolution unresolved. Confirmation testing and regression testing have status Not Executed.

## [INC-003] Department admin reopens a resolved issue

Proposed type · Bug

Labels · DSIMS, CSC422, INC-003, api-testing

### 1. Incident ID

INC-003

### 2. Module

Complaint lifecycle

### 3. Evidence classification

API-confirmed incident

### 4. Environment

Local Express/Node.js API and synthetic MongoDB fixture. Tested revision 22bb9da6d4b90c398989d33385b854019c8e219e. Fixture core.

- TC-182 · bb-20261227-161335 · 2026-12-27T11:13:39.950207+00:00

### 5. Requirement and test case references

FR-L02, FR-L03, FR-L07, DR-03 | TC-182, WI-18. | SR-05, DE-01, SC-04.

### 6. Preconditions

Restore the core fixture and confirm the case-specific role, issue state and assignment in the linked incident.

### 7. Steps to reproduce or review

1. Load the case fixture and record the relevant issue and notification state.
2. Use the request in the linked sanitized case record.
3. Compare the response and recorded state against the expected result.

Recorded requests

- TC-182 · `PATCH /issues/a5d501050000000000000007/status`

### 8. Expected result and acceptance criteria

Department admin may close, not reopen, a resolved issue; only owner can reopen through designated route.

### 9. Actual result

HTTP 200, resolved→in_progress, history 4→5 and notification 8→9.

### 10. Impact

An administrator can change a completed issue back to active work outside the student reopen workflow.

### 11. Severity and priority

High / P1

### 12. Supporting evidence

- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/incidents/INC-003-TC-182.md
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-161335/TC-182/api-evidence.json
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/white-box-testing/results/wb-20261227-150039/jest-results.json
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-161335/TC-182/api-response.png

The response PNGs render captured API records.

### 13. Resolution and retest status

Resolution unresolved. Confirmation testing and regression testing have status Not Executed.

## [INC-004] Invalid complaint priority returns HTTP 500

Proposed type · Bug

Labels · DSIMS, CSC422, INC-004, api-testing

### 1. Incident ID

INC-004

### 2. Module

Complaint submission

### 3. Evidence classification

API-confirmed incident

### 4. Environment

Local Express/Node.js API and synthetic MongoDB fixture. Tested revision 22bb9da6d4b90c398989d33385b854019c8e219e. Fixture core.

- TC-21 · bb-20261227-172640 · 2026-12-27T12:26:45.053494+00:00

### 5. Requirement and test case references

FR-I01, FR-I02, DR-01, DR-04 | TC-21. | None directly duplicated; see related requirement/validation records when applicable.

### 6. Preconditions

Restore the core fixture and confirm the case-specific role, issue state and assignment in the linked incident.

### 7. Steps to reproduce or review

1. Load the case fixture and record the relevant issue and notification state.
2. Use the request in the linked sanitized case record.
3. Compare the response and recorded state against the expected result.

Recorded requests

- TC-21 · `POST /issues`

### 8. Expected result and acceptance criteria

Reject priority=critical with controlled 4xx; no data mutation.

### 9. Actual result

HTTP 500; no issue/notification created.

### 10. Impact

A caller receives a server error for a correctable input error.

### 11. Severity and priority

Medium / P2

### 12. Supporting evidence

- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/incidents/INC-004-to-010-Black-Box-Findings.md
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-172640/TC-21/api-evidence.json
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-172640/TC-21/api-response.png

The response PNGs render captured API records.

### 13. Resolution and retest status

Resolution unresolved. Confirmation testing and regression testing have status Not Executed.

## [INC-005] Numeric complaint title returns HTTP 500

Proposed type · Bug

Labels · DSIMS, CSC422, INC-005, api-testing

### 1. Incident ID

INC-005

### 2. Module

Complaint submission

### 3. Evidence classification

API-confirmed incident

### 4. Environment

Local Express/Node.js API and synthetic MongoDB fixture. Tested revision 22bb9da6d4b90c398989d33385b854019c8e219e. Fixture core.

- TC-102 · bb-20261227-172640 · 2026-12-27T12:26:56.728963+00:00

### 5. Requirement and test case references

FR-I01, FR-I02, DR-01 | TC-102. | SC-16.

### 6. Preconditions

Restore the core fixture and confirm the case-specific role, issue state and assignment in the linked incident.

### 7. Steps to reproduce or review

1. Load the case fixture and record the relevant issue and notification state.
2. Use the request in the linked sanitized case record.
3. Compare the response and recorded state against the expected result.

Recorded requests

- TC-102 · `POST /issues`

### 8. Expected result and acceptance criteria

Reject numeric title=7 with controlled 4xx; no data mutation.

### 9. Actual result

HTTP 500; no issue/notification created.

### 10. Impact

A caller receives a server error for a correctable input error.

### 11. Severity and priority

Medium / P2

### 12. Supporting evidence

- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/incidents/INC-004-to-010-Black-Box-Findings.md
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-172640/TC-102/api-evidence.json
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-172640/TC-102/api-response.png

The response PNGs render captured API records.

### 13. Resolution and retest status

Resolution unresolved. Confirmation testing and regression testing have status Not Executed.

## [INC-011] Numeric resolution summary returns HTTP 500

Proposed type · Bug

Labels · DSIMS, CSC422, INC-011, api-testing

### 1. Incident ID

INC-011

### 2. Module

Complaint resolution

### 3. Evidence classification

API-confirmed incident

### 4. Environment

Local Express/Node.js API and synthetic MongoDB fixture. Tested revision 22bb9da6d4b90c398989d33385b854019c8e219e. Fixture core.

- TC-109 · bb-20261227-184203 · 2026-12-27T13:42:14.263044+00:00

### 5. Requirement and test case references

FR-L02, FR-L03, FR-L07, SC-16 | TC-109. | SC-16.

### 6. Preconditions

Restore the core fixture and confirm the case-specific role, issue state and assignment in the linked incident.

### 7. Steps to reproduce or review

1. Load the case fixture and record the relevant issue and notification state.
2. Use the request in the linked sanitized case record.
3. Compare the response and recorded state against the expected result.

Recorded requests

- TC-109 · `PATCH /issues/a5d501050000000000000006/status`

### 8. Expected result and acceptance criteria

Reject numeric summary=30 with controlled 4xx and unchanged state.

### 9. Actual result

HTTP 500; database unchanged.

### 10. Impact

The handler fails to return a useful validation response.

### 11. Severity and priority

Medium / P2

### 12. Supporting evidence

- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/incidents/INC-011-to-019-Black-Box-Findings.md
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-184203/TC-109/api-evidence.json
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-184203/TC-109/api-response.png

The response PNGs render captured API records.

### 13. Resolution and retest status

Resolution unresolved. Confirmation testing and regression testing have status Not Executed.

## [INC-012] Unrelated history note consumes reopen allowance

Proposed type · Bug

Labels · DSIMS, CSC422, INC-012, api-testing

### 1. Incident ID

INC-012

### 2. Module

Complaint reopening

### 3. Evidence classification

API-confirmed incident

### 4. Environment

Local Express/Node.js API and synthetic MongoDB fixture. Tested revision 22bb9da6d4b90c398989d33385b854019c8e219e. Fixture core.

- TC-190 · bb-20261227-185042 · 2026-12-27T13:50:52.618689+00:00

### 5. Requirement and test case references

FR-L04, DR-03 | TC-190. | SC-07.

### 6. Preconditions

Restore the core fixture and confirm the case-specific role, issue state and assignment in the linked incident.

### 7. Steps to reproduce or review

1. Load the case fixture and record the relevant issue and notification state.
2. Use the request in the linked sanitized case record.
3. Compare the response and recorded state against the expected result.

Recorded requests

- TC-190 · `PATCH /issues/a5d501050000000000000020/reopen`

### 8. Expected result and acceptance criteria

Third actual student reopen is allowed after two successful reopen transitions; unrelated note not counted.

### 9. Actual result

HTTP 400, too many reopens; state unchanged.

### 10. Impact

Students can lose an allowed reopen attempt.

### 11. Severity and priority

Medium / P2

### 12. Supporting evidence

- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/incidents/INC-011-to-019-Black-Box-Findings.md
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-185042/TC-190/api-evidence.json
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-185042/TC-190/api-response.png

The response PNGs render captured API records.

### 13. Resolution and retest status

Resolution unresolved. Confirmation testing and regression testing have status Not Executed.

## [INC-013] Escalated feedback notification is sent to incorrect recipient

Proposed type · Bug

Labels · DSIMS, CSC422, INC-013, api-testing

### 1. Incident ID

INC-013

### 2. Module

Feedback escalation

### 3. Evidence classification

API-confirmed incident

### 4. Environment

Local Express/Node.js API and synthetic MongoDB fixture. Tested revision 22bb9da6d4b90c398989d33385b854019c8e219e. Fixture core.

- TC-82 · bb-20261227-194450 · 2026-12-27T14:45:04.505741+00:00
- TC-83 · bb-20261227-194515 · 2026-12-27T14:45:28.963113+00:00
- TC-131 · bb-20261227-195103 · 2026-12-27T14:51:19.007710+00:00
- TC-132 · bb-20261227-195129 · 2026-12-27T14:51:44.756528+00:00
- TC-133 · bb-20261227-195156 · 2026-12-27T14:52:09.707687+00:00
- TC-135 · bb-20261227-195244 · 2026-12-27T14:52:58.895767+00:00
- TC-225 · bb-20261227-200840 · 2026-12-27T15:08:53.690772+00:00
- TC-226 · bb-20261227-200904 · 2026-12-27T15:09:19.164860+00:00
- TC-227 · bb-20261227-200930 · 2026-12-27T15:09:44.217066+00:00
- TC-228 · bb-20261227-200955 · 2026-12-27T15:10:10.222518+00:00
- TC-229 · bb-20261227-201021 · 2026-12-27T15:10:36.116668+00:00
- TC-230 · bb-20261227-201047 · 2026-12-27T15:11:01.764341+00:00
- TC-231 · bb-20261227-201113 · 2026-12-27T15:11:26.778981+00:00
- TC-232 · bb-20261227-201137 · 2026-12-27T15:11:51.736021+00:00
- TC-233 · bb-20261227-201202 · 2026-12-27T15:12:16.445064+00:00
- TC-234 · bb-20261227-201227 · 2026-12-27T15:12:41.901604+00:00
- TC-280 · bb-20261227-201930 · 2026-12-27T15:19:44.941540+00:00
- TC-281 · bb-20261227-201956 · 2026-12-27T15:20:12.347241+00:00
- TC-282 · bb-20261227-202024 · 2026-12-27T15:20:40.096134+00:00

### 5. Requirement and test case references

FR-F01, FR-F02, FR-F03, FR-F05, FR-F02; documented 2,000-character comment maximum | TC-82, TC-83, TC-131, TC-132, TC-133, TC-135, TC-225, TC-226, TC-227, TC-228, TC-229, TC-230, TC-231, TC-232, TC-233, TC-234, TC-280, TC-281, TC-282. | SC-10.

### 6. Preconditions

Restore the core fixture and confirm the case-specific role, issue state and assignment in the linked incident.

### 7. Steps to reproduce or review

1. Load the case fixture and record the relevant issue and notification state.
2. Use the request in the linked sanitized case record.
3. Compare the response and recorded state against the expected result.

Recorded requests

- TC-82 · `POST /feedback/issue/a5d50105000000000000000e`
- TC-83 · `POST /feedback/issue/a5d50105000000000000000e`
- TC-131 · `POST /feedback/issue/a5d50105000000000000000e`
- TC-132 · `POST /feedback/issue/a5d50105000000000000000e`
- TC-133 · `POST /feedback/issue/a5d50105000000000000000e`
- TC-135 · `POST /feedback/issue/a5d50105000000000000000e`
- TC-225 · `POST /feedback/issue/a5d50105000000000000000e`
- TC-226 · `POST /feedback/issue/a5d50105000000000000000e`
- TC-227 · `POST /feedback/issue/a5d50105000000000000000e`
- TC-228 · `POST /feedback/issue/a5d50105000000000000000e`
- TC-229 · `POST /feedback/issue/a5d50105000000000000000e`
- TC-230 · `POST /feedback/issue/a5d50105000000000000000e`
- TC-231 · `POST /feedback/issue/a5d50105000000000000000e`
- TC-232 · `POST /feedback/issue/a5d50105000000000000000e`
- TC-233 · `POST /feedback/issue/a5d50105000000000000000e`
- TC-234 · `POST /feedback/issue/a5d50105000000000000000e`
- TC-280 · `POST /feedback/issue/a5d50105000000000000000e`
- TC-281 · `POST /feedback/issue/a5d50105000000000000000e`
- TC-282 · `POST /feedback/issue/a5d50105000000000000000e`

### 8. Expected result and acceptance criteria

Create feedback and notify actual eligible super-admin account on escalation.

### 9. Actual result

HTTP 201 and feedback created, but super-admin notice recipient mismatch in 19 cases.

### 10. Impact

Super administrators may miss feedback that requires review.

### 11. Severity and priority

High / P1

### 12. Supporting evidence

- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/incidents/INC-011-to-019-Black-Box-Findings.md
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-194450/TC-82/api-evidence.json
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-194515/TC-83/api-evidence.json
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-195103/TC-131/api-evidence.json
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-195129/TC-132/api-evidence.json
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-195156/TC-133/api-evidence.json
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-195244/TC-135/api-evidence.json
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-200840/TC-225/api-evidence.json
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-200904/TC-226/api-evidence.json
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-200930/TC-227/api-evidence.json
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-200955/TC-228/api-evidence.json
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-201021/TC-229/api-evidence.json
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-201047/TC-230/api-evidence.json
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-201113/TC-231/api-evidence.json
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-201137/TC-232/api-evidence.json
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-201202/TC-233/api-evidence.json
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-201227/TC-234/api-evidence.json
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-201930/TC-280/api-evidence.json
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-201956/TC-281/api-evidence.json
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-202024/TC-282/api-evidence.json
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-194450/TC-82/api-response.png
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-194515/TC-83/api-response.png
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-195103/TC-131/api-response.png
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-195129/TC-132/api-response.png
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-195156/TC-133/api-response.png
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-195244/TC-135/api-response.png
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-200840/TC-225/api-response.png
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-200904/TC-226/api-response.png
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-200930/TC-227/api-response.png
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-200955/TC-228/api-response.png
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-201021/TC-229/api-response.png
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-201047/TC-230/api-response.png
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-201113/TC-231/api-response.png
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-201137/TC-232/api-response.png
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-201202/TC-233/api-response.png
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-201227/TC-234/api-response.png
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-201930/TC-280/api-response.png
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-201956/TC-281/api-response.png
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-202024/TC-282/api-response.png

The response PNGs render captured API records.

### 13. Resolution and retest status

Resolution unresolved. Confirmation testing and regression testing have status Not Executed.

## [INC-014] Flagged feedback incorrectly requires a 30-character comment

Proposed type · Bug

Labels · DSIMS, CSC422, INC-014, api-testing

### 1. Incident ID

INC-014

### 2. Module

Feedback submission

### 3. Evidence classification

API-confirmed incident

### 4. Environment

Local Express/Node.js API and synthetic MongoDB fixture. Tested revision 22bb9da6d4b90c398989d33385b854019c8e219e. Fixture core.

- TC-283 · bb-20261227-202051 · 2026-12-27T15:21:06.149085+00:00
- TC-284 · bb-20261227-202116 · 2026-12-27T15:21:30.951215+00:00
- TC-285 · bb-20261227-202142 · 2026-12-27T15:21:56.302576+00:00

### 5. Requirement and test case references

FR-F01, FR-F03, FR-F05, FR-F02 (corrected) | TC-283, TC-284, TC-285, WF-05A, WF-05B. | SC-09.

### 6. Preconditions

Restore the core fixture and confirm the case-specific role, issue state and assignment in the linked incident.

### 7. Steps to reproduce or review

1. Load the case fixture and record the relevant issue and notification state.
2. Use the request in the linked sanitized case record.
3. Compare the response and recorded state against the expected result.

Recorded requests

- TC-283 · `POST /feedback/issue/a5d50105000000000000000e`
- TC-284 · `POST /feedback/issue/a5d50105000000000000000e`
- TC-285 · `POST /feedback/issue/a5d50105000000000000000e`

### 8. Expected result and acceptance criteria

Optional omitted/empty/29-character comment accepted if other fields valid.

### 9. Actual result

HTTP 400, no feedback/notification created.

### 10. Impact

Students can fail to flag feedback that meets the approved rules.

### 11. Severity and priority

Medium / P2

### 12. Supporting evidence

- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/incidents/INC-011-to-019-Black-Box-Findings.md
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-202051/TC-283/api-evidence.json
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-202116/TC-284/api-evidence.json
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-202142/TC-285/api-evidence.json
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/white-box-testing/results/wb-20261227-150039/jest-results.json
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-202051/TC-283/api-response.png
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-202116/TC-284/api-response.png
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-202142/TC-285/api-response.png

The response PNGs render captured API records.

### 13. Resolution and retest status

Resolution unresolved. Confirmation testing and regression testing have status Not Executed.

## [INC-019] Existing issue assignee can be replaced

Proposed type · Bug

Labels · DSIMS, CSC422, INC-019, api-testing

### 1. Incident ID

INC-019

### 2. Module

Complaint assignment

### 3. Evidence classification

API-confirmed incident

### 4. Environment

Local Express/Node.js API and synthetic MongoDB fixture. Tested revision 22bb9da6d4b90c398989d33385b854019c8e219e. Fixture core.

- TC-173 · bb-20261227-200534 · 2026-12-27T15:05:49.201331+00:00

### 5. Requirement and test case references

FR-L01, FR-L05, DR-03 | TC-173. | SR-05, DE-01, SC-05.

### 6. Preconditions

Restore the core fixture and confirm the case-specific role, issue state and assignment in the linked incident.

### 7. Steps to reproduce or review

1. Load the case fixture and record the relevant issue and notification state.
2. Use the request in the linked sanitized case record.
3. Compare the response and recorded state against the expected result.

Recorded requests

- TC-173 · `PATCH /issues/a5d501050000000000000005/assign`

### 8. Expected result and acceptance criteria

Reject second assignment and preserve original assignee, state and history.

### 9. Actual result

HTTP 200, assignee/state changed.

### 10. Impact

Responsibility for an assigned issue can be changed unexpectedly.

### 11. Severity and priority

High / P1

### 12. Supporting evidence

- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/incidents/INC-011-to-019-Black-Box-Findings.md
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-200534/TC-173/api-evidence.json
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/black-box-testing/results/bb-20261227-200534/TC-173/api-response.png

The response PNGs render captured API records.

### 13. Resolution and retest status

Resolution unresolved. Confirmation testing and regression testing have status Not Executed.

## [INC-020] Later issue update appears to restart feedback eligibility window

Proposed type · Investigation

Labels · DSIMS, CSC422, INC-020, white-box-testing

### 1. Incident ID

INC-020

### 2. Module

Feedback eligibility

### 3. Evidence classification

White-box observation

### 4. Environment

Mocked Jest run wb-20261227-150039 on source revision 22bb9da6d4b90c398989d33385b854019c8e219e. API and database confirmation pending.

### 5. Requirement and test case references

FR-F01 | WF-17, WF-18. | SR-08, SC-08.

### 6. Preconditions

Use the frozen clock and synthetic issue history specified in WF-17 and WF-18.

### 7. Steps to reproduce or review

1. Review the mock inputs for WF-17 and WF-18.
2. Compare the handling event and subsequent edit or closure timestamps.
3. Review the controller outcome and assertions in the saved Jest run.

### 8. Expected result and acceptance criteria

Latest successful handling event anchors 336-hour deadline; later edit/close does not reset it.

### 9. Actual result

WF-17/WF-18 failed in mocked Jest run; source checks updatedAt. API/database confirmation not executed.

### 10. Impact

A later edit or closure may allow feedback outside the approved deadline.

### 11. Severity and priority

Medium / P2

### 12. Supporting evidence

- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/incidents/INC-020-Feedback-Window-Unit-Observation.md
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/white-box-testing/results/wb-20261227-150039/jest-results.json

### 13. Resolution and retest status

Resolution unresolved. Confirmation testing and regression testing have status Not Executed.

## [INC-023] Complaint category and priority domain not fully specified

Proposed type · Task

Labels · DSIMS, CSC422, INC-023, static-testing

### 1. Incident ID

INC-023

### 2. Module

Complaint SRS

### 3. Evidence classification

Requirements or design review finding

### 4. Environment

Static review of work products pinned at commit 105886e04d0382d9f653ef047430d31d5329314f.

### 5. Requirement and test case references

SR-03

### 6. Preconditions

Use the linked baseline and static review IDs.

### 7. Steps to reproduce or review

1. Open the pinned Static Testing Report and locate SR-03.
2. Compare the referenced documents and source using the observations below.

Compare FR-I01/I02 with categories map and issue schema; use static finding SR-03.

### 8. Expected result and acceptance criteria

Record complete allowed category/subcategory catalog and priority values, and reject mismatched pairs.

### 9. Actual result

The SRS refers to valid categories and priority but does not enumerate the domains. INC-004 is a separate observed 500 response, not the documentation omission.

### 10. Impact

Implementers and testers may disagree about valid complaint values.

### 11. Severity and priority

Medium / P2

### 12. Supporting evidence

- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/static-testing/Static-Testing-Report.md
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/backend/utils/categories.js
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/backend/models/issues.model.js

### 13. Resolution and retest status

Resolution unresolved. Confirmation testing and regression testing have status Not Executed.

## [INC-024] Complaint retry identity and idempotency are missing

Proposed type · Investigation

Labels · DSIMS, CSC422, INC-024, static-testing

### 1. Incident ID

INC-024

### 2. Module

Complaint submission

### 3. Evidence classification

Static risk requiring runtime confirmation

### 4. Environment

Static review of work products pinned at commit 105886e04d0382d9f653ef047430d31d5329314f.

### 5. Requirement and test case references

SR-04, SC-03, DB-05

### 6. Preconditions

Use the linked baseline and static review IDs.

### 7. Steps to reproduce or review

1. Open the pinned Static Testing Report and locate SR-04, SC-03, DB-05.
2. Compare the referenced documents and source using the observations below.

Review FR-I05/D-07, createIssue and issue schema/indexes. First agree operation identity, then design controlled double-click/replay and competing-request test. Do not report a duplicate was observed.

### 8. Expected result and acceptance criteria

Agree same-operation identity and retry protocol; one submission key per deliberate operation; ensure exactly one complaint/notification for replay.

### 9. Actual result

SRS leaves operation identity undefined; source and schema lack persisted submission key/fingerprint and atomic uniqueness design. TC-168 is Blocked and TC-170 Pending; duplicate behavior not established dynamically.

### 10. Impact

Retries may be treated as separate submissions.

### 11. Severity and priority

High / P1

### 12. Supporting evidence

- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/static-testing/Static-Testing-Report.md
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/backend/controllers/issues.controller.js
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/backend/models/issues.model.js
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/specifications/Test-Specification.md

### 13. Resolution and retest status

Resolution unresolved. Confirmation testing and regression testing have status Not Executed.

## [INC-025] Complaint deletion permissions conflict across documents

Proposed type · Task

Labels · DSIMS, CSC422, INC-025, static-testing

### 1. Incident ID

INC-025

### 2. Module

Complaint deletion policy

### 3. Evidence classification

Requirements or design review finding

### 4. Environment

Static review of work products pinned at commit 105886e04d0382d9f653ef047430d31d5329314f.

### 5. Requirement and test case references

SR-06, DE-02

### 6. Preconditions

Use the linked baseline and static review IDs.

### 7. Steps to reproduce or review

1. Open the pinned Static Testing Report and locate SR-06, DE-02.
2. Compare the referenced documents and source using the observations below.

Compare FR-I04/L06 and project report §§8.2,8.9,11.2 against static report SR-06/DE-02; update design/SRS. Persistent audit is separate INC-035.

### 8. Expected result and acceptance criteria

Consistent student own-Submitted deletion, no department admin/management delete, super admin Resolved/Closed only with reason and audit.

### 9. Actual result

SRS D-02 and project report endpoint/permission matrix conflict; Test Plan resolves intended behavior. No additional runtime deletion-permission failure is claimed here.

### 10. Impact

Conflicting role rules make deletion behavior harder to implement and verify consistently.

### 11. Severity and priority

Medium / P2

### 12. Supporting evidence

- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/static-testing/Static-Testing-Report.md
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/Test-Plan.md
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/backend/routes/issues.routes.js

### 13. Resolution and retest status

Resolution unresolved. Confirmation testing and regression testing have status Not Executed.

## [INC-026] Administrative editing lacks dedicated SRS requirement

Proposed type · Task

Labels · DSIMS, CSC422, INC-026, static-testing

### 1. Incident ID

INC-026

### 2. Module

Administrative editing SRS

### 3. Evidence classification

Requirements or design review finding

### 4. Environment

Static review of work products pinned at commit 105886e04d0382d9f653ef047430d31d5329314f.

### 5. Requirement and test case references

SR-07

### 6. Preconditions

Use the linked baseline and static review IDs.

### 7. Steps to reproduce or review

1. Open the pinned Static Testing Report and locate SR-07.
2. Compare the referenced documents and source using the observations below.

Compare Appendix C D-05, Test Plan §4, adminEditIssue and SR-07; reconcile documents.

### 8. Expected result and acceptance criteria

Explicitly specify allowed actor, campus/department, eligible states, changed fields, reason ≥15 and history preservation.

### 9. Actual result

Appendix C leaves administrative editing open; Test Plan sets project-specific expectations but SRS has no scored dedicated FR.

### 10. Impact

The SRS omits an agreed basis for verifying administrative edits.

### 11. Severity and priority

Medium / P2

### 12. Supporting evidence

- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/static-testing/Static-Testing-Report.md
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/Test-Plan.md
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/backend/controllers/issues.controller.js

### 13. Resolution and retest status

Resolution unresolved. Confirmation testing and regression testing have status Not Executed.

## [INC-027] Feedback data/privacy and escalation contract is incomplete

Proposed type · Task

Labels · DSIMS, CSC422, INC-027, static-testing

### 1. Incident ID

INC-027

### 2. Module

Feedback SRS and data design

### 3. Evidence classification

Requirements or design review finding

### 4. Environment

Static review of work products pinned at commit 105886e04d0382d9f653ef047430d31d5329314f.

### 5. Requirement and test case references

SR-09, DE-08

### 6. Preconditions

Use the linked baseline and static review IDs.

### 7. Steps to reproduce or review

1. Open the pinned Static Testing Report and locate SR-09, DE-08.
2. Compare the referenced documents and source using the observations below.

Compare FR-F02–F04 and docs/database-design.md with submitFeedback and role-specific responses; document complete agreed policy.

### 8. Expected result and acceptance criteria

Document integer rating, boolean flags, optional comment, anonymized response fields and all three escalation triggers consistently in SRS and logical model.

### 9. Actual result

SRS leaves type/visibility detail incomplete; database-design description of escalation lists only low rating. Related runtime defects INC-013/014 concern recipient routing and optional-comment enforcement, which are separate verified observations.

### 10. Impact

Implementers and testers may disagree about anonymity, valid inputs and escalation.

### 11. Severity and priority

Medium / P2

### 12. Supporting evidence

- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/static-testing/Static-Testing-Report.md
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/docs/database-design.md
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/backend/controllers/feedback.controller.js

### 13. Resolution and retest status

Resolution unresolved. Confirmation testing and regression testing have status Not Executed.

## [INC-035] Deletion removes parent issue without durable audit and referential cleanup

Proposed type · Investigation

Labels · DSIMS, CSC422, INC-035, static-testing

### 1. Incident ID

INC-035

### 2. Module

Complaint deletion and persistence

### 3. Evidence classification

Static risk requiring runtime confirmation

### 4. Environment

Static review of work products pinned at commit 105886e04d0382d9f653ef047430d31d5329314f.

### 5. Requirement and test case references

DE-07, SC-17, DB-06

### 6. Preconditions

Use the linked baseline and static review IDs.

### 7. Steps to reproduce or review

1. Open the pinned Static Testing Report and locate DE-07, SC-17, DB-06.
2. Compare the referenced documents and source using the observations below.

Inspect Project Report design, delete controller and feedback ref schema; approve archive design then run guarded local delete with known related records and compare retained audit/relationships. Distinct from INC-025 eligibility documentation.

### 8. Expected result and acceptance criteria

Approved durable audit retains actor/time/reason/scope and issue snapshot; agree archive/cleanup behavior for related feedback and notifications; atomic rollback if deletion fails.

### 9. Actual result

Design promises retained deletion reason but uses embedded issue history; deletion path removes parent issue, feedback references remain a documented risk and no independent archive is specified. No live orphan proved by this static review.

### 10. Impact

Deletion may remove audit context or leave related records without a parent.

### 11. Severity and priority

High / P1

### 12. Supporting evidence

- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/static-testing/Static-Testing-Report.md
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/backend/controllers/issues.controller.js
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/backend/models/feedback.model.js
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/backend/models/issues.model.js

### 13. Resolution and retest status

Resolution unresolved. Confirmation testing and regression testing have status Not Executed.

## [INC-038] Issue update can persist before notification failure

Proposed type · Investigation

Labels · DSIMS, CSC422, INC-038, static-testing

### 1. Incident ID

INC-038

### 2. Module

Complaint status update and notifications

### 3. Evidence classification

Static risk requiring runtime confirmation

### 4. Environment

Static review of work products pinned at commit 105886e04d0382d9f653ef047430d31d5329314f.

### 5. Requirement and test case references

SC-15

### 6. Preconditions

Use the linked baseline and static review IDs.

### 7. Steps to reproduce or review

1. Open the pinned Static Testing Report and locate SC-15.
2. Compare the referenced documents and source using the observations below.

Inspect save→create→catch sequence. Controlled failure injection with before/after state on disposable local replica set is required to demonstrate persistence outcome.

### 8. Expected result and acceptance criteria

Failed mutation should not alter status/history/notification state; proposed transactional behavior needs agreement and verification.

### 9. Actual result

updateIssueStatus() saves issue then awaits notification creation; catch returns HTTP 500 if latter fails, so partial persistence is a source-level risk. Integration fault injection QP-L07 not executed.

### 10. Impact

The caller may see an error even though the status changed.

### 11. Severity and priority

High / P1

### 12. Supporting evidence

- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/static-testing/Static-Testing-Report.md
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/backend/controllers/issues.controller.js

### 13. Resolution and retest status

Resolution unresolved. Confirmation testing and regression testing have status Not Executed.

## [INC-039] History actor schema references Admin for student events

Proposed type · Task

Labels · DSIMS, CSC422, INC-039, static-testing

### 1. Incident ID

INC-039

### 2. Module

Complaint history schema

### 3. Evidence classification

Static code or schema finding

### 4. Environment

Static review of work products pinned at commit 105886e04d0382d9f653ef047430d31d5329314f.

### 5. Requirement and test case references

DB-01

### 6. Preconditions

Use the linked baseline and static review IDs.

### 7. Steps to reproduce or review

1. Open the pinned Static Testing Report and locate DB-01.
2. Compare the referenced documents and source using the observations below.

Inspect backend/models/issues.model.js lines 5–15 and student creation/reopen history writes; later verify actor references in controlled population.

### 8. Expected result and acceptance criteria

History actor reference resolves to correct collection by updater role; student and admin events trace correctly.

### 9. Actual result

updates.updated_by uses fixed ref Admin while updater_role includes student. Static schema mismatch; no populated missing actor observation recorded.

### 10. Impact

Lookup may fail to resolve the student actor for a history event.

### 11. Severity and priority

Medium / P2

### 12. Supporting evidence

- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/static-testing/Static-Testing-Report.md
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/backend/models/issues.model.js
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/backend/controllers/issues.controller.js

### 13. Resolution and retest status

Resolution unresolved. Confirmation testing and regression testing have status Not Executed.

## [INC-040] Feedback schema lacks integer-only rating constraint

Proposed type · Task

Labels · DSIMS, CSC422, INC-040, static-testing

### 1. Incident ID

INC-040

### 2. Module

Feedback schema

### 3. Evidence classification

Static code or schema finding

### 4. Environment

Static review of work products pinned at commit 105886e04d0382d9f653ef047430d31d5329314f.

### 5. Requirement and test case references

DB-03

### 6. Preconditions

Use the linked baseline and static review IDs.

### 7. Steps to reproduce or review

1. Open the pinned Static Testing Report and locate DB-03.
2. Compare the referenced documents and source using the observations below.

Inspect feedback.model.js lines 26–31 and controller integer check. Unit model validation separately if authorized.

### 8. Expected result and acceptance criteria

Both controller and schema reject noninteger ratings when policy requires 1–5 integer.

### 9. Actual result

Feedback.rating is Number with min/max but no explicit integer validator; API currently checks integer. Do not claim API accepted fractional rating.

### 10. Impact

A write path outside the API may store a fractional rating.

### 11. Severity and priority

Medium / P2

### 12. Supporting evidence

- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/static-testing/Static-Testing-Report.md
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/backend/models/feedback.model.js
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/backend/controllers/feedback.controller.js

### 13. Resolution and retest status

Resolution unresolved. Confirmation testing and regression testing have status Not Executed.

## [INC-041] Department office-location uniqueness disagrees with schema

Proposed type · Task

Labels · DSIMS, CSC422, INC-041, static-testing

### 1. Incident ID

INC-041

### 2. Module

Department schema and data design

### 3. Evidence classification

Requirements or design review finding

### 4. Environment

Static review of work products pinned at commit 105886e04d0382d9f653ef047430d31d5329314f.

### 5. Requirement and test case references

DB-07

### 6. Preconditions

Use the linked baseline and static review IDs.

### 7. Steps to reproduce or review

1. Open the pinned Static Testing Report and locate DB-07.
2. Compare the referenced documents and source using the observations below.

Compare docs/database-design.md lines 45/270 with departments.model.js lines 15–25/39–40. Review existing data before any proposed uniqueness migration.

### 8. Expected result and acceptance criteria

Agree whether global or campus-scoped location must be unique; align design and schema/index accordingly.

### 9. Actual result

Logical design describes unique office location; model office_location only required, email unique, campus index exists. No live duplicate or index inspection was performed; desired scope needs confirmation.

### 10. Impact

Schema and design imply different constraints for office locations.

### 11. Severity and priority

Medium / P2

### 12. Supporting evidence

- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/static-testing/Static-Testing-Report.md
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/docs/database-design.md
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/backend/models/departments.model.js

### 13. Resolution and retest status

Resolution unresolved. Confirmation testing and regression testing have status Not Executed.

## [INC-042] Logical user role/status enums disagree with stored schema

Proposed type · Task

Labels · DSIMS, CSC422, INC-042, static-testing

### 1. Incident ID

INC-042

### 2. Module

Account schemas and data design

### 3. Evidence classification

Requirements or design review finding

### 4. Environment

Static review of work products pinned at commit 105886e04d0382d9f653ef047430d31d5329314f.

### 5. Requirement and test case references

DB-08

### 6. Preconditions

Use the linked baseline and static review IDs.

### 7. Steps to reproduce or review

1. Open the pinned Static Testing Report and locate DB-08.
2. Compare the referenced documents and source using the observations below.

Compare docs/database-design.md lines 64/78–81 with student/admin models. Confirm canonical naming policy and update documentation.

### 8. Expected result and acceptance criteria

Align logical document/fixtures/API names to agreed canonical actual status/role enum values.

### 9. Actual result

Design uses rejected/dept_admin/suspended; student model stores pending/active/suspended, admin role department_admin/management/super_admin and admin status active/inactive. No invalid runtime insert claimed.

### 10. Impact

Consumers of the logical design may use values absent from the stored enums.

### 11. Severity and priority

Medium / P2

### 12. Supporting evidence

- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/testing/static-testing/Static-Testing-Report.md
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/docs/database-design.md
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/backend/models/students.model.js
- https://github.com/rehanali1092/DSIMS-Software-Testing-Project/blob/105886e04d0382d9f653ef047430d31d5329314f/backend/models/admins.model.js

### 13. Resolution and retest status

Resolution unresolved. Confirmation testing and regression testing have status Not Executed.

