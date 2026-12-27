"""Start the isolated DSIMS environment and verify local readiness on Windows."""

from contextlib import ExitStack
import ctypes
from ctypes import wintypes
from datetime import datetime
import json
import os
from pathlib import Path
import platform
import secrets
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
from uuid import uuid4


ROOT = Path(__file__).resolve().parents[3]
LOCAL = ROOT / "testing" / ".local"
TOOLS = LOCAL / "tools"
CHROME = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
SUT = "5a7bed38b15f005bcc971c1848d5f8ddbd7f8448"
DB_NAME = "dsims_csc422_test"
DB_PORT = 27018
MONGO_HOST = f"127.0.0.1:{DB_PORT}"
BACKEND = "http://localhost:5000"
FRONTEND = "http://localhost:5173"
REPLICA_SET = "dsims-csc422-local"
DB_URI = f"mongodb://{MONGO_HOST}/{DB_NAME}?replicaSet={REPLICA_SET}&directConnection=true"
NODE = shutil.which("node")
NPM = shutil.which("npm.cmd")
MONGOD = shutil.which("mongod")
MONGOSH = shutil.which("mongosh")
HTTP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
RESULTS = {}


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def command(arguments, cwd=ROOT, env=None, timeout=25):
    result = subprocess.run(arguments, cwd=cwd, env=env, capture_output=True, text=True,
                            encoding="utf-8", errors="replace", timeout=timeout)
    require(result.returncode == 0, f"{Path(arguments[0]).name} exited {result.returncode}")
    return (result.stdout or result.stderr).strip()


def emit(check_id, verdict, detail):
    RESULTS[check_id] = verdict
    print(f"{check_id} | {verdict} | {detail}", flush=True)


def check(check_id, action):
    try:
        emit(check_id, "Pass", action())
        return True
    except Exception as error:
        emit(check_id, "Fail", str(error).splitlines()[0])
        return False


def hardware():
    class Memory(ctypes.Structure):
        _fields_ = [("length", wintypes.DWORD), ("load", wintypes.DWORD)] + [
            (key, ctypes.c_ulonglong) for key in (
                "total", "free", "page_total", "page_free", "virtual_total",
                "virtual_free", "virtual_extra")
        ]
    memory = Memory()
    memory.length = ctypes.sizeof(memory)
    require(ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(memory)), "RAM query failed")
    cpu = command([NODE, "-p", "require('node:os').cpus()[0].model"])
    print(f"Run time: {datetime.now().astimezone().isoformat(timespec='seconds')}")
    print(f"OS: {platform.platform()} ({platform.machine()})")
    print(f"CPU: {cpu.strip()}, {os.cpu_count()} logical processors")
    print(f"RAM: {memory.total / 2**30:.2f} GiB total, {memory.free / 2**30:.2f} GiB available")
    print(f"Workspace drive: {shutil.disk_usage(ROOT).free / 2**30:.2f} GiB free")
    print(f"Git: {command(['git', '--version'])}")
    print(f"Python: {platform.python_version()}")
    print(f"MongoDB: {command([MONGOD, '--version']).splitlines()[0]}")
    print(f"mongosh: {command([MONGOSH, '--version'])}")


def baseline():
    tracked = ["backend", "frontend", ".github"]
    require(not command(["git", "diff", "--name-only", SUT, "--", *tracked]),
            "Tracked application or deployment paths differ from the pinned baseline")
    require(not command(["git", "ls-files", "--others", "--exclude-standard", "--", *tracked]),
            "Unexpected untracked application or deployment files")
    return f"Application and workflows match {SUT}; checkout {command(['git', 'rev-parse', 'HEAD'])}"


def installed(package_dir, package):
    folder = ROOT / package_dir
    env = {**os.environ, "npm_config_cache": str(LOCAL / "npm-cache")}
    command([NPM, "ls", "--depth=0", "--offline"], folder, env, timeout=60)
    unit = f"node_modules/{package}"
    lock = json.loads((folder / "package-lock.json").read_text(encoding="utf-8"))
    actual = json.loads((folder / unit / "package.json").read_text(encoding="utf-8"))["version"]
    require(actual == lock["packages"][unit]["version"], f"{package} does not match the lockfile")
    return f"npm ls --depth=0 --offline succeeded; {package} {actual} matches lockfile"


