# DSIMS CSC-422 Testing Change Log

## Word report removal

- Removed `DSIMS_CSC422_Integrated_Test_Report.docx` from the repository at the project owner's request. The underlying Test Plan, Test Specification, environment record, execution CSVs, incident records, completion report and original evidence remain available. Updated the root/testing indexes, handoff and progress record so no current link points to the removed DOCX. The optional read-only generator now writes only to ignored `testing/.local/reports/`; no test result or application source changed.

## Integrated Word report and quality evaluation

- Replaced the original 615-page Word compilation with a six-page Task 5 package after review. It now contains only the six required document/record sections, concise Task 4 judgement within the completion section, and three selected existing evidence images. Detailed case tables, all case-level execution rows, full incident records and every original screenshot remain in the linked repository files. The generator was simplified accordingly; no result or source application file changed.

- Read the supplied six-page CCP description and the relevant document structures in the supplied ISO/IEC/IEEE 29119-3:2013 PDF. Expanded the existing Test Completion Report with a Task 4 evidence-based quality judgement and clearly labelled requirement-to-execution indicator; no missing result was inferred.
- The initial Word compilation copied full source records and 313 evidence images; that oversized version was superseded by the concise report above. The current [read-only generator](generate_final_report.py) references the authoritative repository records and does not execute tests or fixture operations.
- Updated the root and testing indexes, handoff and progress record so the report and underlying evidence are easy to locate. The root README marks the earlier “104 tests” application claim as historical rather than current CSC-422 evidence.

## Evidence publication correction

- Removed the `results/` exclusions from `testing/.gitignore` after the project owner clarified that all screenshots and measured output must be pushed with the testing package. Included 665 existing black-box, white-box and non-functional evidence files, including real UI screenshots and raw coverage/measurement output. No test was rerun and no verdict changed.
- Reviewed the evidence files before staging: all 315 JSON files parsed; detected credential/token fields were redacted values or Boolean state flags. Kept `testing/.local/`, runtime credentials, MongoDB files, caches and bytecode ignored. Updated the current handoff, execution log, package indexes and completion report so their Git evidence claims match the repository.
- Added a root `.gitignore` exception for future white-box `results/**/coverage/` and `.lcov` evidence while leaving generic application coverage and private `.local/` data ignored.

## Latest documentation handoff

- Created [COMPLETE_PROJECT_HANDOFF.md](COMPLETE_PROJECT_HANDOFF.md) as the single A-to-Z reading guide for group report preparation. It reconciles the current 324-case black-box index, 60-vector white-box run, two measured NFR checks, 48 static findings, 20 Open incident IDs, incomplete work, exact artifact locations and ignored local evidence.
- Updated the package index, progress record and roadmap to link the handoff and distinguish historical planning text from current owner-run execution. No application source, approved Test Plan, test result, fixture or raw evidence was changed or executed for this documentation update.

## 26 December 2026

### Phase 0 — Documentation baseline

- Converted the finalized DOCX to [Test-Plan.md](Test-Plan.md). Preserved the front matter, 16 ordered sections, 17 tables, 45 selected functions, requirement references, inclusions and exclusions, acceptance criteria, and schedule.
- Verified all 77 nonempty body paragraphs and 152 table rows, including headers, against the DOCX. Matched the 45 unique function definitions at the SUT revision named in the plan.
- Added the [implementation roadmap](IMPLEMENTATION_ROADMAP.md), [project progress record](PROJECT_PROGRESS.md), this change log, and the [testing package index](README.md).
- Kept the application and existing repository edits untouched. Tests and evidence collection remain unstarted.

### Phase 1 — Static review documentation

- Converted the finalized `DSIMS_Static_Testing_Report.docx` to [Static-Testing-Report.md](static-testing/Static-Testing-Report.md). Preserved all 48 finding IDs, original evidence, review checklist, corrected requirements and constraints, and all 18 JavaScript corrections as fenced snippets.
- Verified 98 nonempty source paragraphs and 203 rows across 35 DOCX tables. Compared the 10 reproduced SRS tables with SRS v2 and checked the 446 numbered source and schema evidence lines against the pinned revision.
- Updated the README, progress record, and roadmap to distinguish completed static identification and correction documentation from pending environment preparation, implementation, and dynamic confirmation.
- Preserved the approved Test Plan and application baseline. No correction was implemented or marked fixed, and no dynamic tests ran.

