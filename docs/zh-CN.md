# AI Hub Community · 简体中文

[**让 AI 帮你安装**](https://aihub.centurymin.com/zh-cn/#agent-install)

> 请按照 https://aihub.centurymin.com/ai-install.md 在此电脑上安装 AI Hub Community。校验下载文件，保留已有数据和设置。请协助我选择项目，连接当前客户端并检查本地 MCP 的交接响应。

[**下载 Windows 版 · 0.3.1**](https://github.com/Code0x54/aihub-community/releases/download/v0.3.1/AIHub-Community.exe) · [**从源代码开始**](../QUICKSTART.zh-CN.md)

**0.3.1** · 从开始菜单打开 AI Hub。要卸载，请选择设置 → 应用 → 已安装的应用 → AI Hub Community → 卸载。默认保留 MyHub 数据。

从 Windows 版 0.2.7 起，应用会在独立窗口中打开。点击 × 即可退出。收到更新通知时，可以立即安装并重启，也可以稍后更新。

**[打开云端快照 ↗](https://aihub.centurymin.com/billing/cloud)** · 电脑关机后也能用手机查看上次交接的内容。免费版支持 1 个项目，Pro 支持 10 个。

在 Windows 应用的 网页和移动端中选择记录、决策和下一步操作，确认后用 Google 登录，在应用中输入一次性代码并发送。在手机上用同一账号打开云端快照。

使用 0.2.3 或 0.2.4 时，请退出 AI Hub 并在原目录更新一次。从 0.2.5 起，Windows 版启动时每天检查一次 GitHub 上的签名更新。 请从应用中打开 Pro 并保留该标签页。确认付款后将自动打开 Pro。

SHA256SUMS 仅用于单独的 EXE 文件。请使用随源代码 ZIP 提供的独立校验值验证压缩包。

[English](en.md) · [한국어](ko.md) · [日本語](ja.md) · [简体中文](zh-CN.md) · [Deutsch](de.md) · [Français](fr.md) · [Español](es.md) · [Português do Brasil](pt-BR.md)

## 下载与系统要求

首发目标为 Windows 11 x64。Windows 10、Windows ARM、macOS、Linux 等系统尚未验证，不保证兼容。计划仅为 Windows 11 x64 提供技术支持。

### 下载 Windows 版

`AIHub-Community.exe` · [EXE SHA-256](../SHA256SUMS) · ≥ 1 GiB · .NET Framework 4.8 · Edge / Chrome

此预览版未签名。安装前请验证校验和。

## 安装

首次安装时需要联网从 NuGet 和 PyPI 下载 Python 和依赖包。安装后无需账号即可离线使用。 请选择私人本地文件夹。无需管理员权限，可选择创建快捷方式。

**安装** → **打开 AI Hub** → 新项目 → 第一条记录 → AI 连接

安装选项 · 浏览 / 桌面快捷方式 · 跳过引导 · 入门指南

![安装](images/setup-zh-CN.png)

## 五分钟示例

**打开示例项目** → **审核** → **批准** / **拒绝**

阅读提案并填写理由，确认后在主页查看决定。无需账户。

![示例 · 发布准备](images/home-zh-CN.png)

## 连接 AI · MCP

请另行安装所需的 AI 客户端。打开项目专用配置，请 AI 总结交接信息。 仅为此项目创建配置。应用默认设置不变。

**AI 连接** → **配置** → **打开 Codex** / **打开 Claude Code** → 复制问题 → 重新诊断

可使用现有 CLI 登录和设置，不会改写默认配置文件。

**网页和移动端** · 安装后不会自动连接 ChatGPT。请在下方发送所选记录，然后在兼容的应用中添加此 MCP 地址并通过 OAuth 登录。 https://mcp.centurymin.com/mcp

本地诊断不会登录应用。使用 AI 应用可能向服务商发送数据并产生费用。

## 备份与恢复

**备份与恢复** → **立即备份** → **恢复为新副本**

保存记录、决策和审核历史。恢复时创建副本并保留原件。 确认当前使用的是恢复后的副本，然后用对应的配置重新打开 AI 会话。请在其他磁盘上妥善保管一份备份。

`MyHub/data` · `MyHub/recovered-*` · `MyHub/connections`

## 隐私

数据保存在 MyHub 中，不发送使用统计信息。请核对要与 AI 客户端共享的内容。 本地诊断不会登录应用。使用 AI 应用可能向服务商发送数据并产生费用。

## 常见问题与故障排除

能离线使用吗？可以。如果安装失败，请关闭所有会话，检查写入权限，然后在同一位置重试。更新前请备份。

- **安装或修复** — 请检查写入权限和可用空间后重试。请保留 MyHub。
- **恢复中断的更新** — 保留 MyHub 数据和备份。请先关闭 AI Hub 和已连接的应用。
- **卸载应用** — AI Hub 将自动关闭。记录、备份和 MCP 设置将保存在 MyHub 中。卸载不会取消订阅。

首发目标为 Windows 11 x64。Windows 10、Windows ARM、macOS、Linux 等系统尚未验证，不保证兼容。计划仅为 Windows 11 x64 提供技术支持。

## 发行说明 · 0.2.5

提供八种界面语言、本地审核和 Windows 安装程序预览版。

首发目标为 Windows 11 x64。Windows 10、Windows ARM、macOS、Linux 等系统尚未验证，不保证兼容。计划仅为 Windows 11 x64 提供技术支持。

[已安装版本的离线恢复指南（英文）](../SUPPORT.md#windows-offline-recovery)

[Community / Pro](EDITIONS.md) · [CLI](../OPERATIONS.md)


### 打开云端快照 · 0.2.6

仅手动发送项目 ID、版本和所选内容。服务器可以解密。30 天后无法访问，每 30 分钟清理一次过期副本。授权后的 7 天内，关联的 AI 也可读取后续发送的副本。撤销权限或删除副本不会影响电脑上的原件。请勿发送机密信息。

MCP (OAuth) · https://mcp.centurymin.com/mcp · handoff / search