def mongo(script):
    env = {**os.environ, "MONGOSH_DISABLE_TELEMETRY": "1"}
    endpoint = f"mongodb://{MONGO_HOST}/admin?directConnection=true&serverSelectionTimeoutMS=2000"
    return command([MONGOSH, "--quiet", "--norc", endpoint, "--eval", script],
                   env=env, timeout=18)


def mongo_guard(data):
    safe_path = json.dumps(str(data).replace("\\", "/").lower())
    return (
        "const config = db.adminCommand({getCmdLineOpts:1}).parsed; "
        f"if (config.net.port !== {DB_PORT} || config.net.bindIp !== '127.0.0.1' || "
        f"config.replication.replSet !== '{REPLICA_SET}' || "
        f"config.storage.dbPath.replaceAll(String.fromCharCode(92), '/').toLowerCase() !== {safe_path}) "
        "throw Error('Dedicated MongoDB target mismatch'); "
    )


def prepare_replica(data):
    guard = mongo_guard(data)
    mongo(guard + f"""
      try {{
        const status = db.adminCommand({{replSetGetStatus:1}});
        if (status.set !== '{REPLICA_SET}') throw Error('Replica-set name mismatch');
      }} catch (error) {{
        if (error.code !== 94) throw error;
        const init = rs.initiate({{_id:'{REPLICA_SET}',members:[{{_id:0, host:'{MONGO_HOST}'}}]}});
        if (!init.ok) throw Error('Replica-set initialization failed');
      }}
      print('Dedicated MongoDB instance verified');
    """)
    wait_until(lambda: mongo(guard + "if (!db.hello().isWritablePrimary) throw Error('No primary'); print('primary');"), 45)
    return f"{MONGO_HOST}, private dbPath, writable single-node replica set {REPLICA_SET}"


def database_probe(data):
    probe_id = uuid4().hex
    return mongo(mongo_guard(data) + f"""
      const session = db.getMongo().startSession();
      const target = session.getDatabase('{DB_NAME}');
      if (target.getName() !== '{DB_NAME}' || !db.hello().isWritablePrimary)
        throw Error('Database name or primary guard failed');
      session.startTransaction();
      target.ccp_environment_probe.insertOne({{_id:'{probe_id}', kind:'synthetic-readiness'}});
      session.commitTransaction();
      if (target.ccp_environment_probe.findOne({{_id:'{probe_id}'}})?.kind !== 'synthetic-readiness')
        throw Error('Read after transaction failed');
      session.endSession();
      print('dsims_csc422_test ping, synthetic transaction commit and read-back succeeded');
    """)


def port_free(port):
    with socket.socket() as listener:
        listener.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        listener.bind(("127.0.0.1", port))


def verify_listener(child, port):
    matches = []
    for line in command(["netstat.exe", "-ano", "-p", "tcp"]).splitlines():
        fields = line.split()
        if len(fields) == 5 and fields[-2:] == ["LISTENING", str(child.pid)]:
            if fields[1].rsplit(":", 1)[-1] == str(port):
                matches.append(fields[1])
    require(matches == [f"127.0.0.1:{port}"], f"Could not verify the private listener on port {port}")


def stop(child):
    if child.poll() is None:
        child.terminate()
        child.wait(timeout=15)


def shutdown_mongo(child, data):
    if child.poll() is None:
        try:
            mongo(mongo_guard(data) + "db.adminCommand({shutdown:1});")
        except RuntimeError:
            # Shutdown normally closes the client's connection.
            pass
        try:
            child.wait(timeout=5)
        except subprocess.TimeoutExpired:
            pass


def process(stack, name, args, cwd, env):
    stream = stack.enter_context((LOCAL / f"{name}-runtime.log").open("wb"))
    child = subprocess.Popen(args, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                             stdout=stream, stderr=subprocess.STDOUT,
                             creationflags=subprocess.CREATE_NO_WINDOW)
    stack.callback(stop, child)
    return child


def wait_until(action, seconds=40, child=None):
    deadline = time.monotonic() + seconds
    while True:
        if child is not None:
            require(child.poll() is None, f"Local process exited {child.returncode}; see ignored runtime log")
        try:
            return action()
        except Exception:
            if time.monotonic() >= deadline:
                raise
            time.sleep(0.65)


