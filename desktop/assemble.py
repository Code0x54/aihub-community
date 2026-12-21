"""Build an offline kit from reviewed Community source and a local wheelhouse."""

import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

desktop = Path(__file__).resolve().parent
source = desktop.parent
wheels = Path(sys.argv[1]).resolve(strict=True)
out = Path(sys.argv[2]).absolute()
if sys.version_info[:2] != (3, 12) or out.exists() or out.resolve() != out:
    raise SystemExit("Use Python 3.12 and a new local output directory")
out.mkdir(mode=0o700)


def run(*args):
    subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", "-m", *args], check=True)


with tempfile.TemporaryDirectory(dir=out.parent) as t:
    staging = Path(t)
    for path in ("LICENSE", "THIRD_PARTY.md", "pyproject.toml"):
        shutil.copyfile(source / path, staging / path)
    shutil.copytree(source / "src", staging / "src")
    run("build", "--no-isolation", "--outdir", str(out), str(staging))
run(
    "pip",
    "--isolated",
    "--disable-pip-version-check",
    "--no-cache-dir",
    "download",
    "--no-index",
    "--no-deps",
    "--only-binary=:all:",
    "--find-links",
    str(wheels),
    "-r",
    str(source / "runtime.lock"),
    "--dest",
    str(out / "wheels"),
)
shutil.copyfile(source / "runtime.lock", out / "requirements.lock")
for name in (
    "desktop.py",
    "upgrade.py",
    "updates.py",
    "desk_worker.py",
    "preferences.py",
    "manage.py",
    "Start.cmd",
    "start.sh",
    "START.md",
    "START-HERE.txt",
):
    shutil.copyfile(desktop / name, out / name)
shutil.copytree(desktop / "ui", out / "ui")
manifest = {
    p.relative_to(out).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
    for p in sorted(out.rglob("*"))
    if p.is_file()
}
(out / "checksums.json").write_text(json.dumps(manifest, indent=2))
print("Built", len(manifest), "files")
