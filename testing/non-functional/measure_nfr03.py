"""Owner-run QP-NFR03: 20 concurrent scoped reads on the local performance fixture."""

from __future__ import annotations

import argparse
import csv
import json
import os
import platform
import re
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from measure_nfr01 import (Blocked, ENDPOINT, REPO, REGISTER, RESULTS,
                           body_is_exact, private_credentials, verify_fixture)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--ack-setup", action="store_true")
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

        try:
            login = requests.post("http://127.0.0.1:5000/auth/login", json={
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

        output.mkdir(parents=True, exist_ok=False)
        release = threading.Barrier(21)

        def read_once(number: int) -> dict:
            session = requests.Session()
            session.headers["Authorization"] = "Bearer " + token
            try:
                release.wait(timeout=15)
            except threading.BrokenBarrierError:
                session.close()
                return {"sequence": number, "duration_ms": 0.0, "http_status": None,
                        "body_valid": False, "error_type": "ReleaseBarrierFailed"}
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
            finally:
                session.close()
            return {"sequence": number, "duration_ms": round(elapsed_ms, 3),
                    "http_status": status, "body_valid": body_valid,
                    "error_type": error_type}

        with ThreadPoolExecutor(max_workers=20) as executor:
            futures = [executor.submit(read_once, number) for number in range(1, 21)]
            try:
                release.wait(timeout=15)
            except threading.BrokenBarrierError:
                pass
            rows = [future.result() for future in futures]
        with (output / "measurements.csv").open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)

        errors = sum(row["http_status"] != 200 or bool(row["error_type"]) for row in rows)
        scope_mismatches = sum(row["http_status"] == 200 and not row["error_type"] and
                               not row["body_valid"] for row in rows)
        verdict = "Pass" if errors == 0 and scope_mismatches == 0 else "Fail"
        reason = "" if verdict == "Pass" else f"{errors} HTTP/transport errors; {scope_mismatches} scope/body mismatches"
        revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip()
        source_state = subprocess.check_output(
            ["git", "status", "--short", "--", "backend", "frontend"], cwd=REPO, text=True).strip()
        summary = {
            "check_id": "QP-NFR03", "status": verdict, "reason": reason,
            "captured_at_utc": datetime.now(timezone.utc).isoformat(),
            "source_revision": revision, "source_worktree_state": source_state or "clean",
            "fixture_profile": "performance", "fixture_reference": credentials["reference"],
            "fixture_run_id": credentials["run_id"], "verified_counts": verified["counts"],
            "endpoint": "GET /issues/my?page=1&limit=20",
            "concurrent_sessions": 20, "completed_requests": len(rows),
            "http_or_transport_errors": errors, "scope_or_body_mismatches": scope_mismatches,
            "max_duration_ms": max(row["duration_ms"] for row in rows),
            "runtime": {"platform": platform.platform(), "python": platform.python_version(),
                        "logical_processors": os.cpu_count()},
            "raw_measurements": str(output / "measurements.csv"),
        }
        (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        with REGISTER.open("a", newline="", encoding="utf-8") as handle:
            csv.writer(handle).writerow([
                args.run_id, "QP-NFR03", verdict, summary["captured_at_utc"], revision,
                "performance", credentials["reference"], 20, "", "", 0, errors + scope_mismatches,
                reason, str(output / "summary.json"), str(output / "measurements.csv"),
            ])
        print(f"QP-NFR03: {verdict}; {20-errors-scope_mismatches}/20 correct scoped reads; "
              f"{reason}; raw evidence in {output}")
        return 0 if verdict == "Pass" else 1
    except (Blocked, KeyError, ValueError, OSError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
