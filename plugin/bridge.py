#!/usr/bin/env python3
"""Bounded IPC adapter. This helper never installs packages or runs ADB itself."""
import hashlib
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

LIMIT = 262144
BUS = ["busctl", "--user", "--json=short", "--timeout=4s", "--auto-start=no", "call"]
SERVICE = "org.omarchy.Phonelink"
OBJECT = [SERVICE, "/Phonelink", SERVICE]

def run(args, timeout=4):
    # Spill large command output to a temporary file, keeping it outside the shell process.
    try:
        with tempfile.TemporaryFile() as output:
            result = subprocess.run(args, stdout=output, stderr=subprocess.DEVNULL, timeout=timeout)
            output.seek(0)
            data = output.read(LIMIT + 1)
            if len(data) > LIMIT:
                return 1, ""
            return result.returncode, data.decode("utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        return 124, ""
    except OSError:
        return 1, ""

def backend_path():
    candidates = [shutil.which("phonelink"), str(Path.home()/".local/lib/phonelink/phonelink"), "/usr/bin/phonelink"]
    for candidate in candidates:
        if candidate and Path(candidate).is_file() and os.access(candidate, os.X_OK):
            return candidate
    return None

def lease_path():
    return Path(os.environ.get("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}"))/"phonelink-plugin-active"

def renew_lease():
    target = lease_path()
    if not target.parent.is_dir():
        return False
    try:
        with tempfile.NamedTemporaryFile(mode="w", dir=target.parent, prefix=".phonelink-lease-", delete=False) as file:
            temporary = Path(file.name)
            file.write(str(int(time.time()) + 25))
        os.replace(temporary, target)
        return True
    except OSError:
        if "temporary" in locals():
            temporary.unlink(missing_ok=True)
        return False

def sanitize_state(state):
    if not isinstance(state, dict):
        raise ValueError("Invalid state")
    required = ("usbReady", "wirelessReady", "running", "pluginIntegration")
    if any(type(state.get(key)) is not bool for key in required):
        raise ValueError("Unsupported state contract")
    # No device identifiers, history or untrusted strings enter tooltips or the shell.
    return {key: state[key] for key in required}

VERSION = re.compile(r"^\d+(\.\d+){0,3}$")

def version_tuple(text):
    return tuple(int(part) for part in text.split(".")) if VERSION.match(text or "") else None

def target_version():
    try:
        value = json.loads((Path(__file__).resolve().parent.parent/"manifest.json").read_text()).get("version", "")
    except (OSError, ValueError, AttributeError):
        return ""
    return value if VERSION.match(str(value)) else ""

def binary_key(path):
    if not path:
        return ""
    # The per-user launcher is a wrapper, so include the actual executable too.
    candidates = [Path(path)]
    if Path(path) == Path.home()/".local/bin/phonelink":
        candidates.append(Path.home()/".local/lib/phonelink/phonelink")
    fingerprints = []
    for candidate in candidates:
        try:
            info = candidate.stat()
            fingerprints.append((info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns))
        except OSError:
            return ""
    return hashlib.sha256(repr(fingerprints).encode()).hexdigest()

def versions(path, cached_key="", cached_version=""):
    key = binary_key(path)
    # Only well-formed version numbers reach the shell; anything else reads as unknown.
    if key and key == cached_key and VERSION.fullmatch(cached_version):
        installed = cached_version
    else:
        installed = run([path, "--version"])[1].strip() if path else ""
    installed = installed if VERSION.match(installed) else ""
    target = target_version()
    have, want = version_tuple(installed), version_tuple(target)
    return {"version": installed, "target": target, "outdated": bool(have and want and have < want), "binaryKey": key}

def backend_state(path):
    if not path:
        return {"available": False, "code": "missing"}
    code, output = run(BUS + OBJECT + ["Status"], timeout=1.5)
    if code == 124:
        return {"available": False, "code": "busy"}
    if code:
        owner_code, owner = run(BUS + [
            "org.freedesktop.DBus", "/org/freedesktop/DBus", "org.freedesktop.DBus",
            "NameHasOwner", "s", SERVICE,
        ], timeout=1)
        try:
            if owner_code == 0 and json.loads(owner) == {"type": "b", "data": [False]}:
                return {"available": False, "code": "stopped"}
        except ValueError:
            pass
        return {"available": False, "code": "busy"}
    try:
        response = json.loads(output)
        state = json.loads(response["data"][0])
        if not isinstance(state, dict) or state.get("pluginIntegration") is not True:
            return {"available": False, "code": "upgrade"}
        sanitized = sanitize_state(state)
    except (ValueError, TypeError, KeyError, IndexError):
        return {"available": False, "code": "unavailable"}
    if not renew_lease():
        return {"available": False, "code": "runtime"}
    return {"available": True, "code": "ready", "state": sanitized}

def status(cached_key="", cached_version=""):
    path = backend_path()
    return {**backend_state(path), **versions(path, cached_key, cached_version)}

def open_panel(title="Phonelink", notice="Install the Phonelink backend using bin/install-user, then enable phonelink.service."):
    state = status()
    path = backend_path()
    if path and state["code"] == "stopped":
        code, _ = run(["systemctl", "--user", "start", "phonelink.service"], 6)
        if code == 0:
            state = status()
        else:
            state = {"available": False, "code": "serviceError"}
    if state["available"] and path:
        code, _ = run(BUS + OBJECT + ["Show"], timeout=1.5)
        if code:
            return {"available": False, "code": "unavailable"}
        return state
    # Notification text comes from the plugin's own catalogs, never backend output.
    if shutil.which("notify-send"):
        run(["notify-send", "--app-name=Phonelink", title[:128], notice[:1000]])
    return state

def main(argv):
    action = argv[1] if len(argv) > 1 else "status"
    if action == "status":
        response = status(*argv[2:4])
    elif action == "open":
        response = open_panel(*(argv[2:4]))
    else:
        response = {"available": False, "code": "unavailable"}
    print(json.dumps(response, separators=(",", ":")))
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))
