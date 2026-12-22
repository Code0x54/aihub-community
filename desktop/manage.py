"""Offline desktop kit. Run with Python 3.12 -I from the extracted kit."""

import argparse
import re
import sqlite3
import shutil
import uuid
from contextlib import closing, contextmanager, ExitStack
import hashlib
import json
import os
import subprocess
import sys
import venv
from pathlib import Path

KIT = Path(__file__).resolve().parent


def ensure(ok, message):
    if not ok:
        raise SystemExit(message)


def safe(path):
    p = path.absolute()
    ensure(".." not in p.parts and not str(p).startswith("\\\\"), "local path required")
    for part in [p, *p.parents]:
        ensure(not part.is_junction() and not part.is_symlink(), "unsafe path")
        if part.is_file():
            ensure(part.stat().st_nlink == 1, "linked file")
    return p


def hash_file(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def verify():
    expected = json.loads((KIT / "checksums.json").read_text())
    for rel, digest in expected.items():
        path = safe(KIT / rel)
        ensure(
            path.is_relative_to(KIT) and hash_file(path) == digest,
            "kit checksum failure",
        )
    ensure(
        {p.relative_to(KIT).as_posix() for p in (KIT / "wheels").iterdir()}
        == {k for k in expected if k.startswith("wheels/")},
        "unexpected dependencies",
    )


def plans(python, data, project):
    import re

    ensure(re.fullmatch("[a-z0-9][a-z0-9_-]{0,63}", project), "invalid project")

    def server(client):
        return {
            "command": str(python),
            "args": [
                "-I",
                "-m",
                "aihub.cli",
                "--data-dir",
                str(data),
                "--project",
                project,
                "serve",
                "--client",
                client,
            ],
        }

    c = server("codex")
    cfg = 'cli_auth_credentials_store = "file"\n[analytics]\nenabled = false\n[mcp_servers.aihub]\n'
    cfg += (
        "command = "
        + json.dumps(c["command"], ensure_ascii=False)
        + "\nargs = "
        + json.dumps(c["args"], ensure_ascii=False)
        + "\n"
    )
    return {
        "codex/config.toml": cfg,
        "claude-mcp.json": json.dumps(
            {"mcpServers": {"aihub": server("claude_code")}},
            ensure_ascii=False,
            indent=2,
        ),
    }


def project_ids(python, data):
    r = subprocess.run(
        [
            python,
            "-I",
            "-X",
            "utf8",
            "-m",
            "aihub.cli",
            "--data-dir",
            data,
            "project",
            "list",
        ],
        capture_output=True,
        timeout=15,
    )
    ensure(r.returncode == 0, "DATABASE_ERROR")
    return {p for p, _ in json.loads(r.stdout)["projects"]}


def probe(spec, project):
    # Only ever run our regenerated command, never executable text from a profile.
    import threading

    env = {
        k: os.environ[k]
        for k in ("SYSTEMROOT", "WINDIR", "TEMP", "TMP", "TMPDIR", "COMSPEC")
        if k in os.environ
    }
    process = subprocess.Popen(
        [spec["command"], *spec["args"]],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        env=env,
    )
    timer = threading.Timer(15, process.kill)
    timer.start()
    try:

        def rpc(id, method, params):
            obj = dict(jsonrpc="2.0", method=method, params=params)
            if id:
                obj["id"] = id
            process.stdin.write((json.dumps(obj) + "\n").encode())
            process.stdin.flush()
            if id:
                response = json.loads(process.stdout.readline())
                if response["id"] != id:
                    raise ValueError()
                return response["result"]

        rpc(
            1,
            "initialize",
            dict(
                protocolVersion="2025-11-25",
                capabilities={},
                clientInfo=dict(name="doctor", version="1"),
            ),
        )
        rpc(None, "notifications/initialized", {})
        names = {t["name"] for t in rpc(2, "tools/list", {})["tools"]}
        value = rpc(
            3, "tools/call", dict(name="handoff", arguments=dict(project_id=project))
        )["structuredContent"]
        return (
            names == {"record_add", "propose", "search", "fetch", "handoff"}
            and value["ok"]
            and value["project_id"] == project
        )
    except (OSError, KeyError, ValueError, TypeError):
        return False
    finally:
        timer.cancel()
        try:
            process.stdin.close()
        except OSError:
            pass
        try:
            process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


def session_trust_only(raw, expected, session):
    """Allow just the desktop session trust entry, never any extra Codex options."""
    import tomllib

    if len(raw) > len(expected.encode()) + 4096:
        return False
    try:
        source = raw.decode("utf8").replace("\r\n", "\n")
        if not source.startswith(expected) or "\r" in source:
            return False
        suffix = source[len(expected):].strip()
        if not re.fullmatch(r'\[projects\.[^\r\n]+\]\ntrust_level = "trusted"', suffix):
            return False
        parsed = tomllib.loads(source)
        projects = parsed.pop("projects")
        if parsed != tomllib.loads(expected) or len(projects) != 1:
            return False
        path, settings = next(iter(projects.items()))
        return (
            isinstance(path, str)
            and os.path.normcase(path) == os.path.normcase(str(safe(session)))
            and session.is_dir()
            and settings == {"trust_level": "trusted"}
        )
    except (ValueError, KeyError, AttributeError, RecursionError, OSError, SystemExit):
        return False


def profiles(root, plan, op, *, home=None, only=None):
    import tomllib

    home = safe(home or root / "profiles")
    specs = {
        "codex/config.toml": tomllib.loads(plan["codex/config.toml"])["mcp_servers"][
            "aihub"
        ],
        "claude-mcp.json": json.loads(plan["claude-mcp.json"])["mcpServers"]["aihub"],
    }
    spec = specs["claude-mcp.json"]
    project = spec["args"][spec["args"].index("--project") + 1]
    data = spec["args"][spec["args"].index("--data-dir") + 1]
    if op != "reset":
        valid = project in project_ids(spec["command"], data)
        if op != "doctor":
            ensure(
                valid, "PROJECT_NOT_FOUND: create or select an exact project ID first"
            )
    if op == "preview":
        print(json.dumps(plan, ensure_ascii=False, indent=2))
        return
    files = {n: safe(home / n) for n in plan if only is None or n == only}

    def state(n):
        p = files[n]
        if not p.exists():
            return "MISSING"
        if not p.is_file():
            return "EDITED"
        raw = p.read_bytes()
        if raw == plan[n].replace("\n", os.linesep).encode():
            return "MATCH"
        if (
            os.name == "nt"
            and op in ("doctor", "configure")
            and n == "codex/config.toml"
            and home == root / "connections" / Path(data).name / project
            and session_trust_only(raw, plan[n], home / "session")
        ):
            return "MATCH"
        return "EDITED"

    states = {n: state(n) for n in files}
    if op == "doctor":
        empty = all(s == "MISSING" for s in states.values())
        for n, s in states.items():
            if empty:
                states[n] = "NOT_CONFIGURED"
            elif s == "MATCH":
                states[n] = (
                    ("READY" if probe(specs[n], project) else "UNREACHABLE")
                    if valid
                    else "PROJECT_NOT_FOUND"
                )
        return states
    edited = [n for n, s in states.items() if s == "EDITED"]
    ensure(
        not edited,
        "EDITED "
        + ", ".join(edited)
        + ": differs from expected profile. Back up and compare with preview manually.",
    )
    if op == "reset":
        for n, p in files.items():
            if state(n) == "MATCH":
                p.unlink()
        return
    for name, p in files.items():
        if states[name] == "MATCH":
            continue
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("x", encoding="utf8") as f:
            f.write(plan[name])


def unique_fields(items):
    ensure(len(dict(items)) == len(items), "duplicate selection")
    return dict(items)


def last_selection(root):
    path = safe(root / "selection.json")
    if not path.exists():
        return None
    try:
        item = json.loads(
            path.read_text(encoding="utf8"), object_pairs_hook=unique_fields
        )
        if (
            isinstance(item, dict)
            and set(item) == {"store", "project"}
            and re.fullmatch("data|recovered-[0-9a-f]{32}", item["store"])
            and re.fullmatch("[a-z0-9][a-z0-9_-]{0,63}", item["project"])
        ):
            return item
    except (ValueError, TypeError, OSError, SystemExit):
        pass
    return {}


@contextmanager
def exclusive(path):
    if os.name == "posix":
        import fcntl

        with safe(path).open("a+b") as handle:
            try:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:
                raise SystemExit("BUSY: close desktop and AI sessions")
            yield
        return
    import msvcrt

    with safe(path).open("a+b") as f:
        f.seek(0)
        try:
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            raise SystemExit("BUSY: close desktop and AI sessions")
        try:
            yield
        finally:
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)


