# AI Hub Community 0.2.5 · Windows 11 x64

[Download AIHub-Community.exe](https://github.com/Code0x54/aihub-community/releases/download/v0.2.5/AIHub-Community.exe) · [Checksums](https://github.com/Code0x54/aihub-community/releases/tag/v0.2.5)

**Upgrading from 0.2.3 or 0.2.4?** Back up MyHub, exit AI Hub, run this installer once and choose the existing folder containing Community.id and MyHub. Select **Install or repair**. Keep the same folder for your records, local MCP profiles and optional Pro module. First-time installation needs an internet connection for Python and dependencies.

**0.2.3·0.2.4 사용자**는 MyHub를 백업하고 앱을 종료한 뒤 기존 폴더에 한 번만 설치하세요. 0.2.5부터 시작 메뉴나 Start.exe로 실행하면 GitHub에서 업데이트를 확인합니다. 작업 중 다운로드가 끝나면 작업실을 종료하고 다시 실행할 때 적용됩니다. 앱 정보에서 자동 확인을 끄거나 직접 확인할 수 있습니다.

## Automatic desktop updates

- Start AI Hub from the Windows shortcut or Start.exe. After a successful check it waits 24 hours before checking again at startup. Open About to check now or switch off automatic updates.
- The launcher verifies an Ed25519 signature and the download digest. An offline PC can still start the existing version. Close earlier workspaces with Exit, including any Pro windows. An update that arrives after startup waits until the next launch.
- Only compatible Windows desktop files can be replaced. Changes to program files pause installation. The updater saves the previous bytes and recovers an interrupted file replacement before opening the workspace. It does not migrate databases, change MCP settings, or replace the Python environment. Core 0.2.3 and schema 3 are unchanged.
- The installer is an unsigned Windows preview. The update signature is separate from Windows Authenticode. Other operating systems and source installations do not receive automatic updates.
- AIHub-Desktop.zip and AIHub-Update.json are for the updater. Use the EXE for installation. Keep the installer for removal.

[Setup](docs/en.md) · [Privacy](PRIVACY.md) · [Help](SUPPORT.md)
