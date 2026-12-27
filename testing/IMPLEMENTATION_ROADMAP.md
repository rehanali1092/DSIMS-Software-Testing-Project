# DSIMS CSC-422 Implementation Roadmap

Rehan Ali and Muhammad Yasir · Namal University, Mianwali  
Submission deadline: 27 December 2026, before 6:00 p.m. Pakistan time

The [finalized Test Plan](Test-Plan.md) controls scope, the 45 selected functions, expected behavior, acceptance criteria, and the SUT revision `5a7bed38b15f005bcc971c1848d5f8ddbd7f8448`. Use the SRS, project report, CCP handout, supplied 2013 edition of ISO/IEC/IEEE 29119-3, and course slides as supporting references. Keep implementation differences visible in the evidence and incident records. Cases with an unresolved expectation remain **Pending** until the expectation is settled.

Effort is in combined person-hours. The allocations retain the plan's 35.5-hour total and schedule blocks. Phase 0 belongs to the first block. The split of the 27 December measurement and retest block into four hours plus one hour is a planning estimate. The owners follow the Test Plan's role assignments and share evidence review. Completion criteria describe future gates.

**Current status:** Read the [complete project handoff](COMPLETE_PROJECT_HANDOFF.md) and [progress record](PROJECT_PROGRESS.md) for actual owner-run outcomes. The phase descriptions and effort estimates below are the original planning baseline; they are not an assertion that execution is still unstarted. At the latest checkpoint, 300/324 black-box IDs have been attempted, 60 white-box vectors and two bounded non-functional checks have been run, and post-fix retesting remains unstarted.

## 0. Establish the documentation baseline

| Item | Detail |
| --- | --- |
| Objective and tasks | Locate and read the final plan. Convert and verify the complete DOCX. Record document paths, SUT revision, project phases, and current status. |
| Techniques and tools | Document comparison and traceability review using Python ZIP/XML parsing, Markdown, and Git. |
| Targets and dependencies | Plan sections 1–16 and the Section 3 function inventory. Requires the finalized DOCX, reference documents, and local access to the SUT revision. |
| Deliverables and completion | Test Plan, roadmap, progress record, change log, and package README. Conversion verified against the DOCX and function names located at the planned source revision. |
| Effort and owner | Part of the 26 December first block. Rehan Ali leads with both members reviewing. |

## 1. Review work products and prepare the environment

**Status:** Complete. The [Static Testing Report](static-testing/Static-Testing-Report.md) records 48 findings and their correction definitions. The [local readiness record](environment/Test-Data-and-Readiness.md) shows 18 passed checks. Correction implementation and dynamic confirmation remain pending.

| Item | Detail |
| --- | --- |
| Objective and tasks | Start the static review and environment preparation in parallel. Review requirements, design, schema, frontend workflows, controllers, and middleware. Record discrepancies with source or requirement references. Establish a dedicated MongoDB target and document tool versions, fixture requirements, reset controls, and smoke entry criteria. |
| Techniques and tools | Static checklist for completeness, consistency, correctness, clarity, and traceability. Git, VS Code, Node.js/npm, MongoDB/mongosh, and a compatible browser. |
| Targets and dependencies | All Section 3 feature groups. Prioritize auth and role middleware, issue and feedback controllers and schemas, administrator actions, report scope, and notification ownership. Requires Phase 0, lockfiles, local tooling, and a disposable database. |
| Deliverables and completion | The [Static Testing Report](static-testing/Static-Testing-Report.md), [Test Data and Readiness record](environment/Test-Data-and-Readiness.md), and environment evidence are complete. Local target isolation and tool readiness were verified. |
| Effort and owner | 4 person-hours across Phases 0–1, 26 December first 2 hours. Muhammad Yasir leads static review and environment setup. Rehan Ali cross-checks requirements. |

## 2. Design traceable cases, structural paths, and fixtures

**Status:** The design baseline is assembled in the [consolidated Test Specification and RTM](specifications/Test-Specification.md), [324-case black-box specification](black-box-testing/Black-Box-Test-Cases.md), and [two-function white-box design](white-box-testing/White-Box-Test-Design.md). All 35 Test Plan Section 4 IDs have planned links and all 45 selected functions have an allocation. TC-170 remains Pending for an undefined API replay identity; TC-195 cannot isolate the last-active guard in the pinned route. Database profiles were later loaded/reset and tests were executed; see the current handoff and result registers.

