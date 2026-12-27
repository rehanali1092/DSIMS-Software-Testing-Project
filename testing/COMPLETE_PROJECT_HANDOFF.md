# DSIMS CSC-422: Complete Project Handoff and Evidence Map

**Checkpoint:** 27 December 2026, after the owner-run `master-20261227-194420` batch.  
**Project:** Distributed Student Issue Management System (DSIMS), Namal University CSC-422.  
**Group:** Rehan Ali and Muhammad Yasir. This file records project work and evidence; it does not claim which person performed an activity unless an execution record identifies them.  
**Current state:** Documentation and test design are complete; substantial local execution and incident documentation are complete; the approved Test Plan exit criteria are **not met**. No application correction or post-fix regression is recorded.

This is the single reading guide for a teammate preparing the report. The linked records hold full case inputs, raw observations, screenshots, and exact steps. **The latest result registers and this handoff supersede historical “not started” text left in design-time notes.** Do not interpret a planned case as an executed case.

The previously uploaded Word report was removed from the repository at the project owner's request. The approved plan, consolidated specification, environment record, execution log, incident records and completion report remain in their linked Markdown/CSV files. The optional [read-only generator](generate_final_report.py) remains available locally; it does not run tests. The full screenshot set stays in the linked `results/` folders.

## 1. What was tested and what controls expected behavior

DSIMS has a React frontend, Express/Node backend, and MongoDB database. Backend work is under `backend/controllers/`, `backend/routes/`, `backend/middleware/`, and `backend/models/`; the frontend uses `frontend/src/pages/`, `components/`, `context/`, `services/`, and related folders. The [approved Test Plan](Test-Plan.md) has 16 sections, 45 selected functions, included/excluded features, levels, quality criteria, entry/exit rules, and schedule. Its source is `DSIMS_Integrated_Test_Plan_v2 (2).docx` in the project owner's Downloads folder. [The consolidated Test Specification](specifications/Test-Specification.md) maps all 35 Test Plan requirement IDs and 45 selected functions to planned procedures/cases. The [roadmap](IMPLEMENTATION_ROADMAP.md) records planned phases; [progress](PROJECT_PROGRESS.md), [change log](CHANGE_LOG.md), and this file record actual status.

Supporting basis: `DSIMS_CSC422_SRS_v2.docx`, `Project_Report.docx`, `Project CSC-422 CCP Description.pdf`, `ISO-IEC-IEEE-29119-3.pdf`, and supplied course slides in local `../basis/`. That basis directory is Git ignored. The original SRS v1.2 and historical Postman export were not located. Do not imply those absent versions were reviewed. [Requirement Clarifications](black-box-testing/Requirement-Clarifications.md) record two approved oracles: feedback eligibility ends **inclusively** at 336 hours after the latest successful handling event, unaffected by later edit/close; student registration password minimum is eight characters. TC-170 still has no approved same-operation API replay identity and remains Pending.

The plan's approved application revision is `5a7bed38b15f005bcc971c1848d5f8ddbd7f8448`. Owner-run result records identify tested revision `22bb9da6d4b90c398989d33385b854019c8e219e` on `main`; documentation records report no tracked backend/frontend difference between these revisions. These revision labels must stay distinct in the final report. The earlier generic `automation/` paths in the approved plan were superseded by the owner's folder organization: scripts and results live inside each testing technique folder. The approved plan itself was not edited to disguise this change.

## 2. Work completed in order

