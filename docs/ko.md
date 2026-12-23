# AI Hub Community · 한국어

[**AI에게 설치 맡기기**](https://aihub.centurymin.com/ko/#agent-install)

> https://aihub.centurymin.com/ai-install.md 안내에 따라 이 PC에 AI Hub Community를 설치해 줘. 다운로드 파일을 검증하고 기존 데이터와 설정은 유지해. 프로젝트 선택을 도와주고 지금 쓰는 클라이언트에 연결한 뒤 로컬 MCP 인수인계 응답까지 확인해 줘.

[**Windows용 다운로드 · 0.3.1**](https://github.com/Code0x54/aihub-community/releases/download/v0.3.1/AIHub-Community.exe) · [**소스로 시작하기**](../QUICKSTART.ko.md)

**0.3.1** · 시작 메뉴에서 AI Hub를 여세요. 제거하려면 Windows 설정 → 앱 → 설치된 앱 → AI Hub Community → 제거를 선택하세요. 직접 삭제를 선택하지 않으면 MyHub 데이터는 PC에 남습니다.

Windows 0.2.7부터 전용 창이 열립니다. ×를 누르면 종료됩니다. 업데이트 알림에서 바로 설치하고 다시 시작하거나 나중에 적용할 수 있습니다.

**[원격 보관함 열기 ↗](https://aihub.centurymin.com/billing/cloud)** · PC를 꺼도 휴대폰에서 마지막 인수인계를 읽을 수 있습니다. 무료 1개, Pro 10개 프로젝트를 지원합니다.

Windows 앱의 웹·모바일 연결에서 공유할 기록·결정·다음 작업을 선택하세요. 내용을 확인한 뒤 Google로 로그인하고 일회용 코드를 앱에 입력해 전송하세요. 휴대폰에서 같은 계정으로 보관함을 열면 됩니다.

0.2.3·0.2.4 사용자는 AI Hub 종료 후 기존 폴더에 한 번만 업데이트하세요. 0.2.5부터 Windows 앱 실행 시 하루 한 번 GitHub에서 서명된 업데이트를 확인합니다. 앱에서 ‘Pro 열기 · 업그레이드’를 누르고 창을 열어 두세요. 결제가 확인되면 Pro가 자동으로 열립니다.

SHA256SUMS는 별도 EXE 전용입니다. 소스 ZIP은 압축 파일과 함께 제공되는 별도 체크섬으로 확인하세요.

[English](en.md) · [한국어](ko.md) · [日本語](ja.md) · [简体中文](zh-CN.md) · [Deutsch](de.md) · [Français](fr.md) · [Español](es.md) · [Português do Brasil](pt-BR.md)

## 다운로드와 시스템 요구사항

출시 대상은 Windows 11 x64입니다. Windows 10, Windows ARM, macOS, Linux 등은 미검증으로 호환성을 보장하지 않습니다. 기술지원은 Windows 11 x64에 한해 제공할 예정입니다.

### Windows용 다운로드

`AIHub-Community.exe` · [EXE SHA-256](../SHA256SUMS) · ≥ 1 GiB · .NET Framework 4.8 · Edge / Chrome

서명되지 않은 시험판입니다. 설치 전 체크섬을 확인하세요.

## 설치

처음 설치할 때 NuGet과 PyPI에서 Python과 필수 패키지를 받기 위해 인터넷이 필요합니다. 설치 후에는 계정 없이 오프라인으로 쓸 수 있습니다. 개인용 로컬 폴더를 선택하세요. 관리자 권한은 필요 없으며 바로가기는 선택 사항입니다.

**설치** → **AI Hub 열기** → 새 프로젝트 → 첫 기록 → AI 연결

설치 옵션 · 찾아보기 / 바탕 화면 바로가기 · 안내 건너뛰기 · 시작 안내

![설치](images/setup-ko.png)

## 5분 예제

**예시 프로젝트 열기** → **검토함** → **승인** / **거절**

제안을 읽고 사유를 입력해 확정한 뒤 홈에서 결정을 확인하세요. 계정은 필요 없습니다.

![예시 · 출시 준비](images/home-ko.png)

## AI 연결 · MCP

사용할 AI 앱은 별도로 설치하세요. 프로젝트 전용 프로필을 열고 인수인계를 요청하세요. 이 프로젝트만 읽는 전용 설정을 만듭니다. 기존 AI 앱의 기본 설정은 그대로 유지됩니다.

**AI 연결** → **연결 준비** → **Codex 열기** / **Claude Code 열기** → 질문 복사 → 다시 진단

기존 CLI의 로그인과 설정을 사용할 수 있습니다. 기본 설정 파일은 변경하지 않습니다.

**웹·모바일 연결** · 설치만으로 ChatGPT에 연결되지는 않습니다. 아래에서 공유할 기록을 보낸 뒤, 지원하는 앱에서 이 MCP 주소를 추가하고 OAuth로 로그인하세요. https://mcp.centurymin.com/mcp

로컬 서버 진단과 AI 앱 로그인은 별개입니다. 실제 앱 사용 시 데이터가 모델 제공자에게 전달되거나 요금이 발생할 수 있습니다.

## 백업과 복구

**백업 및 복구** → **지금 백업** → **새 사본으로 복구**

모든 기록과 결정, 검토 이력을 한 번에 저장합니다. 복구하면 새 사본이 만들어지고 원본은 유지됩니다. 복구한 사본이 선택됐는지 확인하고 그 프로필로 AI 세션을 다시 여세요. 다른 드라이브에도 백업을 안전하게 보관하세요.

`MyHub/data` · `MyHub/recovered-*` · `MyHub/connections`

## 개인정보

데이터는 MyHub에 저장되며 사용 통계는 전송하지 않습니다. AI 앱과 공유할 내용을 확인하세요. 로컬 서버 진단과 AI 앱 로그인은 별개입니다. 실제 앱 사용 시 데이터가 모델 제공자에게 전달되거나 요금이 발생할 수 있습니다.

## 자주 묻는 질문과 문제 해결

오프라인에서도 쓸 수 있나요? 네. 설치가 실패하면 세션을 모두 닫고 쓰기 권한을 확인한 뒤 같은 경로에서 재시도하세요. 업데이트 전에 백업하세요.

- **설치 또는 복구** — 폴더 쓰기 권한과 여유 공간을 확인하고 다시 시도하세요. MyHub는 보존하세요.
- **중단된 업데이트 복구** — MyHub 데이터와 백업은 유지됩니다. 먼저 AI Hub와 연결된 앱을 닫으세요.
- **앱 제거** — AI Hub 창은 자동으로 닫힙니다. 기록과 백업, MCP 설정은 MyHub에 보관합니다. 구독은 별도로 해지해야 합니다.

출시 대상은 Windows 11 x64입니다. Windows 10, Windows ARM, macOS, Linux 등은 미검증으로 호환성을 보장하지 않습니다. 기술지원은 Windows 11 x64에 한해 제공할 예정입니다.

## 릴리스 노트 · 0.2.5

8개 언어 UI, 로컬 검토, Windows 설치기 시험판을 제공합니다.

출시 대상은 Windows 11 x64입니다. Windows 10, Windows ARM, macOS, Linux 등은 미검증으로 호환성을 보장하지 않습니다. 기술지원은 Windows 11 x64에 한해 제공할 예정입니다.

[설치본 오프라인 복구 안내(영어)](../SUPPORT.md#windows-offline-recovery)

[Community / Pro](EDITIONS.md) · [CLI](../OPERATIONS.md)


### 원격 보관함 열기 · 0.2.6

직접 보낼 때만 프로젝트 ID와 버전, 선택한 내용이 전송됩니다. 서버에서 복호화할 수 있습니다. 30일 뒤 열람이 만료되며 30분마다 만료된 사본을 정리합니다. 연결한 AI는 승인 후 최대 7일 동안 새로 보낸 사본도 읽을 수 있습니다. 보관함에서 권한을 회수하거나 사본을 삭제해도 PC 원본은 유지됩니다. 비밀정보는 제외하세요.

MCP (OAuth) · https://mcp.centurymin.com/mcp · handoff / search
