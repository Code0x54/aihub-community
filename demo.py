"""A local five-minute handoff. Only creates a new synthetic store."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

root = Path(tempfile.mkdtemp(prefix="handoff-", dir=Path.cwd()))
print("Demo folder", root, flush=True)
base = [sys.executable, "-I", "-X", "utf8", "-m", "aihub.cli", "--data-dir", str(root)]
project = ["--project", "atlas"]


def run(*args):
    return json.loads(subprocess.check_output([*base, *args]))


run("init")
run("project", "create", "--id", "atlas", "--name", "Atlas", "--key", "demo1")
record = run(*project, "record_add", json.dumps({
    "kind": "claim", "source": "demo agent", "body": "Deployment complete",
    "idempotency_key": "demo2"
}))
proposal = run(*project, "propose", json.dumps({
    "kind": "decision", "payload": {
        "key": "release", "statement": "Hold the release",
        "next": "Run the recovery test", "supersedes_id": None
    }, "reason": "A deployment report is not evidence of a recovery test",
    "base_revision": 0, "record_ids": [record["id"]], "idempotency_key": "demo3"
}))
before = run(*project, "handoff")
if before["decisions"] or before["pending"] != [proposal["id"]]:
    raise SystemExit("Unexpected initial handoff")
print("Pending proposal only. Review the proposed hold. To approve, enter a reason and then atlas.", flush=True)
subprocess.run([*base, *project, "review", proposal["id"], "--approve",
                "--revision", "1", "--key", "demo4"], check=True)
after = run(*project, "handoff")
if after["pending"] or after["decisions"][0]["statement"] != "Hold the release":
    raise SystemExit("Unexpected final handoff")
print("Approved decision:", after["decisions"][0]["statement"])
print("Next action:", after["decisions"][0]["next"])
print("Project export:", root / "exports" / run(*project, "export")["file"])
