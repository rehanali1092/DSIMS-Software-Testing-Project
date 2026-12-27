# DSIMS Test Data and Environment Readiness

**Scope** · CSC-422 Phase 1, 26 December 2026, Pakistan time  
**Objective** · Verify that the pinned DSIMS application can start and be inspected with the planned tools on a dedicated local MongoDB database. These checks establish environment readiness. Formal smoke, functional, structural, concurrency, and load suites belong to later phases.

## Source and host

- Approved SUT revision `5a7bed38b15f005bcc971c1848d5f8ddbd7f8448`.
- Documentation checkout `main` at `22bb9da6d4b90c398989d33385b854019c8e219e`. Tracked backend, frontend, and deployment workflows matched the approved SUT revision.
- Windows 10 x64, build 19045. Intel Core i5-6300U at 2.40 GHz, four logical processors. The final run measured 7.86 GiB RAM total, 1.08 GiB available, and 64.57 GiB free on the workspace drive. These are readiness observations, separate from later performance-run conditions.

## Configuration and isolation

| Component | Configuration and verification method |
| --- | --- |
| Backend | `http://localhost:5000` with the loopback listener restricted to `127.0.0.1:5000` by a test-only Node preload. Uses the existing `backend/server.js` entry point. The regular backend command is `npm.cmd start` from `backend/`. |
| Frontend | `http://localhost:5173` using the locked Vite dev server with `--host 127.0.0.1 --port 5173 --strictPort`. The regular frontend entry point is `npm.cmd run dev` from `frontend/`. |
| Backend variables | `PORT=5000`, `FRONTEND_URL=http://localhost:5173`, the dedicated `MONGO_URI`, and a randomly generated process-only `JWT_SECRET`. Secret values are omitted from files and evidence. |
| Frontend variable | `VITE_API_URL=http://localhost:5000`. |
| MongoDB | Database `dsims_csc422_test` on `127.0.0.1:27018`, in replica set `dsims-csc422-local`. The dedicated data directory is `testing/.local/mongo-data/`. The alternate port keeps the existing Windows MongoDB service on 27017 separate. |
| MongoDB guard | The startup script checks its private listener and MongoDB's live bind address, port, replica-set name, and data path before replica-set initiation or probe writes. It verifies the writable primary and selected database name before writing. |
| Verification and reset links | The checked-in code logs simulated verification links under `http://localhost:5000/auth/verify/` and simulated password reset links under the configured frontend URL. Registration and reset were outside the readiness checks performed. |

The only database data written by readiness is a unique synthetic marker in `ccp_environment_probe` for each completed write probe. The script commits the marker in a transaction and reads it back by its generated ID. It performs no collection or database reset. The existing service and its databases stay separate. Package downloads use their public distributors, while browser and application readiness requests use loopback only.

## Toolchain and installation

| Tool | Installed or verified version |
| --- | --- |
| Git | 2.53.0.windows.2 |
| Node.js and npm | 24.15.0 and 11.12.1 |
| Backend dependencies | Installed with `npm ci`; Mongoose 9.5.0 matches the lockfile |
| Frontend dependencies | Installed with `npm ci`; Vite 8.0.13 matches the lockfile |
| MongoDB server and shell | 8.2.6 and mongosh 2.8.3 |
| Python and Requests | Python 3.14.4; Requests 2.32.5 in the local virtual environment |
| Selenium, Chrome and ChromeDriver | Selenium 4.39.0; Chrome 159.0.8154.113; ChromeDriver 159.0.8154.112 from the same Chrome build family |
| JavaScript unit and coverage tools | Jest package 30.2.0; c8 10.1.3; CLI versions captured in the readiness evidence |
| Java and JMeter | Portable Amazon Corretto 17.0.21.1 LTS and Apache JMeter 5.6.3 |

Node 24 is compatible with the locked Vite engine range `^20.19.0 || >=22.12.0` and Mongoose range `>=20.19.0`. Package manifests and lockfiles were preserved. Portable tools and dependency caches use ignored local paths. The Java archive was verified against its vendor SHA-256 and the JMeter ZIP against Apache's SHA-512. [Apache JMeter downloads](https://jmeter.apache.org/download_jmeter.cgi) · [Corretto downloads](https://docs.aws.amazon.com/corretto/latest/corretto-17-ug/downloads-list.html) · [ChromeDriver version matching](https://developer.chrome.com/docs/chromedriver/downloads/version-selection)

## Reproduce on Windows

From the repository root, use PowerShell with Git, compatible Node/npm and Python, MongoDB and mongosh on PATH, and Chrome installed at the standard Windows location.

