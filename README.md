# Smart Camera Rotation

A camera mod for **Escape from Duckov**. Click to align. Hold to track. Release to aim freely.

**[Subscribe on the Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3867985428)** · [简体中文](#简体中文) · [한국어](#한국어)

Click the mouse wheel on any spot and the camera turns until that spot is level with your duck, to the left or to the right. No dragging, no overshooting.

![Clicking the wheel turns the camera until the clicked spot is level](HorizontalCameraRotation/publish/images/1-align.gif)

| Input | What happens |
| --- | --- |
| Click the wheel | The camera turns in 0.2 seconds so that the spot you clicked is level with you. |
| Hold the wheel | The camera stays locked on that spot while you move. It follows the spot, not enemies and not your mouse. |
| Release the wheel | Tracking stops and you aim freely again. |
| Left Ctrl + W | Back to the default view at once. |

![Holding the wheel keeps the spot level while you run](HorizontalCameraRotation/publish/images/2-track.gif)

## Settings

The mod works on its own. With [ModSetting](https://steamcommunity.com/sharedfiles/filedetails/?id=3595729494) you can change the keys, the rotation time, tracking and the advanced values in the game's settings. The menu is in English, Simplified Chinese, Korean and Japanese.

Do not use it together with another camera rotation mod. Made and played on a 21:9 screen, not tested in co-op.

## Build

Needs Windows and the game. Run in PowerShell from `HorizontalCameraRotation`:

```powershell
.\Build.ps1          # build the DLL
.\Build.ps1 -Local   # build a test copy and install it in the game as "Smart Camera Rotation (local)"
```

| Path | Content |
| --- | --- |
| `ModBehaviour.cs` | Aligning, tracking and resetting the camera |
| `CameraOptions.cs` | Saved settings |
| `SettingsMenu.cs` | Optional ModSetting menu |
| `publish/` | Workshop page, images, translations and upload tool |

[Development notes (Korean)](HorizontalCameraRotation/README.md)

## 简体中文

用鼠标滚轮点击任意位置，镜头就会旋转，直到该位置与你的鸭子处于同一水平线（左侧或右侧）。不用拖动，也不会转过头。

| 操作 | 效果 |
| --- | --- |
| 点击滚轮 | 镜头在 0.2 秒内旋转，让点击的位置与你保持水平。 |
| 按住滚轮 | 移动时镜头始终锁定该位置。追踪的是固定地点，不是敌人，也不是鼠标。 |
| 松开滚轮 | 停止追踪，恢复自由瞄准。 |
| 左 Ctrl + W | 立即恢复默认视角。 |

本 Mod 可以单独使用。如果同时启用 [ModSetting](https://steamcommunity.com/sharedfiles/filedetails/?id=3595729494)，就能在游戏设置中调整按键和所有选项。请勿与其他镜头旋转 Mod 同时使用。

**[在 Steam 创意工坊订阅](https://steamcommunity.com/sharedfiles/filedetails/?id=3867985428)**

## 한국어

원하는 지점을 마우스 휠로 클릭하면 그 지점이 내 오리의 왼쪽이나 오른쪽에 수평으로 놓일 때까지 카메라가 돌아갑니다. 드래그할 필요도, 너무 많이 돌아갈 일도 없습니다.

| 입력 | 동작 |
| --- | --- |
| 휠 클릭 | 클릭한 지점이 나와 수평이 되도록 0.2초 동안 카메라가 회전합니다. |
| 휠 누르고 있기 | 이동해도 카메라가 그 지점에 고정됩니다. 적이나 마우스가 아니라 처음 찍은 지점을 따라갑니다. |
| 휠 놓기 | 추적이 끝나고 다시 자유롭게 조준합니다. |
| 왼쪽 Ctrl + W | 즉시 기본 시점으로 돌아갑니다. |

이 모드만으로 작동합니다. [ModSetting](https://steamcommunity.com/sharedfiles/filedetails/?id=3595729494)을 함께 쓰면 게임 설정에서 키와 모든 항목을 바꿀 수 있습니다. 다른 카메라 회전 모드와 함께 쓰지 마세요.

**[Steam 창작마당에서 구독](https://steamcommunity.com/sharedfiles/filedetails/?id=3867985428)**

## Credits and license

Inspired by [Camera Rotation Control](https://steamcommunity.com/sharedfiles/filedetails/?id=3591182470) by Leonon, where you turn the camera by dragging.

The code is under the [MIT license](LICENSE). The game footage in `publish/images` belongs to the makers of the game and is not covered by it.
