# Community 0.2.3 · source preview

The CLI and stdio server provide local project records, search, version checks, human review and an audit history. A replacement proposal preserves earlier review history. Backup and recovery cover the full store. Export covers one project.

Test target: Windows x64 and Python 3.12. The source preview does not ship a Python interpreter, Windows desktop installer, external AI clients, model weights or a payment service. No external account or payment is required to run the demo. See [Operations](OPERATIONS.md) before using an existing store.

0.2.3 adds opt-in human-facing translations. The data schema remains at version 3. This preview has not been published.

Only source code is available here. The Windows installer has not been released. The SHA256SUMS file covers the separate EXE only. Verify the source ZIP against its own checksum supplied alongside the archive.

## Windows installer preview

Release target: Windows 11 x64. Other systems, including Windows 10, Windows on ARM, macOS and Linux, are unverified. Compatibility is not guaranteed. Technical support is planned only for Windows 11 x64.

[Install](docs/en.md) · [Verify the executable](SHA256SUMS) · [Changes](CHANGELOG.md) · [Known limitations](SUPPORT.md)

Keep the installer for removal. Use a separate folder for this preview. Do not point it at a legacy installation. Preserve the full original store and verify a backup before trying any migration. Windows-to-Windows upgrades between distinct installer versions have not been verified.
