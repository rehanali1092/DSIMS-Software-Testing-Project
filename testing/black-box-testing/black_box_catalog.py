"""Read the approved Markdown tables as the single source of black-box case inputs.

Importing this module does not contact the application or database.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "black-box-testing" / "Black-Box-Test-Cases.md"
CASE_RE = re.compile(r"^TC-\d{2,3}$")


@dataclass(frozen=True)
class Case:
    case_id: str
    technique: str
    function: str
    requirements: str
    route_note: str
    setup_note: str
    inputs: dict[str, str]
    expected: str


def cells(line: str) -> list[str]:
    """Split Markdown pipes while preserving an escaped pipe inside a cell."""
    value = line.strip()
    if not (value.startswith("|") and value.endswith("|")):
        return []
    return [part.strip().replace(r"\|", "|") for part in re.split(r"(?<!\\)\|", value[1:-1])]


def read_cases() -> dict[str, Case]:
    result: dict[str, Case] = {}
    technique = function = requirements = route = setup = ""
    headers: list[str] = []
    for line in SPEC.read_text(encoding="utf-8").splitlines():
        if re.match(r"^## [1-6]\. ", line):
            technique = line[3:].strip()
        if line.startswith("### "):
            function, requirements, route, setup, headers = line[4:].strip(), "", "", "", []
            continue
        if line.startswith("**Requirements**"):
            requirements = line.split("**Requirements**", 1)[1].strip()
            continue
        if line.startswith("**Route**"):
            route = line.split("**Route**", 1)[1].strip()
            continue
        if line.startswith("**Setup**"):
            setup = line.split("**Setup**", 1)[1].strip()
            continue
        row = cells(line)
        if row and row[0] == "Test Case ID":
            headers = row
        elif row and CASE_RE.fullmatch(row[0]):
            if len(row) != len(headers) or headers[-1] != "Expected Result":
                raise ValueError(f"Malformed case row {row[0]}")
            case_id = row[0]
            if case_id in result:
                raise ValueError(f"Duplicate {case_id}")
            result[case_id] = Case(
                case_id, technique, function, requirements, route, setup,
                dict(zip(headers[1:-1], row[1:-1])), row[-1]
            )
    if len(result) != 324 or set(result) != {f"TC-{n:02d}" for n in range(1, 325)}:
        raise ValueError(f"Case catalog differs from approved 324 IDs: {len(result)}")
    return result


def literal(raw: str):
    """Convert only the explicit literal notation used by case input cells."""
    value = raw.strip().strip("`")
    if value.lower() in {"omitted", "n/a", "none"}:
        return MISSING
    match = re.fullmatch(r'"(.)"\.repeat\((\d+)\)', value)
    if match:
        return match.group(1) * int(match.group(2))
    # Preserve identifiers/contact numbers with leading zeroes as strings.
    # JSON numeric syntax does not admit 00000009999.
    if value in {"true", "false", "null"} or re.fullmatch(r"-?(?:0|[1-9]\d*)(?:\.\d+)?", value):
        return json.loads(value)
    if value.startswith('"') and value.endswith('"'):
        return json.loads(value)
    return value


MISSING = object()
