"""Build a 324-row status index from the approved design and owner-run CSV.

This reads local documentation only. It does not contact the application or database.
"""

import csv
from collections import Counter
from pathlib import Path

from black_box_catalog import read_cases

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "Black-Box-Test-Results.csv"
DEST = HERE / "Black-Box-Case-Status.csv"


def main():
    cases = read_cases()
    with RESULTS.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    latest = {}
    for row in rows:
        case_id = row["Case ID"]
        if case_id not in cases:
            raise ValueError(f"Result references unknown case: {case_id}")
        if row["Status"] not in {"Pass", "Fail", "Blocked"}:
            raise ValueError(f"Unexpected result status: {case_id}")
        latest[case_id] = row
    if len(cases) != 324:
        raise ValueError("Approved case catalog is incomplete")
    fields = ["Case ID", "Technique", "Function", "Requirement IDs", "Final Status",
              "Latest Run ID", "Latest Run Date UTC", "Reason", "Actual Result Evidence"]
    counts = Counter()
    with DEST.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for case_id in sorted(cases, key=lambda value: int(value[3:])):
            case, run = cases[case_id], latest.get(case_id)
            status = run["Status"] if run else ("Pending" if case_id == "TC-170" else "Not Executed")
            counts[status] += 1
            writer.writerow({"Case ID": case_id, "Technique": case.technique,
                             "Function": case.function, "Requirement IDs": case.requirements,
                             "Final Status": status, "Latest Run ID": run["Run ID"] if run else "",
                             "Latest Run Date UTC": run["Run Date UTC"] if run else "",
                             "Reason": run["Failure or Block Reason"] if run else (
                                 "Same-operation API replay identity/procedure unresolved" if case_id == "TC-170"
                                 else "No owner-run evidence yet"),
                             "Actual Result Evidence": run["Actual Result Evidence"] if run else ""})
    print(f"Cases={len(cases)}; run rows={len(rows)}; latest statuses={dict(counts)}")


if __name__ == "__main__":
    main()
