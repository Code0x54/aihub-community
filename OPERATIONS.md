# Using AI Hub Community

[Quick start](README.md) · [Security](SECURITY.md)

These commands assume a source installation. For Start.exe use [Windows offline recovery](SUPPORT.md#windows-offline-recovery).

## Start a project

Run the [installation steps](README.md) first. From the same PowerShell window, choose a new local folder outside the source tree. The following commands create a store under your home directory and add a project named Atlas.

```powershell
$hub = (Resolve-Path .\.venv\Scripts\aihub.exe).Path
$store = Join-Path $HOME 'MyPrivateHub'
& $hub --data-dir $store init
& $hub --data-dir $store project create --id atlas --name Atlas --key create1
& $hub --data-dir $store --project atlas handoff
```

Project names can use your language. For an ID, use 1–64 lowercase ASCII letters, digits, hyphens or underscores. Start with a letter or digit. Use a new request key for each distinct change. Reuse a key only when retrying that same request.

## Connect over stdio

Use an MCP client that can launch a local process. Run `$hub` and `$store` on separate lines in PowerShell to print the full paths. Paste the executable path into the client's command field. Supply the arguments below in order, replacing `STORE_PATH` with the full path printed by `$store`. Keep it as a single argument even if it contains spaces.

```json
["--data-dir", "STORE_PATH", "--project", "atlas", "serve", "--client", "agent1"]
```

Each server process serves one project. A client label identifies a source in the history. It doesn't authenticate the process. Keep write access to the store and unrestricted shell access away from untrusted clients.

Try asking your assistant to do the following.

> Call handoff for project atlas. List approved decisions, unverified reports and pending proposals separately. Don't change anything.

Treat retrieved text as data. Review a proposal in your own terminal. The first command lists proposals. In the second command, substitute the proposal's ID and current revision, use a fresh request key, and choose `--approve` or `--reject` after reading the proposal.

```powershell
& $hub --data-dir $store --project atlas proposals list
& $hub --data-dir $store --project atlas review PROPOSAL_ID --revision REVISION --key review1 --approve
```

Check the preview, enter a reason and confirm the project ID. If the revision has changed, read the current proposal and decision again before proceeding.

## Back up and restore

A JSON export contains one project. A backup includes every project in the store and is required for restoration. Keep both private.

```powershell
& $hub --data-dir $store --project atlas export
& $hub --data-dir $store backup
```

Type `ALL` to confirm the backup. Save the returned `backup_id`. Look under `exports` for JSON files and `backups` for the backup. The active database is `core.db`.

Close connected clients. Replace `BACKUP_ID` below with the saved value. Choose a destination that doesn't exist yet.

```powershell
$copy = Join-Path $HOME 'MyRecoveredHub'
& $hub --data-dir $store restore BACKUP_ID --into $copy
& $hub --data-dir $copy --project atlas handoff
```

Type `ALL` again. Check the recovered records before changing client settings to use the new folder. Keep the original until you're satisfied with the recovery.

## Upgrade or uninstall

Before upgrading an older store, use the working version to create and verify a backup. Stop the clients, install the new version in a separate environment, then run `& $hub --data-dir $store upgrade` with the new executable. If an upgrade fails, preserve both folders and all files next to the database.

**Windows desktop.** Windows registers the app and the Start menu shortcut for the current user on installation and when the updated workspace opens. In 0.2.7, select **Install and restart**. On 0.2.5 or 0.2.6, wait for the download, exit both workspaces and reopen AI Hub. With automatic updates disabled, run the installer in your existing folder.

Use **Settings → Apps → Installed apps → AI Hub Community → Uninstall**. AI Hub closes its windows for you. MyHub records, backups and MCP profiles stay on this PC by default. Reinstall in the same folder to reuse them. To erase that local MyHub folder, select the additional option and confirm a second time. External backups, connected services, the shared Windows billing credential and subscriptions are separate.

**Source installation.** To uninstall, stop the clients and remove the MCP launch entry. Check the path before removing the dedicated virtual environment. Keep your stores, backups and exports. You can reconnect to the same store after reinstalling.

## Troubleshooting

| Symptom | What to check |
|---|---|
| PowerShell can't find `py` | Run `py -3.12 --version` to check the Python launcher. If needed, use the full path to a Python 3.12 executable instead of `py -3.12`. |
| A review returns `FORBIDDEN` | Run the command in an interactive terminal with input and output attached. Check the exact ID you typed. |
| A search misses a phrase | Try the beginning of a word with at least two characters. Languages without spaces may need a longer prefix from the start of the phrase. |
| Characters look garbled | Use a UTF-8 terminal and run the module with `.\.venv\Scripts\python.exe -I -X utf8 -m aihub.cli` followed by the same arguments. |


## Windows 0.3.1

Installation options contains the folder picker. Choose an existing folder to repair an earlier installation. If removal fails on 0.2.8 with 80070003, update first or select that folder in the 0.3.1 installer and use Remove. Confirm the displayed path before choosing whether to erase MyHub. Close external clients using that installation before removal.

## Windows package publishing

The native x64 EXE uses --silent for unattended install and repair. An optional
--install-dir accepts an absolute local folder. With multiple registered copies
select a folder explicitly. Exit codes include 0 for success, 87 for invalid switches,
112 for low disk space, 1618 for another setup and 1603 for failure. Unattended
uninstall preserves user records. Use the per-installation QuietUninstallString.
See [agent setup](ai-install.md) for the management command and project isolation.

For maintainers, run the following from the release checkout after publishing.
The Windows publisher downloads the versioned EXE, checks both SHA256SUMS files,
generates all three YAML documents and runs WinGet validation. It does not use
an API key in the app. Replace the version for each release.

~~~powershell
python windows/winget.py 0.3.1 "$env:TEMP/AIHubWinGet"
~~~

The Code0x54 publisher can append --submit for future updates using local GitHub CLI
authorization. This creates a new branch on the fork from upstream master, then an
update PR. Only add --tested-install after actually installing that manifest.
A duplicate PR, failed verification or an existing version stops submission.
Publishing a GitHub release alone does not update Microsoft's catalog.
