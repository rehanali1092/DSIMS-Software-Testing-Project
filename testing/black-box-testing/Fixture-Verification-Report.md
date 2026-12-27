# Black-Box Fixture Definition Verification

**Scope** Static review of TC-01–TC-324 against the checked-in synthetic definitions on 27 December 2026. This report records no database load, test execution, outcome, or measured coverage. Every case is Not Executed. A fixture marked verified means its *definition* was checked, not that it was seeded or observed at runtime. The application revision assumed by the definitions is `5a7bed38b15f005bcc971c1848d5f8ddbd7f8448`.

## Exact reference key

| Key | File and contents inspected |
| --- | --- |
| C | [data/campuses.json](../fixtures/data/campuses.json): C-A, C-B |
| D | [data/departments.json](../fixtures/data/departments.json): A-CS, A-SVC, B-CS, B-SVC |
| S | [data/students.json](../fixtures/data/students.json): 15 student aliases and account states |
| A | [data/administrators.json](../fixtures/data/administrators.json): 11 administrator aliases, roles and scopes |
| I | [data/complaints.json](../fixtures/data/complaints.json): 35 core issues and ordered history |
| F | [data/feedback.json](../fixtures/data/feedback.json): four feedback records |
| N | [data/notifications.json](../fixtures/data/notifications.json): eight notifications |
| AUTH | [data/auth-scenarios.json](../fixtures/data/auth-scenarios.json): six private token overlays and local session methods |
| INPUT | [black-box-inputs/input-vectors.json](../fixtures/black-box-inputs/input-vectors.json): valid bodies, boundary strings, invalid inputs and factor definitions |
| RP | [reporting/complaints.json](../fixtures/reporting/complaints.json) and [reporting/expected-counts.json](../fixtures/reporting/expected-counts.json): ten reporting records and expected totals |
| PM | [performance/distribution.json](../fixtures/performance/distribution.json): later performance profile, separate from these black-box core cases |
| GEN | [scripts/fixture-data.cjs](../fixtures/scripts/fixture-data.cjs): alias/ObjectId and timestamp materialization, profile selection |
| OPS | [scripts/manage-fixtures.cjs](../fixtures/scripts/manage-fixtures.cjs) and [fixture README](../fixtures/README.md): later authorized seed, verify, reset, clear and isolation guards |

## Static checks completed

- Parsed all listed JSON definitions and reviewed both scripts without invoking them. The core templates contain 2 campuses, 4 departments, 15 students, 11 administrators, 35 issues, 4 feedback records and 8 notifications. The case specification has exactly 324 unique case IDs, TC-01–TC-324.
- Every student department belongs to that student's campus. Every scoped administrator department belongs to its campus. Every core issue owner and assigned administrator matches its campus and department. Feedback references its issue owner and assignee, and each issue has at most one existing feedback. Notification recipient and issue references resolve.
- Defined unread counts are S-A1 = 2 and S-A2 = 1. The five reopen aliases have 0, 1, 2, 3 and 2 successful Resolved-to-In-Progress owner events respectively; the final alias also has an unrelated note containing “reopened”.
- RP contains 10 records with status totals 3 Submitted, 1 Under Review, 2 In Progress, 2 Resolved, 1 Closed and 1 Rejected. C-A has 6 and C-B has 4. The T−5 to T−1 day window contains R-01, R-04, R-07 and R-10. These calculations match the RP oracle definition. They do not verify the application's report output.
- AUTH defines valid and expired verification tokens, valid and expired reset tokens, and a reset token intended to be consumed during a later approved procedure. It stores no usable credential in the repository. INPUT now defines the approved seven-, eight- and nine-character registration candidates.

## Case-to-fixture verification

Status uses **Verified through existing fixture definitions**, **Requires controlled setup before execution**, or **Pending requirement/procedure**. A verified row may still require routine login, profile load and restoration during an approved run. No base alias needed by the 324 cases was missing from the checked-in definitions. The controlled variants below are documented but are not seeded records.

