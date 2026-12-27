# DTD Phase 2 · Muhammad Yasir

Rehan Ali reported all 21 work items. Muhammad Yasir is the Jira assignee. Fixes and document corrections were committed locally on `fix/rehan-phase2-defects` at `618f14ce6c537047102dc2d9219a8447df57340e`. The Jira statuses are In Progress pending independent review and a suitable workflow status.

## Stage screenshots

[Stage-by-stage screenshot index](../Screenshot-Evidence-Index.md) includes the published fix, Jira resolution comments, a fresh 35-pass retest, the review handoff and the closure view. Older notes in this report describe the status at the time of the original handoff.

## Evidence

- [Verified Jira comments and statuses](Muhammad-Yasir-DTD-Phase2-Jira-Verification.json) records all 21 comments and issue URLs after Jira read-back.
- [Sanitized local results](Muhammad-Yasir-DTD-Phase2-Checks.json) record 35 passed checks, including 11 historical failed case scenarios across 10 API incidents. The focused suite uses the existing core and reporting fixture definitions with fresh disposable credentials, the actual Express routes and a loopback MongoDB container. It is separate from the owner-run baseline and does not append to its test registers.
- [Traceability CSV](Muhammad-Yasir-DTD-Phase2-Traceability.csv) maps all issues to their root cause, correction and confirmation or review evidence.
- [Requirements supplement](../../../specifications/DSIMS-Requirements-Supplement.md) reconciles the six documentation findings while preserving the original SRS.
- [Revised middleware architecture](../../../../docs/architecture.md) records the actual order and role checks.

The complete historical test inventory was not rerun. Azure, production data and live email delivery were outside the local run. Independent verification, live Jira screenshots and workflow publication remain pending. DTD-38 documents data requirements; it does not implement the outstanding cross-collection and history-reference changes.

The dedicated branch and test evidence are committed locally. Automatic approval review blocked publication to GitHub pending explicit approval of the destination. The disposable test database was stopped after verification.

## Jira traceability

| Issue | Incident | Confirmation or review |
|---|---|---|
| [DTD-22](https://namal-testing-team26.atlassian.net/browse/DTD-22) | INC-001 | TC-27 → HTTP 403 without report counts |
| [DTD-23](https://namal-testing-team26.atlassian.net/browse/DTD-23) | INC-006 | TC-60 → HTTP 400 without an account |
| [DTD-24](https://namal-testing-team26.atlassian.net/browse/DTD-24) | INC-008 | TC-39 → HTTP 400 without a new admin or notice |
| [DTD-25](https://namal-testing-team26.atlassian.net/browse/DTD-25) | INC-007 | TC-98 → HTTP 400 without an account |
| [DTD-26](https://namal-testing-team26.atlassian.net/browse/DTD-26) | INC-009 | TC-51 → HTTP 403 with account and notice state unchanged |
| [DTD-27](https://namal-testing-team26.atlassian.net/browse/DTD-27) | INC-010 | TC-52 → HTTP 403 with account and notice state unchanged |
| [DTD-28](https://namal-testing-team26.atlassian.net/browse/DTD-28) | INC-015 | TC-147 → HTTP 400 with feedback and notices unchanged |
| [DTD-29](https://namal-testing-team26.atlassian.net/browse/DTD-29) | INC-017 | TC-286 → HTTP 400 with account and notices unchanged |
| [DTD-30](https://namal-testing-team26.atlassian.net/browse/DTD-30) | INC-016 | TC-153 and TC-167 → HTTP 403 without state changes |
| [DTD-31](https://namal-testing-team26.atlassian.net/browse/DTD-31) | INC-028 | Static comparison with SR-10 and Test Plan §4 |
| [DTD-32](https://namal-testing-team26.atlassian.net/browse/DTD-32) | INC-018 | TC-287 → HTTP 400 with account and notices unchanged |
| [DTD-33](https://namal-testing-team26.atlassian.net/browse/DTD-33) | INC-021 | Static comparison with SR-01 and Test Plan; localhost verification accepted once |
| [DTD-34](https://namal-testing-team26.atlassian.net/browse/DTD-34) | INC-022 | Static comparison with SR-02 and Test Plan §4 |
| [DTD-35](https://namal-testing-team26.atlassian.net/browse/DTD-35) | INC-029 | Static comparison with SR-12 and Test Plan §4 |
| [DTD-36](https://namal-testing-team26.atlassian.net/browse/DTD-36) | INC-030 | Static comparison with SR-13 and Test Plan quality table |
| [DTD-37](https://namal-testing-team26.atlassian.net/browse/DTD-37) | INC-032 | Static comparison with server and route code |
| [DTD-38](https://namal-testing-team26.atlassian.net/browse/DTD-38) | INC-031 | Static comparison with SR-14 and original data definitions |
| [DTD-39](https://namal-testing-team26.atlassian.net/browse/DTD-39) | INC-037 | Concurrent local check returned one HTTP 200 and one HTTP 400 |
| [DTD-40](https://namal-testing-team26.atlassian.net/browse/DTD-40) | INC-033 | 11th local authentication request returned HTTP 429 |
| [DTD-41](https://namal-testing-team26.atlassian.net/browse/DTD-41) | INC-036 | Student and admin sessions denied after status changed; current scope used |
| [DTD-42](https://namal-testing-team26.atlassian.net/browse/DTD-42) | INC-034 | Local default and configured test origin both generated the correct link |
