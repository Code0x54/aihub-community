[Windows · 日本語](docs/ja.md)

[**AI にインストールを依頼**](https://aihub.centurymin.com/ja/#agent-install)

> https://aihub.centurymin.com/ai-install.md に従って、この PC に AI Hub Community をインストールしてください。ファイルを検証し、既存のデータと設定を維持してください。プロジェクト選択を手伝い、このクライアントに接続してローカル MCP の引き継ぎ応答を確認してください。

初回リリースの対象は Windows 11 x64 です。Windows 10、Windows ARM、macOS、Linux などは未検証で、互換性は保証されません。技術サポートは Windows 11 x64 に限る予定です。

[**Windows 版をダウンロード · 0.3.1**](https://github.com/Code0x54/aihub-community/releases/download/v0.3.1/AIHub-Community.exe)

**0.3.1** · スタートから AI Hub を開きます。削除するには、設定 → アプリ → インストールされているアプリ → AI Hub Community → アンインストールを選びます。削除を選択しない限り、MyHub データは残ります。

Windows 版 0.2.7 からは専用ウィンドウで起動します。× で終了できます。更新通知が届いたら、すぐにインストールして再起動するか、後で適用するかを選べます。

**[クラウド保管庫を開く ↗](https://aihub.centurymin.com/billing/cloud)** · PC の電源を切っても、最後に送った引き継ぎをスマホで読めます。無料版は 1 件、Pro は 10 件のプロジェクトに対応します。

Windows アプリの ウェブとモバイルで記録、決定事項、次の作業を選び、内容を確認します。Google でログインし、使い捨てコードをアプリに入力して送信します。スマホで同じアカウントから保管庫を開きます。

0.2.3 または 0.2.4 ではアプリを終了し、同じフォルダーに一度だけ更新してください。0.2.5 以降は Windows で起動時に 1 日 1 回、GitHub で署名付き更新を確認します。 アプリから Pro を開き、タブを閉じずにお待ちください。決済が確認されると Pro が自動で開きます。

初回インストール時に NuGet と PyPI から Python と必要なパッケージを取得するため、ネット接続が必要です。設定後はアカウントなしでオフラインでも利用できます。

CLI · Python 3.12

# AI Hub Community クイックスタート

[English](README.md) · [한국어](QUICKSTART.ko.md) · [日本語](QUICKSTART.ja.md) · [简体中文](QUICKSTART.zh-CN.md) · [Español](QUICKSTART.es.md) · [Português (Brasil)](QUICKSTART.pt-BR.md) · [Français](QUICKSTART.fr.md) · [Deutsch](QUICKSTART.de.md)

AI がデプロイ完了を報告しました。ところが、復旧テストはまだです。このデモでは、レビュー担当者が**リリースを保留する**と決めたとき、次の担当者にその判断がどう引き継がれるかを確認します。

Windows x64 と Python 3.12 を用意してください。書き込み可能な場所にソース一式を展開し、`demo.py` があるフォルダーで PowerShell を開きます。初回のセットアップでは依存パッケージをダウンロードする場合があります。インストール後は、AI のアカウントがなくてもオフラインで試せます。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.lock
.\.venv\Scripts\python.exe -m pip install --no-build-isolation --no-deps .
.\.venv\Scripts\python.exe -I -X utf8 demo.py
```

## ターミナルでの操作

1. `Review reason:` — 保留の提案を読み、承認する場合は `復旧テストが終わるまで待ちます。` などの理由を入力して Enter キーを押します。
2. `Type project ID to confirm:` — `atlas` と入力して Enter キーを押します。確定する前なら Ctrl+C で中止できます。

別のプロセスが承認済みの決定を読み取ります。次の 2 行が表示されれば、リリースの保留と、次に行う復旧テストの両方が引き継がれています。

```text
Approved decision: Hold the release
Next action: Run the recovery test
```

実際にデプロイされることはありません。実行するたびに `handoff-` で始まるフォルダーが作成されます。最後に表示される JSON ファイルは 1 プロジェクト分のエクスポートです。保存先全体を復元するには、別途バックアップを取ってください。

[MCP の接続、バックアップ、復元の手順（英語）](OPERATIONS.md)
