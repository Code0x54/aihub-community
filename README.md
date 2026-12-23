# AI Hub Community

**Carry project decisions between Claude Code and Codex.** AI Hub keeps proposals, human decisions, and next steps in a local SQLite database that both assistants can read through MCP.

[**Try the interactive demo**](https://aihub.centurymin.com/en/#demo)　·　[**한국어 데모**](https://aihub.centurymin.com/ko/#demo)

[Windows 11 x64 download](https://github.com/Code0x54/aihub-community/releases/latest/download/AIHub-Community.exe) · [Run from source](#developer-quick-start-in-powershell)

[**Install with an AI assistant**](https://aihub.centurymin.com/en/#agent-install) · [**한국어 설치 프롬프트**](https://aihub.centurymin.com/ko/#agent-install) · [Agent guide](ai-install.md)

> Follow https://aihub.centurymin.com/ai-install.md to install AI Hub Community on this PC. Verify the download and keep my data and settings. Help me choose a project and connect this client. Check the local MCP handoff.

WinGet ID **Centurymin.AIHubCommunity** is subject to catalog approval. The agent guide includes a checksum-verified GitHub fallback.

Claude Code proposes a deployment. **What should Codex do if you say no?** Try both choices with sample data. The browser demo needs no install, account, or live AI model.

[![Sample handoff showing how rejecting or approving a Claude Code proposal changes the next step for Codex.](docs/images/handoff-demo.gif)](https://aihub.centurymin.com/en/#demo)

| Your decision in the demo | Next step shown to Codex |
| --- | --- |
| Reject the deployment | Keep the release on hold and ask for another review. |
| Approve the deployment | Run a smoke test on staging. |

**Community is free and open source** under [Apache 2.0](LICENSE). After setup, the desktop app works offline. You can try the sample project without connecting either assistant.

[English](docs/en.md) · [한국어](docs/ko.md) · [日本語](docs/ja.md) · [简体中文](docs/zh-CN.md) · [Deutsch](docs/de.md) · [Français](docs/fr.md) · [Español](docs/es.md) · [Português do Brasil](docs/pt-BR.md)

## Continue on your phone

**Optional.** Open **Web & mobile** on Windows. Pick the notes, decisions and next step you want to share. Review the selection, sign in with Google and enter the one-time code in the Windows app. [Open the snapshot on your phone](https://aihub.centurymin.com/billing/cloud) using the same account, even after turning off the PC. Community covers one project, Pro up to ten. Send again to update it.

For a client that supports custom remote MCP and OAuth, enter https://mcp.centurymin.com/mcp and approve one published project. The current OAuth callback is restricted to ChatGPT. Installing on Windows does not connect a chat automatically. Try “Call handoff and tell me when the snapshot was sent.” The remote tools are read-only. [Data and access limits](PRIVACY.md#optional-cloud-snapshots).

## Install on Windows

![Create a project, open an example or restore a backup](docs/images/setup-en.png)

**Windows 0.3.1.** Use **Settings → Apps → Installed apps → AI Hub Community → Uninstall**. AI Hub closes its windows for you. MyHub records, backups and MCP profiles stay on this PC by default. Reinstall in the same folder to reuse them. To erase that local MyHub folder, select the additional option and confirm a second time. External backups, connected services, the shared Windows billing credential and subscriptions are separate.

Starting with the 0.2.7 Windows build, AI Hub opens in its own window using Microsoft Edge WebView2. Opening the shortcut twice brings the existing Community workspace forward. Close the window with × to exit. Sign-in, billing and cloud links can still open the default browser. If the runtime is unavailable, you can choose to continue in the browser.

The Windows 11 x64 preview has an **unsigned installer**. Check the installer against the `SHA256SUMS` file on the [same release](https://github.com/Code0x54/aihub-community/releases/latest) before opening it. Windows 10, Windows on ARM, macOS, and Linux are unverified.

1. **Install.** Run [AIHub-Community.exe](https://github.com/Code0x54/aihub-community/releases/latest/download/AIHub-Community.exe), select **Install** or use **Installation options** to change the folder. Allow 1 GB of space. Setup downloads Python and dependencies from NuGet and PyPI and verifies their hashes.
2. **Review a proposal.** Select **Open AI Hub** and **Open sample project**. Read the proposal to hold a release, enter a reason, and approve it.
3. **Check the handoff.** Return home to see the decision and the recovery test that still needs to run.

<details>
<summary>See the desktop review and handoff screens</summary>

![Review a sample proposal](docs/images/review.png)

![Read the approved decision and the next action](docs/images/handoff.png)

</details>

<details>
<summary>Update an existing installation or open Pro</summary>

**Coming from 0.2.3 or 0.2.4?** Back up `MyHub`, exit AI Hub, and run the installer once in the existing folder containing `Community.id` and `MyHub`. Select **Install or repair** to keep your records and MCP profiles.

From 0.2.5, the Windows shortcut and `Start.exe` check GitHub for signed desktop updates at startup, once a day after a successful check. In 0.2.7 and later choose **Install and restart** or **Later** in the notification. A deferred update can be applied from **About AI Hub** or on the next clean start. If Pro is still open, close that window and retry. On a 0.2.5 or 0.2.6 installation, use **Exit** in each old workspace before reopening. [Update details](RELEASE.md)

**Optional Pro.** Open Pro in Community and keep the tab open during checkout. Once the subscription is verified, Pro opens in the same workspace. If you already subscribed, use the same Google account. [Compare editions](docs/EDITIONS.md)

</details>

[Windows setup](docs/en.md) · [Backup and recovery](docs/en.md#back-up-and-recover) · [Troubleshooting](SUPPORT.md) · [Privacy](PRIVACY.md)

## Connect an assistant

In **AI connections**, select **Set up** for the app you use, then open it. Existing CLI sign-in and settings can be reused. **Server ready** only confirms that the local MCP server responded. Copy the suggested question into the client and check again for a handoff timestamp. Install the clients separately. They may send data to their providers and incur charges.

Start a new session with a request like this, replacing `atlas` with your project ID.

> Call `handoff` for project `atlas`. List approved decisions, unverified reports, and pending proposals separately. What should I check next? Leave the project unchanged.

Assistants can record results and propose changes. You approve or reject proposals in AI Hub. The CLI and the Model Context Protocol (MCP) server use the same local store for one person on one PC.

[Desktop MCP setup](docs/en.md#connect-an-assistant--mcp) · [Create a project from the CLI](OPERATIONS.md#start-a-project) · [Connect over stdio](OPERATIONS.md#connect-over-stdio)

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

## Build the desktop app

Use a private source copy, a Python 3.12 virtual environment, the pinned build tools, and a trusted wheelhouse for your target OS.

1. Run `python -I -X utf8 desktop/assemble.py WHEELHOUSE NEW_FOLDER` and follow `START.md` in the generated kit.
2. To build the Windows installer, run `python -I -B windows/build.py KIT --online OUTPUT` with absolute paths to the assembled kit and a new output folder. The installer packages the launcher and Community. It downloads Python and third-party wheels at setup.

Set `AIHUB_LANG` to `en`, `ko`, `ja`, `zh-CN`, `es`, `pt-BR`, `fr`, or `de` for localized CLI help, confirmation prompts, and error hints. Leave it unset for the English demo above. Machine keys and confirmation values stay unchanged.

## License and development

[Apache License 2.0](LICENSE) applies to the Community source. [Third-party dependencies](THIRD_PARTY.md) have their own licenses. AI coding tools were used in design and implementation.

[Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Release notes](RELEASE.md) · [Backup and recovery](OPERATIONS.md#back-up-and-restore)

## Windows runtime

The Windows 0.3.1 launcher embeds the Core, WinForms and x64 loader DLLs from [Microsoft.Web.WebView2 1.0.4402.50](https://www.nuget.org/packages/Microsoft.Web.WebView2/1.0.4402.50). The build pins the NuGet archive SHA-256. The SDK LICENSE.txt and NOTICE.txt ship with the window executable and are extracted beside it under .desktop-updates/window-*. The Evergreen WebView2 Runtime is supplied separately by Microsoft.
