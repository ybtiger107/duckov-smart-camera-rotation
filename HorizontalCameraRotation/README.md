# Smart Camera Rotation

## 현재 버전 1.4.0

게임에 설치했다. 1.3.0의 동작은 사용자가 확인했다. 1.4.0의 설정 연동은 모의 테스트를 통과했고 게임 화면에서의 확인이 남았다. 창작마당에는 아직 게시하지 않았다.

| 조작 | 동작 |
| --- | --- |
| 휠 클릭 | 클릭한 지점이 캐릭터와 수평이 되도록 0.2초 동안 회전한다. 짧게 눌러도 정렬을 마친다. |
| 휠 누름 유지 | 처음 찍은 월드 좌표를 고정하고 캐릭터가 이동해도 수평을 유지한다. 적이나 이후 마우스 이동을 추적하지 않는다. |
| 휠 놓기 | 추적을 종료한다. |
| 왼쪽 Ctrl + W | 기본 시점으로 즉시 초기화한다. |

## 설정

[ModSetting](https://steamcommunity.com/sharedfiles/filedetails/?id=3595729494)을 활성화하면 게임 설정의 Mod설정 탭에 Smart Camera Rotation이 표시된다. 메뉴를 등록할 때 게임 언어에 따라 한국어, 영어, 중국어 간체, 일본어 중 하나를 사용한다. 다른 언어는 영어로 표시한다.

- 수평 정렬 키, 초기화 보조키와 초기화 키를 따로 지정한다. 보조키를 지우면 단일 키로 초기화하므로 먼저 W를 이동에 쓰지 않는 다른 키로 바꾼다.
- 회전 시간은 0~1초 사이에서 0.01초 단위로 설정한다. 0초는 즉시 정렬이다. 추적을 끄면 키를 길게 눌러도 한 번만 정렬한다.
- 고급 설정에서 중앙 무시 반경(기본 30px), 최대 추적 속도(540°/초), 최소 거리(0.25), 시계·반시계 방향 키와 회전 각도(3°)를 조절한다.
- 모든 설정 기본값 복원 버튼은 초기화 조합키를 포함해 위 기본값으로 되돌린다.

설정은 모든 세이브 슬롯이 공유한다. 처음 실행할 때만 기존 `Options.csv`를 읽어 `%USERPROFILE%\AppData\LocalLow\TeamSoda\Duckov\SmartCameraRotation.json`을 만든다. ModSetting 없이도 이 파일을 사용한다. 직접 편집할 때는 게임을 종료하고 키 이름에 Unity KeyCode(예: Mouse2, LeftControl, W, None)를 사용한다.

## 빌드와 설치

PowerShell에서 `.\Build.ps1`을 실행한다. 기본 Steam 경로가 다르면 `-Managed`에 게임의 `Duckov_Data\Managed` 경로를 지정한다. 게임에 포함된 Newtonsoft.Json의 netstandard 2.0 참조와 게임의 2.1 버전 차이로 CS1701 경고가 나올 수 있다.

기존 활성화 상태를 유지하기 위해 내부 이름은 `HorizontalCameraRotation`을 사용한다. 게임을 종료하고 `Duckov_Data\Mods\HorizontalCameraRotation`에 DLL과 `info.ini`를 복사한다. 기존 `Options.csv`가 있으면 덮어쓰지 않는다. CameraRotationControl은 동시에 켜지 않는다.

## 창작마당 출시 초안

- **Click to align. Hold to track. Release to aim freely.**
- 정사각형 검정 배경 중앙에 주황색 기본 조준선만 배치한다. 게임 원본 조준선과 사용 권한을 먼저 확인한다.
- Steam BBCode로 핵심 기능, 조작표, 설정, 호환성, 출처를 정리한다. 실제 플레이 약 12초로 클릭, 이동 중 추적, 해제, 초기화를 보여준다.
- 영어, 중국어 간체, 한국어, 일본어부터 준비한다. 이후 중국어 번체, 러시아어, 브라질 포르투갈어, 독일어, 프랑스어, 스페인어로 확대한다. 설정은 게임 언어를 따르고 미지원 언어는 영어로 표시한다.

## 출시 전 확인

1. 실제 게임에서 ModSetting 유무, 설정 이관, 재시작, 16:9·21:9·32:9 화면을 확인한다. 다른 회전 모드와의 충돌 여부도 점검한다.
2. [Leonon의 CameraRotationControl](https://steamcommunity.com/sharedfiles/filedetails/?id=3591182470) 출처를 명시하고 재사용 권한과 AI 사용 표시 요건을 확인한다. 게임 업로더가 공개로 설정할 수 있으므로 다국어 등록 방식과 공개 범위를 확인하고 게시 승인 후 업로드한다.