| Item | Detail |
| --- | --- |
| Objective and tasks | Build a single specification with conditions, cases, ordered procedures, inputs, expected results, and an RTM. Define synthetic fixtures and isolated reset steps. Draw CFGs and connection matrices, calculate complexity, and select independent paths. Specify compound-condition coverage and identify infeasible paths. |
| Techniques and tools | Equivalence partitioning, boundary value checking, robustness and worst-case selection, state-transition tables, decision tables, and structural analysis. Markdown, diagram tooling as needed, MongoDB/mongosh, and the existing Node.js toolchain. |
| Targets and dependencies | Map all Section 3 groups and Section 4 rules, including password recovery and administrator creation. Structural targets are `updateIssueStatus` and `submitFeedback`. Requires Phase 0, applicable findings and environment details from Phase 1, and traceable expected outcomes. |
| Deliverables and completion | `specifications/Test-Specification.md` with linked cases and RTM, coverage design, fixture definitions, and updated readiness record. Every in-scope requirement maps to a planned case. Both CFGs, complexity calculations, and feasible independent paths are reviewable. |
| Effort and owner | 6 person-hours, 26 December next 3 hours. Rehan Ali owns black-box design and traceability. Muhammad Yasir owns fixtures and white-box design. |

## 3. Run smoke, unit, structural, and initial API tests

**Current status:** The [black-box folder](black-box-testing/README.md) contains API scripts and actual result registers; the [white-box folder](white-box-testing/README.md) contains Jest assertions and measured coverage. The latest white-box run has 60 vectors (54 Pass, 6 Fail); black-box results are summarized in the current handoff. This phase's original objective and completion criteria remain below.

| Item | Detail |
| --- | --- |
| Objective and tasks | Verify the actual local target and run smoke checks before suites. Exercise real controller functions with controlled dependencies and record statement and branch coverage for both structural targets. Begin P1 API and database checks. |
| Techniques and tools | Unit fixtures, parameterized assertions, mocks, branch and path testing, API integration, and before/after data checks. A compatible JavaScript runner and coverage tool, Python Requests or Postman, and mongosh. |
| Targets and dependencies | `updateIssueStatus`, `submitFeedback`, and first P1 access, intake, and persistence paths. Requires Phase 2 cases, installed dependencies, an isolated local target, synthetic accounts, and the plan's smoke entry checks. |
| Deliverables and completion | Execution log, automation, initial API evidence, coverage output for both modules, and linked incident records. Log actual outcomes with revision and case IDs. Justify uncovered or infeasible branches and blocked cases. |
| Effort and owner | 6 person-hours, 26 December next 3 hours. Muhammad Yasir owns unit execution and coverage. Rehan Ali owns initial API execution. |

## 4. Run prioritized API, browser, system integration, and acceptance scenarios

**Current status:** The owner ran a local API suite and a real-browser tracking observation. TC-168 browser double-click is Blocked after inconclusive timeouts; TC-169 remains Not Executed; TC-170 remains Pending. Full system and representative-user acceptance work remains incomplete. See the current handoff and [execution log](execution/Execution-Log.md).

| Item | Detail |
| --- | --- |
| Objective and tasks | Continue P1 API scenarios, then eligible P2 cases. Verify browser and service interactions from registration and local verification through submission, handling, notifications, reporting, and feedback. Record acceptance observations and label any team walkthrough. |
| Techniques and tools | Integration and system integration, Selenium system tests with explicit waits and assertions, and requirement-based acceptance checks. Python Requests or Postman, Selenium WebDriver, browser, and mongosh. |
| Targets and dependencies | Remaining Section 3 groups, including recovery and administrator creation, own versus foreign issue and notification actions, feedback privacy, and report counts. Requires Phase 3 smoke readiness, repeatable fixtures, and the relevant agreed cases. |
| Deliverables and completion | Updated execution log, automation, sanitized request/response records and screenshots, known-count comparisons, and acceptance notes. Execute eligible P1 cases and assign supported final statuses or explain outstanding cases. |
| Effort and owner | 8 person-hours, 27 December 08:00–12:00 PKT. Rehan Ali leads API and Selenium. Muhammad Yasir supports fixture resets, integrity checks, and incidents. |

## 5. Measure non-functional quality

