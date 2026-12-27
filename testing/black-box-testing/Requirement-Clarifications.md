# Approved Black-Box Requirement Clarifications

These decisions were supplied by the project owner on 27 December 2026 for the 324-case Black-Box Test Specification. They supplement the approved Test Plan and the original SRS for test oracles. The original SRS, Test Plan, and Static Testing Report remain unchanged for traceability. No application correction or execution is implied.

| Decision | Approved expected behavior | Affected cases | Static-review link |
| --- | --- | --- | --- |
| FR-F01 feedback deadline | The owner may submit eligible feedback through exactly 14 days (336 hours) after the latest successful resolution or rejection event. At 336 hours minus 1 second and at exactly 336 hours, accept. At 336 hours plus 1 second, reject. Closing or editing the complaint does not restart this window. | TC-207–TC-209; also TC-141–TC-143 and other feedback cases using the same eligibility rule | SR-08 and SC-08 in the [Static Testing Report](../static-testing/Static-Testing-Report.md) |
| FR-A08 student registration password | The minimum length is eight characters. A valid seven-character registration password is rejected without creating an account. Valid eight- and nine-character passwords permit registration as pending and unverified. | TC-213–TC-215; valid base registrations must also use at least eight characters | FR-A08 registration baseline in the [Static Testing Report](../static-testing/Static-Testing-Report.md); the password minimum is this later owner decision |

The exact cutoff requires a controlled request time and a fresh issue with a matching resolution or rejection history event. The password cases require a fresh identity for each accepted registration. These are preparation requirements, not evidence that the fixture was loaded. TC-170 remains Pending until its API replay identity and procedure are approved. All 324 cases remain Not Executed.
