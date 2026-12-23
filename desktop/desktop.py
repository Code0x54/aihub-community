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
managed = just_updated = False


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


def write_marker(file, value):
    temp = safe(file.with_name(".marker-" + secrets.token_hex(16)))
    try:
        with temp.open("x", encoding="utf8") as f:
            json.dump(value, f)
        temp.replace(safe(file))
    finally:
        temp.unlink(missing_ok=True)


def guide_state():
    try:
        value = json.loads(safe(root / "guide.json").read_bytes())
        if isinstance(value, dict) and value.get("step") in ("note", "clients", "done"):
            return value
    except (ValueError, OSError):
        pass
    return {}


CLIENTS = {"codex/config.toml": "codex", "claude-mcp.json": "claude_code"}


def client_session(store, project, client):
    # Only actual calls on this session can advance its last-read indicator.
    import asyncio
    from aihub import cli

    if client not in CLIENTS.values() or not re.fullmatch(r"data|recovered-[0-9a-f]{32}", store):
        raise ValueError()
    if not re.fullmatch("[a-z0-9][a-z0-9_-]{0,63}", project):
        raise ValueError()
    receipt = safe(root / "connections" / store / project / ("read-" + client))

    class Session(cli.Hub):
        def call(self, name, **params):
            answer = super().call(name, **params)
            if name == "handoff" and answer.get("ok"):
                try:
                    write_marker(receipt, int(time.time()))
                except (OSError, ValueError):
                    pass
            return answer

    with cli.database(safe(root / store), "serve", "owner") as conn:
        hub = Session(conn, project, client, reviewer=False)
        hub.revision()
        asyncio.run(cli.serve(hub))


def session_command(binary, python, home, store, project, profile, isolated):
    import os
    # Keep the OS user and default browser. Never extract or transfer auth files.
    env = {k: os.environ[k] for k in (
        "SYSTEMROOT", "WINDIR", "COMSPEC", "PROCESSOR_ARCHITECTURE", "PATH",
        "SYSTEMDRIVE", "PATHEXT", "USERPROFILE", "HOMEDRIVE", "HOMEPATH", "HOME",
        "APPDATA", "LOCALAPPDATA", "TEMP", "TMP", "TMPDIR", "CODEX_HOME",
        "CLAUDE_CONFIG_DIR", "USERNAME", "USERDOMAIN", "PROGRAMFILES", "PROGRAMDATA"
    ) if k in os.environ}
    codex = profile == "codex/config.toml"
    if isolated:
        if codex:
            env["CODEX_HOME"] = str(home / "codex")
            return [binary], env
        env["CLAUDE_CONFIG_DIR"] = str(safe(home / "claude"))
        return [binary, "--strict-mcp-config", "--mcp-config", str(home / profile),
                "--setting-sources", ""], env
    spec = dict(command=str(python), args=[
        "-I", "-B", "-X", "utf8", str(kit / "desktop.py"), "--session-mcp",
        str(root), store, project, CLIENTS[profile]
    ])
    if codex:
        literal = lambda v: json.dumps(v, ensure_ascii=False)
        server = "{command=" + literal(spec["command"]) + ",args=" + literal(spec["args"]) + "}"
        return [binary, "-c", "mcp_servers.aihub=" + server], env
    cfg = json.dumps({"mcpServers": {"aihub": spec}}, ensure_ascii=False)
    return [binary, "--strict-mcp-config", "--mcp-config", cfg], env


