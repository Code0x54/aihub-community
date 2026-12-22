# Windows help

Release target: Windows 11 x64. Other systems, including Windows 10, Windows on ARM, macOS and Linux, are unverified. Compatibility is not guaranteed. Technical support is planned only for Windows 11 x64.

[Download checklist and setup](docs/en.md) · [All eight languages](README.md) · [Installed app recovery](SUPPORT.md#windows-offline-recovery) · [Source CLI recovery](OPERATIONS.md#back-up-and-restore)

## Troubleshooting

- **Setup stopped.** Leave Windows security enabled. Stop if the publisher or hash is unexpected. Use a short private folder on a fixed disk with at least 1 GiB free. Avoid network, synced and redirected folders. Do not elevate to bypass file permissions. Choose a new folder for a first installation. For a retry, select the original product folder. Never overwrite an unrelated installation.
- **The window did not open.** Set a working default browser, then run Start.exe. The browser must allow JavaScript and local loopback. Keep the launch URL private. Exit from inside the workspace before closing the tab.
- **No AI response.** Check the selected project and store. Restore missing settings in AI connections. Preserve files marked as edited. Close old sessions, restart with the project profile and ask for a handoff. The check tests a local server, not your provider account.
- **A change conflicts.** Compare the new decision with the draft before resubmitting. A rejected proposal stays in history.
- **Data looks wrong.** Stop writes, close clients and preserve the entire MyHub folder, including database side files. Use Backup and recovery to restore a known backup as a copy. Recheck the selected project, decisions and pending reviews before reconnecting clients. If the workspace cannot open, follow [Windows offline recovery](SUPPORT.md#windows-offline-recovery). Never initialize a replacement over your original.
- **Interrupted maintenance.** Reopen the same installer on the same path. Use Recover interrupted update for a pending update, then verify the handoff before retrying. Install or repair retries initial setup. A changed program file can block repairs. Keep both copies and request help.
- **Uninstall.** Use **Settings → Apps → Installed apps → AI Hub Community → Uninstall**. AI Hub closes its windows for you. MyHub records, backups and MCP profiles stay on this PC by default. Reinstall in the same folder to reuse them. To erase that local MyHub folder, select the additional option and confirm a second time. External backups, connected services, the shared Windows billing credential and subscriptions are separate.

Report only the app and Windows versions, language, action, sanitized error and synthetic steps. See [security reporting](SECURITY.md).

## Windows offline recovery

Reinstalling missing components may require internet access to NuGet and PyPI. These steps are for a copy installed with **AIHub-Community.exe**. Source users should follow [Back up and restore](OPERATIONS.md#back-up-and-restore).

1. Exit AI Hub and all connected AI clients. Stop writes. Copy the **entire MyHub folder** to a private location outside the installation, including any database side files, backups, recovered stores and profiles. Keep the original intact. Do not initialize a new database, edit selection.json or delete WAL or SHM files.
2. If an update was interrupted, use **Recover interrupted update** in the matching installer before continuing. If the runtime is missing or damaged, do not rely on its CLI. After preserving MyHub, use **Install or repair** in the original folder with the same verified installer. If repair fails, use a clean installation of the same version in a new private folder. With both apps closed, copy only a verified backup directory (including its manifest.json and core.db) into the new installation's MyHub/data/backups under the same ID, without overwriting anything. Use data as the source below. If a trusted installer or backup is unavailable, stop and request help.
3. Open PowerShell in the folder containing **Start.exe**. Run the following blocks in order in one window. Check the last selection and the available backup IDs. A backup covers the whole store.

```powershell
$root = (Resolve-Path -LiteralPath '.\MyHub').Path
$hub = (Resolve-Path -LiteralPath '.\MyHub\runtime\Scripts\aihub.exe').Path
$selection = Join-Path $root 'selection.json'
if (Test-Path -LiteralPath $selection) { Get-Content -LiteralPath $selection -Raw -Encoding UTF8 }
Get-ChildItem -LiteralPath $root -Directory | Where-Object { $_.Name -cmatch '^(data|recovered-[0-9a-f]{32})$' } | ForEach-Object {
    $folder = Join-Path $_.FullName 'backups'
    if (Test-Path -LiteralPath $folder) { Get-ChildItem -LiteralPath $folder -Directory | Select-Object FullName,LastWriteTime }
}
```

4. Enter the source **store** name (data or the complete recovered- name), then the desired backup directory name. Check its location and date. If the selection is missing or the source is unclear, confirm the correct backup before proceeding. The destination must be new. At the confirmation prompt type **ALL**.

```powershell
$name = Read-Host 'Source store'
if ($name -cnotmatch '^(data|recovered-[0-9a-f]{32})$') { throw 'Invalid store' }
$store = Join-Path $root $name
$id = Read-Host 'Backup ID'
if ($id -cnotmatch '^[0-9a-f]{32}$') { throw 'Invalid backup ID' }
$copy = Join-Path $root ('recovered-' + [guid]::NewGuid().ToString('N'))
& $hub --data-dir $store restore $id --into $copy
if ($LASTEXITCODE -ne 0) { throw 'Restore failed. Keep the original and stop.' }
$copy
& $hub --data-dir $copy project list
```

5. Enter a project ID from the list and verify decisions, pending proposals and next steps.

```powershell
$project = Read-Host 'Project ID'
& $hub --data-dir $copy --project $project handoff
if ($LASTEXITCODE -ne 0) { throw 'Check the project and backup before switching.' }
```

6. Run Start.exe. Open **Backup and recovery** (also available on the error screen), then select the exact new **recovered-** folder under **Active store**. Choose your project and compare the handoff again. Reopen the app to confirm the selection. In **AI connections**, configure or verify this copy’s dedicated profiles and reopen your AI clients with those profiles. Keep the old store and its profiles until all checks pass. If the workspace still cannot open, keep both copies and request help.
## Removing a Windows installation with long paths

If 0.2.8 reports DirectoryNotFoundException or 80070003, open the 0.3.0 installer, expand Installation options, select the installed folder, and choose Remove. Check the displayed location. Keep MyHub unless you want to permanently erase the local records, connections and backups in that installation. Close any connected CLI session before retrying a locked file. Removing the app does not cancel a subscription.