def database_file(data):
    for ext in ("-wal", "-shm", "-journal"):
        safe(data / ("core.db" + ext))
    return safe(data / "core.db")


def inspect_store(python, data, project=None, *, latest=True):
    return inspect_file(python, database_file(data), project, latest=latest)


def inspect_file(python, path, project=None, *, latest=True, sealed=False):
    ensure(path.is_file(), "MISSING_DATABASE")
    script = """from pathlib import Path
import sqlite3,sys,json,aihub
from importlib.metadata import version as installed
from aihub.db import migrations,version,check
assert Path(aihub.__file__).resolve().is_relative_to(Path(sys.prefix).resolve())
files=migrations()
c=sqlite3.connect(Path(sys.argv[1]).as_uri()+sys.argv[2],uri=True)
c.execute('begin')
print(json.dumps(dict(package=installed('aihub-community'),schema=version(c,files),latest=len(files),heads=check(c))))
c.close()"""
    result = subprocess.run(
        [
            python,
            "-I",
            "-X",
            "utf8",
            "-c",
            script,
            path,
            "?mode=ro&immutable=1" if sealed else "?mode=ro",
        ],
        capture_output=True,
        timeout=90,
    )
    ensure(result.returncode == 0, "SCHEMA_INVALID_OR_DAMAGED")
    info = json.loads(result.stdout)
    ensure(not latest or info["schema"] == info["latest"], "UPGRADE_REQUIRED")
    ensure(not project or project in info["heads"], "PROJECT_NOT_FOUND")
    return info


