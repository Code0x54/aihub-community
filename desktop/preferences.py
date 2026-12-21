"""Installation-level UI preference. Never open a project or require its runtime."""

import hashlib
import json
import locale
import os
import secrets
from pathlib import Path

SUPPORTED = ("auto", "en", "ko", "ja", "zh-CN", "es", "pt-BR", "fr", "de")


def preference(root, request, safe):
    def unique(items):
        if len(dict(items)) != len(items):
            raise ValueError
        return dict(items)

    def read():
        raw = b""
        if path.exists():
            with path.open("rb") as f:
                raw = f.read(4097)
        revision = hashlib.sha256(raw).hexdigest()
        if not raw:
            return dict(language="auto", revision=revision, damaged=path.exists())
        try:
            data = json.loads(raw, object_pairs_hook=unique)
            if (
                isinstance(data, dict)
                and set(data) == {"language"}
                and data["language"] in SUPPORTED
            ):
                return dict(**data, revision=revision)
        except ValueError:
            pass
        return dict(language="auto", revision=revision, damaged=True)

    path = safe(root.with_name(root.name + ".language.json"))
    if request == {"op": "language"}:
        state = read()
        state["system"] = (locale.getlocale()[0] or "").replace("_", "-")
        return state
    if (
        set(request) != {"op", "language", "revision"}
        or request["language"] not in SUPPORTED
    ):
        return {"error": "INVALID_INPUT"}
    lock = safe(path.with_suffix(".lock"))
    with lock.open("a+b") as handle:
        if os.name == "nt":
            import msvcrt

            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl

            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        current = read()
        if current["revision"] != request["revision"]:
            return dict(current, error="CONFLICT")
        tmp = safe(path.with_suffix("." + secrets.token_hex(16) + ".tmp"))
        with tmp.open("x", encoding="utf8") as f:
            json.dump({"language": request["language"]}, f)
            f.flush()
            os.fsync(f.fileno())
        tmp.replace(safe(path))
        return read()
