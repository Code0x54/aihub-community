import json
import re
import sqlite3
from unicodedata import normalize

from .canonical import canonical_json as dump
from .canonical import hash_value, sha256_text
from .db import Error, now, require, transaction, uid
from .terms import TOKEN_RE, build_match_query


def tokens(value):
    return [w.lower() for w in TOKEN_RE.findall(normalize("NFC", value))]


def postings(value):
    # Encode identical Python tokens in both modes. UTF-8 hex preserves prefix matching.
    return " ".join(t.encode().hex() for t in tokens(value))


def text(value, n=512):
    require(
        isinstance(value, str)
        and value.strip()
        and len(value) <= n
        and not any(0xD800 <= ord(x) <= 0xDFFF for x in value)
    )
    return value


def slug(v):
    require(re.fullmatch("[a-z0-9][a-z0-9_-]{0,63}", text(v)))
    return v


def fields(data, keys):
    require(isinstance(data, dict) and set(data) == set(keys.split()))


def integer(v):
    require(type(v) == int and 0 <= v < 2**63)


class Hub:
    def __init__(self, c, p, client="local", *, reviewer=False):
        self.c = c
        self.p = slug(p)
        require(re.fullmatch("[a-zA-Z0-9_-]{1,32}", client))
        self.client = client
        self.reviewer = reviewer
        self.actor = (
            "reviewer/" + c.execute("select owner from meta").fetchone()[0]
            if reviewer
            else "agent/" + client
        )

    def revision(self):
        row = self.c.execute(
            "select revision from projects where p=?", (self.p,)
        ).fetchone()
        require(row, "NOT_FOUND")
        return row[0]

    def get(self, id, kind):
        row = self.c.execute(
            "select doc from entities where p=? and id=? and kind=?",
            (self.p, text(id), kind),
        ).fetchone()
        require(row, "NOT_FOUND")
        return json.loads(row[0])

    def rows(self, kind):
        return [
            json.loads(s)
            for (s,) in self.c.execute(
                "select doc from entities where p=? and kind=? order by json_extract(doc,'$.created_seq') desc",
                (self.p, kind),
            )
        ]

    def put(self, kind, doc):
        id = doc["id"]
        doc["revision"] = doc.get("revision", 0) + 1
        doc.setdefault("created_seq", self.seq)
        s = dump(doc)
        self.c.execute(
            "insert into entities values(?,?,?,?,?) on conflict(p,id) do update set doc=excluded.doc,revision=excluded.revision",
            (self.p, id, kind, doc["revision"], s),
        )
        self.c.execute(
            "insert into revisions values(?,?,?,?,?)",
            (self.p, id, doc["revision"], self.seq, s),
        )
        self.changed[id] = hash_value(doc)
        return doc

    def link(self, a, b):
        self.c.execute("insert into links values(?,?,?)", (self.p, a, b))

    def active(self, key):
        return next(
            (
                d
                for d in self.rows("decision")
                if d["key"] == key and d["status"] == "active"
            ),
            None,
        )

    def review_paths(self):
        """Compute ancestor state from the current snapshot, never rewrite history."""
        rows = self.rows("proposal")
        paths = {}
        totals = {}
        for q in reversed(rows):
            parent = q.get("retry_of")
            # Parents must already exist in creation order. Missing and cyclic links fail closed.
            root, depth, closed = paths.get(parent, (q["id"], 0, bool(parent)))
            q["line_closed"] = closed or bool(q.get("replaced_by"))
            live = q["status"] == "proposed" and not q["line_closed"]
            totals[root] = totals.get(root, 0) + int(live)
            paths[q["id"]] = (
                root,
                depth + int(live),
                q["line_closed"] or q["status"] not in ("proposed", "failed"),
            )
        for q in rows:
            root, depth, closed = paths[q["id"]]
            q["line_available"] = not closed and totals[root] == depth
        return rows

    def require_open_path(self, proposal_id):
        item = next(q for q in self.review_paths() if q["id"] == proposal_id)
        require(not item["line_closed"], "ALREADY_REVIEWED")
        require(item["line_available"], "ALREADY_REVIEWED")

    def validate(self, x):
        data = x["payload"]
        require(isinstance(data, dict))
        integer(x["base_revision"])
        if x["kind"] == "state_patch":
            require(data and data.keys() <= {"current", "next"})
            for v in data.values():
                text(v)
            old = self.get(self.p, "state")
            actual = old["revision"]
            require(
                actual == x["base_revision"],
                "REVISION_CONFLICT",
                actual_revision=actual,
            )
            require(any(old[k] != v for k, v in data.items()))
            return old
        require(x["kind"] == "decision" and x["record_ids"])
        fields(data, "key statement next supersedes_id")
        for k in ["statement", "next"]:
            text(data[k])
        old = self.active(slug(data["key"]))
        if data["supersedes_id"] is not None:
            self.get(data["supersedes_id"], "decision")
        actual = old["revision"] if old else 0
        require(
            actual == x["base_revision"]
            and (old or {}).get("id") == data["supersedes_id"],
            "REVISION_CONFLICT",
            actual_revision=actual,
        )
        return old

    def mutate(self, op, x):
        if op == "create":
            fields(x, "name")
            self.c.execute(
                "insert into projects values(?,?,0,?)",
                (self.p, text(x["name"], 128), self.time),
            )
            return self.put("state", dict(id=self.p, current="", next=""))
        if op == "record_add":
            test = x.get("kind") == "test"
            fields(x, "kind body source" + (" check_name reported" if test else ""))
            require(x["kind"] in ("claim", "test", "reference"))
            if test:
                text(x["check_name"], 64)
                require(x["reported"] in ("pass", "fail", "not_run"))
            text(x["source"], 256)
            return self.put(
                "record",
                dict(
                    x,
                    id="r_" + uid(),
                    actor=self.actor,
                    client=self.client,
                    created_at=self.time,
                    content_hash=sha256_text(text(x["body"], 8192)),
                ),
            )
        if op == "propose":
            retry = "retry_of" in x
            fields(
                x,
                "kind reason base_revision record_ids payload"
                + (" retry_of" if retry else ""),
            )
            text(x["reason"])
            ids = x["record_ids"]
            require(type(ids) == list and len(ids) <= 16)
            for id in ids:
                self.get(id, "record")
            require(len(set(ids)) == len(ids))
            self.validate(x)
            if retry:
                require(self.reviewer, "FORBIDDEN")
                parent = self.get(x["retry_of"], "proposal")
                self.require_open_path(parent["id"])
                require(
                    parent["kind"] == x["kind"]
                    and parent["payload"].get("key") == x["payload"].get("key")
                    and parent["status"] in ("proposed", "failed")
                    and not parent.get("replaced_by")
                    and (
                        parent["base_revision"] != x["base_revision"]
                        or parent["payload"].get("supersedes_id")
                        != x["payload"].get("supersedes_id")
                    )
                )
                # The write transaction holds this branch until commit.
            doc = self.put(
                "proposal",
                dict(
                    x,
                    id="p_" + uid(),
                    proposed_by=self.actor,
                    created_at=self.time,
                    status="proposed",
                ),
            )
            if retry:
                self.link(doc["id"], parent["id"])
            for id in ids:
                self.link(doc["id"], id)
            return doc
        if op == "verify":
            fields(x, "id revision note")
            r = self.get(x["id"], "record")
            require(r.get("reported") in ("pass", "fail"))
            integer(x["revision"])
            require(
                x["revision"] == 0 and not self.confirmed(x["id"]), "REVISION_CONFLICT"
            )
            doc = self.put(
                "verification",
                dict(
                    id="v_" + x["id"],
                    record_id=x["id"],
                    note=text(x["note"]),
                    reviewer=self.actor,
                    verified_at=self.time,
                ),
            )
            self.link(doc["id"], r["id"])
            return doc
        fields(x, "id revision approve note")
        require(type(x["approve"]) == bool)
        integer(x["revision"])
        q = self.get(x["id"], "proposal")
        require(q["status"] == "proposed", "ALREADY_REVIEWED")
        require(
            q["revision"] == x["revision"],
            "REVISION_CONFLICT",
            actual_revision=q["revision"],
        )
        q.update(
            reviewed_by=self.actor,
            reviewed_at=self.time,
            review_note=text(x["note"]),
            status="rejected",
        )
        if x["approve"]:
            self.require_open_path(q["id"])
            try:
                old = self.validate(q)
            except Error as e:
                if e.data["error"] != "REVISION_CONFLICT":
                    raise
                q.update(status="failed", failure=e.data)
                return self.put("proposal", q)
            if q["kind"] == "state_patch":
                doc = self.put(
                    "state",
                    dict(
                        old, **q["payload"], updated_by=self.actor, updated_at=self.time
                    ),
                )
            else:
                if old:
                    self.put(
                        "decision", dict(old, status="superseded", valid_to=self.time)
                    )
                doc = self.put(
                    "decision",
                    dict(
                        q["payload"],
                        id="d_" + uid(),
                        status="active",
                        reason=q["reason"],
                        approved_by=self.actor,
                        valid_from=self.time,
                        proposal_id=q["id"],
                        record_ids=q["record_ids"],
                    ),
                )
                self.link(doc["id"], q["id"])
            q.update(status="committed", result_id=doc["id"])
            child = q
            while child.get("retry_of"):
                parent = self.get(child["retry_of"], "proposal")
                require(not parent.get("replaced_by"), "ALREADY_REVIEWED")
                if parent["status"] == "proposed":
                    parent.update(
                        status="superseded",
                        reviewed_by=self.actor,
                        reviewed_at=self.time,
                        review_note=q["review_note"],
                    )
                parent.update(replaced_by=q["id"])
                self.put("proposal", parent)
                child = parent
        return self.put("proposal", q)

    def write(self, op, key, **x):
        require(
            op in ("record_add", "propose")
            or self.reviewer
            and op in ("create", "review", "verify"),
            "FORBIDDEN",
        )
        require(not re.search(r"\s", text(key, 200)))
        h = hash_value([op, self.p, self.actor, x])
        with transaction(self.c):
            row = self.c.execute(
                "select request_hash,result from receipts where p=? and actor=? and key=?",
                (self.p, self.actor, key),
            ).fetchone()
            if row:
                require(h == row[0], "IDEMPOTENCY_MISMATCH")
                return dict(json.loads(row[1]), replayed=True)
            if op == "create":
                require(
                    not self.c.execute(
                        "select 1 from projects where p=?", (self.p,)
                    ).fetchone(),
                    "ALREADY_EXISTS",
                )
                self.seq = 1
            else:
                self.seq = self.revision() + 1
            self.time = now()
            self.changed = {}
            doc = self.mutate(op, x)
            self.c.execute(
                "update projects set revision=? where p=?", (self.seq, self.p)
            )
            prev = self.c.execute(
                "select digest from audit where p=? order by seq desc limit 1",
                (self.p,),
            ).fetchone()
            event = dict(
                p=self.p,
                seq=self.seq,
                at=self.time,
                id=uid(),
                actor=self.actor,
                action=op,
                prev=prev[0] if prev else None,
                changed=self.changed,
                request_hash=h,
            )
            self.c.execute(
                "insert into audit values(?,?,?,?)",
                (self.p, self.seq, dump(event), hash_value(event)),
            )
            result = dict(
                ok=True,
                project_id=self.p,
                id=doc["id"],
                revision=doc["revision"],
                project_revision=self.seq,
                event_id=event["id"],
                replayed=False,
            )
            if "failure" in doc:
                result.update(doc["failure"])
            self.c.execute(
                "insert into receipts values(?,?,?,?,?,?)",
                (self.p, self.actor, key, h, dump(result), self.seq),
            )
            return result

    def confirmed(self, id):
        return bool(
            self.c.execute(
                "select 1 from entities where p=? and id=? and kind='verification'",
                (self.p, "v_" + id),
            ).fetchone()
        )

    def search(self, query, limit=8, *, scan=False):
        match = build_match_query(normalize("NFC", text(query, 256)))
        terms = re.findall(r'"(.*?)"', match or "")
        fts = " OR ".join(t.encode().hex() + "*" for t in terms)
        integer(limit)
        require(1 <= limit <= 50)
        docs = {r["id"]: r for r in self.rows("record")}
        ids = []
        if match and not scan:
            try:
                self.c.execute(
                    "create virtual table if not exists temp.idx using fts5(id UNINDEXED,body)"
                )
                self.c.execute("delete from temp.idx")
                self.c.executemany(
                    "insert into temp.idx values(?,?)",
                    [(i, postings(r["body"])) for i, r in docs.items()],
                )
                ids = [
                    i
                    for (i,) in self.c.execute(
                        "select id from temp.idx where idx match ? order by bm25(idx),id limit ?",
                        (fts, limit),
                    )
                ]
            except sqlite3.OperationalError:
                scan = True
        if match and scan:
            scores = {
                i: sum(any(w.startswith(t) for w in tokens(r["body"])) for t in terms)
                for i, r in docs.items()
            }
            ids = sorted((i for i in docs if scores[i]), key=lambda i: (-scores[i], i))[
                :limit
            ]
        return dict(
            mode="scan" if scan else "fts",
            results=[
                dict(
                    id=i,
                    source=docs[i]["source"],
                    kind=docs[i]["kind"],
                    snippet=docs[i]["body"][:160],
                    verified=self.confirmed(i),
                )
                for i in ids
            ],
        )

    def handoff(self, key=None, offset=0, snapshot_revision=None):
        integer(offset)
        if key is not None:
            slug(key)
        rev = self.revision()
        if snapshot_revision is not None:
            integer(snapshot_revision)
        require(
            (not offset and snapshot_revision is None) or snapshot_revision == rev,
            "SNAPSHOT_CHANGED",
        )
        decisions = sorted(
            (
                d
                for d in self.rows("decision")
                if d["status"] == "active" and (key is None or d["key"] == key)
            ),
            key=lambda d: d["key"],
        )
        refs = [
            dict(
                id=r["id"],
                text=r["body"][:160],
                client=r["client"],
                source=r["source"],
                created_at=r["created_at"],
                verified=False,
            )
            for r in self.rows("record")
            if r["kind"] != "test"
        ]
        pending = [
            q["id"]
            for q in self.review_paths()
            if q["status"] == "proposed"
            and not q["line_closed"]
            and (key is None or q["payload"].get("key") == key)
        ]
        out = dict(
            snapshot_revision=rev,
            state=self.get(self.p, "state"),
            references=refs[:3],
            pending=pending[:5],
        )
        page = decisions[offset : offset + 10]
        while True:
            checks = {}
            for d in page:
                d["approved_at"] = d["valid_from"]
                for id in d["record_ids"]:
                    r = self.get(id, "record")
                    if r["kind"] == "test":
                        checks[id] = dict(
                            id=id,
                            check_name=r["check_name"],
                            reported=r["reported"],
                            verified=self.confirmed(id),
                        )
            end = offset + len(page)
            omitted = dict(
                references=len(refs) - len(out["references"]),
                pending=max(0, len(pending) - 5),
                decisions=max(0, len(decisions) - end),
            )
            out.update(
                decisions=page,
                checks=list(checks.values()),
                omitted=omitted,
                requires_fetch=any(omitted.values()),
                next_offset=end if end < len(decisions) else None,
            )
            if (
                len(dump(dict(ok=True, project_id=self.p, **out)).encode("utf8"))
                <= 65536
            ):
                return out
            if out["references"]:
                out["references"].pop()
            elif len(page) > 1:
                page.pop()
            else:
                raise Error("INVALID_INPUT")

    def call(self, name, project_id, **args):
        require(project_id == self.p, "NOT_FOUND")
        if name in ("record_add", "propose"):
            key = args.pop("idempotency_key", None)
            return self.write(name, key, **args)
        with transaction(self.c, False):
            self.revision()
            if name == "fetch":
                fields(args, "type id")
                kind = args["type"]
                require(kind in ("record", "proposal", "state", "decision"))
                doc = self.get(args["id"], kind)
                if kind == "record":
                    doc["verified"] = self.confirmed(args["id"])
                    if doc["verified"]:
                        doc["verification"] = self.get("v_" + doc["id"], "verification")
                value = {"item": doc}
            elif name == "handoff":
                value = self.handoff(**args)
            elif name == "search":
                require("scan" not in args)
                value = self.search(**args)
            else:
                raise Error("FORBIDDEN")
            return dict(ok=True, project_id=self.p, **value)
