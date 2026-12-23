"""Build exactly one WinGet manifest. Network submission is opt-in, from a publisher PC."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import subprocess
import urllib.request
import urllib.parse

PRODUCT = "Centurymin.AIHubCommunity"
UPSTREAM = "microsoft/winget-pkgs"
OWNER = "Code0x54"
FORK = OWNER + "/winget-pkgs"
REPO = OWNER + "/aihub-community"
BASE = "https://github.com/" + REPO
SITE = "https://aihub.centurymin.com/"
EXE = "AIHub-Community.exe"
SCHEMA = "1.28.0"


def check(valid, message):
    if not valid:
        raise RuntimeError(message)


def manifests(version, digest):
    check(re.fullmatch(r"\d+\.\d+\.\d+", version), "stable version required")
    check(re.fullmatch("[0-9a-fA-F]{64}", digest), "invalid SHA-256")
    tag = "v" + version
    common = f"PackageIdentifier: {PRODUCT}\nPackageVersion: {version}\n"
    result = {}
    for suffix, kind, body in [
        ("", "version", "DefaultLocale: en-US\n"),
        (".installer", "installer", f"""InstallerType: exe
Scope: user
InstallModes:
- silent
- silentWithProgress
InstallerSwitches:
  Silent: --silent
  SilentWithProgress: --silent
UpgradeBehavior: install
AppsAndFeaturesEntries:
- DisplayName: AI Hub Community
  Publisher: Centurymin
Installers:
- Architecture: x64
  InstallerUrl: {BASE}/releases/download/{tag}/{EXE}
  InstallerSha256: {digest.upper()}
"""),
        (".locale.en-US", "defaultLocale", f"""PackageLocale: en-US
Publisher: Centurymin
PublisherUrl: {SITE}
PublisherSupportUrl: {BASE}/issues
PrivacyUrl: {SITE}en/privacy/
PackageName: AI Hub Community
PackageUrl: {SITE}
License: Apache-2.0
LicenseUrl: {BASE}/blob/{tag}/LICENSE
ShortDescription: Keep project decisions and handoffs on your PC for Codex and Claude Code.
Description: AI Hub Community stores project notes, proposals and human approvals locally. Connect Codex and Claude Code through project-specific MCP profiles. An internet connection is needed to install Python and dependencies.
Tags:
- ai
- claude-code
- codex
- mcp
- productivity
ReleaseNotesUrl: {BASE}/releases/tag/{tag}
"""),
    ]:
        header = f"# yaml-language-server: $schema=https://aka.ms/winget-manifest.{kind}.{SCHEMA}.schema.json\n\n"
        result[PRODUCT + suffix + ".yaml"] = header + common + body + f"ManifestType: {kind}\nManifestVersion: {SCHEMA}\n"
    return result


def api(path, body=None):
    command = ["gh", "api", path]
    data = None
    if body is not None:
        command.extend(["--method", "POST", "--input", "-"])
        data = json.dumps(body).encode()
    return json.loads(subprocess.check_output(command, input=data))


def prepare_branch(version, docs):
    check(api("user")["login"] == OWNER, "wrong publishing account")
    check(api("repos/"+FORK)["parent"]["full_name"] == UPSTREAM, "check fork")
    branch = "aihub-community-" + version
    upstream = "repos/" + UPSTREAM
    prefix = "repos/" + FORK + "/git/"
    base = api(upstream + "/commits/master")
    folder = "manifests/c/" + PRODUCT.replace(".", "/") + "/" + version
    query = urllib.parse.quote(f'repo:{UPSTREAM} is:pr is:open "{PRODUCT}"')
    check(not api("search/issues?q=" + query)["total_count"], "existing PR, review before submitting")
    # Read the exact tree path. Only a confirmed 404 means absent.
    path = upstream + "/contents/" + folder + "?ref=" + base["sha"]
    status = subprocess.run(["gh", "api", "-i", path], capture_output=True)
    check(status.returncode and re.match(rb"HTTP/\S+ 404\b", status.stdout), "version present or lookup failed")
    entries = [dict(path=folder + "/" + name, mode="100644", type="blob", content=text)
               for name, text in docs.items()]
    tree = api(prefix+"trees", dict(base_tree=base["commit"]["tree"]["sha"], tree=entries))
    commit = api(prefix+"commits", dict(message=f"Add {PRODUCT} version {version}",
                                        tree=tree["sha"], parents=[base["sha"]],
                                        author=dict(name=OWNER, email="18183643+Code0x54@users.noreply.github.com")))
    api(prefix+"refs", dict(ref="refs/heads/"+branch, sha=commit["sha"]))
    print("Prepared", FORK, branch, commit["sha"])
    return branch


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("version")
    parser.add_argument("out", type=Path)
    parser.add_argument("--local", type=Path, help="pre-release installer, generation only")
    parser.add_argument("--branch", action="store_true")
    parser.add_argument("--submit", action="store_true", help="create an update PR from a publisher PC")
    parser.add_argument("--tested-install", action="store_true")
    args = parser.parse_args()
    version = args.version
    check(re.fullmatch(r"\d+\.\d+\.\d+", version), "invalid version")
    publish = args.branch or args.submit
    if args.local:
        check(not publish, "use a verified public release to publish")
        digest = hashlib.sha256(args.local.read_bytes()).hexdigest()
    else:
        url = BASE + "/releases/download/v" + version + "/"
        with urllib.request.urlopen(url + EXE, timeout=60) as f:
            raw = f.read(64*1024*1024)
        check(raw.startswith(b"MZ") and len(raw) < 64*1024*1024, "invalid executable")
        digest = hashlib.sha256(raw).hexdigest()
        with urllib.request.urlopen(url + "SHA256SUMS", timeout=30) as f:
            entries = f.read(4096).decode("ascii").splitlines()
        check([s for s in entries if s.endswith("  "+EXE)] == [digest+"  "+EXE], "release digest mismatch")
        expected = Path(__file__).resolve().parents[1] / "SHA256SUMS"
        check(expected.read_text("ascii").strip() == digest+"  "+EXE, "source checksum mismatch")
    docs = manifests(version, digest)
    folder = args.out / version
    folder.mkdir(parents=True, exist_ok=True)
    for name, data in docs.items():
        (folder/name).write_bytes(data.encode("utf8"))
    check(set(p.name for p in folder.iterdir()) == set(docs), "unexpected manifest files")
    subprocess.run(["winget", "validate", "--manifest", str(folder)], check=True)
    print(version, digest, folder)
    if publish:
        branch = prepare_branch(version, docs)
        if args.submit:
            tested = "x" if args.tested_install else " "
            body = f"""Update {PRODUCT} to {version} from {BASE}/releases/tag/v{version}.

- [x] Checked for duplicate open pull requests
- [x] One package version only
- [x] Validated locally with winget validate --manifest
- [{tested}] Tested with winget install --manifest
- [x] Manifest schema {SCHEMA}
"""
            pr = api("repos/"+UPSTREAM+"/pulls", dict(title=f"Update: {PRODUCT} to {version}",
                     head=OWNER+":"+branch, base="master", body=body))
            print(pr["html_url"])


if __name__ == "__main__":
    main()