| Test Case ID or Range | Required Fixture | Existing File or Fixture Reference | Verification Status |
| --- | --- | --- | --- |
| TC-01–TC-04 | Fresh registration identity; S-A1 for duplicate email or student ID; C-A/A-CS | INPUT registration; S: S-A1; C/D: C-A/A-CS | Requires controlled setup before execution: fresh identity and restoration |
| TC-05–TC-13 | Active S-A1, DA-A1, M-A, SA-1; pending, suspended and inactive accounts | S: S-A1, S-PENDING-UNVERIFIED, S-PENDING-APPROVE, S-SUSPENDED; A: DA-A1, M-A, SA-1, DA-INACTIVE; AUTH | Verified through existing fixture definitions |
| TC-14–TC-18 | Own/foreign scope actors; I-SUB and anonymous I-ANON | S: S-A1/S-A2; A: DA-A1/DA-A3/DA-B1; I: I-SUB/I-ANON | Verified through existing fixture definitions |
| TC-19–TC-22 | Valid issue body, owner and valid/foreign department | INPUT complaint; S: S-A1; D: A-CS/B-CS; C: C-A/C-B | Requires controlled setup before execution: restore after accepted creation |
| TC-23–TC-28 | Reporting-only profile and exact aggregates | RP; A: M-A/SA-1; S: S-A1; GEN profile selection | Verified through existing fixture definitions; reporting profile must be isolated |
| TC-29–TC-31 | Existing own feedback, foreign owner and unrated issue | F: F-NORMAL; I: I-F-ALREADY/I-F-RES; S: S-A1/S-A2 | Verified through existing fixture definitions |
| TC-32–TC-33 | Department-handled feedback, management denial | F: F-NORMAL/F-ESC-OPEN; A: DA-A1/M-A | Verified through existing fixture definitions |
| TC-34–TC-35 | Recipient-specific unread notifications | N: N-A1-1/N-A1-2/N-A2-1; S: S-A1/S-A2 | Verified through existing fixture definitions |
| TC-36–TC-41 | Scoped admin creators, fresh email, valid/foreign campus-department pair | A: SA-1/DA-A1; C/D: C-A/A-CS/B-CS; INPUT admin_create | Requires controlled setup before execution: fresh admin identity and restoration |
| TC-42–TC-43 | Unverified students with valid/expired private verification token | S: S-VERIFY-VALID/S-VERIFY-EXPIRED; AUTH | Verified through existing fixture definitions; token materialization needs later approval |
| TC-44–TC-48 | Active session, missing/malformed/expired/logged-out token states | S: S-A1; AUTH methods | Requires controlled setup before execution: obtain, expire or revoke local sessions |
| TC-49–TC-53 | Eligible student/admin, pending student, inactive admin, unknown email | S: S-RESET-VALID/S-PENDING-APPROVE; A: DA-RESET-VALID/DA-INACTIVE; AUTH | Requires controlled setup before execution: obtain private simulated reset link where applicable |
| TC-54–TC-60 | Fresh registration identity and semester candidates 0,1,2,6,11,12,13 | INPUT registration; C/D: C-A/A-CS | Requires controlled setup before execution: distinct identity or restoration per accepted row |
| TC-61–TC-70 | Own-scope issue request and literal title/description lengths | INPUT complaint; S: S-A1; D: A-CS | Requires controlled setup before execution: restore accepted creations |
| TC-71–TC-76 | Assigned In Progress and Under Review issues; reason/summary lengths | I: I-PROGRESS/I-REVIEW; A: DA-A1; INPUT resolution/rejection | Requires controlled setup before execution: restore state after accepted updates |
| TC-77–TC-80 | Resolved own issue with zero prior reopens; trimmed reasons | I: I-REOPEN-0; S: S-A1; INPUT reopen | Requires controlled setup before execution: restore after successful reopen |
| TC-81–TC-90 | Assigned unrated Resolved issue, rating and optional-comment lengths | I: I-F-RES; S: S-A1; A: DA-A1; INPUT feedback | Requires controlled setup before execution: restore after each accepted feedback |
| TC-91–TC-93 | Fresh valid single-use reset token and input lengths 7/8/9 | S: S-RESET-VALID; AUTH; INPUT reset_password | Requires controlled setup before execution: unique fresh token or restoration per successful row |
| TC-94–TC-96 | Scoped editable issue, title change and edit reasons | I: I-ADMIN-EDIT; A: DA-A1; INPUT admin_edit | Requires controlled setup before execution: restore after accepted edit |
| TC-97–TC-100 | Registration body with omitted email/student ID, null/fractional semester | INPUT registration/robustness; C/D: C-A/A-CS | Verified through existing fixture definitions |
| TC-101–TC-105 | Issue body, malformed or absent department reference | INPUT complaint/robustness; D: A-CS; S: S-A1 | Verified through existing fixture definitions |
| TC-106–TC-109 | In-scope I-PROGRESS, malformed status/ID/summary | I: I-PROGRESS; A: DA-A1; INPUT robustness | Verified through existing fixture definitions |
| TC-110–TC-114 | Assigned unrated I-F-RES and malformed rating/outcome | I: I-F-RES; S: S-A1; INPUT robustness | Verified through existing fixture definitions |
| TC-115–TC-129 | Fifteen title × description valid corner inputs | INPUT worst_case/complaint; S: S-A1; D: A-CS | Requires controlled setup before execution: restore each accepted creation |
| TC-130–TC-135 | Fresh eligible I-F-RES plus I-F-REJ; all base escalation triggers | I: I-F-RES/I-F-REJ; S: S-A1; INPUT decision_tables | Requires controlled setup before execution: fresh unrated state per accepted row |
| TC-136–TC-143 | Foreign owner, Closed, unassigned, unhandled, already rated and timed issues | I: I-F-RES/I-F-CLOSED/I-F-UNASSIGNED/I-F-UNHANDLED/I-F-ALREADY/I-F-BEFORE/I-F-AFTER/I-F-EDITED-EXPIRED; F: F-NORMAL | Requires controlled setup before execution: refresh T for TC-141; restore accepted TC-137 |
| TC-144–TC-147 | Escalated unreviewed and normal feedback; scoped actors | F: F-ESC-OPEN/F-NORMAL; A: SA-1/DA-A1; INPUT feedback_review | Requires controlled setup before execution: restore reviewed record after TC-144 |
| TC-148–TC-153 | Verified/unverified pending, foreign-campus and active students | S: S-PENDING-APPROVE/S-PENDING-UNVERIFIED/S-B-PENDING/S-A1; A: DA-A1/DA-A3/M-A | Requires controlled setup before execution: restore after approval |
| TC-154–TC-158 | Eligible Resolved/Closed and ineligible In Progress deletion targets | I: I-DEL-RES/I-DEL-CLOSED/I-DEL-INELIGIBLE; F: F-DELETE-LINKED; A: SA-1/DA-A1 | Requires controlled setup before execution: disposable targets, audit check and restoration |
| TC-159–TC-160 | Own and foreign unread notifications | N: N-A1-1/N-A2-1; S: S-A1/S-A2 | Requires controlled setup before execution: restore read flags after TC-159 |
| TC-161–TC-164 | Valid, expired, malformed and consumed reset token states | S: S-RESET-VALID/S-RESET-EXPIRED/S-RESET-CONSUMED; AUTH | Requires controlled setup before execution: first successful reset establishes TC-164 consumed state |
| TC-165–TC-167 | Verified in-scope and foreign pending students; management role | S: S-PENDING-REJECT/S-B-PENDING; A: DA-A1/M-A | Requires controlled setup before execution: restore after rejection |
| TC-168–TC-169 | One browser operation versus two deliberate submissions; fresh complaint identity | INPUT complaint; S: S-A1; C/D: C-A/A-CS | TC-168's double-click and count procedure is now [P-UI-DBLCLICK](../specifications/Test-Specification.md#2-ordered-procedures-for-the-existing-cases). Restore created complaints; TC-169 remains two separately intentional submissions. |
| TC-170 | Same-operation API replay identity | INPUT complaint supplies payload only; no supported replay identity/procedure is defined | Pending requirement/procedure; do not execute or infer a pass/fail |
| TC-171–TC-173 | Unassigned Submitted, assigned Under Review, same/foreign admins | I: I-SUB/I-REVIEW; A: DA-A1/DA-A2/DA-B1 | Requires controlled setup before execution: restore after successful assignment |
| TC-174–TC-176 | Submitted and assigned Under Review issues | I: I-SUB/I-REVIEW; A: DA-A1 | Requires controlled setup before execution: restore after accepted TC-175/TC-176 |
| TC-177 | Unassigned Under Review guard variant | I: I-REVIEW is an assigned source template; overlay specified below | Requires controlled setup before execution: exceptional disposable state absent from core JSON |
| TC-178–TC-186 | Assigned Under Review/In Progress/Resolved/Closed/Rejected states | I: I-REVIEW/I-PROGRESS/I-RES/I-CLOSED/I-REJ; A: DA-A1 | Requires controlled setup before execution: restore accepted transitions |
| TC-187–TC-192 | Reopen counts 0/2/3 and unrelated “reopened” note; foreign owner/Closed | I: I-REOPEN-0/I-REOPEN-2/I-REOPEN-3/I-REOPEN-WORD/I-CLOSED; S: S-A1/S-A2 | Requires controlled setup before execution: restore accepted reopens |
| TC-193–TC-194 | Active DA-A2 and inactive DA-INACTIVE | A: SA-1/DA-A2/DA-INACTIVE | Requires controlled setup before execution: restore account statuses |
| TC-195 | Exactly one active super admin | A: SA-1/SA-2; controlled overlay below | Requires controlled setup before execution: SA-2 temporarily inactive |
| TC-196 | Department admin tries status change | A: DA-A1/DA-A2 | Verified through existing fixture definitions |
| TC-197–TC-199 | Submitted editable own/foreign issue and Under Review issue | I: I-SUB-EDIT/I-REVIEW; S: S-A1/S-A2 | Requires controlled setup before execution: restore accepted edit |
| TC-200–TC-202 | Submitted disposable deletion target and ineligible/foreign records | I: I-SUB-DELETE/I-REVIEW; S: S-A1/S-A2 | Requires controlled setup before execution: restore deleted issue and any linked state |
| TC-203 | Two own unread and one foreign unread notification | N: N-A1-1/N-A1-2/N-A2-1; S: S-A1/S-A2 | Requires controlled setup before execution: restore read flags |
| TC-204–TC-206 | Fresh reset token with expiry at T+1 s, T and T−1 s | S: S-RESET-VALID; AUTH; INPUT reset_password | Requires controlled setup before execution: controlled clock/token expiry per row |
| TC-207–TC-209 | Fresh assigned Resolved issue; latest handling event at T−14 days+1 s, T−14 days, T−14 days−1 s | I: I-F-RES template; S: S-A1; A: DA-A1; [approved rule](Requirement-Clarifications.md) | Requires controlled setup before execution: precise event time and clock per row |
| TC-210–TC-212 | Super admin, valid scoped creation body and password lengths 7/8/9 | A: SA-1; C/D: C-A/A-CS; INPUT admin_create | Requires controlled setup before execution: fresh admin email and restoration |
| TC-213–TC-215 | Fresh registration identity and approved password lengths 7/8/9 | INPUT registration password variants; C/D: C-A/A-CS; [approved rule](Requirement-Clarifications.md) | Requires controlled setup before execution: distinct identities or restoration |
| TC-216 | Eligible Resolved issue with 21-character deletion reason | I: I-DEL-RES; A: SA-1; INPUT super_delete | Requires controlled setup before execution: disposable target and restoration |
| TC-217 | Unreviewed escalated feedback with 21-character notes | F: F-ESC-OPEN; A: SA-1; INPUT feedback_review | Requires controlled setup before execution: restore review state |
| TC-218–TC-221 | Empty/blank title, null description, invalid category | INPUT complaint/robustness; S: S-A1; D: A-CS | Verified through existing fixture definitions |
| TC-222–TC-224 | Invalid role, null password, malformed campus | INPUT admin_create/robustness; A: SA-1 | Verified through existing fixture definitions |
| TC-225–TC-249 | Five ratings × five valid comment lengths on fresh eligible issue | I: I-F-RES; S: S-A1; INPUT worst_case/feedback | Requires controlled setup before execution: fresh unrated issue or restoration for 25 accepted rows |
| TC-250–TC-264 | Five title × three description lengths on Submitted owner issue | I: I-SUB-EDIT; S: S-A1; INPUT worst_case | Requires controlled setup before execution: restore accepted edits |
| TC-265–TC-279 | Five title × three edit-reason lengths on admin-owned issue | I: I-ADMIN-EDIT; A: DA-A1; INPUT worst_case/admin_edit | Requires controlled setup before execution: restore accepted edits |
| TC-280–TC-285 | Remaining escalation combinations; omitted/empty/29-char comment variants | I: I-F-RES; S: S-A1; INPUT feedback; [SC-09](../static-testing/Static-Testing-Report.md) | Requires controlled setup before execution: fresh unrated state per accepted row |
| TC-286–TC-287 | Unverified pending and already active rejection applicants | S: S-PENDING-UNVERIFIED/S-A1; A: DA-A1 | Verified through existing fixture definitions |
| TC-288–TC-295 | Missing conditional admin fields, management role, unauthorized actor | INPUT admin_create; A: SA-1/M-A; C/D: C-A/A-CS | Requires controlled setup before execution: fresh identity and restoration for TC-294 |
| TC-296 | Two active super admins before suspending SA-2 | A: SA-1/SA-2 | Requires controlled setup before execution: restore SA-2 |
| TC-297–TC-298 | DA-A2 valid session before suspension, then existing-session and fresh-login denial | A: DA-A2/SA-1; AUTH suspended-account method | Requires controlled setup before execution: capture local session, suspend DA-A2, restore |
| TC-299–TC-324 | Remaining direct status pairs and unauthorized scope | I: I-SUB/I-REVIEW/I-PROGRESS/I-RES/I-CLOSED/I-REJ; A: DA-A1/DA-A3/DA-B1 | Requires controlled setup before execution: restore states after any accepted pair |