### Phase 1 — Local environment readiness

- Installed backend and frontend dependencies from their existing lockfiles. Prepared Jest, c8, Requests, Selenium, ChromeDriver, Apache JMeter, and portable Java using local tooling paths.
- Added the [environment and readiness record](environment/Test-Data-and-Readiness.md), reproducible scripts, and sanitized evidence. Ignored local downloads, profiles, data files, and runtime logs.
- Used a dedicated loopback MongoDB replica set on port 27018 to preserve the existing service on 27017. Verified transaction commit and read-back with a disposable synthetic probe.
- Passed ENV-01 through ENV-18, including local HTTP, CORS, and browser-to-API connectivity. Earlier Java and browser launch limitations are recorded in the evidence.
- Preserved the application, approved Test Plan, Static Testing Report, and Azure deployment configuration. Scenario fixtures, formal test design, and formal execution remain pending.

### Phase 2.1 — Synthetic fixture review package

- Added the [fixture index](fixtures/README.md) and [review tables](fixtures/Synthetic-Test-Data.md), plus core database templates, auth scenario methods, black-box request vectors and two mock definitions.
- Added a ten-complaint reporting profile with independently reconciled expected counts and a deterministic 1,000-complaint performance profile.
- Prepared offline generation and guarded seed, verification, reset and clear actions. The pinned Mongoose Campus model uses the actual collection name `campus` even though the fixture filename is `campuses.json`.
- Inspected the definitions offline against schema fields, relationships, history and counts. Database loading, reset and all test execution remain pending.

## 27 December 2026

### Phase 2 — Black-box test design

- Documented 203 black-box cases across six techniques. Added function selection rationale, fixture preconditions, expected outcomes, and requirement-to-case ranges.
- Linked the existing fixture package and recorded the additional isolated state needed for the unassigned Under Review case. No database operation, application execution, or test execution took place.

### Phase 2 — Black-box specification review corrections

- Preserved TC-01–TC-203 and added TC-204–TC-324. Completed the eight escalation rules, SC-09 comment variants, token and feedback timing boundaries, account/admin decisions, and the full direct status matrix. Documented 324 unique planned cases.
- Added requirement and fixture traceability, corrected the foreign-campus filter and intentional submission outcomes, and recorded controlled overlays and Pending expectations.
- No application or database action or test execution took place.

### Phase 2 — Black-box specification finalization and fixture verification

- Recorded the owner's approved FR-F01 inclusive 336-hour feedback window and FR-A08 eight-character student registration minimum in [Requirement Clarifications](black-box-testing/Requirement-Clarifications.md). Updated TC-208 and TC-213–TC-215 from Pending proposed outcomes to defined expected results. Kept TC-170 Pending for its unresolved replay procedure.
- Corrected robustness references to TC-54–TC-60, TC-61–TC-67 and TC-81–TC-87, and corrected nonexistent-department and invalid-status references to TC-105 and TC-107. Clarified TC-283–TC-285 comment variants, TC-286–TC-287 applicant states, and TC-298's `loginUser()` trace. Added `authorizeRoles()` to the remaining-function allocation.
- Added seven-, eight- and nine-character registration input vectors and updated the [synthetic data review](fixtures/Synthetic-Test-Data.md). The [Fixture Verification Report](black-box-testing/Fixture-Verification-Report.md) maps all 324 IDs to definitions, identifies controlled setup, verifies reporting and core relationships statically, and names candidate shared-evidence scenarios.
- Confirmed the 36 direct state pairs, eight escalation combinations and six technique counts by static document checks. No application code or database was changed; no fixture was loaded and no test case was executed.

### Phase 2 — Exact Black-Box input documentation

