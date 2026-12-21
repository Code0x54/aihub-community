"""Short-lived worker under the installed runtime. No paths supplied by the browser."""

import json
import sys
from pathlib import Path

from aihub.cli import parse, unique
from aihub.core import Hub
from aihub.db import (
    Error,
    backup,
    database,
    locked,
    restore,
    safe,
    transaction,
    uid,
)


def dispatch(root, x):
    op = x["op"]
    data = safe(root / sys.argv[2])
    if op == "restore":
        with locked(data, True):
            target = root / ("recovered-" + uid())
            restore(data, x["id"], target)
        with database(target, "upgrade") as c:
            return {
                "folder": target.name,
                "projects": c.execute("select count(*) from projects").fetchone()[0],
            }
    if op == "backups":
        folder = safe(data / "backups")
        return {
            "backups": sorted(
                [
                    dict(
                        id=p.name,
                        created=safe(p / "manifest.json").stat().st_mtime,
                        size=safe(p / "core.db").stat().st_size,
                    )
                    for p in folder.glob("*")
                    if safe(p / "manifest.json").is_file()
                    and safe(p / "core.db").is_file()
                ],
                key=lambda x: -x["created"],
            )
        }
    with database(data) as c:
        if op == "backup":
            return {"id": backup(c, data)}
        if op == "projects":
            return {
                "projects": [
                    dict(id=p, name=n, revision=r)
                    for p, n, r in c.execute(
                        "select p,name,revision from projects order by created_at desc"
                    )
                ]
            }
        p = x["project"]
        h = Hub(c, p, client="desktop", reviewer=True)
        if op == "create":
            return h.write("create", x["key"], name=x["name"].strip())
        h.revision()
        if op == "view":
            with transaction(c, False):
                records = h.rows("record")
                ver = {v["record_id"]: v for v in h.rows("verification")}
                for r in records:
                    r["verification"] = ver.get(r["id"])
                return dict(
                    revision=h.revision(),
                    state=h.get(p, "state"),
                    records=records,
                    proposals=h.review_paths(),
                    decisions=h.rows("decision"),
                )
        key = x["key"]
        if op == "review":
            return h.write(
                "review",
                key,
                id=x["id"],
                revision=x["revision"],
                approve=x["approve"],
                note=x["note"],
            )
        if op == "verify":
            return h.write("verify", key, id=x["id"], revision=0, note=x["note"])
        if op == "add":
            extra = (
                {"check_name": x["check_name"], "reported": x["reported"]}
                if x["kind"] == "test"
                else {}
            )
            return h.write(
                "record_add",
                key,
                kind=x["kind"],
                source=x["source"],
                body=x["body"],
                **extra,
            )
        if op == "propose":
            return h.write(
                "propose",
                key,
                kind=x["kind"],
                base_revision=x["base"],
                payload=x["payload"],
                reason=x["reason"],
                record_ids=x["ids"],
                **({"retry_of": x["retry_of"]} if "retry_of" in x else {}),
            )
        raise Error("INVALID_INPUT")


try:
    answer = dispatch(safe(Path(sys.argv[1])), unique(parse(sys.stdin.buffer.read())))
    print(json.dumps(answer))
except Error as e:
    print(json.dumps(e.data))
except (ValueError, TypeError, KeyError, AttributeError):
    print('{"error":"INVALID_INPUT"}')
except Exception:
    print('{"error":"STORAGE_ERROR"}')
