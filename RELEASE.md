# AI Hub Community 0.3.0 · Windows 11 x64

[Download AIHub-Community.exe](https://github.com/Code0x54/aihub-community/releases/download/v0.3.0/AIHub-Community.exe) · [Checksums](https://github.com/Code0x54/aihub-community/releases/tag/v0.3.0)

- Installation, progress, completion and maintenance have separate controls. Skip the first-run guide or resume it from your workspace.
- Set up Codex and Claude Code independently. Normal launches can reuse an existing CLI sign-in. Check the last successful handoff separately from the local server status. Use Web & mobile for optional snapshots.
- Fix full removal failing with 80070003 on long nested paths. Update before uninstalling or choose the existing folder in Installation options. MyHub is kept by default. Erasing personal data requires a second confirmation. Subscription cancellation is separate.

**Upgrading from 0.2.3 or 0.2.4?** Back up MyHub, exit AI Hub, run this installer once and choose the existing folder containing Community.id and MyHub. Select **Install or repair**. Keep the same folder for your records, local MCP profiles and optional Pro module. First-time installation needs an internet connection for Python and dependencies.

**0.2.3·0.2.4 사용자**는 MyHub를 백업하고 앱을 종료한 뒤 기존 폴더에 한 번만 설치하세요. 0.2.5부터 시작 메뉴나 Start.exe로 실행하면 GitHub에서 업데이트를 확인합니다. 작업 중 다운로드가 끝나면 작업실을 종료하고 다시 실행할 때 적용됩니다. 앱 정보에서 자동 확인을 끄거나 직접 확인할 수 있습니다.

## Windows app management

Windows registers the app and the Start menu shortcut for the current user on installation and when the updated workspace opens. In 0.2.7, select **Install and restart**. On 0.2.5 or 0.2.6, wait for the download, exit both workspaces and reopen AI Hub. With automatic updates disabled, run the installer in your existing folder.

Use **Settings → Apps → Installed apps → AI Hub Community → Uninstall**. AI Hub closes its windows for you. MyHub records, backups and MCP profiles stay on this PC by default. Reinstall in the same folder to reuse them. To erase that local MyHub folder, select the additional option and confirm a second time. External backups, connected services, the shared Windows billing credential and subscriptions are separate.

## Windows app window

Open the shortcut to launch AI Hub or bring its existing window forward. Close with × to stop that workspace. Sign-in, checkout and cloud links can open your default browser. If WebView2 is unavailable, you can choose to continue in a browser.

**기존 0.2.5·0.2.6 사용자**는 앱 정보에서 업데이트를 확인하세요. 다운로드가 끝나면 열려 있는 Pro와 Community 작업실의 종료 메뉴를 누르고 시작 메뉴에서 AI Hub를 다시 여세요. 0.2.7부터는 전용 창의 ×로 종료하고 다음 업데이트부터 알림에서 바로 설치·재시작하거나 나중에 적용할 수 있습니다.

## Automatic desktop updates

- Start AI Hub from the Windows shortcut or Start.exe. After a successful check it waits 24 hours before checking again at startup. Open About to check now or switch off automatic updates.
- The launcher verifies an Ed25519 signature and the download digest. An offline PC can still start the existing version. Close earlier workspaces with Exit, including any Pro windows. In 0.2.5 and 0.2.6, exit all workspaces and reopen the shortcut once the download finishes. From 0.2.7, use Install and restart or Later.
- Only compatible Windows desktop files can be replaced. Changes to program files pause installation. The updater saves the previous bytes and recovers an interrupted file replacement before opening the workspace. It does not migrate databases, change MCP settings, or replace the Python environment. Core 0.2.3 and schema 3 are unchanged.
- The installer is an unsigned Windows preview. The update signature is separate from Windows Authenticode. Other operating systems and source installations do not receive automatic updates.
- AIHub-Desktop.zip and AIHub-Update.json are for the updater. Use the EXE for installation.

[Setup](docs/en.md) · [Privacy](PRIVACY.md) · [Help](SUPPORT.md)