```powershell
python -X utf8 testing/environment/scripts/install-tools.py
& 'testing/.local/venv/Scripts/python.exe' -X utf8 testing/environment/scripts/readiness.py
```

The installer accepts tool names such as `java` or `browser` to retry an individual installation. The readiness script checks dependencies, starts its dedicated services, performs the environment checks, and stops the processes it started. Add `--serve` to the readiness command to keep the local stack running in the same terminal until Ctrl+C. Application URLs become available only while that stack is running.

Do not copy production configuration. The startup script explicitly sets the database URI, browser API URL, and process-local secret. A port collision blocks startup instead of terminating or reusing another listener. Do not use the bulk enterprise seeder on the local environment for this phase.

## Synthetic data status

The readiness probe is the only data loaded. The [Phase 2.1 fixture package](../fixtures/README.md) defines synthetic accounts, scenario records, reporting counts, and a separate 1,000-complaint profile. Approval is pending for fixture loading or reset. The probe collection provides no login or functional workflow data.

## Readiness results

Final run started at **19:12:57 PKT** on 26 December 2026. The status table records the final outcomes. Earlier failures and retries are retained in the evidence below.

| ID | Check | Status | Actual observation |
| --- | --- | --- | --- |
| ENV-01 | Source baseline | Pass | Tracked application and deployment files match the approved revision. |
| ENV-02 | Node.js and npm | Pass | Node v24.15.0 and npm 11.12.1 available. The installed runtime meets the locked engine ranges. |
| ENV-03 | Backend dependencies | Pass | Lockfile installation and offline top-level dependency listing succeeded, including Mongoose 9.5.0. |
| ENV-04 | Frontend dependencies | Pass | Lockfile installation and offline top-level dependency listing succeeded, including Vite 8.0.13. |
| ENV-05 | MongoDB service | Pass | Dedicated process started on `127.0.0.1:27018` and responded to ping. |
| ENV-06 | Database isolation | Pass | Private data path, loopback listener, and writable single-node replica set verified. |
| ENV-07 | MongoDB connectivity | Pass | Committed and read back a synthetic transaction marker in `dsims_csc422_test`. |
| ENV-08 | Backend availability | Pass | Local API root returned HTTP 200. The backend logged the dedicated database name. |
| ENV-09 | Frontend availability | Pass | Headless Chrome rendered the React registration form at the local frontend. |
| ENV-10 | Frontend-to-backend connectivity | Pass | Chrome recorded HTTP 200 for the registration form's local `GET /campuses`. |
| ENV-11 | CORS | Pass | Preflight returned HTTP 204 and allowed `http://localhost:5173`. |
| ENV-12 | Python Requests | Pass | Imported Requests 2.32.5 in the test virtual environment. |
| ENV-13 | Selenium and browser | Pass | Launched a Selenium 4.39.0 session with Chrome 159.0.8154.113 and ChromeDriver 159.0.8154.112. |
| ENV-14 | Unit tooling | Pass | Jest package 30.2.0 installed and CLI invoked. The CLI reports 30.1.3. |
| ENV-15 | Coverage tooling | Pass | c8 10.1.3 CLI invoked. |
| ENV-16 | JMeter | Pass | JMeter 5.6.3 version command succeeded with Amazon Corretto 17.0.21.1. |
| ENV-17 | Test-only configuration | Pass | Verified both loopback listeners, the dedicated database target, local browser API origin, and process-local test configuration. |
| ENV-18 | Azure and production isolation | Pass | The run targeted loopback services and the dedicated MongoDB disk path. No Azure resource or original database was accessed by the readiness checks. |

**Verdict · Ready.** All 18 environment checks passed. The final run stopped the processes it started. Restart with the commands above when the next milestone is authorized.

## Evidence and readiness history

- [Baseline checks and hashes](../evidence/environment/00-baseline.txt).
- [Initial installation](../evidence/environment/01-installation.txt). The first Java provider returned HTTP 403.
- [Initial readiness](../evidence/environment/02-readiness-initial.txt). Some tools were still installing. MongoDB isolation and a synthetic transaction read-back passed.
- [Readiness after app dependency installation](../evidence/environment/03-readiness-after-install.txt). Local app startup and CORS succeeded. The browser session closed under the sandbox, and Java was still unavailable.
- [Portable Java retry](../evidence/environment/04-java-retry.txt).
- [Final readiness pass](../evidence/environment/05-readiness-final.txt).
- [Post-run source and service verification](../evidence/environment/06-post-verification.txt).

Only sanitized status output is maintained as shared evidence. Runtime logs, archives, the virtual environment, database files, and browser profiles are ignored under `testing/.local/`.