| Stage | What was done and why | Where to read the detail | Current status |
| --- | --- | --- | --- |
| 0. Baseline | Converted and checked the finalized DOCX Test Plan; set the 45-function and 35-requirement scope. | [Test Plan](Test-Plan.md), [change log](CHANGE_LOG.md) | Complete. |
| 1. Static review | Reviewed requirements, design, source and schema without application execution; preserved findings and proposed corrections. | [Static Testing Report](static-testing/Static-Testing-Report.md) | 48 findings identified and correction text documented; no correction implemented or closed. |
| 1. Environment | Prepared isolated local MongoDB replica set, backend/frontend/tooling; recorded 18 readiness checks. | [Readiness record](environment/Test-Data-and-Readiness.md), [environment evidence](evidence/environment/05-readiness-final.txt) | Historical readiness check complete; recheck before any later execution. |
| 2. Data and design | Designed guarded synthetic core/reporting/performance fixtures, 324 black-box cases, two white-box CFG/path sets, and RTM. | [Fixtures](fixtures/README.md), [black-box cases](black-box-testing/Black-Box-Test-Cases.md), [white-box design](white-box-testing/White-Box-Test-Design.md), [RTM](specifications/Test-Specification.md) | Design complete with documented limitations. |
| 3–4. Functional and structural execution | Project owner ran local API/browser and Jest cases; latest statuses were reconciled from run registers. | [Execution log](execution/Execution-Log.md), [black-box status](black-box-testing/Black-Box-Case-Status.csv), [white-box results](white-box-testing/White-Box-Test-Results.csv) | Partial against full plan; exact counts below. |
| 5. Non-functional | Measured one local read response criterion and one concurrent scoped-read criterion. | [NFR results](non-functional/NFR-Results.csv) | Two specific checks Pass; other planned checks unmeasured. |
| 6. Incidents | Grouped observed failures by issue and recorded steps, expected/actual, provisional severity/priority, evidence and Open status. | [Incidents](incidents/INC-001-TC-27.md), [execution log](execution/Execution-Log.md) | 19 black-box incident IDs plus one unit observation Open; no post-fix retest. |
| 7–8. Evaluation and package | Reconciled a checkpoint completion report and documented deviations. | [Test Completion Report](Test-Completion-Report.md) | Report is a checkpoint, not final acceptance; package review/submission outstanding. |

## 3. Static review findings: 48 separate findings

| Work product | IDs | Count | Main subjects |
| --- | --- | ---: | --- |
| Requirements | SR-01–SR-14 | 14 | Registration/verification/recovery, complaint input and operation identity, lifecycle/deletion/editing, feedback and review, management scope, NFR and data rules. |
| Design | DE-01–DE-08 | 8 | Role and transition matrix, deletion rights/audit, report scope, middleware and throttling, verification URL, escalation recipients. |
| Source | SC-01–SC-18 | 18 | Session/account eligibility, reset, student approvals, submission identity, transitions/assignment/reopen, validation, feedback window/comment/escalation/review, admin references, atomic updates/deletion. |
| Schema | DB-01–DB-08 | 8 | History actor reference, integer semester/rating, admin department scope, submission identity, deletion audit, office uniqueness and stored enum values. |
| **Total** | | **48** | Full original evidence, corrected text, 18 proposed JavaScript snippets, schema definitions and checklist are in the [authoritative static report](static-testing/Static-Testing-Report.md). |

**Status distinction:** finding identification = complete; proposed correction documentation = complete; correction implementation = not started; dynamic confirmation of those corrections = not started. The 48 static observations are not 48 dynamically confirmed defects. Where later API/unit cases show related behavior, cite both the static finding and the separate execution evidence. Do not paste a proposed correction as if it were deployed code.

## 4. Environment, fixtures and safe evidence boundary

All recorded dynamic testing used **local loopback services**, not Azure: backend `127.0.0.1:5000`, frontend `127.0.0.1:5173`, and disposable MongoDB `dsims_csc422_test` on `127.0.0.1:27018` with replica set `dsims-csc422-local`. Scripts and setup are in [environment](environment/Test-Data-and-Readiness.md) and [fixtures](fixtures/README.md). Runtime credentials, JWTs and generated reset values stay under ignored `testing/.local/`; never include them in Git or the final report. Some verification output changed after login because the application writes `students.last_login`; that was fixture drift from a test side effect, not a reason to claim the whole database was corrupt. The guarded clear/seed/verify workflow restored known profiles before later cases.

| Profile | Synthetic record counts | Use |
| --- | --- | --- |
| Core | 2 campuses, 4 departments, 15 students, 11 admins, 35 issues, 4 feedback, 8 notifications | Most API and state cases. |
| Reporting | Same campus/department/student/admin counts; 10 issues, 0 feedback, 0 notifications | Known report totals and management scope. |
| Performance | Same account counts; 1,000 issues, 0 feedback, 0 notifications | Local bounded read measurements only. |

The checked-in [fixture definitions](fixtures/Synthetic-Test-Data.md) and generator are synthetic. Profile changes were guarded and recorded; previous failures of fixture verification and their recovery should be described as execution/setup history, not rewritten as clean first attempts. The final report may cite the [readiness DOCX](environment/DSIMS-Phase-1-Readiness-Results.docx), but must use actual evidence and current statuses.

## 5. Black-box design and current execution

