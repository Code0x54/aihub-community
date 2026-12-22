"""Optional Windows activation. The local workspace never leaves this machine."""
import ctypes
import hashlib
import http.client
import io
import json
import os
import re
import secrets
import subprocess
import tempfile
import time
import zipfile
from pathlib import Path
from threading import Timer

from manage import safe

BASE = Path(__file__).resolve().parent
HOST = "aihub.centurymin.com"
SHA = "e35f729f838f94eac1831dc23ec3f2f15160409ab58589489c20066bcad57c16"
FILES = {
    "board.css": "b82a90c83d47f3c54bf6006084dd3b27eba7891715af800a41a505a5c360099b",
    "board.js": "c205fccfd4b8783b3036048e688b04085e9ab10b62c5b390218bb1b9b489d302",
    "board.pyc": "6984a6ff41ced947acdcc943abcb33c7bb099200eaa16be45ebe03015294d724",
    "dropbox_client.pyc": "0e145aef845d3a5a1b36ca4b4c17a84713aa3c545f71e9eea282feb080f19147",
    "export_guard.pyc": "f683aad3b10341b2a39885a790e6ae1807e8e1548518b6d9e7936f8eb09a354d",
    "index.html": "cdf91b7dc24a68228babd8139e2111263a9551fd393343db647ee11bbe71ad3e",
    "messages.json": "fa72559b2ba941164058e5a1dbd2615c6fd72c1c599f73da07278d1f1587de0f",
    "paid_device.pyc": "5e1ba2067b166ab8f8e4872201f2b9090fd5cbec1930eb233058f5997bacf3fa",
    "personal.pyc": "0197a503188b82ea1fa07c982455126f0bf97edcf654b89dcb926d3858e36bfc",
    "plus.js": "9011199d354f74c7a5f1fdb86eeebd7c2bd9ecbfdbf483bdf5d2c8594da2e995",
    "profiles.pyc": "e2dd7f966a90975aa30f5d8c95d8343bbb6241b2087387932f50b96d50047ee6",
    "review.pyc": "bc93d2fca79c6b628a284e4dfd74dc3d8c4d222d16354908de8e4e73ec14b64c",
    "terms.json": "f6b85d7412421340d261240d03ec8026be1d9c572bca31f8d445364d52cd6560",
    "vault.pyc": "7e7a87829dfd4628c04fd60cd8b6bd9f8dd9f528520182fb08dfa50946f6d690",
    "workspace.pyc": "bc429bd1b7303a464a8c5131d1a52bbb15d6ffa18fb00d70c22b2fd971bfd247"
}
PENDING = {}


class Blob(ctypes.Structure):
    _fields_ = [("length", ctypes.c_ulong), ("ptr", ctypes.c_void_p)]


def protect(raw, encrypt):
    data = ctypes.create_string_buffer(raw)
    src = Blob(len(raw), ctypes.addressof(data))
    dst = Blob()
    lib = ctypes.windll.crypt32
    fn = lib.CryptProtectData if encrypt else lib.CryptUnprotectData
    if not fn(ctypes.byref(src), None, None, None, None, 1, ctypes.byref(dst)):
        raise OSError("Windows user key unavailable")
    try:
        return ctypes.string_at(dst.ptr, dst.length)
    finally:
        ctypes.windll.kernel32.LocalFree(ctypes.c_void_p(dst.ptr))


def request(op, token=None, **fields):
    headers = {"Content-Type": "application/json"}
    if token:
        if not re.fullmatch(r"[\w-]{54}", token, re.ASCII):
            raise ValueError()
        headers["Authorization"] = "Bearer " + token
    conn = http.client.HTTPSConnection(HOST, timeout=15)
    try:
        conn.request("POST", "/billing/" + op, json.dumps(fields), headers)
        r = conn.getresponse()
        if op == "access" and r.status == 401:
            return {"active": False}
        if r.status != 200:
            raise OSError("Subscription check failed")
        return r.read(2000001) if op == "module" else json.loads(r.read(2048))
    finally:
        conn.close()


def verify(folder):
    if {p.name for p in safe(folder).iterdir()} != FILES.keys():
        raise ValueError("Unexpected module contents")
    for name, expected in FILES.items():
        f = safe(folder / name)
        if f.stat().st_size > 2000000 or hashlib.sha256(f.read_bytes()).hexdigest() != expected:
            raise ValueError("Module integrity check failed")


def install(token):
    dest = safe(BASE / "Pro-024")
    if not dest.exists():
        raw = request("module", token)
        if hashlib.sha256(raw).hexdigest() != SHA:
            raise ValueError("Invalid package")
        with tempfile.TemporaryDirectory(dir=BASE) as t, zipfile.ZipFile(io.BytesIO(raw)) as package:
            folder = Path(t) / "payload"
            folder.mkdir()
            for name in FILES:
                (folder / name).write_bytes(package.read("Pro/" + name))
            verify(folder)
            try:
                folder.rename(dest)
            except FileExistsError:
                pass  # A second window may have finished first.
    verify(dest)
    return dest


def launch(folder, python):
    import updates
    updates.local(updates.STATE).mkdir(exist_ok=True)
    with updates.lock("windows", shared=True) as handle:
        os.set_handle_inheritable(handle, True)
        startup = subprocess.STARTUPINFO(lpAttributeList={"handle_list": [handle]})
        proc = subprocess.Popen(
            [python, "-I", "-B", "-X", "utf8", folder / "board.pyc", "--test"],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW, cwd=folder, startupinfo=startup,
        )
    timer = Timer(20, proc.kill)
    timer.start()
    try:
        with proc.stdout as stream:
            link = stream.readline(256).decode("ascii").strip()
        if not re.fullmatch(r"http://127\.0\.0\.1:\d{1,5}/#[A-Za-z0-9_-]{43}", link):
            proc.kill()
            raise OSError("Cannot start Pro")
        return {"url": link}
    finally:
        timer.cancel()


def handle(x, port, python):
    now = time.monotonic()
    for k in list(PENDING):
        if PENDING[k][0] < now:
            del PENDING[k]
    path = safe(Path(os.environ["LOCALAPPDATA"]) / "AIHub" / "Billing" / "device.bin")
    action = x["action"]
    if action in ("begin", "tryOpen"):
        if path.is_file():
            try:
                token = protect(path.read_bytes(), False).decode("ascii")
            except (OSError, UnicodeError):
                token = ""
            if token and request("access", token)["active"] is True:
                return launch(install(token), python)
        if action=="tryOpen":
            return {"login":True}
        verifier = secrets.token_urlsafe(40)
        key = hashlib.sha256(verifier.encode("ascii")).hexdigest()
        if len(PENDING) >= 10:
            PENDING.pop(next(iter(PENDING)))
        PENDING[key] = (now + 1800, verifier)
        return {"challenge": key, "port": port}
    if action != "finish" or not re.fullmatch("[A-F0-9]{12}", x["code"]):
        raise ValueError()
    _, verifier = PENDING.pop(x["challenge"])
    token = request("redeem", code=x["code"], verifier=verifier)["token"]
    if request("access", token)["active"] is not True:
        raise PermissionError()
    folder = install(token)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        f.write(protect(token.encode("ascii"), True))
    try:
        tmp.replace(safe(path))
    finally:
        tmp.unlink(missing_ok=True)
    return launch(folder, python)
