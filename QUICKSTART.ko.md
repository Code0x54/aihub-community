[Windows · 한국어](docs/ko.md)

[**AI에게 설치 맡기기**](https://aihub.centurymin.com/ko/#agent-install)

> https://aihub.centurymin.com/ai-install.md 안내에 따라 이 PC에 AI Hub Community를 설치해 줘. 다운로드 파일을 검증하고 기존 데이터와 설정은 유지해. 프로젝트 선택을 도와주고 지금 쓰는 클라이언트에 연결한 뒤 로컬 MCP 인수인계 응답까지 확인해 줘.

출시 대상은 Windows 11 x64입니다. Windows 10, Windows ARM, macOS, Linux 등은 미검증으로 호환성을 보장하지 않습니다. 기술지원은 Windows 11 x64에 한해 제공할 예정입니다.

[**Windows용 다운로드 · 0.3.1**](https://github.com/Code0x54/aihub-community/releases/download/v0.3.1/AIHub-Community.exe)

**0.3.1** · 시작 메뉴에서 AI Hub를 여세요. 제거하려면 Windows 설정 → 앱 → 설치된 앱 → AI Hub Community → 제거를 선택하세요. 직접 삭제를 선택하지 않으면 MyHub 데이터는 PC에 남습니다.

Windows 0.2.7부터 전용 창이 열립니다. ×를 누르면 종료됩니다. 업데이트 알림에서 바로 설치하고 다시 시작하거나 나중에 적용할 수 있습니다.

**[원격 보관함 열기 ↗](https://aihub.centurymin.com/billing/cloud)** · PC를 꺼도 휴대폰에서 마지막 인수인계를 읽을 수 있습니다. 무료 1개, Pro 10개 프로젝트를 지원합니다.

Windows 앱의 웹·모바일 연결에서 공유할 기록·결정·다음 작업을 선택하세요. 내용을 확인한 뒤 Google로 로그인하고 일회용 코드를 앱에 입력해 전송하세요. 휴대폰에서 같은 계정으로 보관함을 열면 됩니다.

0.2.3·0.2.4 사용자는 AI Hub 종료 후 기존 폴더에 한 번만 업데이트하세요. 0.2.5부터 Windows 앱 실행 시 하루 한 번 GitHub에서 서명된 업데이트를 확인합니다. 앱에서 ‘Pro 열기 · 업그레이드’를 누르고 창을 열어 두세요. 결제가 확인되면 Pro가 자동으로 열립니다.

처음 설치할 때 NuGet과 PyPI에서 Python과 필수 패키지를 받기 위해 인터넷이 필요합니다. 설치 후에는 계정 없이 오프라인으로 쓸 수 있습니다.

CLI · Python 3.12

# AI Hub Community 시작하기

[English](README.md) · [한국어](QUICKSTART.ko.md) · [日本語](QUICKSTART.ja.md) · [简体中文](QUICKSTART.zh-CN.md) · [Español](QUICKSTART.es.md) · [Português (Brasil)](QUICKSTART.pt-BR.md) · [Français](QUICKSTART.fr.md) · [Deutsch](QUICKSTART.de.md)

한 AI가 배포를 마쳤다고 보고했습니다. 검토자는 복구 시험을 먼저 해야 한다고 봅니다. 이 예제에서는 **배포를 보류**한 뒤, 다음 작업자가 어떤 결정을 전달받는지 확인합니다.

Windows 64비트와 Python 3.12가 필요합니다. 쓰기 가능한 새 소스 폴더에서 `demo.py`가 보이는지 확인하고 PowerShell을 여세요. 처음에는 설치 파일을 내려받을 수 있습니다. 설치 후에는 인터넷이나 AI 계정 없이 예제를 실행할 수 있습니다.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.lock
.\.venv\Scripts\python.exe -m pip install --no-build-isolation --no-deps .
.\.venv\Scripts\python.exe -I -X utf8 demo.py
```

## 터미널에서 확인할 내용

1. `Review reason:` — 배포 보류 제안을 읽고 동의하면 `복구 시험을 먼저 진행합니다.`처럼 이유를 적고 Enter를 누르세요.
2. `Type project ID to confirm:` — `atlas`를 입력하고 Enter를 누르세요. 승인 전에 중단하려면 Ctrl+C를 누르세요.

새 프로세스가 승인된 결정을 읽습니다. 아래 두 줄이 나오면 배포 보류와 다음 작업인 복구 시험이 모두 전달된 것입니다.

```text
Approved decision: Hold the release
Next action: Run the recovery test
```

실제 배포는 일어나지 않습니다. 실행할 때마다 `handoff-`로 시작하는 새 폴더가 생깁니다. 마지막 줄에 표시되는 JSON은 한 프로젝트의 내보내기 파일입니다. 전체 저장소를 복구하려면 별도 백업이 필요합니다.

[MCP 연결, 백업 및 복구 안내(영어)](OPERATIONS.md)
