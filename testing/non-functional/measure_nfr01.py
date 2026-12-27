"""Owner-run QP-NFR01 measurement on the guarded local performance fixture.

No request is made unless --run and --ack-setup are both supplied. This script
never targets the public deployment and never logs a credential or bearer token.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import platform
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path


TESTING = Path(__file__).resolve().parents[1]
REPO = TESTING.parent
LOCAL = TESTING / ".local"
RESULTS = Path(__file__).resolve().parent / "results"
REGISTER = Path(__file__).resolve().parent / "NFR-Results.csv"
FIXTURE_SCRIPT = TESTING / "fixtures" / "scripts" / "manage-fixtures.cjs"
ENDPOINT = "http://127.0.0.1:5000/issues/my"
THRESHOLD_MS = 1000.0


class Blocked(RuntimeError):
    pass


def private_credentials(path: Path) -> dict:
    resolved = path.resolve(strict=True)
    if not resolved.is_relative_to(LOCAL.resolve()):
        raise Blocked("Credential file must stay under ignored testing/.local/")
    data = json.loads(resolved.read_text(encoding="utf-8"))
    if data.get("profile") != "performance" or data.get("counts", {}).get("issues") != 1000:
        raise Blocked("QP-NFR01 requires the 1,000-issue performance fixture")
    return data


def verify_fixture(credentials: dict) -> dict:
    try:
        process = subprocess.run(
            ["node", str(FIXTURE_SCRIPT), "verify", "performance", credentials["reference"]],
            cwd=REPO, capture_output=True, text=True, timeout=45, check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise Blocked(f"Fixture verification unavailable ({type(exc).__name__})") from exc
    if process.returncode:
        raise Blocked("Performance fixture verification failed; restore it before measuring")
    try:
        verified = json.loads(process.stdout)
    except ValueError as exc:
        raise Blocked("Fixture verification returned an invalid summary") from exc
    if verified.get("profile") != "performance" or verified.get("counts", {}).get("issues") != 1000:
        raise Blocked("Verified fixture has the wrong profile or issue count")
    return verified


def body_is_exact(body, expected_ids: list[str], owner_id: str) -> bool:
    if not isinstance(body, dict) or body.get("total") != 400 or body.get("count") != 20:
        return False
    rows = body.get("issues")
    if not isinstance(rows, list) or len(rows) != 20:
        return False
    return ([row.get("_id") for row in rows] == expected_ids and
            all(row.get("student_id") == owner_id for row in rows))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true", help="Explicitly execute the local measurement")
    parser.add_argument("--ack-setup", action="store_true", help="Confirm isolated setup is ready")
    parser.add_argument("--credential-file", type=Path, required=True)
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    try:
        if not args.run or not args.ack_setup or not re.fullmatch(r"[A-Za-z0-9_-]{3,60}", args.run_id):
            raise Blocked("Use --run --ack-setup and a unique simple --run-id")
        output = RESULTS / args.run_id
        if output.exists():
            raise Blocked("Result directory exists; use a fresh run ID")
        credentials = private_credentials(args.credential_file)
        verified = verify_fixture(credentials)
        aliases = credentials["aliases"]
        expected_ids = [aliases[f"P-S-A1-{number:04d}"]["id"] for number in range(400, 380, -1)]
        owner_id = aliases["S-A1"]["id"]
        import requests

        session = requests.Session()
        try:
            login = session.post("http://127.0.0.1:5000/auth/login", json={
                "email": "test26f980001@namal.edu.pk", "password": credentials["password"]
            }, timeout=15, allow_redirects=False)
        except requests.RequestException as exc:
            raise Blocked(f"Local synthetic login unavailable ({type(exc).__name__})") from exc
        if login.status_code != 200:
            raise Blocked(f"Local synthetic login returned HTTP {login.status_code}")
        try:
            token = login.json().get("token")
        except ValueError as exc:
            raise Blocked("Local synthetic login returned invalid JSON") from exc
        if not isinstance(token, str) or not token:
            raise Blocked("Local synthetic login provided no token")
        session.headers["Authorization"] = "Bearer " + token

        output.mkdir(parents=True, exist_ok=False)
        samples = []
        for index in range(35):
            phase = "warmup" if index < 5 else "measured"
            started = time.perf_counter_ns()
            status = None
            body_valid = False
            error_type = ""
            try:
                response = session.get(ENDPOINT, params={"page": 1, "limit": 20},
                                       timeout=10, allow_redirects=False)
                elapsed_ms = (time.perf_counter_ns() - started) / 1_000_000
                status = response.status_code
                try:
                    body_valid = status == 200 and body_is_exact(response.json(), expected_ids, owner_id)
                except ValueError:
                    error_type = "InvalidJSON"
            except requests.RequestException as exc:
                elapsed_ms = (time.perf_counter_ns() - started) / 1_000_000
                error_type = type(exc).__name__
            samples.append({
                "phase": phase, "sequence": index + 1 if phase == "warmup" else index - 4,
                "captured_at_utc": datetime.now(timezone.utc).isoformat(),
                "duration_ms": round(elapsed_ms, 3), "http_status": status,
                "body_valid": body_valid, "error_type": error_type,
            })

        with (output / "measurements.csv").open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(samples[0]))
            writer.writeheader()
            writer.writerows(samples)

        measured = samples[5:]
        warmup_errors = sum(row["http_status"] != 200 or not row["body_valid"] for row in samples[:5])
        measured_errors = sum(row["http_status"] != 200 or not row["body_valid"] for row in measured)
        p95_ms = None
        if not warmup_errors and not measured_errors:
            sorted_ms = sorted(row["duration_ms"] for row in measured)
            p95_ms = sorted_ms[math.ceil(0.95 * len(sorted_ms)) - 1]
        verdict = "Pass" if p95_ms is not None and p95_ms <= THRESHOLD_MS else "Fail"
        reason = ("" if verdict == "Pass" else
                  f"{warmup_errors} warm-up and {measured_errors} measured responses failed status/body checks"
                  if p95_ms is None else f"p95 {p95_ms:.3f} ms exceeds {THRESHOLD_MS:.0f} ms")
        revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip()
        source_state = subprocess.check_output(
            ["git", "status", "--short", "--", "backend", "frontend"], cwd=REPO, text=True).strip()
        summary = {
            "check_id": "QP-NFR01", "status": verdict, "reason": reason,
            "captured_at_utc": datetime.now(timezone.utc).isoformat(),
            "source_revision": revision, "source_worktree_state": source_state or "clean",
            "fixture_profile": "performance", "fixture_reference": credentials["reference"],
            "fixture_run_id": credentials["run_id"], "verified_counts": verified["counts"],
            "endpoint": "GET /issues/my?page=1&limit=20", "warmup_count": 5,
            "measured_count": 30, "p95_nearest_rank": 29,
            "p95_ms": p95_ms, "threshold_ms": THRESHOLD_MS,
            "warmup_errors": warmup_errors, "measured_errors": measured_errors,
            "runtime": {"platform": platform.platform(), "python": platform.python_version(),
                        "logical_processors": os.cpu_count()},
            "raw_measurements": str(output / "measurements.csv"),
        }
        (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        with REGISTER.open("a", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow([args.run_id, "QP-NFR01", verdict, summary["captured_at_utc"], revision,
                             "performance", credentials["reference"], 30, p95_ms,
                             THRESHOLD_MS, warmup_errors, measured_errors, reason,
                             str(output / "summary.json"), str(output / "measurements.csv")])
        print(f"QP-NFR01: {verdict}; p95={p95_ms} ms; {reason}; raw evidence in {output}")
        return 0 if verdict == "Pass" else 1
    except (Blocked, KeyError, ValueError, OSError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