- Replaced the inputs and setup in all TC-01–TC-324 rows with complete request bodies, literal synthetic email and student-number values, route parameters, computed core/reporting fixture ObjectIds, actor identities, state prerequisites and restoration notes. Used deterministic repeat expressions for long strings and private credential references for values generated only by a future authorized fixture load.
- Replaced generic function preconditions with the precise row-level setup. Used the existing 65-character complaint base description where the older specification used a 60-character nominal string absent from the input catalog. Kept all case IDs, six techniques, requirement traces and expected results. Removed the historical Previous count column.
- Added an unresolved-input register for private passwords and tokens, JWTs, the run-time reference T, disposable and generated IDs, TC-168's browser operation procedure, TC-170's pending API replay identity, and TC-195's source-level last-active-guard isolation limit. Updated the [Fixture Verification Report](black-box-testing/Fixture-Verification-Report.md) with the TC-195 limitation.
- Checked all 324 rows and the fixture generator's deterministic IDs without loading fixtures, accessing MongoDB, starting the application or executing test cases. The synthetic dataset and application source were not changed.

### Phase 2 — Function-wise case table format correction

- Replaced the combined “Exact inputs and setup” cell in all 324 case rows with separate, named input columns for each function. Moved the route and shared setup above the relevant table. Kept Expected Result as the final column and added Valid/Invalid labels to the equivalence-partition expected results without changing their outcome text.
- Made type-sensitive literals explicit: JSON string `"5"` versus numeric `5`, JSON string `"true"` versus Boolean `true`, empty strings, and whitespace-only input. Corrected TC-143's displayed handling event to the actual earlier resolution time, excluding its later same-status edit.
- Verified 52 function-wise tables, all 324 unique IDs, the six technique counts, and unchanged substantive expected results by static document checks. No cases were executed and no application code or synthetic data was changed.

### Phase 2 — White-box structural design

- Added [White-Box Test Design](white-box-testing/White-Box-Test-Design.md) for the two functions fixed by the approved plan: `updateIssueStatus()` and `submitFeedback()`.
- Documented decision nodes, sparse CFG connection matrices, normal-flow cyclomatic complexity, independent-path candidates, existing mock-vector links, compound-condition coverage and exception paths. Kept current source flow distinct from the approved business oracle and justified the unreachable terminal-state guard.
- Updated the package index and progress record. No structural case was executed, no coverage was measured, and no application code or synthetic fixture was changed.
- Clarified the white-box document with definitions for nodes, edges, paths, matrices, and complexity; retained directed CFG diagrams, full square connection matrices with row counts, complete independent-path sequences, separate input-column structural case tables, T/F/short-circuit condition tables, an eight-combination escalation table, and an empty measured-coverage record. Recorded the fixed feedback mock-output mismatch for future preparation.
- Reorganized the white-box design by function. Each function now starts with its exact repository source snippet, followed by its decision logic, CFG, matrix, complexity, independent paths, structural inputs, condition and exception checks, and an unmeasured coverage record. Shared execution rules remain at the end. No application or fixture code was changed and no case was run.
- Added the original repository line number beside every included source-code line in the two white-box function sections. The numbering is presentation only; the JavaScript text after each separator matches the source files.

### Phase 2 — Consolidated design and traceability finalization

- Added [Consolidated Test Specification and Traceability Matrix](specifications/Test-Specification.md), with ordered API, UI and mock procedures, 15 supplemental selected-function observations, eight quality/integrity procedures, allocation of all 45 selected functions, and links for all 35 Test Plan requirement IDs.
- Defined TC-168 as one filled browser form followed by one double-click and a before/after complaint count. Preserved TC-170 as Pending because its same-operation API replay identity is undefined, and retained TC-195's source-level last-active-guard isolation limit.
- Completed the two white-box mock JSON definitions with a matching issue ID, explicit successful handling-event timestamps at 336 hours minus/plus 1 ms and at the cutoff, late edit/close vectors, status-rule vectors, rating/comment boundaries, and all eight escalation input combinations. Specified how the future mock returns feedback fields from the create argument.
- Updated the white-box case tables, fixture index, black-box cross-references, roadmap, package index and progress record. Parsed both JSON files and checked IDs and document links statically. No application source, core database fixture, approved Test Plan, or static report was changed; no test or coverage run occurred.

### Phase 3/4 — Automation code preparation only

