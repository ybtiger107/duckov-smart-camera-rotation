# Smart Camera Rotation

## 현재 버전 1.4.0

1.3.0의 동작은 사용자가 확인했다. 1.4.0은 ModSetting을 켠 상태의 플레이 영상에서 정렬과 추적을 확인했다. 재시작 후 설정 유지와 ModSetting을 끈 상태는 확인하지 않고 출시하기로 했다(2027-01-02 사용자 결정). 2027-01-02에 [Steam 창작마당](https://steamcommunity.com/sharedfiles/filedetails/?id=3867985428)에 공개했다.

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

설정은 모든 세이브 슬롯이 공유한다. 처음 실행할 때 `%USERPROFILE%\AppData\LocalLow\TeamSoda\Duckov\SmartCameraRotation.json`을 기본값으로 만든다. ModSetting 없이도 이 파일을 사용한다. 직접 편집할 때는 게임을 종료하고 키 이름에 Unity KeyCode(예: Mouse2, LeftControl, W, None)를 사용한다.

## 빌드와 설치

PowerShell에서 `.\Build.ps1`을 실행한다. 기본 Steam 경로가 다르면 `-Managed`에 게임의 `Duckov_Data\Managed` 경로를 지정한다. 게임에 포함된 Newtonsoft.Json의 netstandard 2.0 참조와 게임의 2.1 버전 차이로 CS1701 경고가 나올 수 있다.

업데이트를 시험할 때는 게임을 끄고 `.\Build.ps1 -Local`을 실행한다. 게임 모드 목록에 **Smart Camera Rotation (local)**로 설치되며 내부 이름이 `HorizontalCameraRotationLocal`이라 창작마당판과 구분된다. 두 판을 동시에 켜지 않는다. 설정 파일은 두 판이 함께 사용한다.

창작마당판의 내부 이름은 `HorizontalCameraRotation`이다. 다른 카메라 회전 모드와 동시에 켜지 않는다.

## 창작마당 출시

`publish/`에 페이지, 이미지, 번역, 업로드 도구가 있다. 업로드는 사용자가 직접 실행한다.

- `python publish\publish.py preview --open`: 검사하고 모든 언어의 페이지를 로컬에 그린다.
- `python publish\publish.py release --dry-run`: Steam에 연결하지 않고 검사와 단계만 확인한다.
- `python publish\publish.py release`: 비공개 항목을 만들고 모드, 썸네일, 이미지, 11개 언어 페이지를 올린다. 공개 전환은 창작마당 페이지에서 직접 한다.
- 설명 문구는 `publish/i18n/template.txt`와 언어별 파일에서 고친다. 설명 이미지는 항목의 갤러리에 올린 Steam 주소를 사용하며 각각 1MB 미만이어야 한다.
- GIF는 2027-01-01 플레이 영상으로 만들었다. 제작 코드는 `publish/images/source`에 있다.

## 출시 전 확인

1. 미확인: 재시작 후 설정 유지, ModSetting을 끈 상태, 21:9 외의 화면, 협동 플레이.
2. [Leonon의 CameraRotationControl](https://steamcommunity.com/sharedfiles/filedetails/?id=3591182470)은 아이디어 출처로 표기한다. 비교 결과 회전·추적·설정 코드는 새로 작성했고, 그대로 가져온 `Options.csv`와 읽기 코드는 출시 전에 삭제했다(2027-01-01 사용자 결정).

## 라이선스

코드는 [MIT](../LICENSE)로 공개한다. `publish/images`에 담긴 게임 화면의 권리는 게임 제작사에 있으며 MIT에 포함되지 않는다.