def dispatch(x):
    if closed.is_set():
        return {"error":"CLOSED"}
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
        if x.get("action") == "restart":
            if not managed:
                return {"state":"blocked"}
            return replace_window(x.get("target"))
        return dict(updates.status(x.get("action")), updated=just_updated)
    if op == "upgrade" and root == kit / "MyHub" and marker.is_file() and python.is_file():
        import upgrade
        result=upgrade.handle(x, http.server_port, python)
        if managed and window and result.get("url") and open_pro(result["url"]):
            return {"native":True}
        return result
    store = x.get("store", "data")
    if not re.fullmatch(r"data|recovered-[0-9a-f]{32}", store):
        raise ValueError()
    data = safe(root / store)
    if op == "guide":
        step = x["step"]
        project = x.get("project", "")
        if step not in ("note", "clients", "done") or not re.fullmatch(r"[a-z0-9_-]{0,64}", project):
            raise ValueError()
        write_marker(root / "guide.json", dict(store=store, project=project, step=step))
        return {}
    if op == "status":
        return dict(
            guide=guide_state(),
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
        profile = x.get("client")
        if profile is not None and profile not in CLIENTS:
            raise ValueError()
        if op in ("connect", "reset"):
            profiles(root, plan, "configure" if op == "connect" else "reset", home=home, only=profile)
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
        import os
        binaries = {}
        for key, client in CLIENTS.items():
            name = "codex.exe" if client == "codex" else "claude.exe"
            binaries[key] = next(
                (str(Path(d) / name) for d in os.get_exec_path()
                 if Path(d).is_absolute() and (Path(d) / name).is_file()), None
            )
        if op == "launch":
            if result.get(profile) != "READY":
                return {"error": "EDITED"}
            binary = binaries[profile]
            if not binary:
                return {"error": "CLIENT_MISSING"}
            sandbox = safe(home / "session")
            sandbox.mkdir(exist_ok=True)
            cmd, env = session_command(binary, python, home, store, project, profile,
                                       x.get("isolated") is True)
            subprocess.Popen(
                cmd, cwd=sandbox, env=env, creationflags=subprocess.CREATE_NEW_CONSOLE
            )
            return {"opened": True}
        reads = {}
        for key, client in CLIENTS.items():
            receipt = safe(home / ("read-" + client))
            if op == "reset" and profile in (None, key):
                receipt.unlink(missing_ok=True)
            try:
                t = json.loads(receipt.read_bytes())
                if isinstance(t, int) and 0 < t <= time.time():
                    reads[key] = t
            except (OSError, ValueError):
                pass
        # Command arguments are static, with the private profile path quoted for PowerShell.
        path = str(home).replace("'", "''")
        return dict(
            status=result, reads=reads, detected={k:bool(v) for k,v in binaries.items()},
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
            if not (isinstance(x,dict) and x.get("op")=="updates" and x.get("action")=="status"):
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


window = None

def window_command(command):
    if window and window.poll() is None:
        try:
            window.stdin.write(command.encode("ascii")+b"\n")
            window.stdin.flush()
        except OSError:
            pass


def open_window(url, pro=False):
    global window
    import updates
    # The address carries a transient secret. Never pass it on the command line.
    try:
        key = subprocess.check_output([str(kit/"Start.exe"),"--prepare-window"],cwd=kit,
                 timeout=20,creationflags=subprocess.CREATE_NO_WINDOW).decode('ascii').strip()
        if not re.fullmatch("[A-F0-9]{64}",key):
            raise ValueError()
        path = updates.local(updates.STATE / ("window-"+key) / "AIHubWindow.exe")
        updates.local(updates.STATE / "WebView")
        window = subprocess.Popen([str(path)]+(["--pro"] if pro else []),cwd=kit,stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                           stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
        window_command(url)
        timer = threading.Timer(35, window.kill)
        timer.start()
        try:
            ready = window.stdout.readline(24).strip()==b"ready"
        finally:
            timer.cancel()
        if ready:
            return
    except (OSError,ValueError,subprocess.SubprocessError):
        pass
    window_command("quit")
    window = None
    if pro:
        return
    import ctypes
    ko = ctypes.windll.kernel32.GetUserDefaultUILanguage() == 1042
    message = ("앱 창을 열지 못했습니다. Microsoft Edge WebView2 런타임을 확인하세요.\n기본 브라우저에서 계속할까요?"
               if ko else "Cannot open the app window. Check the Microsoft Edge WebView2 Runtime.\nContinue in your default browser?")
    if ctypes.windll.user32.MessageBoxW(None,message,"AI Hub",0x24)!=6 or not webbrowser.open(url):
        closed.set()


def open_pro(link):
    if not re.fullmatch(r"http://127\.0\.0\.1:\d{1,5}/#[A-Za-z0-9_-]{43}",link):
        raise ValueError()
    proc=subprocess.Popen([sys.executable,"-IB","desktop.py","--pro-window"],cwd=kit,
                          creationflags=subprocess.CREATE_NO_WINDOW,stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
    with proc.stdin:
        proc.stdin.write(link.encode("ascii")+b"\n")
    with proc.stdout:
        return proc.stdout.readline(16).strip()==b"ready"


def pro_window():
    from http.client import HTTPConnection
    from urllib.parse import urlsplit
    link=sys.stdin.readline(256).strip()
    if not re.fullmatch(r"http://127\.0\.0\.1:\d{1,5}/#[A-Za-z0-9_-]{43}",link):
        return
    open_window(link,True)
    if not window:
        return
    print("ready",flush=True)
    while window.poll() is None:
        if removing():
            window_command("quit")
            window.wait(timeout=10)
            break
        time.sleep(.25)
    url=urlsplit(link)
    conn=HTTPConnection("127.0.0.1",url.port,timeout=5)
    try:
        conn.request("POST","/query",body=b'{"op":"exit"}',headers={
            "Authorization":"Bearer "+url.fragment,"Content-Type":"application/json","Origin":"http://"+url.netloc})
        conn.getresponse().read()
    except (OSError,HTTPException):
        pass
    finally:
        conn.close()


def activate():
    """Open another tab of the existing workspace without storing its access URL."""
    import updates
    updates.write(updates.STATE / "show", b"1")


def replace_window(expected):
    import updates
    if any(v[-1]>time.monotonic() for v in pending.values()) or closed.is_set():
        return {"state":"busy"}
    if expected != updates.available() or not expected or not updates.enabled():
        return updates.status("status")
    if updates.status("status")["state"]=="modified":
        return {"state":"modified"}
    result = updates.apply_worker()
    if result == 2:
        return {"state":"blocked"}
    if result != 0:
        if (updates.STATE / "transaction").exists():
            return {"state":"repair"}
        return {"state":"modified" if updates.status("status")["state"]=="modified" else "failed"}
    # Only the verified, newly installed host receives this lock. The new URL
    # travels through anonymous pipes and an authenticated same-origin response.
    import os
    from threading import Timer
    try:
        os.set_handle_inheritable(instance, True)
        try:
            child = subprocess.Popen([sys.executable,"-I","-B","-X","utf8","desktop.py",
                                      "--replacement",str(instance)]+(["--native"] if window else []),cwd=kit,
                        creationflags=subprocess.CREATE_NO_WINDOW,
                        startupinfo=subprocess.STARTUPINFO(lpAttributeList={"handle_list":[instance]}),
                        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        finally:
            os.set_handle_inheritable(instance, False)
        timeout = Timer(60, child.kill)
        timeout.start()
        try:
            with child.stdout as pipe:
                url = pipe.readline(256).decode("ascii").strip()
            if window and url=="native":
                return {"state":"native"}
            if not re.fullmatch(r"http://127\.0\.0\.1:\d{1,5}/#[A-Za-z0-9_-]{43}",url):
                raise OSError("new window did not start")
        finally:
            timeout.cancel()
        return {"state":"restarted","url":url}
    except Exception:
        return {"state":"reopen"}
    finally:
        closed.set()


def removing():
    return (kit / ".aihub-removing").exists()


def serve(print_url):
    if managed:
        if removing():
            return
        # Also handles replacement hosts launched directly by 0.2.7 and
        # desktops handed off by the browser-based 0.2.5/0.2.6 launcher.
        import ctypes
        try:
            subprocess.run([str(kit / "Start.exe"), "--register"], cwd=kit,
                           creationflags=subprocess.CREATE_NO_WINDOW, check=True, timeout=25)
        except (OSError, subprocess.SubprocessError):
            ko = ctypes.windll.kernel32.GetUserDefaultUILanguage() == 1042
            ctypes.windll.user32.MessageBoxW(None,
                "Windows 앱 등록 실패. 같은 폴더에 설치 또는 복구를 실행하세요." if ko else
                "Windows registration failed. Run Install or repair in the same folder.", "AI Hub", 48)
        if removing():
            return
    global http, origin, touched
    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as http:
        http.daemon_threads = False
        origin = "http://127.0.0.1:" + str(http.server_port)
        link = origin + "/#" + secret
        if managed and (not print_url or args.native):
            open_window(link)
            if print_url:
                print("native" if window else link, flush=True)
        elif print_url:
            print(link, flush=True)
        else:
            if not webbrowser.open(link):
                print(link, flush=True)
        http.timeout = .5
        while not closed.is_set() and (window is not None or time.monotonic() - touched < 3600):
            if (managed and removing()) or (window and window.poll() is not None):
                break
            http.handle_request()
            if managed:
                import updates
                show = updates.local(updates.STATE / "show")
                if show.is_file():
                    show.unlink(missing_ok=True)
                    touched = time.monotonic()
                    if window:
                        window_command("activate")
                    elif not print_url:
                        webbrowser.open(link)
        window_command("quit")


def start_host():
    global instance, just_updated
    import _winapi
    import updates
    updates.local(updates.STATE).mkdir(exist_ok=True)
    if args.replacement is not None:
        instance = args.replacement
        just_updated = True
        try:
            serve(True)
        finally:
            _winapi.CloseHandle(instance)
        return
    if not args.managed and not args.print_url:
        # Older launchers hold a shared update lock until this entry point returns.
        updates.launch()
        return
    with contextlib.ExitStack() as stack:
        try:
            instance = stack.enter_context(updates.lock("instance"))
        except OSError as exc:
            if exc.winerror not in (32,33):
                raise
            activate()
            return
        updates.local(updates.STATE / "show").unlink(missing_ok=True)
        if (updates.STATE / "transaction").exists() or (updates.STATE / "pending").exists():
            result = updates.apply_worker()
            if result == 0 or (json.loads((kit/"desktop-release.json").read_bytes())["version"] != updates.VERSION):
                # Relaunch only after this process releases its host lock.
                stack.close()
                updates.launch()
                return
            if (updates.STATE / "transaction").exists():
                import ctypes
                ctypes.windll.user32.MessageBoxW(None,"AI Hub could not restore the previous version. Open the installer to repair it.","AI Hub",16)
                return
        if updates.enabled() and not (updates.STATE / "pending").exists():
            updates.start_check()
        serve(args.print_url)


def agent_cli(argv):
    """Local project profiles only. Never mutate an AI client's global config."""
    import updates
    import manage
    parser = argparse.ArgumentParser(prog="aihub", allow_abbrev=False, description=(
        "Windows desktop management. Use connect codex|claude|--all --project ID, "
        "then verify. Use open codex|claude to start a new session."))
    parser.add_argument("command", choices="status projects create doctor connect verify open backup update".split())
    parser.add_argument("client", choices=["codex", "claude"], nargs="?")
    parser.add_argument("--project")
    parser.add_argument("--name")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--json", action="store_true")
    def result(ok, **details):
        data = dict(ok=ok, version=updates.VERSION, **details)
        print(json.dumps(data, ensure_ascii=False, indent=None if "--json" in argv else 2))
        return 0 if ok else 1
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return result(False, error="INVALID_ARGUMENTS") if exc.code else 0
    action = args.command
    if ((args.client or args.all) and action not in ("doctor", "connect", "verify", "open")
            or args.client and args.all or action == "connect" and not (args.client or args.all)
            or action == "open" and not args.client or args.name and action != "create"
            or args.project and action in ("projects", "update", "status", "backup")):
        return result(False, error="INVALID_ARGUMENTS")
    try:
        if removing() or safe(root / "update.pending").exists():
            return result(False, error="MAINTENANCE_REQUIRED")
        info = dispatch(dict(op="status"))
        if not info.get("installed"):
            return result(False, error="NOT_INSTALLED")
        choice = info["selection"]
        if choice == {}:
            return result(False, error="INVALID_SELECTION")
        store = (choice or {}).get("store", "data")
        if action == "status":
            return result(True, installed=True, store=store, selection=choice,
                          updates_enabled=updates.enabled())
        if action == "update":
            updates.local(updates.STATE).mkdir(exist_ok=True)
            if not updates.enabled():
                return result(False, error="UPDATES_DISABLED")
            updates.check(True)
            state = updates.status(None)
            if state["state"] == "modified":
                return result(False, error="MODIFIED_FILES")
            if state["target"]:
                rc = updates.apply_worker()
                if rc:
                    return result(False, error="BUSY" if rc == 2 else "UPDATE_NOT_APPLIED")
                current = json.loads(safe(kit / updates.INDEX).read_bytes())["version"]
                if current != state["target"]:
                    return result(False, error="UPDATE_NOT_APPLIED")
                reg = subprocess.run([str(kit / "Start.exe"), "--register"], cwd=kit,
                                     timeout=25, creationflags=subprocess.CREATE_NO_WINDOW)
                return result(reg.returncode == 0, applied=state["target"], registered=not reg.returncode)
            return result(state["state"] == "current", state=state["state"])
        if action in ("doctor", "verify", "connect", "open"):
            manage.verify()
        if not safe(root / store / "core.db").is_file():
            return result(False, error="DATABASE_MISSING")
        def invoke(op, **kwargs):
            response = dispatch(dict(op=op, store=store, **kwargs))
            if response.get("error"):
                raise ValueError(response["error"])
            return response
        if action == "backup":
            return result(True, store=store, backup=invoke("backup")["id"])
        projects = invoke("projects")["projects"]
        if action == "projects":
            return result(True, store=store, projects=projects)
        project = args.project or (choice or {}).get("project")
        if action == "create":
            if not args.project or not re.fullmatch("[a-z0-9][a-z0-9_-]{0,63}", project):
                return result(False, error="INVALID_PROJECT")
            if any(p["id"] == project for p in projects):
                return result(False, error="ALREADY_EXISTS")
            invoke("create", project=project, name=args.name or project, key=secrets.token_hex(16))
            return result(True, store=store, project=project)
        if not project and action == "doctor" and not (args.client or args.all):
            return result(True, store=store, projects=len(projects), mcp="NO_PROJECT_SELECTED")
        if not project or not any(p["id"] == project for p in projects):
            return result(False, error="PROJECT_NOT_FOUND" if project else "PROJECT_REQUIRED")
        keys = {"codex": "codex/config.toml", "claude": "claude-mcp.json"}
        selected = keys.get(args.client)
        if action == "open":
            return result(True, **invoke("launch", project=project, client=selected))
        answer = invoke("connect" if action == "connect" else "diagnose",
                        project=project, client=selected)
        clients = {label: dict(profile=answer["status"][key],
                               executable_detected=answer["detected"][key],
                               last_session_read=answer["reads"].get(CLIENTS[key]))
                   for label, key in keys.items() if not selected or key == selected}
        ready = all(c["profile"] == "READY" for c in clients.values())
        return result(ready, store=store, project=project, profiles=clients,
                      scope="dedicated", tools_and_handoff=ready)
    except (SystemExit, ValueError) as exc:
        reason = str(exc).split(" ", 1)[0]
        return result(False, error=reason if re.fullmatch("[A-Z_]{2,48}", reason) else "CHECK_FAILED")
    except Exception:
        return result(False, error="OPERATION_FAILED")


if __name__ == "__main__":
    import contextlib
    if sys.argv[1:2] == ["--cli"]:
        root = safe(kit / "MyHub")
        sys.exit(agent_cli(sys.argv[2:]))
    if sys.argv[1:2] == ["--session-mcp"]:
        root = safe(Path(sys.argv[2]))
        client_session(*sys.argv[3:])
        sys.exit(0)
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=kit / "MyHub")
    parser.add_argument("--print-url", action="store_true")
    parser.add_argument("--native",action="store_true")
    parser.add_argument("--managed", action="store_true")
    parser.add_argument("--pro-window", action="store_true")
    parser.add_argument("--replacement", type=int)
    args = parser.parse_args()
    root = safe(args.root)
    managed = (sys.platform=="win32" and root==kit/"MyHub" and
               (kit/"desktop-release.json").is_file() and (kit/"Community.id").is_file())
    if managed and removing():
        sys.exit(0)
    if managed and args.pro_window:
        pro_window()
    elif managed:
        start_host()
    else:
        serve(args.print_url)
