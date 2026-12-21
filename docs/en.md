# AI Hub Community · English

**Only source code is available here. The Windows installer has not been released.** [**Start from source**](../README.md#developer-quick-start-in-powershell)

The SHA256SUMS file covers the separate EXE only. Verify the source ZIP against its own checksum supplied alongside the archive.

[English](en.md) · [한국어](ko.md) · [日本語](ja.md) · [简体中文](zh-CN.md) · [Deutsch](de.md) · [Français](fr.md) · [Español](es.md) · [Português do Brasil](pt-BR.md)

## Download and requirements

Release target: Windows 11 x64. Other systems, including Windows 10, Windows on ARM, macOS and Linux, are unverified. Compatibility is not guaranteed. Technical support is planned only for Windows 11 x64.

### Windows installer preview (unreleased)

`AIHub-Community.exe` · [EXE SHA-256](../SHA256SUMS) · ≥ 1 GiB · .NET Framework 4.8 · Edge / Chrome

Unsigned preview. Verify the checksum before installation.

## Install

Choose a private local folder. No administrator access is required. Check the SHA-256 before you double-click. Keep the default or enter a new folder name on a fixed drive. Python is included. Choose shortcuts if needed.

**Start menu** / **Desktop shortcut** → **Install or repair** → **Open AI Hub** (`Start.exe`)

![Install](images/setup-en.png)

## Five-minute project

**Open sample project** → **Reviews** → **Approve** / **Reject**

Read the proposal. Enter a reason, confirm, and check the decision on the home screen. No account needed.

![Example · Release readiness](images/home-en.png)

## Connect an assistant · MCP

Install your preferred client separately. Use the project profile and ask for a handoff. Create profiles for this project only. App defaults stay unchanged.

**AI connections** → **Configure both apps** → **Check again** → **Open Codex** / **Open Claude Code**

Local checks do not sign you in. Using AI apps may send data to providers and incur charges.

## Back up and recover

**Backup and recovery** → **Back up now** → **Restore as copy**

Save records, decisions and reviews. Restoring creates a copy and keeps the original. After restoring, verify the active copy and reopen AI sessions with its profile. Keep a private backup on another drive.

`MyHub/data` · `MyHub/recovered-*` · `MyHub/connections`

## Privacy

Local data stays in MyHub. No usage reports are sent. Review what you share with an AI client. Local checks do not sign you in. Using AI apps may send data to providers and incur charges.

## FAQ and troubleshooting

Can I work offline? Yes. If setup fails, close all sessions, check permissions and retry in the same folder. Back up before updating. To remove the app, run setup again.

- **Install or repair** — Choose another folder or retry after checking write access and free space. Keep MyHub intact.
- **Recover interrupted update** — Keep MyHub data and backups. Close AI Hub and connected clients first.
- **Remove app** — Application removed. Your data remains in MyHub.

Release target: Windows 11 x64. Other systems, including Windows 10, Windows on ARM, macOS and Linux, are unverified. Compatibility is not guaranteed. Technical support is planned only for Windows 11 x64.

## Release notes · 0.2.3

Eight interface languages, local review and a Windows installer preview.

Release target: Windows 11 x64. Other systems, including Windows 10, Windows on ARM, macOS and Linux, are unverified. Compatibility is not guaranteed. Technical support is planned only for Windows 11 x64.

[Offline recovery for an installed copy (English)](../SUPPORT.md#windows-offline-recovery)

[Community / Pro](EDITIONS.md) · [CLI](../OPERATIONS.md)