def show(info):
    print(
        "OK",
        info["package"],
        "schema",
        info["schema"],
        "projects",
        len(info["heads"]),
        flush=True,
    )


def stores(root):
    return [
        safe(p)
        for p in [root / "data", *root.glob("recovered-*")]
        if re.fullmatch("data|recovered-[0-9a-f]{32}", p.name) and p.is_dir()
    ]


def stage_check(step):
    # Named boundaries are patched only by the isolated regression harness.
    pass


PYTHON = "Scripts/python.exe" if os.name == "nt" else "bin/python"
SITE = "Lib/site-packages" if os.name == "nt" else "lib/python3.12/site-packages"


def require_idle(path):
    if os.name == "posix":
        # SQLite clients use byte range locks. flock alone does not cover
        # them. Also check for idle open handles, or fail closed.
        import fcntl

        try:
            with path.open("r+b") as stream:
                fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
                fcntl.lockf(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
                if sys.platform == "linux":
                    # A write lease requires zero competing opens (including idle ones).
                    fcntl.fcntl(stream, fcntl.F_SETLEASE, fcntl.F_WRLCK)
                    fcntl.fcntl(stream, fcntl.F_SETLEASE, fcntl.F_UNLCK)
                elif sys.platform == "darwin":
                    # Include our own descriptor as a positive control.
                    result = subprocess.run(
                        ["/usr/sbin/lsof", "-nP", "-Fp", "--", str(path)],
                        capture_output=True,
                        timeout=15,
                    )
                    ensure(
                        result.returncode == 0
                        and not result.stderr
                        and result.stdout.splitlines() == [f"p{os.getpid()}".encode()],
                        "BUSY",
                    )
                else:
                    raise SystemExit("BUSY: cannot establish exclusive access")
        except (OSError, AttributeError, subprocess.TimeoutExpired):
            raise SystemExit("BUSY: cannot establish exclusive access")
        return
    # SQLite can have an open, idle handle with no active transaction.
    import ctypes
    from ctypes import wintypes as w

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    open_file = kernel.CreateFileW
    open_file.argtypes = [
        w.LPCWSTR,
        w.DWORD,
        w.DWORD,
        w.LPVOID,
        w.DWORD,
        w.DWORD,
        w.HANDLE,
    ]
    open_file.restype = w.HANDLE
    handle = open_file(str(path), 0x80000000, 0, None, 3, 0, None)
    ensure(handle != w.HANDLE(-1).value, "BUSY: close database users before recovery")
    kernel.CloseHandle(w.HANDLE(handle))


def prepare_rollback(db):
    # Called under the installation and store locks. Never unlink SQLite files.
    require_idle(db)
    sidecars = [
        safe(db.with_name(db.name + suffix)) for suffix in ("-wal", "-journal", "-shm")
    ]
    for path in sidecars:
        if path.exists():
            require_idle(path)
            if path != sidecars[2]:
                ensure(
                    path.stat().st_size == 0,
                    "UNRESOLVED_DATABASE_WRITES: preserve database and journal",
                )
    try:
        with closing(
            sqlite3.connect(db.as_uri() + "?mode=rw", uri=True, timeout=0)
        ) as c:
            c.execute("BEGIN EXCLUSIVE")
            ensure(
                c.execute("PRAGMA integrity_check").fetchall() == [("ok",)],
                "DATABASE_INVALID",
            )
            c.rollback()
            ensure(
                c.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()[0] == 0, "BUSY"
            )
    except sqlite3.Error as err:
        raise SystemExit("BUSY_OR_INVALID_DATABASE: recovery paused") from err
    require_idle(db)
    ensure(
        not any(p.exists() for p in sidecars), "BUSY: SQLite has not released the store"
    )


def rollback(root):
    marker = safe(root / "update.pending")
    record = json.loads(marker.read_text(), object_pairs_hook=unique_fields)
    ensure(
        re.fullmatch("update-[0-9a-f]{32}", record["work"])
        and re.fullmatch("data|recovered-[0-9a-f]{32}", record["store"]),
        "invalid recovery journal",
    )
    work = safe(root / record["work"])
    data = safe(root / record["store"])
    db = database_file(data)
    previous = safe(work / "previous")
    runtime = safe(root / "runtime")
    original = safe(work / "original.db")
    old_python = safe((previous if previous.exists() else runtime) / PYTHON)
    before = record["before"]
    # A prior recover may have already restored either component. Use the
    # surviving artifacts, including 0.2.2 journals without snapshot hashes.
    prepare_rollback(db)
    seals = safe(work / "snapshots.json")
    if seals.exists():
        hashes = json.loads(seals.read_text(), object_pairs_hook=unique_fields)
        ensure(hash_file(db) in (hashes["old"], hashes["new"]), "DATABASE_CHANGED")
        ensure(
            hash_file(original if original.exists() else db) == hashes["old"],
            "SNAPSHOT_CHANGED",
        )
    if original.exists():
        require_idle(original)
        ensure(
            not any(
                safe(original.with_name(original.name + s)).exists()
                for s in ("-wal", "-shm", "-journal")
            ),
            "SNAPSHOT_BUSY",
        )
        ensure(
            inspect_file(old_python, original, latest=False, sealed=True) == before,
            "SNAPSHOT_INVALID",
        )
        if not seals.exists():
            # Old releases can have already moved the runtime back.
            active = safe(runtime / PYTHON)
            info = inspect_file(
                active if active.is_file() else old_python,
                db,
                latest=False,
                sealed=True,
            )
            ensure(info["heads"] == before["heads"], "DATABASE_CHANGED")
        require_idle(db)
        ensure(
            not any(
                safe(db.with_name(db.name + s)).exists()
                for s in ("-wal", "-shm", "-journal")
            ),
            "BUSY",
        )
        original.replace(db)
    stage_check("rollback_database")
    ensure(
        inspect_file(old_python, db, latest=False, sealed=True) == before,
        "recovery mismatch",
    )
    if previous.exists():
        if runtime.exists():
            runtime.rename(safe(work / "failed"))
        stage_check("rollback_detached")
        previous.rename(runtime)
    stage_check("rollback_runtime")
    info = inspect_file(safe(runtime / PYTHON), db, latest=False, sealed=True)
    ensure(info == before, "recovery mismatch")
    marker.rename(safe(work / "rolled-back.json"))
    print("ROLLED_BACK", data.name, flush=True)
    show(info)


def update(root, data, project, python, install, run):
    runtime = safe(root / "runtime")
    db = database_file(data)
    require_idle(db)
    before = inspect_store(python, data, project, latest=False)
    print("BEFORE", flush=True)
    show(before)
    for folder, dirs, files in os.walk(
        runtime, onerror=lambda e: sys.exit("runtime unreadable")
    ):
        for name in dirs + files:
            entry = Path(folder) / name
            st = entry.lstat()
            if os.name == "posix" and entry.is_symlink():
                # CPython may create lib64 -> lib even with symlinks=False.
                ensure(
                    entry == runtime / "lib64"
                    and os.readlink(entry) == "lib"
                    and not (runtime / "lib").is_symlink(),
                    "linked runtime entry",
                )
                continue
            ensure(
                not getattr(st, "st_file_attributes", 0) & 0x400
                and (name in dirs or st.st_nlink == 1),
                "linked runtime entry",
            )
    work = safe(root / ("update-" + uuid.uuid4().hex))
    work.mkdir()
    stage = work / "candidate"
    stage.mkdir()
    with closing(sqlite3.connect(db)) as conn:
        ensure(
            conn.execute("pragma wal_checkpoint(truncate)").fetchone()[0] == 0, "BUSY"
        )
    ensure(
        not any(
            (data / ("core.db" + s)).exists() for s in ("-wal", "-shm", "-journal")
        ),
        "BUSY",
    )
    source_hash = hash_file(db)
    shutil.copyfile(db, stage / "core.db")
    marker = safe(root / "update.pending")
    tmp = work / "plan.json"
    tmp.write_text(json.dumps(dict(work=work.name, store=data.name, before=before)))
    tmp.rename(marker)
    try:
        runtime.rename(work / "previous")
        shutil.copytree(work / "previous", runtime, symlinks=True)
        install()
        stage_check("package")
        run("-m", "aihub.cli", "--data-dir", str(stage), "upgrade")
        run("-m", "pip", "--isolated", "--disable-pip-version-check", "check")
        after = inspect_store(python, stage, project)
        ensure(before["heads"] == after["heads"], "audit mismatch")
        ensure(
            (last_selection(root) or None)
            == (dict(store=data.name, project=project) if project else None),
            "selection changed",
        )
        if before["schema"] != after["schema"]:
            backups = safe(data / "backups")
            backups.mkdir(exist_ok=True)
            for entry in (stage / "backups").iterdir():
                entry.rename(safe(backups / entry.name))
            ensure(
                not (stage / "core.db-wal").exists()
                or not (stage / "core.db-wal").stat().st_size,
                "uncheckpointed",
            )
            require_idle(db)
            ensure(
                hash_file(db) == source_hash
                and not any(
                    (data / ("core.db" + ext)).exists()
                    for ext in ("-wal", "-shm", "-journal")
                ),
                "DATABASE_CHANGED",
            )
            shutil.copyfile(db, work / "saved.tmp")
            (work / "snapshots.tmp").write_text(
                json.dumps(
                    {
                        "old": hash_file(work / "saved.tmp"),
                        "new": hash_file(stage / "core.db"),
                    }
                )
            )
            (work / "snapshots.tmp").rename(work / "snapshots.json")
            (work / "saved.tmp").rename(work / "original.db")
            (stage / "core.db").replace(db)
        stage_check("database")
        ensure(
            inspect_store(python, data, project) == after, "update verification failed"
        )
        stage_check("validated")
        marker.rename(work / "committed.json")
    except BaseException:
        try:
            rollback(root)
        except BaseException as error:
            raise SystemExit(
                "RECOVERY_REQUIRED: close all apps and run manage.py recover on this installation"
            ) from error
        raise
    show(after)


def maintenance(root, op, data, project, python, install, run):
    with ExitStack() as stack:
        stack.enter_context(exclusive(root / "maintenance.lock"))
        for folder in stores(root):
            stack.enter_context(exclusive(folder / "lock"))
        if op == "recover":
            ensure((root / "update.pending").is_file(), "no pending update")
            return rollback(root)
        ensure(not (root / "update.pending").exists(), "RECOVERY_REQUIRED")
        return update(root, data, project, python, install, run)


def main():
    if os.name == "posix":
        os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "action",
        choices=[
            "install",
            "doctor",
            "update",
            "recover",
            "remove",
            "preview",
            "configure",
            "reset",
        ],
    )
    parser.add_argument("root", type=Path)
    parser.add_argument("--project")
    parser.add_argument("--package", choices=["wheel", "sdist"], default="wheel")
    a = parser.parse_args()
    ensure(
        (os.name == "nt" or sys.platform in ("darwin", "linux"))
        and sys.version_info[:2] == (3, 12),
        "Python 3.12 required",
    )
    root = safe(a.root)
    runtime = safe(root / "runtime")
    data = safe(root / "data")
    marker = safe(root / "installation.json")
    if not marker.exists():
        ensure(
            a.action == "install" and not root.exists(),
            "choose a new private directory",
        )
        root.mkdir(parents=True, mode=0o700)
        marker.write_text('{"format":"aihub-windows-1"}')
    ensure(
        json.loads(marker.read_text()) == {"format": "aihub-windows-1"},
        "not a managed root",
    )
    python = safe(runtime / PYTHON)
    op = a.action
    if op == "recover":
        return maintenance(root, op, None, None, None, None, None)
    ensure(
        not safe(root / "update.pending").exists(),
        "RECOVERY_REQUIRED: run manage.py recover",
    )
    choice = last_selection(root)
    ensure(choice != {}, "INVALID_SELECTION: reopen desktop and select a store")
    selected = choice["project"] if choice else None
    if choice:
        data = safe(root / choice["store"])
    if op in ("install", "update", "doctor"):
        verify()
        print(
            "TARGET",
            data.name,
            "PROJECT",
            selected or "(none)",
            "SHARED_RUNTIME",
            runtime,
            flush=True,
        )
        if choice:
            ensure(database_file(data).is_file(), "MISSING_DATABASE")
    a.project = a.project or selected or "atlas"
    if op == "install" and (not python.is_file() or not (runtime / SITE / "pip/__init__.py").is_file()):
        venv.EnvBuilder(with_pip=True, symlinks=False).create(runtime)
    ensure(python.is_file(), "missing runtime")

    def run(*args):
        subprocess.run([str(python), "-I", "-X", "utf8", *args], cwd=root, check=True)

    def pip(*args):
        run(
            "-m",
            "pip",
            "--isolated",
            "--disable-pip-version-check",
            "--no-cache-dir",
            *args,
        )

    if op in ("preview", "configure", "reset"):
        profiles(root, plans(python, data, a.project), op)
        return
    if op == "remove":
        pip("uninstall", "-y", "aihub-community")
        print("Package removed. Runtime, data, backups and profiles retained.")
        return

    def install_package():
        suffix = ".whl" if a.package == "wheel" else ".tar.gz"
        names = [
            k
            for k in json.loads((KIT / "checksums.json").read_text())
            if "/" not in k and k.endswith(suffix)
        ]
        ensure(len(names) == 1, "ambiguous artifact")
        pkg = KIT / names[0]
        # Bootstrap only from the verified local wheel set, before handling sdists.
        [installer] = [
            line
            for line in (KIT / "requirements.lock").read_text().splitlines()
            if line.startswith("pip==")
        ]
        pip(
            "install",
            "--no-index",
            "--no-deps",
            "--only-binary=:all:",
            "--find-links",
            str(KIT / "wheels"),
            installer,
        )
        pip(
            "install",
            "--no-index",
            "--find-links",
            str(KIT / "wheels"),
            "--no-build-isolation",
            "setuptools==84.2.1",
            "wheel==0.48.0",
        )
        pip(
            "install",
            "--no-index",
            "--find-links",
            str(KIT / "wheels"),
            "--no-build-isolation",
            "--upgrade",
            str(pkg),
        )

    if op == "update" or (
        op == "install"
        and (runtime / SITE / "aihub/__init__.py").exists()
        and database_file(data).exists()
    ):
        return maintenance(root, op, data, selected, python, install_package, run)
    if op == "install":
        install_package()
        run(
            "-m",
            "aihub.cli",
            "--data-dir",
            str(data),
            "upgrade" if data.exists() else "init",
        )
    pip("check")
    if op == "doctor" and data.name != "data":
        try:
            original = inspect_store(python, root / "data", latest=False)
            print(
                "ORIGINAL",
                "OK"
                if original["schema"] == original["latest"]
                else "UPGRADE_REQUIRED",
            )
        except SystemExit as err:
            print("ORIGINAL", str(err))
    show(inspect_store(python, data, selected))
    if op == "doctor":
        plans_to_check = [("CLI", a.project, root / "profiles")]
        if selected:
            plans_to_check.insert(
                0, ("DESKTOP", selected, root / "connections" / data.name / selected)
            )
        failed = False
        for label, project, home in plans_to_check:
            status = profiles(root, plans(python, data, project), op, home=home)
            print(label, "expected", data.name, project, json.dumps(status))
            if "EDITED" in status.values():
                print(
                    "Different target or edited file. Compare with preview. Existing files preserved."
                )
            failed |= any(s not in ("READY", "NOT_CONFIGURED") for s in status.values())
        if failed:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