The [case specification](black-box-testing/Black-Box-Test-Cases.md) contains **324 IDs**, function-specific tables with separate exact-input columns and expected results. The six methods, requirements and fixture mapping are in that file and the [fixture verification report](black-box-testing/Fixture-Verification-Report.md). The API/browser automation, guarded observers, batch scripts, append-only [result register](black-box-testing/Black-Box-Test-Results.csv) and [latest 324-ID status index](black-box-testing/Black-Box-Case-Status.csv) are in `black-box-testing/`. The scripts do not turn HTTP success alone into a Pass; the recorded oracle also checks response and state where specified.

| Technique | Designed | Pass | Fail | Blocked | Not Executed | Pending |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Equivalence Partitioning | 53 | 46 | 5 | 0 | 2 | 0 |
| Boundary Value Analysis | 57 | 45 | 3 | 0 | 9 | 0 |
| Robustness Testing | 25 | 22 | 3 | 0 | 0 | 0 |
| Worst-Case Testing | 70 | 60 | 10 | 0 | 0 | 0 |
| Decision Table Testing | 57 | 32 | 15 | 1 | 8 | 1 |
| State Transition Testing | 62 | 54 | 4 | 0 | 4 | 0 |
| **Total** | **324** | **259** | **40** | **1** | **23** | **1** |

The append-only register has **304 run rows for 300 distinct attempted IDs**, including retries and verdict clarifications. The latest status per ID is authoritative; 300/324 = **92.6% attempted**. A case rerun without an application correction is **not** a post-fix retest. The 40 Fail IDs map to 19 Open black-box incidents below, not 40 distinct product defects. All these results are from synthetic local API/browser execution, not the public deployment.

**Incomplete case IDs and reasons:** TC-47–48 and TC-297–298 require controlled expired/logged-out or pre-suspension JWT state; TC-91–93 and TC-161–164 require fresh reset tokens and controlled consume/reuse state; TC-141–143 and TC-207–209 need an exact 336-hour clock/handling-event setup; TC-204–206 need an exact reset-token lifetime clock; TC-169 needs two intentional UI submissions; TC-177 needs a controlled missing issue ID; TC-195 cannot isolate the last-active-super-admin guard from an earlier self-target guard in this route. Those **23** remain Not Executed by owner decision. TC-168 is **Blocked** after two inconclusive double-click browser timeouts. TC-170 is **Pending** because the replay operation identity and API procedure are undefined. Neither Blocked nor Pending is Pass or Fail. Details are in [deviations DEV-01–03](execution/Execution-Log.md).

Supplemental **AC-TRACK-01 Pass** is in [System-Acceptance-Results.csv](black-box-testing/System-Acceptance-Results.csv): a synthetic student's own issue title/status matched between actual browser list/detail UI and authorized API, with unchanged database state. This is one team-run tracking observation, outside the 324-case count. It does **not** demonstrate representative-user usability or complete end-to-end acceptance.

## 6. White-box design, execution and coverage

The two selected decision-heavy functions are `updateIssueStatus()` in `backend/controllers/issues.controller.js` and `submitFeedback()` in `backend/controllers/feedback.controller.js`. Their full numbered code excerpts, control-flow graphs, connection matrices, complexity calculations, independent paths and test vectors are in [White-Box-Test-Design.md](white-box-testing/White-Box-Test-Design.md). The former governs lifecycle and authorization; the latter governs feedback eligibility, validation and escalation. The design records normal-flow cyclomatic complexity **15** and **14**, respectively, and flags one theoretical issue path as infeasible. These are design calculations, separate from measured coverage.

Latest owner Jest/mock run `wb-20261227-150039`: **60 vectors, 54 Pass, 6 Fail**. Failing vectors: **WI-18, WI-19, WF-05A, WF-05B, WF-17, WF-18**. WI-18/WI-19 correspond to lifecycle API incidents INC-003/INC-002; WF-05A/B support optional-comment INC-014; WF-17/18 are **unit-level** feedback-window observations in INC-020 and await API/database confirmation. An earlier run had a WI-02 harness problem; the corrected harness run is the latest, while the earlier record remains historical. See [results](white-box-testing/White-Box-Test-Results.csv) and [coverage](white-box-testing/White-Box-Coverage.csv).

| Selected function | Statements | Branches | Decision outcomes |
| --- | --- | --- | --- |
| `updateIssueStatus()` | 41/42 = **97.62%** | 46/48 = **95.83%** | 27/28 = **96.43%** |
| `submitFeedback()` | 42/42 = **100%** | 42/42 = **100%** | 26/26 = **100%** |

These are **only selected-function Jest/mock measurements**. They do not mean overall backend/frontend coverage or prove database integration. Raw Jest output and coverage files are included under `white-box-testing/results/wb-20261227-150039/`.