The table covers each ID from TC-01 through TC-324 exactly once. TC-170 is the only Pending case. Other rows have defined oracles but still need authorized preparation and execution.

## Exact controlled preparations for later approval

1. **Common isolation.** Record source revision and reference time T, use the private loopback target `127.0.0.1:27018/dsims_csc422_test`, and select only one profile. The OPS script requires the exact target, verifies a single-node `dsims-csc422-local` primary and private data path, checks a fixture manifest, and refuses unowned records. Its `generate` action is offline; `seed`, `reset` and `clear` are database actions and were not invoked here. Store generated credentials only under ignored `testing/.local/fixtures/`. For each mutating case, capture a pre-state and later restore the relevant fixture or use a new fresh alias before another case. A new positive registration must have a unique institutional-format email, student ID and contact value. No real student data is used.
2. **TC-177 exceptional issue.** Copy the shape of I-REVIEW into a disposable record with a new ObjectId, owner S-A1, campus C-A, department A-CS, status `under_review`, `assigned_to_admin_id = null`, and an ordered Submitted-to-Under-Review history. Do not put this otherwise unreachable state in the normal core fixture. Prepare it only in the isolated run and remove it using the approved owned-record cleanup procedure.
3. **TC-195 last super admin.** Start with SA-1 active and SA-2 inactive, with no other active super admin. Attempt to inactivate SA-1; expected refusal leaves SA-1 active. The pinned `updateAdminStatus()` checks self-target before counting active super admins, so this request cannot isolate the last-active guard. Do not claim that guard was covered by this case. Restore SA-2 active before TC-296 or other admin cases. TC-296 instead starts with both active.
4. **TC-204–TC-206 reset cutoff.** Use a distinct fresh valid token and eligible S-RESET-VALID account state for each row. Hold request time T fixed. Prepare stored expiry T+1 second, T and T−1 second respectively. Keep the token single use and compare password state before/after. Exact T requires an approved controllable clock or equally precise isolated harness. TC-164 separately creates a consumed-token state by a first successful reset with R(8), then retries that token with different R(9).
5. **TC-207–TC-209 feedback cutoff.** Copy I-F-RES into three disposable issues with new IDs. Each is owned by S-A1, scoped to C-A/A-CS, assigned to DA-A1, currently Resolved, and has no feedback. Give each an ordered successful resolution event at T−14 days+1 second, T−14 days, or T−14 days−1 second. Ensure request time is T; an unrelated closing or edit must not change the selected event. Expected outcomes are accept, accept, reject respectively.
6. **Other time/session cases.** Refresh the reference anchor before TC-141 if its 60-second margin elapsed. For TC-42–43 and TC-49–53, materialize only synthetic private tokens. For TC-44–48, locally obtain a valid session then create the specified missing, malformed, expired or logged-out state. For TC-297–298, capture DA-A2's session before approved suspension, check old-session denial, then attempt a new login with valid private credentials. Restore DA-A2 active afterward.
7. **TC-170.** The input body exists, but a baseline-compatible identity for one API operation and its replay procedure do not. Keep Pending and do not execute until the project owner defines the operation boundary and observable replay method. The two deliberate submissions in TC-169 remain separate operations.