def http_status(url, headers=None, method="GET", expected=200):
    require(url.startswith((BACKEND + "/", FRONTEND + "/")), "Refusing nonlocal HTTP request")
    with HTTP.open(urllib.request.Request(url, headers=headers or {}, method=method), timeout=10) as response:
        require(response.status == expected, f"Expected HTTP {expected}, received {response.status}")
        return dict(response.headers.items()), response.read().decode("utf-8")


def browser_checks():
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC

    driver_path = TOOLS / "chromedriver-win64" / "chromedriver.exe"
    require(driver_path.is_file(), "ChromeDriver is missing")
    options = webdriver.ChromeOptions()
    options.binary_location = str(CHROME)
    options.set_capability("goog:loggingPrefs", {"performance": "ALL"})
    for arg in (
        "--headless=new", "--no-first-run", "--disable-default-apps",
        "--disable-gpu", "--disable-background-networking",
        "--proxy-server=127.0.0.1:9", "--proxy-bypass-list=localhost;127.0.0.1;[::1]",
        f"--user-data-dir={LOCAL / ('chrome-profile-' + uuid4().hex)}",
    ):
        options.add_argument(arg)
    service = Service(str(driver_path), log_output=str(LOCAL / "chromedriver-runtime.log"))
    with webdriver.Chrome(service=service, options=options) as browser:
        caps = browser.capabilities
        driver_version = " ".join(command([str(driver_path), "--version"]).split()[:2])
        emit("ENV-13", "Pass", f"Selenium {command([sys.executable, '-c', 'import selenium; print(selenium.__version__)'])}; "
             f"Chrome {caps['browserVersion']}; {driver_version}")
        browser.set_page_load_timeout(25)
        browser.get(FRONTEND + "/register")
        WebDriverWait(browser, 15).until(EC.presence_of_element_located((By.NAME, "campus_id")))
        emit("ENV-09", "Pass", "Local Chrome rendered the React registration form")

        def campus_get(driver):
            for entry in driver.get_log("performance"):
                event = json.loads(entry["message"])["message"]
                if event["method"] != "Network.responseReceived":
                    continue
                response = event["params"]["response"]
                if response["url"] == BACKEND + "/campuses" and response["status"] == 200:
                    return True
            return False

        WebDriverWait(browser, 15).until(campus_get)
        emit("ENV-10", "Pass", "React registration made a local GET /campuses and Chrome recorded HTTP 200")


def show_js(tool):
    manifest = TOOLS / "javascript" / "node_modules" / tool / "package.json"
    package = json.loads(manifest.read_text(encoding="utf-8"))
    cli = package["bin"][tool] if isinstance(package["bin"], dict) else package["bin"]
    version = command([NODE, str(manifest.parent / cli), "--version"])
    return f"{tool} package {package['version']}; CLI reports {version}"


def jmeter_version():
    java_candidates = list(TOOLS.glob("*/bin/java.exe"))
    java = shutil.which("java") or (str(java_candidates[0]) if java_candidates else None)
    require(java is not None, "Java runtime is missing")
    jar = TOOLS / "apache-jmeter-5.6.3" / "bin" / "ApacheJMeter.jar"
    require(jar.is_file(), "Apache JMeter archive is missing")
    version = command([java, "-version"]).splitlines()[0]
    meter = command([java, f"-Duser.home={LOCAL}", "-jar", str(jar), "-v"], LOCAL, timeout=35)
    require("5.6.3" in meter, "Unexpected JMeter version")
    return f"{version}; Apache JMeter 5.6.3 version command succeeded"


