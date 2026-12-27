# DTD Phase 1 · Reporting evidence

[DSIM testing defect](https://namal-testing-team26.atlassian.net/jira/core/projects/DTD/list/) · Muhammad Yasir reported 21 issues and assigned them to Rehan Ali. All 21 were verified in **To Do**.

| Created | Existing matches | Failed | Blocked |
|---:|---:|---:|---:|
| 21 | 0 | 0 | 0 |

The pre-create JQL returned zero visible work items. The post-create report checked the summary, labels, description, linked evidence, reporter, assignee, priority and status against each submitted issue. All 21 were initially filed as Task. After Bug was enabled in DTD, the nine API-confirmed tickets were converted in place. The unit-only observation and eleven static findings remain Tasks. P1 maps to High and P2 maps to Medium.

- [Verified Jira records (CSV)](Muhammad-Yasir-DTD-Tracking.csv) contains fields retrieved through the Atlassian connector. It is a local export of verified Jira records.
- [Verified Jira snapshot (JSON)](Muhammad-Yasir-DTD-Verified.json) contains the query, results and descriptions, with personal identifiers and email addresses omitted.
- [Yasir’s filtered issue list](https://namal-testing-team26.atlassian.net/issues?jql=project%20%3D%20DTD%20AND%20labels%20%3D%20CSC422%20AND%20reporter%20%3D%20currentUser()%20ORDER%20BY%20key%20ASC) shows the 21 issues for the authenticated reporter.
- [Example black-box issue](https://namal-testing-team26.atlassian.net/browse/DTD-1) and [example static finding](https://namal-testing-team26.atlassian.net/browse/DTD-11) show the recorded descriptions, severity, priority and source evidence.

## Issue mapping

| Incident | Jira issue | Current type | Evidence classification | Priority |
|---|---|---|---|---|
| INC-002 | [DTD-1](https://namal-testing-team26.atlassian.net/browse/DTD-1) | Bug | API-confirmed incident | High |
| INC-003 | [DTD-3](https://namal-testing-team26.atlassian.net/browse/DTD-3) | Bug | API-confirmed incident | High |
| INC-004 | [DTD-2](https://namal-testing-team26.atlassian.net/browse/DTD-2) | Bug | API-confirmed incident | Medium |
| INC-005 | [DTD-5](https://namal-testing-team26.atlassian.net/browse/DTD-5) | Bug | API-confirmed incident | Medium |
| INC-011 | [DTD-4](https://namal-testing-team26.atlassian.net/browse/DTD-4) | Bug | API-confirmed incident | Medium |
| INC-012 | [DTD-6](https://namal-testing-team26.atlassian.net/browse/DTD-6) | Bug | API-confirmed incident | Medium |
| INC-013 | [DTD-7](https://namal-testing-team26.atlassian.net/browse/DTD-7) | Bug | API-confirmed incident | High |
| INC-014 | [DTD-9](https://namal-testing-team26.atlassian.net/browse/DTD-9) | Bug | API-confirmed incident | Medium |
| INC-019 | [DTD-8](https://namal-testing-team26.atlassian.net/browse/DTD-8) | Bug | API-confirmed incident | High |
| INC-020 | [DTD-10](https://namal-testing-team26.atlassian.net/browse/DTD-10) | Task | White-box observation | Medium |
| INC-023 | [DTD-11](https://namal-testing-team26.atlassian.net/browse/DTD-11) | Task | Requirements or design review finding | Medium |
| INC-024 | [DTD-13](https://namal-testing-team26.atlassian.net/browse/DTD-13) | Task | Static risk requiring runtime confirmation | High |
| INC-025 | [DTD-12](https://namal-testing-team26.atlassian.net/browse/DTD-12) | Task | Requirements or design review finding | Medium |
| INC-026 | [DTD-14](https://namal-testing-team26.atlassian.net/browse/DTD-14) | Task | Requirements or design review finding | Medium |
| INC-027 | [DTD-16](https://namal-testing-team26.atlassian.net/browse/DTD-16) | Task | Requirements or design review finding | Medium |
| INC-035 | [DTD-15](https://namal-testing-team26.atlassian.net/browse/DTD-15) | Task | Static risk requiring runtime confirmation | High |
| INC-038 | [DTD-17](https://namal-testing-team26.atlassian.net/browse/DTD-17) | Task | Static risk requiring runtime confirmation | High |
| INC-039 | [DTD-18](https://namal-testing-team26.atlassian.net/browse/DTD-18) | Task | Static code or schema finding | Medium |
| INC-040 | [DTD-20](https://namal-testing-team26.atlassian.net/browse/DTD-20) | Task | Static code or schema finding | Medium |
| INC-041 | [DTD-19](https://namal-testing-team26.atlassian.net/browse/DTD-19) | Task | Requirements or design review finding | Medium |
| INC-042 | [DTD-21](https://namal-testing-team26.atlassian.net/browse/DTD-21) | Task | Requirements or design review finding | Medium |

## Issue type correction

On 2026-12-27T18:13:52.098Z, a fresh Jira search returned 21 issues. Nine existing issues were converted to Bug and twelve remained Task. Zero operations failed or stayed blocked. The Bug and Task types use the same To Do status. The comparison checked original issue IDs and keys, reporter, assignee, status, summary, description, priority, labels, creation time, attachments and comments. The nine changes affected only issue type. [Verified Jira list](https://namal-testing-team26.atlassian.net/issues?jql=project%20%3D%20DTD%20AND%20key%20in%20(DTD-1%2CDTD-2%2CDTD-3%2CDTD-4%2CDTD-5%2CDTD-6%2CDTD-7%2CDTD-8%2CDTD-9%2CDTD-10%2CDTD-11%2CDTD-12%2CDTD-13%2CDTD-14%2CDTD-15%2CDTD-16%2CDTD-17%2CDTD-18%2CDTD-19%2CDTD-20%2CDTD-21)%20ORDER%20BY%20key%20ASC).

## Live UI evidence still needed

The correction screenshot is pending. The desktop capture opened a different active tab and was excluded. Use the verified Jira list above to capture the corrected Bug and Task classifications.

The desktop capture returned the editor window. It was excluded from the reporting evidence. Capture the following from the signed-in Jira browser for the academic report.

| Filename | Jira view |
|---|---|
| Muhammad-Yasir-DTD-Project-Overview.png | [Project summary](https://namal-testing-team26.atlassian.net/jira/core/projects/DTD/summary) |
| Muhammad-Yasir-DTD-All-Issues.png | [Project list](https://namal-testing-team26.atlassian.net/jira/core/projects/DTD/list/) |
| Muhammad-Yasir-DTD-Board.png | [Project board](https://namal-testing-team26.atlassian.net/jira/core/projects/DTD/board/) |
| Muhammad-Yasir-INC-002-Black-Box.png | [DTD-1](https://namal-testing-team26.atlassian.net/browse/DTD-1), including reporter, assignee, priority and evidence |
| Muhammad-Yasir-INC-023-Static.png | [DTD-11](https://namal-testing-team26.atlassian.net/browse/DTD-11), including static classification, severity and evidence |
| Muhammad-Yasir-DTD-Individual-Contribution.png | Jira search using `project = DTD AND labels = CSC422 AND reporter = currentUser() ORDER BY key ASC` |