## 7. Testing levels and measured non-functional results

| Level / characteristic | Actual evidence | Limit |
| --- | --- | --- |
| Unit/structural | 60 mocked white-box controller vectors and selected-function coverage above. | External DB/service behavior is mocked. |
| Integration/API | 300 distinct black-box IDs attempted against local Express/MongoDB with guarded fixture and state observation. | 23 IDs unexecuted; one blocked, one pending. |
| System/browser | TC-168 attempted but Blocked; AC-TRACK-01 real browser tracking Pass. | Full registration-to-resolution/feedback UI journey not completed. |
| Acceptance/usability | AC-TRACK-01 is a team tracking observation. | No representative-user usability measurement or broad acceptance sign-off. |
| Local QP-NFR01 read response | **Pass**: 1,000-issue profile; five warmups, 30 measured reads, zero errors, nearest-rank p95 **16.268 ms** versus **1,000 ms** limit. [Register](non-functional/NFR-Results.csv), local `non-functional/results/nfr-20261227-162239/`. | Bounded local read, not Azure or general load capacity. |
| Local QP-NFR03 concurrent scoped reads | **Pass**: 20/20 concurrent reads returned correct HTTP/body and scope; zero transport/server errors; maximum observed **377.6 ms** is diagnostic only. [Register](non-functional/NFR-Results.csv), local `non-functional/results/nfr-20261227-162542/`. | No competing-write result or separate response-time threshold claimed. |

Recovery/restart, representative-user usability, competing writes, broader authorization matrix and other planned stress/load/endurance observations remain unmeasured. Never treat the two measured checks as a whole-system performance or security pass.

## 8. Open incident register and principal findings

All incident records include unique ID, reproduction, approved expected result, actual observation, provisional severity/priority, status and evidence. **All remain Open.** Full detail and case links: [INC-001](incidents/INC-001-TC-27.md), [INC-002](incidents/INC-002-TC-174.md), [INC-003](incidents/INC-003-TC-182.md), [INC-004–010](incidents/INC-004-to-010-Black-Box-Findings.md), [INC-011–019](incidents/INC-011-to-019-Black-Box-Findings.md), [INC-020](incidents/INC-020-Feedback-Window-Unit-Observation.md).

| Incident | Linked failing case(s) | Recorded finding and evidence limit |
| --- | --- | --- |
| INC-001 | TC-27 | Foreign-campus management report filter returned HTTP 200 with **own-campus** counts; expected rejection. **No foreign-campus data leak was observed.** |
| INC-002 | TC-174, WI-19 | Direct Submitted → Under Review succeeded without self-assignment; status, history and notification changed. |
| INC-003 | TC-182, WI-18 | Department admin moved Resolved → In Progress; history and notification changed despite prohibited transition. |
| INC-004 | TC-21 | Invalid priority produced HTTP 500 rather than controlled 4xx; no database change. |
| INC-005 | TC-102 | Numeric title produced HTTP 500 rather than controlled 4xx; no database change. |
| INC-006 | TC-60 | Semester 13 produced HTTP 500 rather than controlled 4xx. |
| INC-007 | TC-98 | Fractional semester 1.5 accepted with HTTP 201. |
| INC-008 | TC-39 | Cross-campus department/admin pairing was created with HTTP 201 and a notice. |
| INC-009 | TC-51 | Pending student received reset token; token state changed. |
| INC-010 | TC-52 | Inactive admin received reset token; token state changed. |
| INC-011 | TC-109 | Numeric resolution summary produced HTTP 500 rather than controlled rejection. |
| INC-012 | TC-190 | Third actual reopen was rejected after an unrelated history note containing “reopened” was counted. |
| INC-013 | TC-82, 83, 131–133, 135, 225–234, 280–282 | 19 feedback cases created records but escalation-notice recipient did not match actual super-admin account. Same observed issue, not 19 separate incidents. |
| INC-014 | TC-283–285, WF-05A/B | Flagged feedback with omitted/empty/29-character optional comment was rejected contrary to clarified oracle. |
| INC-015 | TC-147 | Non-escalated feedback review was accepted. |
| INC-016 | TC-153, 167 | Management role performed departmental student approval/rejection. |
| INC-017 | TC-286 | Rejection of an unverified student was accepted. |
| INC-018 | TC-287 | Rejection of an already-active student was accepted. |
| INC-019 | TC-173 | Existing issue assignee was replaced. |
| INC-020 | WF-17/18 only | Unit mock indicates later edit/close can restart feedback-window timing through `updatedAt`; **API/database confirmation is pending**. This is separate from the 19 black-box incidents. |