| Item | Detail |
| --- | --- |
| Objective and tasks | Measure first-page performance, authorization security, concurrent reads and writes, restart recovery, and representative usability when participants are available. Capture the plan's bounded local smoke, load, stress, spike, and short endurance workloads. Record sample sizes, limits, stop conditions, and raw observations. |
| Techniques and tools | Percentile measurement, role/action/ownership validation, coordinated local concurrency, before/after persistence comparisons, and timed task observation. k6, JMeter, or a documented HTTP client, plus mongosh and host metrics. |
| Targets and dependencies | NFR-01–05, DR-02, FR-I05, FR-L05, and FR-F05. Exercise student listing, selected protected operations, submissions, assignments, feedback, and persisted history. Requires known fixtures, a separate 1,000-complaint dataset, an isolated restart target, recorded run conditions, and agreed operation identity for replay scenarios. |
| Deliverables and completion | Raw timings, evidence references, authorization and persistence observations, and results against Section 6 criteria. For representative usability, apply the plan's Not Executed rule if participants are unavailable and label any team walkthrough separately. Record additional workloads as characterization wherever the plan specifies no pass/fail threshold. |
| Effort and owner | 4 person-hours within 27 December 12:00–14:30 PKT. Rehan Ali leads measurements. Muhammad Yasir supports concurrency, recovery, and database evidence. |

## 6. Triage incidents and run confirmation and regression

| Item | Detail |
| --- | --- |
| Objective and tasks | Triage incidents throughout execution. Within this block, reproduce remaining priority findings where authorized, record severity and priority, retest available fixes, and run related regression cases. |
| Techniques and tools | Incident review, confirmation and regression testing. Defect tracker, original reproducer or procedure, applicable API/unit/browser tools, and versioned evidence. |
| Targets and dependencies | Impacted Section 3 functions and adjacent high-risk workflows. Requires original evidence, expected outcome, a recorded revision, and an available fix for confirmation testing. |
| Deliverables and completion | `incidents/` index and tracker links/exports, original outcome, and linked retest and regression entries where applicable. Record open issues and unavailable fixes. |
| Effort and owner | 1 person-hour within 27 December 12:00–14:30 PKT, with triage also occurring during earlier execution. Muhammad Yasir owns incident tracking. Both members run assigned retests. |

## 7. Evaluate SUT quality and finalize test documentation

| Item | Detail |
| --- | --- |
| Objective and tasks | Reconcile the RTM, outcomes, coverage, incidents, non-functional measurements, deviations, and residual risks. Evaluate functional and non-functional quality and write the completion report. |
| Techniques and tools | Requirements coverage, execution progress, pass rate, structural coverage, and severity/status analysis using the Test Plan's formulas. Markdown, execution CSV, evidence, coverage outputs, and defect tracker. |
| Targets and dependencies | All planned requirements, both structural functions, and the selected non-functional characteristics. Requires final execution records or explicitly documented gaps from Phases 3–6. |
| Deliverables and completion | `Test-Completion-Report.md` and reconciled references. Every planned case has a final status or an explained gap. Metrics use consistent denominators and missing values are labeled under the plan's rules. |
| Effort and owner | 5 person-hours, 27 December 14:30–17:00 PKT. Rehan Ali leads reporting. Muhammad Yasir verifies coverage, data integrity evidence, and incidents. |

## 8. Review the package and prepare submission

| Item | Detail |
| --- | --- |
| Objective and tasks | Check document versions, links, readability, source and setup references, evidence sanitization, repository navigation, and submission materials. |
| Techniques and tools | Rubric walkthrough, traceability spot checks, Git, Markdown, and QOBE. |
| Targets and dependencies | All five CCP tasks and their artifacts. Requires the completion report and an accessible package. Repository publication and submission require explicit authorization. |
| Deliverables and completion | Review-ready package with README navigation, source/reference, test documentation, sanitized evidence, and incident links. Resolve or disclose package gaps and preserve the submission buffer. |
| Effort and owner | 1.5 person-hours, 27 December 17:00–17:45 PKT. Both members review. A designated team member handles submission before 18:00 PKT. |

## Rubric coverage

| CCP task | Roadmap phases |
| --- | --- |
| 1. Test Planning | 0–2 |
| 2. Software Testing | 1–5 |
| 3. Test Execution and Defect Management | 3–6 |
| 4. SUT Quality Evaluation | 5 and 7 |
| 5. Test Documentation | 0–8 |