- Added an exact-row black-box catalog reader for all 324 case IDs and a guarded, one-case-at-a-time Python Requests/unittest API runner. The runner saves sanitized actual responses and contains Selenium screenshot code for a clearly labelled API evidence rendering. Full Pass remains dependent on the case oracle and before/after state.
- Added real-browser Selenium code for TC-168's single-form double-click and TC-169's two separate submissions, with before/after UI screenshots and issue-ID/count checks. TC-170 remains Pending.
- Added Jest mocks and approved-oracle assertions for the 26 `updateIssueStatus()` and 34 `submitFeedback()` vectors, plus future coverage collection, selected-function count extraction and screenshot code. The source-versus-oracle differences remain expected future test hypotheses.
- Added an empty execution-log CSV template and an automation index. Checked Python/JavaScript/PowerShell syntax and white-box vector/oracle ID completeness statically. No API, browser, Jest, database, fixture or coverage operation was executed; no application code, approved Test Plan or static report changed.

### Script placement and result registers

- Moved the API catalog/runner and TC-168/169 browser script into [black-box-testing](black-box-testing/README.md), alongside the source cases and a blank black-box results register. Future records include technique, function, requirement source, actual evidence, status and failure/block reason.
- Moved Jest, its run wrapper and coverage screenshot helper into [white-box-testing](white-box-testing/README.md). Added blank vector-results and function-coverage registers for actual Pass/Fail reasons and measured statement, branch and decision-outcome coverage.
- Removed the separate automation and execution directories after relocating their useful files. No test or coverage run occurred.

### First owner-run and white-box harness correction

- The project owner verified an isolated core fixture and ran black-box TC-05 and TC-14. Both runners reported Pass and wrote their local evidence and case rows. The assistant did not execute them.
- The owner ran all 60 Jest vectors under `wb-20261227-145152`. Raw output shows 53 passed and 7 failed. WI-02 was a harness preparation error (`omit` nested under `overrides`); six failures are approved-oracle differences already anticipated in the white-box design. No runtime defect is closed or marked fixed.
- Updated the Jest fixture reader to handle nested `omit`. Updated the PowerShell wrapper to create `source-worktree.txt` even when clean, and made the coverage helper label a missing legacy file as unrecorded. Raw coverage and Jest JSON remain in the owner-run directory; selected-function CSV/screenshots await owner postprocessing or rerun. No application source was changed and the assistant ran no tests.

### Owner execution records and final-evidence preparation