def main():
    LOCAL.mkdir(parents=True, exist_ok=True)
    hardware()
    source_ok = check("ENV-01", baseline)
    check("ENV-02", lambda: f"Node {command([NODE, '--version'])}; npm {command([NPM, '--version'])}")
    backend_ok = check("ENV-03", lambda: installed("backend", "mongoose"))
    frontend_ok = check("ENV-04", lambda: installed("frontend", "vite"))
    check("ENV-12", lambda: "Requests " + command([sys.executable, "-c", "import requests; print(requests.__version__)"]))
    check("ENV-14", lambda: show_js("jest"))
    check("ENV-15", lambda: show_js("c8"))
    check("ENV-16", jmeter_version)
    data = LOCAL / "mongo-data"
    data.mkdir(exist_ok=True)
    mongo_ready = False
    if not source_ok:
        emit("ENV-05", "Blocked", "Readiness startup requires the pinned application baseline")
    with ExitStack() as stack:
        if source_ok:
            def boot_mongo():
                port_free(DB_PORT)
                child = process(stack, "mongodb", [MONGOD, "--bind_ip", "127.0.0.1", "--port", str(DB_PORT),
                                "--dbpath", str(data), "--replSet", REPLICA_SET,
                                "--wiredTigerCacheSizeGB", "0.25"], ROOT, os.environ)
                wait_until(lambda: mongo("if (!db.adminCommand({ping:1}).ok) throw Error('Ping failed');"),
                           child=child)
                stack.callback(shutdown_mongo, child, data)
                verify_listener(child, DB_PORT)
                return f"Dedicated mongod PID {child.pid} started on {MONGO_HOST}"
            if check("ENV-05", boot_mongo) and check("ENV-06", lambda: prepare_replica(data)):
                mongo_ready = check("ENV-07", lambda: database_probe(data))

        if mongo_ready and backend_ok and frontend_ok:
            def boot_app():
                port_free(5000)
                port_free(5173)
                env = {**os.environ, "MONGO_URI": DB_URI, "JWT_SECRET": secrets.token_urlsafe(48),
                       "FRONTEND_URL": FRONTEND, "PORT": "5000", "VITE_API_URL": BACKEND}
                env.pop("NODE_OPTIONS", None)
                require(env["MONGO_URI"].startswith(f"mongodb://{MONGO_HOST}/{DB_NAME}?"),
                        "Unexpected application database target")
                backend = process(stack, "backend", [NODE, "--require",
                                  str(Path(__file__).with_name("bind-backend-loopback.cjs")), "server.js"],
                                  ROOT / "backend", env)
                def db_connected():
                    log = (LOCAL / "backend-runtime.log").read_text(encoding="utf-8", errors="replace")
                    require(f"Connected DB: {DB_NAME}" in log, "App did not log the dedicated database")
                wait_until(db_connected, child=backend)
                _, body = wait_until(lambda: http_status(BACKEND + "/"), child=backend)
                require("DSIMS Backend Running" in body, "Unexpected response on backend port")
                verify_listener(backend, 5000)
                emit("ENV-08", "Pass", "Local backend root returned HTTP 200 and logged dsims_csc422_test")
                frontend = process(stack, "frontend", [NODE, "node_modules/vite/bin/vite.js", "--host",
                                   "127.0.0.1", "--port", "5173", "--strictPort"],
                                   ROOT / "frontend", env)
                wait_until(lambda: http_status(FRONTEND + "/"), child=frontend)
                verify_listener(frontend, 5173)
                return "Loopback app listeners, process-local JWT, MongoDB target and VITE_API_URL verified"
            if check("ENV-17", boot_app):
                def cors():
                    headers, _ = http_status(BACKEND + "/campuses",
                                             {"Origin": FRONTEND, "Access-Control-Request-Method": "GET"},
                                             method="OPTIONS", expected=204)
                    allow = {k.lower(): v for k, v in headers.items()}
                    require(allow.get("access-control-allow-origin") == FRONTEND, "CORS origin mismatch")
                    return f"Local preflight HTTP 204; allowed origin {FRONTEND}"
                check("ENV-11", cors)
                try:
                    browser_checks()
                except Exception as error:
                    unmet = next((k for k in ("ENV-13", "ENV-09", "ENV-10") if k not in RESULTS), None)
                    if unmet:
                        emit(unmet, "Fail", f"{type(error).__name__}: {str(error).splitlines()[0] if str(error) else 'readiness condition timed out'}")
                emit("ENV-18", "Pass", "All readiness traffic and writes targeted loopback test services; no Azure access or deployment action")
        for n in range(1, 19):
            key = f"ENV-{n:02}"
            if key not in RESULTS:
                emit(key, "Blocked", "An earlier local environment prerequisite was unmet")
        if "--serve" in sys.argv and RESULTS["ENV-17"] == "Pass":
            print("Local test environment running. Press Ctrl+C to stop these processes.", flush=True)
            try:
                while True:
                    time.sleep(2)
            except KeyboardInterrupt:
                pass
    print("Readiness processes started by this command were stopped.", flush=True)
    return int(any(x != "Pass" for x in RESULTS.values()))


if __name__ == "__main__":
    sys.exit(main())
