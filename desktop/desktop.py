"""Serve only an authenticated single-user workspace on an ephemeral loopback port."""

import argparse
import json
import re
import secrets
import subprocess
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

kit = Path(__file__).resolve().parent
sys.path.insert(0, str(kit))
from preferences import preference
from manage import plans, profiles, safe, PYTHON, SITE  # noqa: E402

guard = threading.Lock()
secret = secrets.token_urlsafe(32)
touched = time.monotonic()
closed = threading.Event()


def run(args, body=None):
    r = subprocess.run(
        args,
        input=body,
        cwd=kit,
        capture_output=True,
        timeout=180,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if r.returncode:
        raise RuntimeError()
    return r.stdout


def last_selection():
    from manage import last_selection as read_selection

    return read_selection(root)


"""One project, one explicit snapshot. The PC verifier never goes into a URL."""
import hashlib
from http.client import HTTPSConnection, HTTPException
import json
import re
import secrets
import threading
import time

lock=threading.Lock()
pending={}


def send(secret,confirm,raw):
    connection=HTTPSConnection("mcp.centurymin.com",timeout=10)
    try:
        connection.request("POST","/sync",body=raw,headers={
            "Authorization":"Bearer "+secret,"Content-Type":"application/json","X-AIHub-Confirm":confirm})
        r=connection.getresponse()
        doc=json.loads(r.read(1024))
        if r.status!=200:
            return {"error":doc.get("error","unavailable")}
        return doc
    finally:
        connection.close()


def matches_view(doc,view):
    from collections import Counter
    return (view.get("revision")==doc["revision"] and
            (not doc["next"] or view["state"].get("next")==doc["next"]) and
            Counter(doc["notes"])<=Counter(r["body"] for r in view["records"]) and
            Counter(doc["decisions"])<=Counter(d["statement"] for d in view["decisions"] if d["status"]=="active"))


def handle(x,transmit=send,view=None):
    project=x["project"]
    if not re.fullmatch("[a-z0-9][a-z0-9_-]{0,63}",project):
        return {"error":"slug"}
    pair=(x.get("store","data"),project)
    if x["op"]=="cloud_cancel":
        with lock:
            pending.pop(x["challenge"],None)
        return {}
    if x["op"]=="cloud_prepare":
        doc=x["snapshot"]
        if set(doc)!={"project","revision","notes","decisions","next"} or doc["project"]!=project:
            return {"error":"invalid_request"}
        if view and not matches_view(doc,view()):
            return {"error":"stale"}
        raw=json.dumps(doc,ensure_ascii=False,separators=(",",":")).encode()
        if len(raw)>49152 or any(len(doc[f])>50 for f in ("decisions","notes")):
            return {"error":"too_large"}
        rows=doc["notes"]+doc["decisions"]+[doc["next"]]
        if any(len(s)>8000 for s in rows) or not any(s.strip() for s in rows):
            return {"error":"empty"}
        secret=secrets.token_urlsafe(32)
        challenge=hashlib.sha256(secret.encode()).hexdigest()
        with lock:
            pending.clear()
            pending[challenge]=(pair,secret,raw,time.monotonic()+300)
        return {"challenge":challenge,"url":"https://aihub.centurymin.com/billing/cloud#pair="+challenge+"."+project}
    code=x["confirm"].strip().lower()
    if not re.fullmatch("[0-9a-f]{12}",code):
        return {"error":"code"}
    with lock:
        req=pending.pop(x["challenge"],None)
    if not req or req[0]!=pair or req[3]<=time.monotonic():
        return {"error":"invalid_grant"}
    if view and not matches_view(json.loads(req[2]),view()):
        return {"error":"stale"}
    try:
        return transmit(req[1],code,req[2])
    except (OSError,ValueError,HTTPException):
        return {"error":"unknown"}


def dispatch(x):
    op = x["op"]
    if op == "language":
        return preference(root, x, safe)
    if op == "exit":
        closed.set()
        return {}
    if safe(root / "update.pending").exists():
        return {"error": "RECOVERY_REQUIRED"}
    python = safe(root / "runtime" / PYTHON)
    marker = safe(root / "installation.json")
    if op == "updates" and sys.platform == "win32" and root == kit / "MyHub" and marker.is_file() and (kit / "desktop-release.json").is_file():
        import updates
        return updates.status(x.get("action"))
    if op == "upgrade" and root == kit / "MyHub" and marker.is_file() and python.is_file():
        import upgrade
        return upgrade.handle(x, http.server_port, python)
    store = x.get("store", "data")
    if not re.fullmatch(r"data|recovered-[0-9a-f]{32}", store):
        raise ValueError()
    data = safe(root / store)
    if op == "status":
        return dict(
            installed=marker.is_file()
            and python.is_file()
            and safe(root / "runtime" / SITE / "aihub/__init__.py").is_file(),
            folder=str(root),
            selection=last_selection(),
            stores=["data"]
            + [
                p.name
                for p in root.glob("recovered-*")
                if re.fullmatch("recovered-[0-9a-f]{32}", p.name)
                and safe(p / "core.db").is_file()
            ],
        )
    if op == "install":
        run([sys.executable, "-I", "-X", "utf8", kit / "manage.py", "install", root])
        return {}
    if not marker.is_file() or json.loads(marker.read_text()) != {
        "format": "aihub-windows-1"
    }:
        raise ValueError()
    if op in ("cloud_prepare","cloud_send","cloud_cancel"):
        return handle(x,view=lambda: dispatch(dict(op="view",store=store,project=x["project"])))
    if op in ("diagnose", "connect", "reset", "launch"):
        project = x["project"]
        plan = plans(python, data, project)
        home = safe(root / "connections" / store / project)
        if op in ("connect", "reset"):
            profiles(root, plan, "configure" if op == "connect" else "reset", home=home)
        result = profiles(root, plan, "doctor", home=home)
        if sys.platform != "win32":
            import shlex

            if op == "launch":
                return {"error": "CLIENT_MISSING"}
            return dict(
                status=result,
                folder=str(home),
                manual=True,
                commands={
                    "codex/config.toml": "CODEX_HOME="
                    + shlex.quote(str(home / "codex"))
                    + " codex",
                    "claude-mcp.json": "CLAUDE_CONFIG_DIR="
                    + shlex.quote(str(home / "claude"))
                    + " claude --strict-mcp-config --mcp-config "
                    + shlex.quote(str(home / "claude-mcp.json")),
                },
            )
        if op == "launch":
            import os

            profile = x["client"]
            if result.get(profile) != "READY":
                return {"error": "EDITED"}
            is_codex = profile == "codex/config.toml"
            name = "codex.exe" if is_codex else "claude.exe"
            binary = next(
                (
                    str(Path(d) / name)
                    for d in os.get_exec_path()
                    if Path(d).is_absolute() and (Path(d) / name).is_file()
                ),
                None,
            )
            if not binary:
                return {"error": "CLIENT_MISSING"}
            sandbox = safe(home / "session")
            sandbox.mkdir(exist_ok=True)
            env = {
                k: os.environ[k]
                for k in (
                    "SYSTEMROOT",
                    "WINDIR",
                    "COMSPEC",
                    "PROCESSOR_ARCHITECTURE",
                    "PATH",
                )
                if k in os.environ
            }
            env.update(
                {
                    k: str(sandbox)
                    for k in (
                        "HOME",
                        "USERPROFILE",
                        "TMP",
                        "TMPDIR",
                        "TEMP",
                        "APPDATA",
                        "LOCALAPPDATA",
                    )
                }
            )
            env["CODEX_HOME"] = str(home / "codex")
            env["CLAUDE_CONFIG_DIR"] = str(safe(home / "claude"))
            cmd = (
                [binary]
                if is_codex
                else [
                    binary,
                    "--strict-mcp-config",
                    "--mcp-config",
                    str(home / profile),
                    "--setting-sources",
                    "",
                ]
            )
            subprocess.Popen(
                cmd, cwd=sandbox, env=env, creationflags=subprocess.CREATE_NEW_CONSOLE
            )
            return {"opened": True}
        # Command arguments are static, with the private profile path quoted for PowerShell.
        path = str(home).replace("'", "''")
        return dict(
            status=result,
            folder=str(home),
            commands={
                "codex/config.toml": f"$env:CODEX_HOME='{path}\\codex'; codex",
                "claude-mcp.json": f"$env:CLAUDE_CONFIG_DIR='{path}\\claude'; claude --strict-mcp-config --mcp-config '{path}\\claude-mcp.json'",
            },
        )
    answer = json.loads(
        run(
            [python, "-I", "-X", "utf8", kit / "desk_worker.py", root, store],
            json.dumps(x).encode(),
        )
    )

    if op == "view" and "revision" in answer:
        item = dict(store=store, project=x["project"])
        if last_selection() != item:
            temp = safe(root / ("selection-" + secrets.token_hex(16) + ".tmp"))
            with temp.open("x", encoding="utf8") as stream:
                json.dump(item, stream)
            temp.replace(safe(root / "selection.json"))
    return answer


files = {
    "/": ("index.html", "text/html"),
    "/locale.js": ("locale.js", "text/javascript"),
    "/messages.json": ("messages.json", "application/json"),
    "/app.js": ("app.js", "text/javascript"),
    "/upgrade": ("upgrade.html", "text/html"),
    "/upgrade.js": ("upgrade.js", "text/javascript"),
    "/style.css": ("style.css", "text/css"),
}


def strict(items):
    if len(dict(items)) != len(items):
        raise ValueError()
    return dict(items)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, status, data, mime="application/json"):
        if not isinstance(data, bytes):
            data = json.dumps(data).encode()
        self.send_response(status)
        for k, v in {
            "Content-Type": mime + "; charset=utf-8",
            "Content-Length": str(len(data)),
            "Cache-Control": "no-store",
            "Referrer-Policy": "no-referrer",
            "X-Content-Type-Options": "nosniff",
            "Content-Security-Policy": "default-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'",
            "Cross-Origin-Resource-Policy": "same-origin",
        }.items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def host_ok(self):
        return self.headers.get_all("Host") == [origin[7:]]

    def do_GET(self):
        if not self.host_ok() or self.path not in files:
            return self.send(403, {"error": "FORBIDDEN"})
        name, mime = files[self.path]
        self.send(200, safe(kit / "ui" / name).read_bytes(), mime)

    def do_POST(self):
        global touched
        if (
            not self.host_ok()
            or self.path != "/api"
            or self.headers.get_all("Origin") != [origin]
            or self.headers.get_content_type() != "application/json"
            or not secrets.compare_digest(
                self.headers.get("Authorization", "").encode(),
                "Bearer ".encode() + secret.encode(),
            )
        ):
            return self.send(403, {"error": "FORBIDDEN"})
        try:
            n = int(self.headers["Content-Length"])
            if not 0 < n <= 131072:
                raise ValueError()
            x = json.loads(self.rfile.read(n), object_pairs_hook=strict)
            touched = time.monotonic()
            with guard:
                answer = dispatch(x)
        except SystemExit as e:
            answer = {
                "error": next(
                    (
                        k
                        for k in ("EDITED", "PROJECT_NOT_FOUND", "DATABASE_ERROR")
                        if k in str(e)
                    ),
                    "INVALID_INPUT",
                )
            }
        except (ValueError, KeyError, TypeError):
            answer = {"error": "INVALID_INPUT"}
        except (PermissionError,):
            answer = {"error": "FORBIDDEN"}
        except Exception:
            answer = {"error": "STORAGE_ERROR"}
        self.send(200, answer)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=kit / "MyHub")
    parser.add_argument("--print-url", action="store_true")
    args = parser.parse_args()
    root = safe(args.root)
    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as http:
        http.daemon_threads = False
        origin = "http://127.0.0.1:" + str(http.server_port)
        link = origin + "/#" + secret
        if args.print_url:
            print(link, flush=True)
        else:
            if not webbrowser.open(link):
                print(link, flush=True)
        http.timeout = 1
        while not closed.is_set() and time.monotonic() - touched < 3600:
            http.handle_request()
