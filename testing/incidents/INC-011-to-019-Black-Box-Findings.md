# Additional owner-run black-box incidents — INC-011 to INC-019

These are mismatches against the approved [black-box case specification](../black-box-testing/Black-Box-Test-Cases.md) on source revision `22bb9da6d4b90c398989d33385b854019c8e219e` and isolated local synthetic fixtures. **All nine incidents are Open.** Severity/priority are provisional triage assignments. Grouped case IDs share an observed behavior; every case retains its own result and evidence. No application correction, confirmation retest or post-fix regression has occurred. API PNGs are labelled response renderings, not UI screenshots.

## INC-011 — Numeric resolution summary causes server error

- **Cases / severity / priority / status:** TC-109; Medium / P2; Open.
- **Steps to reproduce:** Restore core; sign in as synthetic `da-a1@dsims.invalid`; confirm issue `a5d501050000000000000006` is In Progress; send TC-109's `PATCH /issues/:issue_id/status` with `new_status=resolved` and numeric `resolution_summary=30`; compare response and issue/notification snapshots.
- **Expected:** Controlled 4xx rejection; issue and notifications unchanged.
- **Actual:** HTTP 500; database unchanged. The response behavior fails the approved invalid-type oracle.
- **Evidence:** [TC-109 result](../black-box-testing/results/bb-20261227-184203/TC-109/api-evidence.json).

## INC-012 — Reopen limit counts an unrelated history note

- **Cases / severity / priority / status:** TC-190; Medium / P2; Open.
- **Steps to reproduce:** Restore core; sign in as student `test26f980001@namal.edu.pk`; confirm issue `a5d501050000000000000020` is Resolved with two actual prior reopen transitions and an unrelated note containing “reopened”; send TC-190's 20-character reopen reason; compare response, status, history and notices.
- **Expected:** Allow the third actual reopen, add one history event and one scoped admin notice.
- **Actual:** HTTP 400 “reopened too many times”; status and history unchanged. [The pinned source](../../backend/controllers/issues.controller.js) counts update messages containing the word rather than successful reopen transitions.
- **Evidence:** [TC-190 result](../black-box-testing/results/bb-20261227-185042/TC-190/api-evidence.json).

## INC-013 — Escalation notification recipient does not match super-admin scope

