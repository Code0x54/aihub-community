# AI Hub Community · 한국어

[**Windows용 다운로드 · 0.2.4**](https://github.com/Code0x54/aihub-community/releases/download/v0.2.4/AIHub-Community.exe) · [**소스로 시작하기**](../QUICKSTART.ko.md)

업데이트 시 앱을 닫고 기존 설치 폴더를 선택하세요. 앱에서 ‘Pro 열기 · 업그레이드’를 누르고 창을 열어 두세요. 결제가 확인되면 Pro가 자동으로 열립니다. Community 0.2.4에서 ‘Pro 열기’를 누르고 같은 Google 계정으로 로그인하세요. 0.2.3 사용자는 기존 폴더에 한 번만 업데이트하세요. 프로젝트와 MCP 설정은 유지됩니다.

SHA256SUMS는 별도 EXE 전용입니다. 소스 ZIP은 압축 파일과 함께 제공되는 별도 체크섬으로 확인하세요.

[English](en.md) · [한국어](ko.md) · [日本語](ja.md) · [简体中文](zh-CN.md) · [Deutsch](de.md) · [Français](fr.md) · [Español](es.md) · [Português do Brasil](pt-BR.md)

## 다운로드와 시스템 요구사항

출시 대상은 Windows 11 x64입니다. Windows 10, Windows ARM, macOS, Linux 등은 미검증으로 호환성을 보장하지 않습니다. 기술지원은 Windows 11 x64에 한해 제공할 예정입니다.

### Windows용 다운로드

`AIHub-Community.exe` · [EXE SHA-256](../SHA256SUMS) · ≥ 1 GiB · .NET Framework 4.8 · Edge / Chrome

서명되지 않은 시험판입니다. 설치 전 체크섬을 확인하세요.

## 설치

처음 설치할 때 NuGet과 PyPI에서 Python과 필수 패키지를 받기 위해 인터넷이 필요합니다. 설치 후에는 계정 없이 오프라인으로 쓸 수 있습니다. 개인용 로컬 폴더를 선택하세요. 관리자 권한은 필요 없으며 바로가기는 선택 사항입니다.

**시작 메뉴** / **바탕 화면 바로가기** → **설치 또는 복구** → **AI Hub 열기** (`Start.exe`)

![설치](images/setup-ko.png)

## 5분 예제

**예시 프로젝트 열기** → **검토함** → **승인** / **거절**

제안을 읽고 사유를 입력해 확정한 뒤 홈에서 결정을 확인하세요. 계정은 필요 없습니다.

![예시 · 출시 준비](images/home-ko.png)

## AI 연결 · MCP

사용할 AI 앱은 별도로 설치하세요. 프로젝트 전용 프로필을 열고 인수인계를 요청하세요. 이 프로젝트만 읽는 전용 설정을 만듭니다. 기존 AI 앱의 기본 설정은 그대로 유지됩니다.

**AI 연결** → **두 앱 설정 만들기** → **다시 진단** → **Codex 열기** / **Claude Code 열기**

로컬 서버 진단과 AI 앱 로그인은 별개입니다. 실제 앱 사용 시 데이터가 모델 제공자에게 전달되거나 요금이 발생할 수 있습니다.

## 백업과 복구

**백업 및 복구** → **지금 백업** → **새 사본으로 복구**

모든 기록과 결정, 검토 이력을 한 번에 저장합니다. 복구하면 새 사본이 만들어지고 원본은 유지됩니다. 복구한 사본이 선택됐는지 확인하고 그 프로필로 AI 세션을 다시 여세요. 다른 드라이브에도 백업을 안전하게 보관하세요.

`MyHub/data` · `MyHub/recovered-*` · `MyHub/connections`

## 개인정보

데이터는 MyHub에 저장되며 사용 통계는 전송하지 않습니다. AI 앱과 공유할 내용을 확인하세요. 로컬 서버 진단과 AI 앱 로그인은 별개입니다. 실제 앱 사용 시 데이터가 모델 제공자에게 전달되거나 요금이 발생할 수 있습니다.

## 자주 묻는 질문과 문제 해결

오프라인에서도 쓸 수 있나요? 네. 설치가 실패하면 세션을 모두 닫고 쓰기 권한을 확인한 뒤 같은 경로에서 재시도하세요. 업데이트 전에 백업하고 제거할 때는 설치 파일을 다시 여세요.

- **설치 또는 복구** — 폴더 쓰기 권한과 여유 공간을 확인하고 다시 시도하세요. MyHub는 보존하세요.
- **중단된 업데이트 복구** — MyHub 데이터와 백업은 유지됩니다. 먼저 AI Hub와 연결된 앱을 닫으세요.
- **앱 제거** — 앱을 제거했습니다. 데이터는 MyHub에 남아 있습니다.

출시 대상은 Windows 11 x64입니다. Windows 10, Windows ARM, macOS, Linux 등은 미검증으로 호환성을 보장하지 않습니다. 기술지원은 Windows 11 x64에 한해 제공할 예정입니다.

## 릴리스 노트 · 0.2.4

8개 언어 UI, 로컬 검토, Windows 설치기 시험판을 제공합니다.

출시 대상은 Windows 11 x64입니다. Windows 10, Windows ARM, macOS, Linux 등은 미검증으로 호환성을 보장하지 않습니다. 기술지원은 Windows 11 x64에 한해 제공할 예정입니다.

[설치본 오프라인 복구 안내(영어)](../SUPPORT.md#windows-offline-recovery)

[Community / Pro](EDITIONS.md) · [CLI](../OPERATIONS.md)
