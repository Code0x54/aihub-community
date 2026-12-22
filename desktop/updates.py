"""Windows release updater. Run with the private runtime, outside the workspace."""
import contextlib
import ctypes
import hashlib
import io
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import sys
import time
from urllib.parse import urlsplit
import urllib.request
import zipfile

BASE = Path(__file__).resolve().parent
STATE = BASE / ".desktop-updates"
VERSION = "0.3.0"
PUBLIC = "08ce2376aad6968cc397b0561f351803ec1aa20940f19c09f0e17b4dbb6a8f74"
RELEASES = "https://github.com/Code0x54/aihub-community/releases/"
INDEX = "desktop-release.json"
LIMIT = 8 * 1024 * 1024


def require(value):
    if not value:
        raise ValueError("Desktop update check failed")


def local(p):
    require(p.is_relative_to(BASE) and ".." not in p.parts)
    for part in (p, *p.parents):
        require(not part.is_symlink() and not part.is_junction())
        if part.is_file():
            require(part.stat().st_nlink == 1)
    return p


def write(p, data):
    temp = local(p.with_name("." + secrets.token_hex(12) + ".tmp"))
    with temp.open("xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    try:
        temp.replace(local(p))
    finally:
        temp.unlink(missing_ok=True)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def version(s):
    require(re.fullmatch(r"(?:0|[1-9]\d{0,5})(?:\.(?:0|[1-9]\d{0,5})){2}", s, re.ASCII))
    return tuple(map(int, s.split(".")))


@contextlib.contextmanager
def lock(name, shared=False):
    # Readers are running windows. Only an exclusive writer can replace files.
    import _winapi as w
    path = local(STATE / name)
    handle = w.CreateFile(str(path), 0x80000000, 1 if shared else 0, 0, 4, 0x80, 0)
    try:
        yield handle
    finally:
        w.CloseHandle(handle)


def url_ok(url):
    u = urlsplit(url)
    require(u.scheme == "https" and u.netloc in (
        "github.com", "release-assets.githubusercontent.com", "objects.githubusercontent.com"))
    if u.netloc == "github.com":
        require(url.startswith(RELEASES))


class Redirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        url_ok(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(url, limit):
    url_ok(url)
    client = urllib.request.build_opener(urllib.request.ProxyHandler({}), Redirects())
    req = urllib.request.Request(url, headers={"User-Agent": "AIHub-Windows-Updater", "Cache-Control": "no-cache"})
    with client.open(req, timeout=8) as r:
        url_ok(r.url)
        require(r.status == 200)
        raw = r.read(limit + 1)
        require(0 < len(raw) <= limit)
        return raw


def signed(raw):
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    require(len(raw) <= 2048)
    meta = json.loads(raw)
    sig = bytes.fromhex(meta.pop("signature"))
    canonical = json.dumps(meta, sort_keys=True, separators=(",", ":")).encode()
    Ed25519PublicKey.from_public_bytes(bytes.fromhex(PUBLIC)).verify(sig, canonical)
    require(meta["product"] == "aihub-community-win-x64-v1")
    require(type(meta["size"]) is int and 0 < meta["size"] <= LIMIT)
    require(re.fullmatch("[a-f0-9]{64}", meta["sha256"]))
    version(meta["version"])
    return meta


def check_zip(meta, raw):
    require(len(raw) == meta["size"] and sha(raw) == meta["sha256"])
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        require(len(z.namelist()) == len(set(z.namelist())) <= 200)
        require(sum(e.file_size for e in z.infolist()) <= 4 * LIMIT)
        release = json.loads(z.read(INDEX))
        require(release["version"] == meta["version"])
        require(set(z.namelist()) == set(release["files"]) | {INDEX})
        for name, digest in release["files"].items():
            require(sha(z.read(name)) == digest)
        return {n: z.read(n) for n in z.namelist()}


def note(state):
    write(STATE / "status", state.encode("ascii"))


def enabled():
    return not local(STATE / "off").exists()


def check(manual=False):
    with lock("network"):
        stamp = local(STATE / "last")
        if not enabled() or local(STATE / "pending").exists():
            return
        if not manual and stamp.exists() and 0 <= time.time() - stamp.stat().st_mtime < 86400:
            return
        note("checking")
        try:
            raw = fetch(RELEASES + "latest/download/AIHub-Update.json", 2048)
            meta = signed(raw)
            if version(meta["version"]) < version(VERSION):
                # A local preview or a withdrawn release must never downgrade.
                note("current")
                write(stamp,b"")
                return
            if version(meta["version"]) > version(VERSION):
                archive = fetch(RELEASES + "download/v" + meta["version"] + "/AIHub-Desktop.zip", meta["size"])
                check_zip(meta, archive)
                if not enabled():
                    return
                write(STATE / "package.zip", archive)
                write(STATE / "pending", raw)
                note("ready")
            else:
                note("current")
            write(stamp, b"")
        except Exception:
            note("failed")
            raise


def paths(record):
    # This channel updates only the existing desktop payload. No data or runtime migration.
    files = record["files"]
    require(1 <= len(files) <= 200)
    for n, h in files.items():
        require(re.fullmatch(r"(?:ui/|Notices/[A-Za-z0-9_.-]+/|Notices/)?[A-Za-z0-9_-][A-Za-z0-9_.-]*", n))
        require(re.fullmatch("[a-f0-9]{64}", h))
        require(n != INDEX and not n.endswith("."))
    require(len(set(n.lower() for n in files)) == len(files))
    return set(files) | {INDEX}


def recover():
    marker = local(STATE / "transaction")
    if not marker.exists():
        return
    rollback = local(STATE / "previous")
    old = json.loads(local(rollback / INDEX).read_bytes())
    names = paths(old)
    changed = json.loads(marker.read_bytes())
    require(set(changed) <= names)
    for n in changed:
        saved = local(rollback / n).read_bytes()
        require(n == INDEX or sha(saved) == old["files"][n])
        require(sha(local(BASE / n).read_bytes()) in (sha(saved), changed[n]))
    for n in changed:
        saved = local(rollback / n).read_bytes()
        if sha(local(BASE / n).read_bytes()) != sha(saved):
            write(BASE / n, saved)
    marker.unlink()
    local(STATE / "pending").unlink(missing_ok=True)
    local(STATE / "last").unlink(missing_ok=True)
    note("failed")


def apply():
    recover()
    pending = local(STATE / "pending")
    if not enabled() or not pending.exists() or local(BASE / "MyHub/update.pending").exists():
        return
    try:
        meta = signed(pending.read_bytes())
        old = json.loads(local(BASE / INDEX).read_bytes())
        require(version(meta["version"]) > version(old["version"]) == version(VERSION))
        payload = check_zip(meta, local(STATE / "package.zip").read_bytes())
        require(paths(old) == set(payload))
        for n, h in old["files"].items():
            if sha(local(BASE / n).read_bytes()) != h:
                note("modified")
                return
        require(shutil.disk_usage(BASE).free > 8 * LIMIT)
        changed = {}
        prev = local(STATE / "previous")
        for n, data in payload.items():
            original = local(BASE / n).read_bytes()
            if data != original:
                dest = local(prev / n)
                dest.parent.mkdir(parents=True, exist_ok=True)
                write(dest, original)
                changed[n] = sha(data)
        require(INDEX in changed)
        write(STATE / "transaction", json.dumps(changed).encode())
        for n in sorted(changed, key=lambda n: n == INDEX):
            write(BASE / n, payload[n])
        for n in payload:
            require(sha(local(BASE / n).read_bytes()) == sha(payload[n]))
        (STATE / "transaction").unlink()
        pending.unlink()
        (STATE / "package.zip").unlink(missing_ok=True)
        note("current")
    except Exception:
        recover()
        pending.unlink(missing_ok=True)
        local(STATE / "last").unlink(missing_ok=True)
        note("failed")
        raise


def worker():
    return [str(BASE / "MyHub/runtime/Scripts/python.exe"), "-I", "-B", "-X", "utf8", str(BASE / "updates.py")]


def available():
    p = local(STATE / "pending")
    if not p.is_file():
        return None
    try:
        value = json.loads(p.read_bytes())["version"]
        if version(value) > version(VERSION):
            return value
    except (ValueError, OSError, KeyError, TypeError):
        pass
    return None


def install():
    # Run only under the private runtime. Exit codes are consumed by the browser host.
    try:
        with lock("network"):
            pending = local(STATE / "pending")
            if not (STATE / "transaction").exists() and pending.exists() and not available():
                # An in-place installer can overtake an older queued download.
                pending.unlink()
                local(STATE / "package.zip").unlink(missing_ok=True)
                local(STATE / "last").unlink(missing_ok=True)
                note("idle")
                return 3
            with lock("windows"):
                recover()
                if not enabled() or not pending.exists():
                    return 3
                apply()
                return 0 if not pending.exists() else 3
    except OSError as exc:
        if getattr(exc, "winerror", 0) in (32, 33):
            return 2
        return 4
    except Exception:
        return 4


def launch():
    # The desktop owns its lifetime lock. Do not keep a second Python process alive.
    subprocess.Popen([str(BASE / "Python/python.exe"), "-I", "-B", "-X", "utf8",
                      "desktop.py", "--managed"], cwd=BASE, creationflags=subprocess.CREATE_NO_WINDOW)
    return 0


def start_check(manual=False):
    subprocess.Popen(worker()+["manual" if manual else "check"], cwd=BASE,
                     creationflags=subprocess.CREATE_NO_WINDOW)


def status(action):
    local(STATE).mkdir(exist_ok=True)
    flag = local(STATE / "off")
    if action == "off":
        write(flag, b"")
    elif action == "on":
        flag.unlink(missing_ok=True)
    result = local(STATE / "status")
    state = result.read_text("ascii") if result.exists() else "idle"
    target = available()
    if not enabled():
        state = "off"
    elif target and state != "modified":
        state = "ready"
    elif action in ("now", "on") and not target:
        note("checking")
        start_check(True)
        state = "checking"
    elif state == "checking" and time.time() - result.stat().st_mtime > 45:
        state = "failed"
    elif state == "ready" and not target:
        state = "idle"
    return {"enabled": enabled(), "state": state, "version": VERSION, "target": target}


def apply_worker():
    return subprocess.run(worker()+["install"], cwd=BASE, creationflags=subprocess.CREATE_NO_WINDOW).returncode


if __name__ == "__main__":
    local(STATE).mkdir(exist_ok=True)
    if sys.argv[1:] == ["launch"]:
        sys.exit(launch())
    if sys.argv[1:] == ["install"]:
        sys.exit(install())
    if sys.argv[1:] in (["check"], ["manual"]):
        check(sys.argv[1] == "manual")
