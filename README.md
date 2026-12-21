# AI Hub Community

[English](docs/en.md) · [한국어](docs/ko.md) · [日本語](docs/ja.md) · [简体中文](docs/zh-CN.md) · [Deutsch](docs/de.md) · [Français](docs/fr.md) · [Español](docs/es.md) · [Português do Brasil](docs/pt-BR.md)

Give your next coding assistant a reliable answer to “What did we decide, and what still needs testing?”

An agent reports that deployment is complete. A reviewer wants to wait for a recovery test. AI Hub keeps both statements and records who approved the decision. The next assistant can pick up the work without reading the entire chat.

[**Download for Windows 11 x64**](https://github.com/Code0x54/aihub-community/releases/download/v0.2.5/AIHub-Community.exe) · [Release files](https://github.com/Code0x54/aihub-community/releases/tag/v0.2.5) · [Run from source](#developer-quick-start-in-powershell)

On 0.2.3 or 0.2.4, close AI Hub and run the new installer once in the same folder. Starting with 0.2.5, the Windows launcher checks GitHub daily for signed updates. Open Pro from the app and keep the tab open. Pro opens automatically when your subscription is confirmed. Select the existing folder containing Community.id and MyHub. Choose **Install or repair** to keep projects and MCP profiles. Change automatic checks in **About AI Hub**.

**Optional Pro** — Open Pro from the app and keep the tab open. Pro opens automatically when your subscription is confirmed. If you subscribed on the website, open Pro in the app with the same Google account. No second installer or purchase is needed.

Updates are checked by **Start.exe** (including shortcuts). A download that completes while you work is applied on the next clean start. See [update details](RELEASE.md).

The SHA256SUMS file covers the separate EXE only. Verify the source ZIP against its own checksum supplied alongside the archive.

## Install on Windows

Release target: Windows 11 x64. Other systems, including Windows 10, Windows on ARM, macOS and Linux, are unverified. Compatibility is not guaranteed. Technical support is planned only for Windows 11 x64.

[Download checklist and installation](docs/en.md) · [EXE SHA-256](SHA256SUMS) · [Troubleshooting](SUPPORT.md)

This preview is unsigned. Verify the SHA-256 above before opening the installer. Keep Windows security enabled. No AI Hub account, subscription, or separate Python installation is required.

1. Open **AIHub-Community.exe**, for a first install pick a new private folder and choose **Install or repair**. First setup downloads a private Python runtime from NuGet and pinned dependencies from PyPI. The installer verifies their hashes. Allow 1 GB of free disk space.
2. Choose **Open AI Hub** and **Open sample project**. Read the proposal. Give a reason and approve the hold.
3. Return to the handoff. Check what was approved and which test is still due. Try a second review with your own sample project.

![Review a synthetic proposal](docs/images/review.png)

![Read the approved decision](docs/images/handoff.png)

Open **AI connections** for dedicated Codex and Claude Code profiles. Existing app defaults stay in place. The AI clients are optional and installed separately. See the [MCP guide](docs/en.md#connect-an-assistant--mcp), [backup guide](docs/en.md#back-up-and-recover), [privacy guide](PRIVACY.md) and [edition comparison](docs/EDITIONS.md).

## Developer quick start in PowerShell

You'll need **Windows x64 and Python 3.12**. Open PowerShell in a fresh, writable copy of the source folder, next to `demo.py`. The installer downloads dependencies unless they're already available locally. After setup, the demo runs offline without an AI account or API key.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.lock
.\.venv\Scripts\python.exe -m pip install --no-build-isolation --no-deps .
.\.venv\Scripts\python.exe -I -X utf8 demo.py
```

The demo creates a new folder named `handoff-…` and shows a pending proposal. It uses sample data and never deploys anything.

| When you see | What to do |
|---|---|
| `Review reason:` | Read the proposal. To approve the hold, enter `Wait for the recovery test.` or give your own reason. |
| `Type project ID to confirm:` | Type `atlas` and press Enter. Press Ctrl+C before confirming to stop. |

A separate process reads the approved decision. Look for these two lines near the end.

```text
Approved decision: Hold the release
Next action: Run the recovery test
```

The final line shows the path to your JSON export. Each run creates a separate project folder. Keep it private.

## Connect an assistant

1. [Create a store outside the repository](OPERATIONS.md#start-a-project). Each project gets its own ID.
2. [Configure an MCP client](OPERATIONS.md#connect-over-stdio) to start the local server for one project. Ask it to call `handoff` first.
3. Use the terminal to review changes. Assistants can submit reports and proposals. A human confirms decisions.

The CLI and the Model Context Protocol (MCP) server use the same local SQLite store. This preview is for one user on one computer. It doesn't include cloud sync or team access controls.

[Backup and recovery](OPERATIONS.md#back-up-and-restore) · [Release notes](RELEASE.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

## License and development

[Apache License 2.0](LICENSE) applies to this source release. [Third-party dependencies](THIRD_PARTY.md) have their own licenses. AI coding tools were used in design and implementation.

## Language and platform preview

Set AIHUB_LANG to en, ko, ja, zh-CN, es, pt-BR, fr or de for localized CLI help, confirmation prompts and error hints on stderr. Leave it unset for the demo above. Machine keys and confirmation values stay unchanged. Test only in a fresh local directory. macOS and Linux have not passed native validation.

## Optional desktop source

From a private copy of this source, use a Python 3.12 virtual environment with the pinned build tools and a trusted wheelhouse for the target OS. Run python -I -X utf8 desktop/assemble.py WHEELHOUSE NEW_FOLDER. The kit is generated locally. Follow START.md in the resulting folder. No other edition is required.

To build the small Windows installer, run `python -I -B windows/build.py KIT --online OUTPUT` with absolute paths to the assembled kit and a new output folder. It packages Community and a launcher. It does not bundle Python or third-party wheels.
