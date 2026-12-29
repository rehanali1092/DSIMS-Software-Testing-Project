"""Build a documentation-only test-level index from approved cases and run records.

This script reads local Markdown, CSV, and JSON evidence. It never starts the SUT,
contacts MongoDB, or executes a test case.
"""

from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path


TESTING = Path(__file__).resolve().parents[1]
BLACK_BOX = TESTING / "black-box-testing"
OUTPUT = Path(__file__).with_name("Test-Level-Case-Index.csv")
sys.path.insert(0, str(BLACK_BOX))
from black_box_catalog import read_cases  # noqa: E402


FIELDS = [
    "Case ID", "Requirement IDs", "Technique", "Function", "Planned level",
    "Procedure", "Design route or scenario", "Design source", "Latest status",
    "Latest run ID", "Observed boundary", "Actual evidence", "Trace note",
]


def linked_evidence(raw: str) -> tuple[str, dict]:
    """Convert an existing owner-run path to a repository-relative link."""
    if not raw:
        return "", {}
    match = re.search(r"(?:^|[\\/])testing[\\/](.*)$", raw, re.I)
    if not match:
        raise ValueError(f"Evidence path is outside testing/: {raw}")
    path = TESTING.joinpath(*re.split(r"[\\/]", match.group(1)))
    if not path.is_file():
        raise FileNotFoundError(path)
    return "../" + path.relative_to(TESTING).as_posix(), json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    cases = read_cases()
    with (BLACK_BOX / "Black-Box-Case-Status.csv").open(encoding="utf-8-sig", newline="") as handle:
        statuses = {row["Case ID"]: row for row in csv.DictReader(handle)}
    if set(statuses) != set(cases):
        raise ValueError("Latest status register does not match the 324 approved TC IDs")

    rows = []
    for case_id in sorted(cases, key=lambda value: int(value[3:])):
        case, status = cases[case_id], statuses[case_id]
        evidence_link, evidence = linked_evidence(status["Actual Result Evidence"])
        if evidence and evidence.get("status") != status["Final Status"]:
            raise ValueError(f"Latest evidence/status disagreement for {case_id}")

        browser = case_id in {"TC-168", "TC-169"}
        if case_id == "TC-168":
            procedure = "P-UI-DBLCLICK"
        elif case_id == "TC-169":
            procedure = "P-UI (two separate submissions)"
        else:
            method = evidence.get("method") or (re.search(r"\b(GET|POST|PATCH|PUT|DELETE)\b", case.route_note) or [None])[0]
            procedure = "P-API-READ" if method == "GET" else "P-API-WRITE" if method in {"POST", "PATCH", "PUT", "DELETE"} else "P-API (method not specified)"

        state = evidence.get("state_observation")
        if browser and evidence:
            observed = "Browser attempt; inconclusive" if status["Final Status"] == "Blocked" else "Browser UI and recorded state"
        elif evidence:
            observed = "HTTP response + database state observation" if isinstance(state, dict) and state else "HTTP response"
        else:
            observed = "None"

        note = ""
        if case_id == "TC-14":
            note = "Supplemental browser/acceptance observation AC-TRACK-01 is a separate row."
        elif case_id == "TC-168":
            note = "Browser submission outcome inconclusive; do not count as Pass or Fail."
        elif case_id == "TC-169":
            note = "Two-operation browser scenario designed; not executed."
        elif case_id == "TC-170":
            note = "Same-operation API replay procedure unresolved; Pending."
        elif not evidence:
            note = "Designed only; no execution evidence."

        rows.append({
            "Case ID": case_id,
            "Requirement IDs": status["Requirement IDs"],
            "Technique": status["Technique"],
            "Function": status["Function"],
            "Planned level": "System/browser" if browser else "API/integration",
            "Procedure": procedure,
            "Design route or scenario": case.route_note,
            "Design source": "../black-box-testing/Black-Box-Test-Cases.md",
            "Latest status": status["Final Status"],
            "Latest run ID": status["Latest Run ID"],
            "Observed boundary": observed,
            "Actual evidence": evidence_link,
            "Trace note": note,
        })

    with (BLACK_BOX / "System-Acceptance-Results.csv").open(encoding="utf-8-sig", newline="") as handle:
        acceptance = list(csv.DictReader(handle))
    if len(acceptance) != 1 or acceptance[0]["Scenario ID"] != "AC-TRACK-01":
        raise ValueError("Expected the single recorded AC-TRACK-01 observation")
    actual = acceptance[0]
    evidence_link, evidence = linked_evidence(actual["Actual Evidence"])
    if evidence.get("status") != actual["Status"]:
        raise ValueError("AC-TRACK-01 result/evidence disagreement")
    rows.append({
        "Case ID": "AC-TRACK-01", "Requirement IDs": "FR-I03; linked TC-14",
        "Technique": "Supplemental team observation", "Function": "getMyIssues(); getIssueById()",
        "Planned level": "System/browser + team acceptance", "Procedure": "P-UI-TRACK",
        "Design route or scenario": "Student signs in, opens My Issues and issue detail, and compares UI title/status with local API; stored state remains unchanged.",
        "Design source": "Test-Specification.md#2-ordered-procedures-for-the-existing-cases",
        "Latest status": actual["Status"], "Latest run ID": actual["Run ID"],
        "Observed boundary": "Real browser UI + API + unchanged issue/notification state",
        "Actual evidence": evidence_link,
        "Trace note": "Separate from 324 TC IDs; team observation, not representative-user usability acceptance.",
    })

    with OUTPUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    from collections import Counter

    print(f"Wrote {len(rows)} trace rows to {OUTPUT.relative_to(TESTING)}")
    print("Latest TC statuses:", dict(Counter(row["Latest status"] for row in rows if row["Case ID"].startswith("TC-"))))
    print("Observed boundaries:", dict(Counter(row["Observed boundary"] for row in rows if row["Case ID"].startswith("TC-"))))


if __name__ == "__main__":
    main()