- **Cases / severity / priority / status:** TC-82, TC-83, TC-131–133, TC-135, TC-225–234 and TC-280–282 (**19 cases**); High / P1; Open.
- **Steps to reproduce:** Restore core between each case; authenticate as the synthetic student; submit the exact rating, dispute flag and comment from each linked case row to `POST /feedback/issue/:issue_id`; compare feedback, department-admin notice and super-admin notice recipient IDs against the approved expected result. Do not count each input variation as a distinct defect without separate triage.
- **Expected:** HTTP 201, one correctly scoped feedback, a notice to the handling admin and, when escalation applies, a notice addressed to a real super-admin account.
- **Actual:** Each linked result recorded HTTP 201 and one feedback with matching fields/response, but **notification matching failed**. The [pinned controller](../../backend/controllers/feedback.controller.js) assigns the escalated `super_admin` notification to `user.user_id` (the submitting student's ID); this supports the recipient mismatch. No broader data leak is inferred from these records.
- **Evidence by case:**

| Cases | Owner-run API records |
| --- | --- |
| TC-82, TC-83 | [TC-82](../black-box-testing/results/bb-20261227-194450/TC-82/api-evidence.json), [TC-83](../black-box-testing/results/bb-20261227-194515/TC-83/api-evidence.json) |
| TC-131–133, TC-135 | [TC-131](../black-box-testing/results/bb-20261227-195103/TC-131/api-evidence.json), [TC-132](../black-box-testing/results/bb-20261227-195129/TC-132/api-evidence.json), [TC-133](../black-box-testing/results/bb-20261227-195156/TC-133/api-evidence.json), [TC-135](../black-box-testing/results/bb-20261227-195244/TC-135/api-evidence.json) |
| TC-225–229 | [TC-225](../black-box-testing/results/bb-20261227-200840/TC-225/api-evidence.json), [TC-226](../black-box-testing/results/bb-20261227-200904/TC-226/api-evidence.json), [TC-227](../black-box-testing/results/bb-20261227-200930/TC-227/api-evidence.json), [TC-228](../black-box-testing/results/bb-20261227-200955/TC-228/api-evidence.json), [TC-229](../black-box-testing/results/bb-20261227-201021/TC-229/api-evidence.json) |
| TC-230–234 | [TC-230](../black-box-testing/results/bb-20261227-201047/TC-230/api-evidence.json), [TC-231](../black-box-testing/results/bb-20261227-201113/TC-231/api-evidence.json), [TC-232](../black-box-testing/results/bb-20261227-201137/TC-232/api-evidence.json), [TC-233](../black-box-testing/results/bb-20261227-201202/TC-233/api-evidence.json), [TC-234](../black-box-testing/results/bb-20261227-201227/TC-234/api-evidence.json) |
| TC-280–282 | [TC-280](../black-box-testing/results/bb-20261227-201930/TC-280/api-evidence.json), [TC-281](../black-box-testing/results/bb-20261227-201956/TC-281/api-evidence.json), [TC-282](../black-box-testing/results/bb-20261227-202024/TC-282/api-evidence.json) |

## INC-014 — Optional flagged-feedback comment rejected

- **Cases / severity / priority / status:** TC-283–285; Medium / P2; Open.
- **Steps to reproduce:** Restore core between cases; authenticate as the synthetic owner; submit flagged feedback on the eligible Resolved issue with respectively omitted, empty or 29-character comment, as specified in each row.
- **Expected:** Accept and escalate under the approved corrected FR-F02 optional-comment rule; no 30-character minimum.
- **Actual:** Each response was HTTP 400; no feedback or notices were created. The [controller](../../backend/controllers/feedback.controller.js) enforces a 30-character minimum for a review flag, which differs from the approved oracle. Do not change the approved expected result to match this behavior.
- **Evidence:** [TC-283](../black-box-testing/results/bb-20261227-202051/TC-283/api-evidence.json), [TC-284](../black-box-testing/results/bb-20261227-202116/TC-284/api-evidence.json), [TC-285](../black-box-testing/results/bb-20261227-202142/TC-285/api-evidence.json).

## INC-015 — Review accepted for non-escalated feedback

- **Cases / severity / priority / status:** TC-147; Medium / P2; Open.
- **Steps to reproduce:** Restore core; authenticate as synthetic super admin; confirm feedback `a5d501060000000000000001` is non-escalated and unreviewed; send TC-147's 20-character review note to `PATCH /feedback/:feedback_id/review`; compare feedback and notification before/after.
- **Expected:** Controlled denial; no review or notification change.
- **Actual:** HTTP 200 and review mutation; the result failed the approved non-escalated review rule.
- **Evidence:** [TC-147 result](../black-box-testing/results/bb-20261227-195616/TC-147/api-evidence.json).

## INC-016 — Management role performs departmental student decisions

- **Cases / severity / priority / status:** TC-153 and TC-167; High / P1; Open.
- **Steps to reproduce:** Restore core between cases; sign in as synthetic Management actor `m-a@dsims.invalid`; submit TC-153 approval of the verified pending student and TC-167 rejection of the pending student through their respective `/admin/` routes; inspect account and notice state.
- **Expected:** Deny both actions outside the approved departmental role; students and notices unchanged.
- **Actual:** Both returned HTTP 200 and changed student/notification records. These are two operations with the same role-boundary discrepancy; confirm their shared cause before any correction.
- **Evidence:** [TC-153](../black-box-testing/results/bb-20261227-195930/TC-153/api-evidence.json), [TC-167](../black-box-testing/results/bb-20261227-200401/TC-167/api-evidence.json).

## INC-017 — Unverified registration rejected as if eligible

- **Cases / severity / priority / status:** TC-286; Medium / P2; Open.
- **Steps to reproduce:** Restore core; sign in as synthetic DA-A1; confirm student `a5d501030000000000000008` is Pending and email-unverified; send TC-286's 20-character rejection reason; compare account and notices.
- **Expected:** Reject the rejection action; account remains Pending and no notice is created.
- **Actual:** HTTP 200; student and notification records changed.
- **Evidence:** [TC-286 result](../black-box-testing/results/bb-20261227-202207/TC-286/api-evidence.json).

## INC-018 — Already active student rejected again

- **Cases / severity / priority / status:** TC-287; High / P1; Open.
- **Steps to reproduce:** Restore core; sign in as synthetic DA-A1; confirm student `a5d501030000000000000001` is Active; send TC-287's 20-character rejection reason; compare account and notices.
- **Expected:** Deny action on already processed account; Active status and notices unchanged.
- **Actual:** HTTP 200; account and notification records changed.
- **Evidence:** [TC-287 result](../black-box-testing/results/bb-20261227-202233/TC-287/api-evidence.json).

## INC-019 — Existing issue assignee replaced

- **Cases / severity / priority / status:** TC-173; High / P1; Open.
- **Steps to reproduce:** Restore core; sign in as synthetic DA-A2; confirm issue `a5d501050000000000000005` is Under Review and assigned to DA-A1; send TC-173's `PATCH /issues/:issue_id/assign`; compare assignee, status, history and notices.
- **Expected:** Deny replacement; preserve the original assignee and state.
- **Actual:** HTTP 200 with changed state. The before/after record shows the approved replacement restriction was not met.
- **Evidence:** [TC-173 result](../black-box-testing/results/bb-20261227-200534/TC-173/api-evidence.json).

## Retest and regression status

The linked source revision has no approved application correction. All nine records remain **Open**; correction-confirmation retests and post-fix regression are **Not Executed**. If a fix is later available, run the exact linked reproducer on a recorded new revision, then run related positive, negative and scope cases. Preserve both the original and new evidence before changing an incident's status.
