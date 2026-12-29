# DSIMS CSC-422 Testing Package

Rehan Ali and Muhammad Yasir · Namal University, Mianwali  
Submission deadline: 27 December 2026, before 6:00 p.m. Pakistan time

This directory holds the shared testing work. **Start with the [complete project handoff](COMPLETE_PROJECT_HANDOFF.md)** for the current A-to-Z status, findings, evidence map and remaining work. The [finalized Test Plan](Test-Plan.md) controls the testing basis, scope, 45 selected functions and expected results. Use the [roadmap](IMPLEMENTATION_ROADMAP.md), [progress record](PROJECT_PROGRESS.md), and [change log](CHANGE_LOG.md) for phase details and history.

## Available documents

| Artifact | Location |
| --- | --- |
| Optional read-only Word report generator; no generated DOCX is stored in this repository | [generate_final_report.py](generate_final_report.py) |
| One-file current handoff, findings and Git/evidence map | [COMPLETE_PROJECT_HANDOFF.md](COMPLETE_PROJECT_HANDOFF.md) |
| Project-level Test Plan | [Test-Plan.md](Test-Plan.md) |
| API, integration, system and acceptance case-to-evidence trace | [Test-Level-Traceability.md](specifications/Test-Level-Traceability.md) and [325-row case index](specifications/Test-Level-Case-Index.csv) |
| Completed static review, original evidence, and documented corrections | [Static-Testing-Report.md](static-testing/Static-Testing-Report.md) |
| Local setup, test data status, and 18 verified readiness checks | [Test-Data-and-Readiness.md](environment/Test-Data-and-Readiness.md) |
| Installation and readiness outputs | [Environment evidence](evidence/environment/05-readiness-final.txt) |
| Phase 2.1 synthetic fixtures, request inputs and mock definitions | [Fixture review package](fixtures/README.md) |
| Black-box specification · 324 exact-input case rows, status matrix, requirement traceability and unresolved-input register | [Black-Box Test Cases](black-box-testing/Black-Box-Test-Cases.md) |
| Static case-by-case-range fixture verification and controlled setup | [Fixture Verification Report](black-box-testing/Fixture-Verification-Report.md) |
| Approved FR-F01 and FR-A08 test-oracle clarifications | [Requirement Clarifications](black-box-testing/Requirement-Clarifications.md) |
| White-box CFGs, connection matrices, complexity, independent paths and structural cases | [White-Box Test Design](white-box-testing/White-Box-Test-Design.md) |
| Consolidated cases, ordered procedures, 45-function allocation and 35-requirement RTM | [Test Specification](specifications/Test-Specification.md) |
| Black-box API/browser scripts, owner-run results and local evidence index | [Black-Box Testing](black-box-testing/README.md) |
| Latest verdict or Not Executed/Pending status for all 324 black-box IDs | [Black-Box-Case-Status.csv](black-box-testing/Black-Box-Case-Status.csv) |
| Task 3 execution summary, evidence sources, deviations and retest status | [Execution-Log.md](execution/Execution-Log.md) |
| Prepared system/team acceptance tracking scenario and result register | [System-Acceptance-Results.csv](black-box-testing/System-Acceptance-Results.csv) |
| White-box Jest scripts, owner-run results and measured coverage | [White-Box Testing](white-box-testing/README.md) |
| Prepared local performance and concurrent-read measurements | [Non-Functional Checks](non-functional/README.md) |
| Execution incident and evidence review | [INC-001](incidents/INC-001-TC-27.md) |
| Additional owner-run incident records | [INC-004–010](incidents/INC-004-to-010-Black-Box-Findings.md) |
| Later grouped owner-run incidents | [INC-011–019](incidents/INC-011-to-019-Black-Box-Findings.md) |
| White-box feedback-window observation pending API confirmation | [INC-020](incidents/INC-020-Feedback-Window-Unit-Observation.md) |
| Actual outcomes, measured coverage, limitations and exit assessment | [Test Completion Report](Test-Completion-Report.md) |
| Phase objectives, owners, estimates, and gates | [IMPLEMENTATION_ROADMAP.md](IMPLEMENTATION_ROADMAP.md) |
| Actual completed work and blockers | [PROJECT_PROGRESS.md](PROJECT_PROGRESS.md) |
| Changes made during each phase | [CHANGE_LOG.md](CHANGE_LOG.md) |

The source Test Plan is `DSIMS_Integrated_Test_Plan_v2 (2).docx` in Rehan's Downloads folder. The local `../basis/` directory contains the supplied SRS v2, project report, CCP handout, ISO/IEC/IEEE 29119-3:2013 PDF, and course slides. That reference directory is ignored by Git. The Test Plan Markdown preserves the original DOCX page numbers and deliverable table. Its canonical location for this repository is `testing/Test-Plan.md`.

The static report documents 48 identified findings across requirements, design, source code, and database schema. It contains the review checklist, evidence, and correction definitions, including the 18 proposed JavaScript replacements. Implementation and dynamic confirmation are pending. See the [progress record](PROJECT_PROGRESS.md#static-finding-status) for those separate statuses.

The approved Test Plan's deliverable table still names the earlier generic `automation/` and `execution/` paths. Following the project owner's later folder instruction, the scripts and result registers now live inside [black-box-testing/](black-box-testing/README.md) and [white-box-testing/](white-box-testing/README.md); the approved Test Plan text is preserved. The `results/` folders now include committed per-case evidence, actual UI screenshots, Jest coverage and NFR measurements for the final single-file Word report. API evidence renderings must be labelled as such; they are not application UI screenshots. Private credentials and local database files remain ignored under `testing/.local/`.

To generate a **private local** Word copy from the recorded files, install the report-only Python packages into the ignored local tool directory and run the generator from the repository root. Output goes to ignored `testing/.local/reports/`, so no DOCX is added to Git automatically:

```powershell
python -m pip install --target testing/.local/report-tools python-docx pillow
python -X utf8 testing/generate_final_report.py
```

The generator reads source documents, CSV/JSON records and existing PNGs. It does not start DSIMS, MongoDB or any test suite.

## Planned deliverables

| Artifact | Location relative to this directory |
| --- | --- |
| Consolidated design, procedures, cases, and RTM | [Test-Specification.md](specifications/Test-Specification.md) |
| Approved loading of synthetic scenario fixtures | [Phase 2.1 instructions](fixtures/README.md); core and reporting profiles were owner-loaded in the isolated local database |
| Additional static evidence, if needed | `evidence/static/`; the original evidence is included in the completed static report |
| White-box design and measured coverage | [White-Box Test Design](white-box-testing/White-Box-Test-Design.md) and [White-Box-Coverage.csv](white-box-testing/White-Box-Coverage.csv) |
| Test scripts and result/evidence records | [Black-Box Testing](black-box-testing/README.md) and [White-Box Testing](white-box-testing/README.md) |
| Non-functional measurement scripts, raw outputs and result register | [Non-Functional Checks](non-functional/README.md) |
| Incident records | [incidents/](incidents/INC-001-TC-27.md) |
| Final outcomes, quality evaluation, and residual risks | [Test-Completion-Report.md](Test-Completion-Report.md); checkpoint is incomplete and must be updated after further execution |

Create each planned location as its first artifact is ready. Use a disposable local database and synthetic accounts for execution. Link every run to its case, source revision, and evidence. Keep credentials and real student data out of the shared package.
