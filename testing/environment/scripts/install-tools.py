"""Install Phase 1 dependencies from the repository root on Windows."""

from concurrent.futures import ThreadPoolExecutor, as_completed
from hashlib import sha256, sha512
from pathlib import Path
from zipfile import ZipFile
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request


ROOT = Path(__file__).resolve().parents[3]
LOCAL = ROOT / "testing" / ".local"
TOOLS = LOCAL / "tools"
DOWNLOADS = LOCAL / "downloads"
CHROME = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
NPM = shutil.which("npm.cmd")


def run(label, args, cwd=ROOT, env=None):
    result = subprocess.run(args, cwd=cwd, env=env, capture_output=True, text=True,
                            encoding="utf-8", errors="replace")
    detail = result.stdout.splitlines() + result.stderr.splitlines()
    # Keep tool diagnostics locally. Shared evidence is collected separately.
    (LOCAL / f"{label}.log").write_text("\n".join(detail), encoding="utf-8")
    if result.returncode:
        raise RuntimeError(f"{label} exited {result.returncode}; see testing/.local/{label}.log")
    return label


def get_json(url):
    with urllib.request.urlopen(url, timeout=50) as response:
        return json.load(response)


def download_zip(url, name, digest=None, expected=None):
    archive_path = DOWNLOADS / name
    with urllib.request.urlopen(url, timeout=75) as source, archive_path.open("wb") as target:
        shutil.copyfileobj(source, target)
    if digest:
        with archive_path.open("rb") as source:
            checksum = digest()
            for chunk in iter(lambda: source.read(1024 * 1024), b""):
                checksum.update(chunk)
        if checksum.hexdigest() != expected.lower():
            raise RuntimeError(f"Checksum mismatch for {name}")
    with ZipFile(archive_path) as archive:
        archive.extractall(TOOLS)


def app_dependencies(component):
    env = {**os.environ, "npm_config_cache": str(LOCAL / "npm-cache")}
    return run(f"{component}-npm-ci", [NPM, "ci", "--no-audit", "--no-fund", "--fetch-retries=1"],
               ROOT / component, env)


def js_tools():
    env = {**os.environ, "npm_config_cache": str(LOCAL / "npm-cache")}
    prefix = TOOLS / "javascript"
    prefix.mkdir(exist_ok=True)
    return run("javascript-tools", [NPM, "install", "--prefix", str(prefix), "--no-audit",
                                    "--no-fund", "--save-exact", "jest@30.2.0", "c8@10.1.3"], env=env)


def python_tools():
    env_dir = LOCAL / "venv"
    executable = env_dir / "Scripts" / "python.exe"
    if not executable.is_file():
        run("python-venv", [sys.executable, "-m", "venv", str(env_dir)])
    env = {**os.environ, "PIP_CACHE_DIR": str(LOCAL / "pip-cache")}
    return run("python-tools", [str(executable), "-m", "pip", "--disable-pip-version-check",
                                "install", "requests==2.32.5", "selenium==4.39.0"], env=env)


def jmeter():
    version = "5.6.3"
    name = f"apache-jmeter-{version}.zip"
    if not (TOOLS / f"apache-jmeter-{version}" / "bin" / "ApacheJMeter.jar").is_file():
        checksum_url = f"https://www.apache.org/dist/jmeter/binaries/{name}.sha512"
        with urllib.request.urlopen(checksum_url, timeout=45) as response:
            expected = re.search(r"(?i)\b[0-9a-f]{128}\b", response.read().decode()).group()
        download_zip(f"https://dlcdn.apache.org/jmeter/binaries/{name}", name, sha512, expected)
    return "Apache JMeter 5.6.3 archive"


def java():
    if shutil.which("java") or list(TOOLS.glob("*/bin/java.exe")):
        return "existing Java"
    name = "amazon-corretto-17-x64-windows-jdk.zip"
    base = "https://corretto.aws/downloads/"
    with urllib.request.urlopen(base + "latest_sha256/" + name, timeout=45) as response:
        expected = re.search(r"(?i)\b[0-9a-f]{64}\b", response.read().decode()).group()
    download_zip(base + "latest/" + name, name, sha256, expected)
    return "Amazon Corretto 17 archive (SHA-256 verified)"


def chrome_driver():
    if not CHROME.is_file():
        raise RuntimeError("Google Chrome was not found at the standard installation path")
    version = subprocess.check_output(
        ["powershell.exe", "-NoProfile", "-Command",
         f"(Get-Item -LiteralPath '{CHROME}').VersionInfo.ProductVersion"], text=True).strip()
    build = version.rsplit(".", 1)[0]
    milestone = version.split(".")[0]
    dashboard = "https://googlechromelabs.github.io/chrome-for-testing/"
    builds = get_json(dashboard + "latest-patch-versions-per-build-with-downloads.json")["builds"]
    release = builds.get(build)
    if release is None:
        releases = get_json(dashboard + "latest-versions-per-milestone-with-downloads.json")
        release = releases["milestones"].get(milestone)
    if release is None:
        raise RuntimeError(f"No ChromeDriver found for installed Chrome milestone {milestone}")
    driver = next(x for x in release["downloads"]["chromedriver"] if x["platform"] == "win64")
    download_zip(driver["url"], "chromedriver-win64.zip")
    return f"ChromeDriver {release['version']} for Chrome {version}"


def main():
    if not NPM:
        raise SystemExit("npm.cmd is required")
    TOOLS.mkdir(parents=True, exist_ok=True)
    DOWNLOADS.mkdir(exist_ok=True)
    actions = {
        "backend": lambda: app_dependencies("backend"),
        "frontend": lambda: app_dependencies("frontend"),
        "javascript": js_tools,
        "python": python_tools,
        "jmeter": jmeter,
        "java": java,
        "browser": chrome_driver,
    }
    selected = sys.argv[1:] or list(actions)
    failed = False
    with ThreadPoolExecutor(max_workers=3) as executor:
        work = {executor.submit(actions[name]): name for name in selected}
        for job in as_completed(work):
            name = work[job]
            try:
                print(f"{name}: installed/available — {job.result()}", flush=True)
            except Exception as error:
                failed = True
                print(f"{name}: {error}", flush=True)
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
