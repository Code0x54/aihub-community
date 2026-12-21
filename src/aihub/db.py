import hashlib
import json
import re
import sqlite3
import time
import uuid
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

import portalocker as pl

from .canonical import canonical_json as dump
from .canonical import hash_value


class Error(Exception):
    def __init__(self, code, **kw):
        super().__init__(code)
        self.data = dict(
            ok=False, error=code, retryable=code in ("BUSY", "OUTCOME_UNKNOWN"), **kw
        )


def require(ok, code="INVALID_INPUT", **kw):
    if not ok:
        raise Error(code, **kw)


def now():
    return datetime.now(UTC).isoformat()


def uid():
    return uuid.uuid4().hex


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def safe(path):
    p = Path(path).absolute()
    require(".." not in p.parts and not str(p).startswith(chr(92) * 2))
    for x in [*reversed(p.parents), p]:
        require(
            not x.is_symlink()
            and not x.is_junction()
            and not (x.is_file() and x.stat().st_nlink != 1)
        )
    return p


@contextmanager
def locked(root, exclusive=False):
    path = safe(root / "lock")
    with path.open("a+b") as fh:
        end = time.monotonic() + 5
        while True:
            try:
                pl.lock(fh, (pl.LOCK_EX if exclusive else pl.LOCK_SH) | pl.LOCK_NB)
                break
            except pl.exceptions.LockException:
                if time.monotonic() > end:
                    raise Error("BUSY")
                time.sleep(0.05)
        try:
            yield
        finally:
            pl.unlock(fh)


@contextmanager
def transaction(c, write=True):
    try:
        c.execute("BEGIN IMMEDIATE" if write else "BEGIN")
        yield
        try:
            c.commit()
        except sqlite3.Error:
            raise Error("OUTCOME_UNKNOWN")
    except sqlite3.Error as e:
        raise Error(
            "BUSY" if "locked" in str(e) or "busy" in str(e) else "STORAGE_ERROR"
        ) from e
    finally:
        if c.in_transaction:
            c.rollback()


SQL = Path(__file__).parent / "sql"


def migrations():
    try:
        manifest = json.loads((SQL / "manifest.json").read_text())
        files = sorted(SQL.glob("*.sql"))
        require(
            [p.name for p in files]
            == ["0001_core.sql", "0002_indexes.sql", "0003_uniqueness.sql"]
            and {p.name: sha(p) for p in files} == manifest,
            "SCHEMA_INVALID",
        )
        return files
    except (OSError, ValueError):
        raise Error("SCHEMA_INVALID")


def version(c, files):
    try:
        require(
            c.execute("select format from meta").fetchall() == [(1,)], "SCHEMA_INVALID"
        )
        rows = c.execute(
            "select version,name,checksum from schema_migrations order by version"
        ).fetchall()
        require(
            rows
            and rows
            == [(i, p.name, sha(p)) for i, p in enumerate(files[: len(rows)], 1)],
            "SCHEMA_INVALID",
        )
        if len(rows) >= 3:
            indexes = {r[1] for r in c.execute("pragma index_list('entities')") if r[2]}
            require(
                {"active_key", "verification_once", "decision_once"} <= indexes,
                "SCHEMA_INVALID",
            )
        return len(rows)
    except sqlite3.Error:
        raise Error("SCHEMA_INVALID")


def migrate(c, files, start, owner):
    with transaction(c):
        if start:
            start = version(c, files)
        for i, path in enumerate(files[start:], start + 1):
            statement = ""
            for line in path.read_text(encoding="utf8").splitlines(True):
                statement += line
                if sqlite3.complete_statement(statement):
                    c.execute(statement)
                    statement = ""
            require(not statement.strip(), "SCHEMA_INVALID")
            c.execute(
                "insert into schema_migrations values(?,?,?,?)",
                (i, path.name, sha(path), now()),
            )
        if not start:
            c.execute("insert into meta values(?,?,1)", (uid(), owner))