- Recorded the corrected owner white-box run `wb-20261227-150039`: 54 Pass, 6 Fail; selected-function coverage is 97.62/95.83/96.43% for `updateIssueStatus()` and 100/100/100% for `submitFeedback()` (statement/branch/decision). The six failed vector IDs and raw evidence remain in the white-box result register and run folder.
- Recorded owner-run black-box cases through `bb-20261227-151652`: 22 of 324 executed, 21 Pass and TC-27 Fail. The owner cleared the already-used core synthetic fixture and seeded/verified the reporting fixture at the same reference time. Core baseline `verify` had first refused because login updated `students.last_login`; the guarded clear and reporting seed then succeeded. The assistant did not operate the database or run cases.
- Reviewed the saved TC-27 API response against corrected SR-11: the unauthorized Campus B filter returned HTTP 200 and Campus A counts, with no observed Campus B counts. Added [INC-001](incidents/INC-001-TC-27.md) and narrowed the future runner reason for this specific case. Preserved the original CSV row and evidence; no retest, application correction or closure was made.
- Updated the testing indexes and progress record for the owner's request to produce one final Word report with actual evidence. API evidence renderings are labelled separately from application UI screenshots. The final report itself has not been generated.
- Recorded owner-run `bb-20261227-153830`: TC-06–TC-13 all Pass in the result register, bringing black-box execution to 30 cases (29 Pass, 1 Fail). The owner cleared the reporting fixture, seeded a fresh core fixture and ran these cases; the assistant did not perform the database operations or execute the tests.
- Prepared the TC-19–22 issue-creation oracle without running cases: a read-only observer checks the guarded fixture before/after each request, records created IDs and existing-record changes, and writes an ignored cleanup allowlist when needed. The runner now requires full state evidence for these four verdicts and refuses reused evidence directories before sending a request. No fixture, application source or existing result was changed by this preparation.
- Recorded owner-run `bb-20261227-154836` through TC-21: TC-20 Pass; TC-21 Blocked because the API returned HTTP 500 for invalid priority while the guarded before/after observer found no database change. The approved row does not specify HTTP status. Original run evidence and verdict remain untouched pending response-oracle adjudication.
- Recorded the remaining owner-run cases in `bb-20261227-154836`: TC-22 Pass and TC-19 Pass. TC-19's guarded before/after evidence shows 35 to 36 issues and 8 to 9 notifications, with no pre-existing records changed. Its ignored cleanup allowlist names the exact new IDs; the fixture has not yet been reset. No assistant-run test or database cleanup occurred.
- The owner then reset and verified the core fixture with TC-19's exact-ID allowlist; the verification output again showed 35 issues and 8 notifications. The assistant did not perform the reset.
- Extended the guarded createIssue state oracle to the other single-request createIssue rows for boundary, robustness and worst-case techniques. Added exact-ID cleanup allowlists to the TC-168/169 browser runner so actual UI evidence can be followed by guarded restoration. Static Python/Node syntax checks passed; no new case was executed by the assistant.
- Recorded owner-run `bb-20261227-155727`: TC-61, TC-67 and TC-68 (Boundary Value Analysis) plus TC-101, TC-104 and TC-105 (Robustness Testing) all Pass. The black-box register now has 40 rows across three executed techniques: 38 Pass, 1 Fail, 1 Blocked. The assistant did not execute these cases.
- Recorded owner-run UI attempt `bb-20261227-160023` for TC-168 as Blocked: Selenium timed out on the login page, saved a real login-page screenshot, and the observer saw no issue or notification change. The frontend and backend source defaults use `localhost` for API/CORS, while the first runner used `127.0.0.1` for the page. Changed only the UI runner's default page origin to `http://localhost:5173` and added stage-specific timeout text for a future owner retry. No application code or database state was changed by the assistant.
- Recorded owner retry `bb-20261227-160329` for TC-168 as Blocked: login and form fill succeeded, but submission timed out on the form; saved actual before/final screenshots and state show no created issue or notification. Added a status-only browser observer for `POST /issues` to distinguish request failure from client-side submission in a later owner retry. No test was run by the assistant, and the application source was not changed.
- Prepared guarded before/after state assertions for high-risk rejected status transitions TC-174 and TC-182, linked to the WI-19 and WI-18 white-box differences. The runner checks fixture status/assignee before the request, records issue/history/notification changes and writes an exact-ID cleanup allowlist if needed. Syntax only was checked; no case, fixture reset or application edit was performed by the assistant.
- Recorded owner-run `bb-20261227-161123` TC-174 as Fail: HTTP 200, Submitted to Under Review mutation, one appended history event and one new notification despite specified denial. Verified the private cleanup allowlist's run ID and notification ID against the saved API evidence. Added [INC-002](incidents/INC-002-TC-174.md). The core fixture has not been reset by the assistant.
- Recorded the owner's guarded reset and verification between transition cases, then owner-run `bb-20261227-161335` TC-182 as Fail: HTTP 200, Resolved to In Progress mutation, one appended history event and one new notification despite specified denial. Verified its cleanup run ID and notification ID against evidence. Added [INC-003](incidents/INC-003-TC-182.md). The assistant did not reset the fixture or run the case.
- Prepared local-only QP-NFR01 and QP-NFR03 scripts under [non-functional](non-functional/README.md), with guarded performance-fixture verification, exact expected owner/first-page data, raw timing CSVs, source revision and sanitized summaries. QP-NFR01 uses the approved 5 warm-ups, 30 timed requests, 29th sorted p95 and 1,000 ms threshold; QP-NFR03 releases 20 independent local read sessions together and requires zero server/scope errors. Added an empty non-functional result register and ignored result directory. No script was run or measurement fabricated.
- Recorded owner-run `nfr-20261227-162239` QP-NFR01 as Pass on the 1,000-issue local performance fixture: five warm-ups, 30 measured reads, zero response/body errors, and nearest-rank p95 16.268 ms against the approved 1,000 ms limit. Recomputed the 29th sorted duration from the saved raw CSV read-only; it matches the summary. The assistant did not perform the measurement.
- Recorded owner-run `nfr-20261227-162542` QP-NFR03 as Pass after a guarded performance reset: 20 concurrent local reads, 20 correct scoped bodies, zero server/transport errors, zero scope mismatches and maximum observed duration 377.6 ms. Checked the saved 20-row raw CSV and summary read-only. The assistant did not perform the measurement.
- Prepared `AC-TRACK-01`, a read-only student issue-tracking system/team acceptance observation linked to TC-14/FR-I03, with actual browser list/detail screenshots, API title/status comparison and guarded unchanged-state check. Added its separate result register and P-UI-TRACK traceability without changing the 324 approved TC rows. The assistant performed only static syntax review; no browser scenario was executed.
- Recorded owner-run `ui-20261227-163146` AC-TRACK-01 as Pass: actual own-list/detail browser screenshots, API/UI title and Submitted status agreement for the synthetic I-SUB issue, and unchanged issue/notification state. The assistant inspected the saved record and screenshots read-only; it did not run the browser scenario.
- Recorded owner-run `bb-20261227-163841` TC-102 as Blocked: the local `POST /issues` limiter returned HTTP 429 after earlier same-student requests, with issue and notification records unchanged. Prepared owner-operated guarded positive and negative createIssue batch scripts, limited positive chunks to eight per fresh local backend process, and statically parsed both PowerShell files. No case or reset was executed by the assistant.
- Recorded owner-run createIssue and registration batches through `bb-20261227-172640`. Corrected the offline case parser so leading-zero synthetic contact numbers remain strings; the first TC-01 parser error produced no SUT request or result. Added guarded student before/after evidence and owner-operated registration batch. The owner reran TC-21/TC-102 after clarifying that HTTP 500 on invalid input is Fail, preserving the earlier provisional rows.
- Recorded owner-run administrator creation, email verification and password-recovery batches through `bb-20261227-174704`. Added guarded public account snapshots and complete state oracles, without exposing usable tokens. Logged ten latest black-box Fail verdicts as open INC-001–010; no application logic was changed or retest claimed.
- Built a reproducible 324-row black-box status index from the append-only owner-run register: 105 Pass, 10 Fail, 1 Blocked, 207 Not Executed and 1 Pending. Drafted the evidence-linked Test Completion Report as an incomplete checkpoint. The assistant did not execute any application test, fixture operation or measurement during these updates.
- Prepared guarded own-issue deletion state checks and recorded owner-run `bb-20261227-175729`: TC-200, TC-201 and TC-202 all Pass with fixture restoration. Regenerated the status index and completion report: 108 Pass, 10 Fail, 1 Blocked, 204 Not Executed and 1 Pending. No application test was run by the assistant.
- Recorded the owner's completed `master-20261227-183349` black-box batch without changing earlier verdicts: 216 run rows, 199 Pass, 12 Fail, 1 Blocked, 111 Not Executed and 1 Pending in the latest 324-case index. TC-109 and TC-190 are new Fail verdicts needing incident triage. The 56 feedback cases stopped before requests because the runner compared equivalent millisecond timestamps as different strings; corrected this to compare parsed instants and increased the guarded feedback observer timeout. Removed a false empty-cleanup warning. Prepared guarded before/after oracles and batch selection for student decisions, assignment, admin status, feedback review, super-admin deletion and notification reads. No application test was executed by the assistant; newly prepared cases have no claimed result.
- Reconciled the owner's completed `master-20261227-194420` batch for Task 3: 304 append-only black-box run rows, 300 unique attempted IDs, 259 Pass, 40 Fail, 1 Blocked, 23 Not Executed and 1 Pending. Added the execution/deviation log and mapped every Fail ID to 19 Open black-box incident IDs with reproduction, expected/actual behavior, provisional severity/priority and evidence. Added unit-level INC-020 for WF-17/WF-18 with API confirmation pending; linked the other four white-box failures to existing incidents. Updated progress, package index and completion checkpoint. No SUT test, fixture operation, application correction, confirmation retest or post-fix regression was performed during this documentation work.
