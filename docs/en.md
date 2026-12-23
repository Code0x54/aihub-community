# AI Hub Community · English

[**Install with AI**](https://aihub.centurymin.com/en/#agent-install)

> Follow https://aihub.centurymin.com/ai-install.md to install AI Hub Community on this PC. Verify the download and keep my data and settings. Help me choose a project and connect this client. Check the local MCP handoff.

[**Download for Windows · 0.3.1**](https://github.com/Code0x54/aihub-community/releases/download/v0.3.1/AIHub-Community.exe) · [**Start from source**](../README.md#developer-quick-start-in-powershell)

**0.3.1** · Open AI Hub from Start. To remove it, go to Settings → Apps → Installed apps → AI Hub Community → Uninstall. Your MyHub data stays on this PC unless you choose to delete it.

Windows 0.2.7 opens in its own window. Close it with ×. When an update is ready, install and restart now or choose Later.

**[Open cloud snapshots ↗](https://aihub.centurymin.com/billing/cloud)** · Read your last handoff on your phone, even with your PC off. Community includes one project and Pro includes ten.

In Web & mobile, select the notes, decisions and next step to share. Review the selection, sign in with Google, then enter the one-time code in the desktop app to send. Open the link again on your phone with the same account.

On 0.2.3 or 0.2.4, close AI Hub and run the new installer once in the same folder. Starting with 0.2.5, the Windows launcher checks GitHub daily for signed updates. Open Pro from the app and keep the tab open. Pro opens automatically when your subscription is confirmed. Select the existing folder containing Community.id and MyHub. Choose **Install or repair** to keep projects and MCP profiles. Change automatic checks in **About AI Hub**.

**Optional Pro** — Open Pro from the app and keep the tab open. Pro opens automatically when your subscription is confirmed. If you subscribed on the website, open Pro in the app with the same Google account. No second installer or purchase is needed.

The SHA256SUMS file covers the separate EXE only. Verify the source ZIP against its own checksum supplied alongside the archive.

[English](en.md) · [한국어](ko.md) · [日本語](ja.md) · [简体中文](zh-CN.md) · [Deutsch](de.md) · [Français](fr.md) · [Español](es.md) · [Português do Brasil](pt-BR.md)

## Download and requirements

Release target: Windows 11 x64. Other systems, including Windows 10, Windows on ARM, macOS and Linux, are unverified. Compatibility is not guaranteed. Technical support is planned only for Windows 11 x64.

### Download for Windows

`AIHub-Community.exe` · [EXE SHA-256](../SHA256SUMS) · ≥ 1 GiB · .NET Framework 4.8 · Edge / Chrome

Unsigned preview. Verify the checksum before installation.

## Install

The first installation needs internet access to download Python and dependencies from NuGet and PyPI. After setup, Community works offline without an account. Choose a private local folder. Installing does not require administrator access. Shortcuts are optional.

**Install** → **Open AI Hub** → New project → First note → AI connections

Installation options · Browse / Desktop shortcut · Skip setup · Get started

![Install](images/setup-en.png)

## Five-minute project

**Open sample project** → **Reviews** → **Approve** / **Reject**

Read the proposal. Enter a reason, confirm, and check the decision on the home screen. No account needed.

![Example · Release readiness](images/home-en.png)

## Connect an assistant · MCP

Install your preferred client separately. Use the project profile and ask for a handoff. Create profiles for this project only. App defaults stay unchanged.

**AI connections** → **Set up** → **Open Codex** / **Open Claude Code** → Copy question → Check again

Use an existing CLI login when available. Your other settings may also load. No global settings are changed.

**Web & mobile** · Installing AI Hub does not connect ChatGPT. Share selected notes below, then add this MCP URL with OAuth in a compatible client. https://mcp.centurymin.com/mcp

Local checks do not sign you in. Using AI apps may send data to providers and incur charges.

## Back up and recover

**Backup and recovery** → **Back up now** → **Restore as copy**

Save records, decisions and reviews. Restoring creates a copy and keeps the original. After restoring, verify the active copy and reopen AI sessions with its profile. Keep a private backup on another drive.

`MyHub/data` · `MyHub/recovered-*` · `MyHub/connections`

## Privacy

Local data stays in MyHub. No usage reports are sent. Review what you share with an AI client. Local checks do not sign you in. Using AI apps may send data to providers and incur charges.

## FAQ and troubleshooting

Can I work offline? Yes. If setup fails, close all sessions, check permissions and retry in the same folder. Back up before updating.

- **Install or repair** — Choose another folder or retry after checking write access and free space. Keep MyHub intact.
- **Recover interrupted update** — Keep MyHub data and backups. Close AI Hub and connected clients first.
- **Remove app** — AI Hub closes automatically. This keeps MyHub records, backups and MCP settings. Uninstalling does not cancel a subscription.

Release target: Windows 11 x64. Other systems, including Windows 10, Windows on ARM, macOS and Linux, are unverified. Compatibility is not guaranteed. Technical support is planned only for Windows 11 x64.

## Release notes · 0.2.5

Eight interface languages, local review and a Windows installer preview.

Release target: Windows 11 x64. Other systems, including Windows 10, Windows on ARM, macOS and Linux, are unverified. Compatibility is not guaranteed. Technical support is planned only for Windows 11 x64.

[Offline recovery for an installed copy (English)](../SUPPORT.md#windows-offline-recovery)

[Community / Pro](EDITIONS.md) · [CLI](../OPERATIONS.md)


### Open cloud snapshots · 0.2.6

Only the project ID, revision and selected text are sent. The server can decrypt them. Access expires after 30 days and expired copies are removed on a 30-minute schedule. A linked AI can read subsequent copies for up to seven days per authorization. Revoke access or delete a copy online without changing the local project. Keep secrets out.

MCP (OAuth) · https://mcp.centurymin.com/mcp · handoff / search