The **40 black-box Fail IDs** above are grouped by behavior. Provisional triage does not mean the application was patched. No approved source fix, confirmation retest, or post-fix regression run exists; original runner retries are not those activities. Static findings remain separate from dynamic incident IDs.

## 9. Evidence and GitHub packaging rules

| Artifact type | Location | Expected in a normal `git add testing`? |
| --- | --- | --- |
| Plans, specs, static report, roadmap, progress, completion report, scripts, fixture definitions and CSV indexes | `testing/` paths linked above | **Yes**; committed in the testing repository. |
| Sanitized Phase 1 readiness text and any checked-in environment proof | `testing/evidence/environment/`, `testing/environment/` | **Yes**, inspect before staging. |
| Black-box per-case JSON and API-rendered PNG | `testing/black-box-testing/results/<run-id>/<case-id>/` | **Yes**. The PNG shows API data and must not be labelled a real application screenshot. |
| Actual AC-TRACK-01 browser screenshots and TC-168 attempt screenshots | `testing/black-box-testing/results/ui-20261227-163146/AC-TRACK-01/` and TC-168 run folders | **Yes**. Actual UI images are identified by run/case. |
| Raw Jest output/coverage and raw NFR measurements | `testing/white-box-testing/results/`, `testing/non-functional/results/` | **Yes**. These support the summary CSVs and measured claims. |
| Runtime DB, credentials, tokens and local tools | `testing/.local/` | **No**; must remain private. |
| Source DOCX/PDF references | local `../basis/` and owner Downloads | **No**; provide separately if the teammate needs primary documents. |

**Critical handoff point:** The repository includes this guide, specifications, incident narratives, result CSVs, per-case API records, actual UI screenshots, rendered API PNGs and raw coverage/performance proof. The 665 evidence files were reviewed for exposed credentials before inclusion; credential/token fields in parsed JSON were redacted or Boolean state flags. Do not copy `testing/.local/`, private credentials, access tokens or real student data into Git or the final Word report. Do not invent or recreate screenshots.

## 10. What remains and how to write the final report honestly

1. **Report the current checkpoint accurately.** Use 324 designed, 259 Pass, 40 Fail, 1 Blocked, 23 Not Executed, 1 Pending; 300 unique attempted IDs and 304 run rows. Use 60 white-box vectors with 54/6 and the per-function coverage above. Keep AC-TRACK-01 and the two NFR checks outside the 324 black-box count.
2. **Attach actual evidence.** For each important claim, cite case ID, run ID, tested revision, fixture profile/reference, expected/actual, and the corresponding sanitized JSON, actual UI screenshot or raw coverage/measurement file. Distinguish rendered API evidence from browser UI. Link failures to their incident IDs.
3. **Explain deviations and scope limits.** Cite [DEV-01–07](execution/Execution-Log.md): unresolved cases, blocked UI, pending replay policy, partial browser/acceptance and NFR work, and no implementation/retest. Do not convert any missing observation into Pass or Fail.
4. **Keep defect states accurate.** 48 static findings have proposed corrections; 19 API incident groups and one unit observation are Open. No correction was implemented, and confirmation/regression are Not Executed. A future fix needs its own source revision and before/after evidence.
5. **Assess against the approved exit criteria.** The [completion checkpoint](Test-Completion-Report.md) states that full plan exit criteria are not met. A final report can assess partial quality and residual risk; it must not claim full acceptance, whole-system coverage, representative usability, or Azure performance.
6. **Prepare the Word report separately.** Use the committed evidence paths and keep results tied to their case/run IDs. The remaining private `testing/.local/` data is not report evidence and stays outside Git.

**Reading order for the report writer:** this file → [approved plan](Test-Plan.md) → [static report](static-testing/Static-Testing-Report.md) → [Test Specification/RTM](specifications/Test-Specification.md) and [black-box cases](black-box-testing/Black-Box-Test-Cases.md) → [white-box design](white-box-testing/White-Box-Test-Design.md) → [execution log](execution/Execution-Log.md), [status CSV](black-box-testing/Black-Box-Case-Status.csv), [coverage CSV](white-box-testing/White-Box-Coverage.csv), [NFR CSV](non-functional/NFR-Results.csv) → [incidents](incidents/INC-001-TC-27.md) → [completion report](Test-Completion-Report.md) → linked raw evidence in the three `results/` folders.