def check(c):
    require(
        c.execute("pragma integrity_check").fetchall() == [("ok",)]
        and not c.execute("pragma foreign_key_check").fetchall(),
        "BACKUP_INVALID",
    )
    heads = {}
    for p, n in c.execute("select p,revision from projects"):
        prev = None
        rows = c.execute(
            "select seq,event,digest from audit where p=? order by seq", (p,)
        ).fetchall()
        require(len(rows) == n, "BACKUP_INVALID")
        for i, (seq, event, h) in enumerate(rows, 1):
            e = json.loads(event)
            require(
                i == seq
                and e["seq"] == seq
                and e["p"] == p
                and e["prev"] == prev
                and hash_value(e) == h,
                "BACKUP_INVALID",
            )
            stored = c.execute(
                "select request_hash,result from receipts where p=? and seq=?", (p, i)
            ).fetchall()
            require(
                len(stored) == 1
                and stored[0][0] == e["request_hash"]
                and json.loads(stored[0][1])["event_id"] == e["id"],
                "BACKUP_INVALID",
            )
            changes = {
                k: hash_value(json.loads(s))
                for k, s in c.execute(
                    "select id,snapshot from revisions where p=? and seq=?", (p, seq)
                )
            }
            require(changes == e["changed"], "BACKUP_INVALID")
            prev = h
        for k, v, s in c.execute(
            "select id,revision,doc from entities where p=?", (p,)
        ):
            require(
                c.execute(
                    "select revision,snapshot from revisions where p=? and id=? order by revision desc limit 1",
                    (p, k),
                ).fetchone()
                == (v, s),
                "BACKUP_INVALID",
            )
        require(
            c.execute(
                "select count(distinct seq) from receipts where p=?", (p,)
            ).fetchone()[0]
            == n,
            "BACKUP_INVALID",
        )
        heads[p] = [n, prev]
    return heads


def dbpath(root):
    path = safe(root / "core.db")
    for suffix in ("-wal", "-shm", "-journal"):
        safe(str(path) + suffix)
    return path


@contextmanager
def database(directory, mode="open", owner="owner"):
    root = safe(directory)
    if root.name == "data" or re.fullmatch(r"recovered-[0-9a-f]{32}", root.name):
        require(not (root.parent / "update.pending").exists(), "RECOVERY_REQUIRED")
    files = migrations()
    if mode == "init":
        root.mkdir(parents=True, exist_ok=True, mode=0o700)
    require(root.is_dir(), "NOT_FOUND")
    with locked(root, mode in ("init", "upgrade", "restore")):
        path = dbpath(root)
        fresh = not path.exists()
        require(not fresh or mode == "init", "NOT_FOUND")
        c = sqlite3.connect(path, isolation_level=None, timeout=5)
        try:
            start = 0 if fresh else version(c, files)
            require(start == len(files) or fresh or mode == "upgrade", "SCHEMA_INVALID")
            c.execute("pragma foreign_keys=on")
            c.execute("pragma busy_timeout=5000")
            c.execute("pragma journal_mode=wal")
            c.execute("pragma synchronous=full")
            if start < len(files):
                if start:
                    backup(c, root)
                migrate(c, files, start, owner)
            yield c
        finally:
            c.close()


def inspect(path):
    c = sqlite3.connect(path.as_uri() + "?mode=ro&immutable=1", uri=True)
    try:
        return dict(
            version=version(c, migrations()),
            heads=check(c),
            size=path.stat().st_size,
            sha256=sha(path),
        )
    finally:
        c.close()


def backup(c, root):
    bid = uid()
    folder = safe(root / "backups" / bid)
    folder.mkdir(parents=True, mode=0o700)
    path = folder / "core.db"
    dst = sqlite3.connect(path)
    try:
        c.backup(dst, pages=256)
        dst.execute("pragma journal_mode=delete")
    finally:
        dst.close()
    (folder / "manifest.json").write_text(dump(inspect(path)), encoding="utf8")
    return bid


def restore(root, bid, target):
    require(re.fullmatch("[a-f0-9]{32}", bid), "BACKUP_INVALID")
    target = safe(target)
    require(not target.exists() and target.parent.is_dir(), "BACKUP_INVALID")
    folder = safe(root / "backups" / bid)
    try:
        path = safe(folder / "core.db")
        expected = json.loads(safe(folder / "manifest.json").read_text(encoding="utf8"))
        require(
            sha(path) == expected["sha256"] and inspect(path) == expected,
            "BACKUP_INVALID",
        )
        tmp = target.with_name(".restore-" + uid())
        tmp.mkdir(mode=0o700)
        import shutil

        dst = tmp / "core.db"
        shutil.copyfile(path, dst)
        require(inspect(dst) == expected, "BACKUP_INVALID")
        tmp.rename(target)
    except (ValueError, OSError, sqlite3.Error, KeyError, TypeError, Error) as exc:
        raise Error("BACKUP_INVALID") from exc


def export(c, root, p):
    with transaction(c, False):
        data = {"format_version": 1}
        for table in ("projects", "entities", "links", "audit", "revisions"):
            cur = c.execute(f"select * from {table} where p=? order by 1,2,3", (p,))
            data[table] = [
                dict(zip([x[0] for x in cur.description], row)) for row in cur
            ]
        require(data["projects"], "NOT_FOUND")
    out = safe(root / "exports")
    out.mkdir(exist_ok=True, mode=0o700)
    path = out / (uid() + ".json")
    tmp = path.with_suffix(".tmp")
    tmp.write_text(dump(data), encoding="utf8")
    tmp.rename(path)
    return path.name
