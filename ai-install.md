# AI Hub Community installation for Windows agents

Windows 11 x64, current user. Run with the user's permission on their PC.
No payment, cloud upload, account export, global MCP edit or administrator session is needed.
Ask before sharing a project with a model. Microsoft and GitHub sign-ins are not required for the download.

1. Inspect installed apps first. Look for **AI Hub Community** by **Centurymin** in
   HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\AIHubCommunity-*.
   Read InstallLocation and DisplayVersion. If more than one copy exists, let the user choose.
   Never guess which project or database is active. Leave a newer version in place.
2. Query the official WinGet source for the exact ID. Use it only if published and the
   publisher, version and GitHub release URL match this product. Skip a stale package.
   The catalog can lag a release. A missing result does not require changing WinGet settings.

~~~powershell
winget show --exact --id Centurymin.AIHubCommunity --source winget
# Only if the checks above pass
winget install --exact --id Centurymin.AIHubCommunity --source winget --scope user --silent
~~~

3. Fallback for 0.3.1. Download the unsigned Windows bootstrapper from the official
   release below. Verify its SHA-256 before launching. This installer downloads pinned
   Python and Python packages over HTTPS. Do not bypass Windows security warnings.
   Close a running workspace normally before updating. Run one install route only.

~~~powershell
$dir = Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $dir -ErrorAction Stop | Out-Null
$exe = Join-Path $dir AIHub-Community.exe
Invoke-WebRequest -UseBasicParsing -Uri 'https://github.com/Code0x54/aihub-community/releases/download/v0.3.1/AIHub-Community.exe' -OutFile $exe -ErrorAction Stop
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $exe).Hash -ne '3cc0f0b772bb13e546796e154f1a8bf46e7a02aca0bc529c4092ba26b1c77797') { throw 'Checksum mismatch' }
$setup = Start-Process -FilePath $exe -ArgumentList '--silent' -PassThru -Wait
if ($setup.ExitCode -ne 0) { throw "Install failed $($setup.ExitCode)" }
~~~

4. Discover the actual folder again. The local management command is separate from
   the Python package CLI. It is never added to PATH. Use only the expected installation.

~~~powershell
$apps = @(Get-ItemProperty 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\AIHubCommunity-*' | Where-Object { $_.Publisher -eq 'Centurymin' -and $_.DisplayName -eq 'AI Hub Community' })
if ($apps.Count -ne 1) { throw 'Select the intended installation in Windows Settings' }
$cli = Join-Path $apps[0].InstallLocation aihub.cmd
& $cli status --json
& $cli doctor --json
& $cli projects --json
~~~

5. Use a project explicitly chosen by the user. If none exists, offer a local starter
   project. Use an ASCII slug, never pass arbitrary user text to a batch command.
   The examples below use starter. Create it only once and only if requested.
   Configure just the requested client. Use --all only when both are requested.

~~~powershell
& $cli create --project starter --json
& $cli connect codex --project starter --json
& $cli verify codex --project starter --json
# For Claude Code use claude instead of codex
# For both use connect --all --project starter and verify --all --project starter
~~~

6. Check each exit code and JSON ok field. Stop on errors. EDITED means keep the
   customized file. Do not reset it. A successful verify checks the five local tools and
   a handoff response for that project. Check executable_detected separately. A ready
   profile does not connect an already open chat. Offer to open a new session with
   the appropriate client. Never install a client or send prompts without permission.

~~~powershell
& $cli open codex --project starter --json
~~~

Ask the new session to call handoff for starter. Confirm the project ID and a real
session read separately. Report installation version, local MCP result and any
remaining authentication step. ChatGPT web and mobile use separate Web & mobile setup.
Local changes stay on the PC until the user shares them.

## Maintenance on request

Use backup --json for the active store. For 0.3.1 use the desktop update control.
The 0.3.1 command wrapper uses the bootstrap Python interpreter, so its update command
cannot verify signatures. For agent-driven maintenance, use the app's private runtime
with the workspace closed and automatic updates enabled. Do not skip verification.

~~~powershell
$homeDir = $apps[0].InstallLocation
& (Join-Path $homeDir 'MyHub\runtime\Scripts\python.exe') -I -B -X utf8 (Join-Path $homeDir 'desktop.py') --cli update --json
~~~

In Windows Settings > Apps > Installed apps select AI Hub Community to uninstall.
Silent removal via the registered QuietUninstallString keeps MyHub, backups and profiles.
No removal or subscription change is part of setup.
