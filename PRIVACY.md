# Your data

## Optional cloud snapshots

Only the project ID, revision and selected text are sent. The server can decrypt them. Access expires after 30 days and expired copies are removed on a 30-minute schedule. A linked AI can read subsequent copies for up to seven days per authorization. Revoke access or delete a copy online without changing the local project. Keep secrets out. Google sign-in links a pseudonymous account ID to the hosted copy. Share only content you have permission to send. An authorized AI provider may retain what it has already received. Your original SQLite database and connection profiles stay local. Keep your own backups.

## Local application

On Windows, Start.exe checks GitHub Releases for a signed desktop update at launch, once per day after a successful check. GitHub and its release CDN receive standard web requests including your IP address. These requests carry no project records, account credentials or MCP settings. Clear **Automatic updates from GitHub** under About to stop future automatic checks and installation. Local work remains available offline.

AI Hub runs on your PC. No vendor account, analytics, update polling or cloud service is required. The Windows desktop loads a temporary loopback address in a WebView2 InPrivate window. WebView2 uses its own local profile folder under .desktop-updates. Optional external sign-in, billing, cloud snapshots and browser fallback use your default browser. The CLI and MCP server use local files. Treat the workspace URL as private.

Records, review reasons, history, settings, client profiles and backups may contain sensitive information. MyHub/data contains the original database. MyHub/recovered-* contains restored copies. Profiles are under MyHub/connections. Protect the Windows account and disk. Local files, exported JSON and regular backups are not encrypted by the app.

Use Operations to export one project or make a backup of the whole store. Removal keeps MyHub by default. The optional deletion step erases that local MyHub folder, including backups inside it. To erase your information, first verify your backups and the exact installation path, then remove your retained files, exports and any separate copies you control. This cannot erase data already shared with another service.

You choose whether to open an AI client. Providers may receive your project information under their own terms and charge fees. Browser history, operating system checks and client network activity are separate from AI Hub. Never post real profiles, credentials or database files.

Initial Windows setup downloads Python from NuGet and dependencies from PyPI. Those services receive normal network request information. Opening Pro is optional. The app checks a linked subscription over HTTPS or opens the AI Hub billing website with your language and a temporary pairing challenge. Google handles sign-in and Paddle handles payment. The website returns a single-use code to this app on the local PC. Windows protects the device credential for your user account. Pro checks access online. Your project data, MCP profiles and local workspace token are not sent to billing. Use subscription management to disconnect devices.

## Desktop client sessions

A normal launch uses the client’s existing Windows profile. Other settings, tools and authorizations in that profile may apply. AI Hub does not copy passwords or cookies. It passes this project's MCP configuration for the new process and records the time of a successful handoff locally. The timestamp is not proof of identity or delivery to a particular person. Diagnostics do not set it. Separate-profile launches can require a new sign-in and do not update this timestamp.
