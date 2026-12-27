# INC-020 — Later issue update appears to reopen the feedback window

**Status:** Open; unit-level observation, API/database confirmation Not Executed.  
**Severity / priority:** Medium / P2, provisional.  
**Cases and basis:** WF-17 and WF-18 in the approved [white-box design](../white-box-testing/White-Box-Test-Design.md); corrected FR-F01 / SC-08.  
**Run and source:** Owner-run `wb-20261227-150039`; revision `22bb9da6d4b90c398989d33385b854019c8e219e`.

## Steps to reproduce

1. Load the exact WF-17 and WF-18 synthetic mock overrides from [submit-feedback.json](../fixtures/white-box-fixtures/submit-feedback.json) in the Jest white-box harness.
2. Keep the successful handling event at `2026-12-11T12:00:00.000Z`. Set the later issue edit (WF-17) or close (WF-18) and `updatedAt` to `2026-12-26T11:00:00.000Z`, as specified by each vector.
3. Invoke the real `submitFeedback()` controller through the mocks at the frozen test time; inspect response and feedback/notification calls against each approved assertion.

**Expected:** The 14-day feedback window remains anchored to the latest successful handling event. The later edit or close does not restart it; both requests are rejected without feedback creation.

**Actual:** Both owner-run Jest vectors failed their approved assertions. The pinned controller checks `issue.updatedAt`, which the later edit/close makes recent; the mock observation supports a window-anchor discrepancy. This does **not** by itself prove a persisted API/database incident.

**Evidence:** [White-box result register](../white-box-testing/White-Box-Test-Results.csv) rows WF-17/WF-18 for `wb-20261227-150039`; raw [Jest result](../white-box-testing/results/wb-20261227-150039/jest-results.json) and [coverage data](../white-box-testing/results/wb-20261227-150039/coverage/coverage-final.json).

**Follow-up:** If the owner later authorizes controlled-time integration work, reproduce the corresponding time-boundary scenario on a disposable local fixture and record actual API/database changes. No correction, confirmation retest or post-fix regression is recorded; keep this incident Open and explicitly unit-level.
