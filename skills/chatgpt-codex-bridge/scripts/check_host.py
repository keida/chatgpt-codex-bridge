"""Read-only prerequisite checks for the existing Windows Bridge installation."""
import argparse
import ctypes
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys


SOURCE_HASHES = {
    "bridge.py": "6174bfe13bee78e0ed902f52c937406119923e0518a655910bc06a861d00b8d4",
    "observe-ui.ps1": "8def261c970c2f177c93c410900c95ca76964c1352cd829652af1c36accedc28",
}
POLICY_FILES = (
    ".codex/AGENTS.md",
    ".codex/config.toml",
    ".codex/skills/boss-worker-control/SKILL.md",
    ".codex/skills/boss-worker-control/references/packets.md",
    ".agents/skills/d-ai/SKILL.md",
)
PACKAGE_COMMAND = (
    "[Console]::OutputEncoding=[Text.UTF8Encoding]::new($false);"
    "$ErrorActionPreference='Stop';"
    "Get-AppxPackage -Name OpenAI.Codex | "
    "Select-Object -First 1 InstallLocation,Version | ConvertTo-Json -Compress"
)


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def directory(path):
    require(path.is_absolute(), "An absolute filesystem path is required: " + str(path))
    require(path.is_dir(), "Existing directory is missing: " + str(path))
    return path.resolve(strict=True)


def runtime_entry(root, name):
    # v0.1 locates its observer and ledger relative to the resolved bridge.py.
    path = root / name
    require(path.resolve(strict=True) == path, "Runtime entry is redirected: " + str(path))
    return path


def readable_file(path, expected_hash=None):
    require(path.is_file(), "Required file is missing: " + str(path))
    actual_hash = hashlib.sha256(path.read_bytes()).hexdigest()
    if expected_hash:
        require(actual_hash == expected_hash, "Original source SHA256 does not match: " + str(path))
        return "Original source SHA256 matches: " + str(path)
    return "File is present and readable: " + str(path)


def identity():
    require(os.name == "nt" and sys.platform == "win32",
            "Windows is required; host checks were not attempted.")
    from ctypes import wintypes

    shell = ctypes.WinDLL("shell32", use_last_error=True)
    shell.IsUserAnAdmin.argtypes = []
    shell.IsUserAnAdmin.restype = wintypes.BOOL
    require(not shell.IsUserAnAdmin(), "Run as the normal Windows user, without elevation.")
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.ProcessIdToSessionId.argtypes = [wintypes.DWORD, ctypes.POINTER(wintypes.DWORD)]
    kernel.ProcessIdToSessionId.restype = wintypes.BOOL
    session = wintypes.DWORD()
    if not kernel.ProcessIdToSessionId(os.getpid(), ctypes.byref(session)):
        raise ctypes.WinError(ctypes.get_last_error())
    require(session.value > 0, "An interactive Windows user session is required.")
    return "Nonadministrator token in Windows session " + str(session.value)


def interpreter():
    require(sys.version_info.major == 3 and sys.version_info.minor >= 7,
            "Python 3.7 or newer is required by the source APIs; runtime compatibility is unverified.")
    require(Path(sys.executable).is_absolute() and Path(sys.executable).is_file(),
            "The current Python executable must be an existing absolute file.")
    return sys.executable + " (Python " + sys.version.split()[0] + ")"


def codex_package():
    result = subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", PACKAGE_COMMAND],
        capture_output=True, encoding="utf-8-sig", timeout=10, check=True,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    require(result.stdout.strip(), "OpenAI.Codex was not found for the current user.")
    package = json.loads(result.stdout)
    require(isinstance(package, dict) and package.get("InstallLocation"),
            "OpenAI.Codex package metadata lacks an installation path.")
    binary = Path(package["InstallLocation"]) / "app/resources/codex.exe"
    require(binary.is_absolute() and binary.is_file(), "Codex executable is missing: " + str(binary))
    return {"binary": str(binary), "version": str(package.get("Version", "UNKNOWN"))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--bridge-home", default=os.environ.get("CHATGPT_CODEX_BRIDGE_HOME"),
        help="Absolute existing runtime directory; defaults to CHATGPT_CODEX_BRIDGE_HOME, then the original directory under the current user's Documents.",
    )
    args = parser.parse_args()
    checks = []

    def check(name, operation):
        try:
            value = operation()
            detail = json.dumps(value) if isinstance(value, dict) else str(value)
            checks.append({"name": name, "passed": True, "detail": detail})
            return value
        except Exception as error:
            checks.append({"name": name, "passed": False, "detail": str(error)})
            return None

    root = None
    package = None
    home = None
    if check("windows.identity", identity) and check("python.interpreter", interpreter):
        home = check("user.profile", lambda: directory(Path.home()))
    if home:
        requested_root = args.bridge_home
        if requested_root is None:
            requested_root = home / "Documents/D-AI-Handoff-Lab/chatgpt-codex-bridge-v01-20261128"
        root = check("runtime.directory", lambda: directory(Path(requested_root)))
        if root:
            check("runtime.README.md", lambda: readable_file(runtime_entry(root, "README.md")))
            for name in SOURCE_HASHES:
                check("runtime." + name, lambda name=name: readable_file(runtime_entry(root, name), SOURCE_HASHES[name]))
            check("runtime.evidence", lambda: directory(runtime_entry(root, "evidence")))
        for relative_path in POLICY_FILES:
            check("policy." + relative_path, lambda relative_path=relative_path: readable_file(home / relative_path))
        package = check("codex.current-user-package", codex_package)

    failed = sum(not item["passed"] for item in checks)
    print(json.dumps({
        "status": "HOST_PREREQUISITES_PRESENT" if failed == 0 else "HOLD_HOST_PREREQUISITES",
        "runtimeCompatibility": "NOT_VERIFIED",
        "workerPermissions": "NOT_VERIFIED",
        "receiptContinuity": "NOT_VERIFIED",
        "bridgeHome": str(root) if root else None,
        "pythonExe": sys.executable,
        "pythonVersion": sys.version.split()[0],
        "codexPackage": package,
        "failedChecks": failed,
        "checks": checks,
        "note": "Prerequisites only. Binding, account/thread state, UI, authorization, receipt contents and write access were not verified. No runtime, ledger, or configuration files were written.",
    }, ensure_ascii=True))


if __name__ == "__main__":
    main()