## Shared execution evidence without duplicate verdicts

The following scenarios may share a single later run record *only if* the actor, payload, starting database state and expected observation are identical and the evidence explicitly lists both IDs: TC-72/TC-179 (resolve I-PROGRESS with R(30)); TC-75/TC-178 (reject I-REVIEW with R(20)); TC-78/TC-187 (owner reopens I-REOPEN-0 with R(20)); TC-85/TC-130 (rating 4, no review flag, resolved Yes, comment omitted on fresh I-F-RES). Boundary rows TC-54–TC-60, TC-61–TC-67 and TC-81–TC-87 are also cited by the robustness rationale; they are not extra test cases. A shared run still needs one recorded outcome per case ID. No such evidence exists yet.

## Remaining limits

- Static definitions cannot prove that seeding, routing, authentication, validation, persistence or report output works. Current loaded profile, credentials and token values were not inspected.
- TC-170 lacks an approved API replay procedure. Its expected one-issue invariant is not an executable oracle until operation identity is settled.
- Controlled setup is still needed for exact clock cutoffs, exceptional Under Review assignment state, last active super admin, fresh identities, consumed tokens, sessions and restoration after mutations. These are documented preparations, not claims of existing seeded records.
- The expanded [case specification](Black-Box-Test-Cases.md#unresolved-exact-inputs) identifies exact pre-existing design literals that are absent as separate same-field entries in the machine input catalog. Their values are documented, but the catalog was not changed in this documentation milestone.
