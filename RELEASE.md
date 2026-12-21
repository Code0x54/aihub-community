# AI Hub Community 0.2.4 · Windows preview

The CLI and stdio server provide local project records, search, version checks, human review and an audit history. A replacement proposal preserves earlier review history. Backup and recovery cover the full store. Export covers one project.

[Download Community for Windows 11 x64](https://github.com/Code0x54/aihub-community/releases/download/v0.2.4/AIHub-Community.exe). Setup verifies downloads from NuGet and PyPI. After installation, local use works offline. External AI clients, models and Pro are optional and distributed separately.

The Windows desktop now opens Pro automatically after verified payment. The local core and paid module remain at 0.2.3. The data schema remains at version 3.

The unsigned EXE is published with [checksums](https://github.com/Code0x54/aihub-community/releases/tag/v0.2.4). The custom source ZIP has its own digest. Automatic GitHub archives may have different byte representations.

## Windows installer preview

Release target: Windows 11 x64. Other systems, including Windows 10, Windows on ARM, macOS and Linux, are unverified. Compatibility is not guaranteed. Technical support is planned only for Windows 11 x64.

[Install](docs/en.md) · [Verify the executable](SHA256SUMS) · [Changes](CHANGELOG.md) · [Known limitations](SUPPORT.md)

Keep the installer for removal. If you have the official Community 0.2.3 Windows installation, back up MyHub and close the app. Choose the same folder and click **Install or repair** once. Existing records and dedicated MCP settings remain in place. For other builds use a separate folder.

Start Community and choose **Open or upgrade to Pro**. Keep the app open during checkout. If you have already paid, use the same Google account. After verification the optional module opens automatically in a new tab. Canceled or expired access leaves Community available. Only the desktop has changed version.
