[Windows · 简体中文](docs/zh-CN.md)

[**让 AI 帮你安装**](https://aihub.centurymin.com/zh-cn/#agent-install)

> 请按照 https://aihub.centurymin.com/ai-install.md 在此电脑上安装 AI Hub Community。校验下载文件，保留已有数据和设置。请协助我选择项目，连接当前客户端并检查本地 MCP 的交接响应。

首发目标为 Windows 11 x64。Windows 10、Windows ARM、macOS、Linux 等系统尚未验证，不保证兼容。计划仅为 Windows 11 x64 提供技术支持。

[**下载 Windows 版 · 0.3.1**](https://github.com/Code0x54/aihub-community/releases/download/v0.3.1/AIHub-Community.exe)

**0.3.1** · 从开始菜单打开 AI Hub。要卸载，请选择设置 → 应用 → 已安装的应用 → AI Hub Community → 卸载。默认保留 MyHub 数据。

从 Windows 版 0.2.7 起，应用会在独立窗口中打开。点击 × 即可退出。收到更新通知时，可以立即安装并重启，也可以稍后更新。

**[打开云端快照 ↗](https://aihub.centurymin.com/billing/cloud)** · 电脑关机后也能用手机查看上次交接的内容。免费版支持 1 个项目，Pro 支持 10 个。

在 Windows 应用的 网页和移动端中选择记录、决策和下一步操作，确认后用 Google 登录，在应用中输入一次性代码并发送。在手机上用同一账号打开云端快照。

使用 0.2.3 或 0.2.4 时，请退出 AI Hub 并在原目录更新一次。从 0.2.5 起，Windows 版启动时每天检查一次 GitHub 上的签名更新。 请从应用中打开 Pro 并保留该标签页。确认付款后将自动打开 Pro。

首次安装时需要联网从 NuGet 和 PyPI 下载 Python 和依赖包。安装后无需账号即可离线使用。

CLI · Python 3.12

# AI Hub Community 快速上手

[English](README.md) · [한국어](QUICKSTART.ko.md) · [日本語](QUICKSTART.ja.md) · [简体中文](QUICKSTART.zh-CN.md) · [Español](QUICKSTART.es.md) · [Português (Brasil)](QUICKSTART.pt-BR.md) · [Français](QUICKSTART.fr.md) · [Deutsch](QUICKSTART.de.md)

AI 报告说部署已完成，但恢复测试还没做。你决定**暂缓发布**。这个示例会让你看到，下一位接手的人如何查到这项决定和待办事项。

请准备 Windows x64 和 Python 3.12。将源码解压到一个有写入权限的新文件夹，在 `demo.py` 所在的目录打开 PowerShell。首次安装可能需要下载依赖包。安装完成后，无需联网或登录 AI 账号即可运行示例。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.lock
.\.venv\Scripts\python.exe -m pip install --no-build-isolation --no-deps .
.\.venv\Scripts\python.exe -I -X utf8 demo.py
```

## 在终端中确认提案

1. `Review reason:` — 阅读暂缓发布的提案。如果同意，请输入理由，例如 `等恢复测试完成后再发布。`，然后按 Enter。
2. `Type project ID to confirm:` — 输入 `atlas` 并按 Enter 确认。确认前可以按 Ctrl+C 退出。

另一个进程会读取已批准的决定。如果看到下面两行，说明暂缓发布的决定和下一步要做的恢复测试都已记录。

```text
Approved decision: Hold the release
Next action: Run the recovery test
```

示例不会触发实际部署。每次运行都会新建一个以 `handoff-` 开头的文件夹。最后一行显示的 JSON 文件只包含一个项目的数据。要恢复整个数据库，请另外创建完整备份。

[连接 MCP 客户端、备份与恢复（英文）](OPERATIONS.md)
