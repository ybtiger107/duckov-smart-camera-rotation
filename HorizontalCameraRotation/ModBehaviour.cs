using System;
using System.Reflection;
using Duckov.UI;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using UnityEngine.Rendering;

namespace HorizontalCameraRotation
{
    [DefaultExecutionOrder(10000)]
    public sealed class ModBehaviour : Duckov.Modding.ModBehaviour
    {
        const BindingFlags PrivateInstance = BindingFlags.NonPublic | BindingFlags.Instance;
        static readonly PropertyInfo AimMousePosition =
            typeof(InputManager).GetProperty("AimMousePosition", PrivateInstance);
        static readonly FieldInfo AimScreenPoint =
            typeof(InputManager).GetField("aimScreenPoint", PrivateInstance);
        static readonly FieldInfo MouseDelta =
            typeof(CharacterInputControl).GetField("mouseDelta", PrivateInstance);

        CameraOptions options = new CameraOptions();
        SettingsMenu menu;
        bool aimSupported = true;
        bool dirty;
        float saveAfter;

        GameCamera rotatingCamera;
        CharacterMainControl lockedCharacter;
        bool alignLeft;
        bool initialTurnComplete;
        float appliedYaw;
        float yawChange;
        float rotationStart;

        GameCamera pendingCamera;
        Vector3 anchor;
        Vector2 lastAim;
        int lastRenderFrame = -1;

        protected override void OnAfterSetup()
        {
            options = CameraOptions.Load();
            if (AimMousePosition == null || !AimMousePosition.CanWrite || AimScreenPoint == null ||
                MouseDelta == null || MouseDelta.FieldType != typeof(Vector2))
            {
                Debug.LogError("[Smart Camera Rotation] Incompatible aim fields. Click rotation disabled.");
                aimSupported = false;
            }
            InputSystem.onAfterUpdate += FilterMouseMotion;
            RenderPipelineManager.beginCameraRendering += OnBeginRendering;
            Camera.onPreCull += UpdateAnchor;
            menu = new SettingsMenu(info, options, OptionsChanged);
            menu.Connect();
            Debug.Log("[Smart Camera Rotation] Ready");
        }

        void OptionsChanged()
        {
            StopRotation();
            options.Validate();
            dirty = true;
            saveAfter = Time.realtimeSinceStartup + 0.3f;
        }

        void SaveIfDirty()
        {
            if (!dirty) return;
            dirty = false;
            options.Save();
        }

        bool Tracking()
        {
            return options.TrackWhileHeld && Input.GetKey(options.Rotate);
        }

        static bool CanControl()
        {
            return Application.isFocused && View.ActiveView == null && InputManager.InputActived;
        }

        // Discard physical motion before the game consumes it, only during a live lock.
        void FilterMouseMotion()
        {
            if (!rotatingCamera || InputState.currentUpdateType != InputUpdateType.Dynamic ||
                !Tracking() || !CanControl() || rotatingCamera != GameCamera.Instance ||
                rotatingCamera.target != lockedCharacter) return;
            CharacterInputControl controls = CharacterInputControl.Instance;
            if (controls) MouseDelta.SetValue(controls, Vector2.zero);
        }

        void Update()
        {
            if (dirty && Time.realtimeSinceStartup >= saveAfter) SaveIfDirty();
            if (!options.Enabled) return;
            bool resetPressed = options.Reset != KeyCode.None && Input.GetKeyDown(options.Reset) &&
                (options.ResetModifier == KeyCode.None || Input.GetKey(options.ResetModifier));
            bool pressed = aimSupported && options.Rotate != KeyCode.None && Input.GetKeyDown(options.Rotate);
            if (!resetPressed && !pressed && !rotatingCamera) return;

            GameCamera rig = GameCamera.Instance;
            if (!CanControl() || !rig || !rig.target || !rig.renderCamera ||
                (!pressed && !resetPressed && (rig != rotatingCamera || rig.target != lockedCharacter)))
            {
                StopRotation();
                return;
            }
            if (resetPressed)
            {
                StopRotation();
                rig.transform.eulerAngles = Vector3.zero;
                return;
            }
            if (pressed)
            {
                StopRotation();
                if (!CaptureTarget(rig)) return;
                rotatingCamera = rig;
                lockedCharacter = rig.target;
                rotationStart = Time.unscaledTime;
                initialTurnComplete = false;
                appliedYaw = 0f;
                yawChange = 0f;
            }

            bool held = Tracking();
            if (!held && initialTurnComplete)
            {
                StopRotation();
                return;
            }
            if (pressed || held)
            {
                Vector3 direction = anchor - lockedCharacter.transform.position;
                direction.y = 0f;
                // Inside the point, the bearing is undefined. Resume with the speed
                // limit even if the player crossed during the initial turn.
                if (direction.sqrMagnitude <= options.NearRadius * options.NearRadius)
                {
                    if (!held) StopRotation();
                    initialTurnComplete = true;
                    return;
                }
                Vector3 right = rig.renderCamera.transform.right;
                right.y = 0f;
                float error = Vector3.SignedAngle(alignLeft ? -right : right, direction, Vector3.up);
                if (initialTurnComplete)
                {
                    float limit = options.MaxTrackingSpeed * Time.unscaledDeltaTime;
                    rig.transform.eulerAngles += Vector3.up * Mathf.Clamp(error, -limit, limit);
                    return;
                }
                yawChange = appliedYaw + error;
            }

            // A quick release finishes only the original turn, with no further tracking.
            float progress = options.RotationSeconds <= 0f ? 1f :
                (Time.unscaledTime - rotationStart) / options.RotationSeconds;
            float yaw = progress >= 1f ? yawChange : Mathf.SmoothStep(0f, yawChange, progress);
            rig.transform.eulerAngles += Vector3.up * (yaw - appliedYaw);
            appliedYaw = yaw;
            initialTurnComplete = progress >= 1f;
            if (!held && initialTurnComplete) rotatingCamera = null;
        }

        bool CaptureTarget(GameCamera rig)
        {
            InputManager input = LevelManager.Instance.InputManager;
            if (!input || Mouse.current == null) return false;
            Camera camera = rig.renderCamera;
            Vector2 aim = input.AimScreenPoint;
            if (!camera.pixelRect.Contains(aim)) return false;

            // Use the same horizontal plane as Duckov's mouse aiming and camera tracking.
            Vector3 player = rig.target.transform.position + Vector3.up * 0.5f;
            Vector2 playerPixel = camera.WorldToScreenPoint(player);
            if ((aim - playerPixel).sqrMagnitude <= options.CenterRadius * options.CenterRadius) return false;

            Ray ray = camera.ScreenPointToRay(aim);
            float distance;
            if (!new Plane(Vector3.up, player).Raycast(ray, out distance)) return false;
            anchor = ray.GetPoint(distance);
            alignLeft = aim.x < camera.pixelRect.center.x;
            pendingCamera = rig;
            lastAim = aim;
            return true;
        }

        void StopRotation()
        {
            rotatingCamera = null;
            pendingCamera = null;
            lockedCharacter = null;
        }

        void FixedUpdate()
        {
            if (!options.Enabled) return;
            int step = 0;
            if (options.Clockwise != KeyCode.None && Input.GetKey(options.Clockwise)) step++;
            if (options.Counterclockwise != KeyCode.None && Input.GetKey(options.Counterclockwise)) step--;
            if (step == 0 || !CanControl()) return;
            GameCamera rig = GameCamera.Instance;
            if (!rig) return;
            StopRotation();
            rig.transform.eulerAngles += Vector3.up * (step * options.KeyStep);
        }

        void OnBeginRendering(ScriptableRenderContext context, Camera camera)
        {
            UpdateAnchor(camera);
        }

        // Keep the clicked map coordinates on the current character's aim plane.
        void UpdateAnchor(Camera camera)
        {
            if (!pendingCamera || camera != pendingCamera.renderCamera ||
                lastRenderFrame == Time.frameCount) return;
            lastRenderFrame = Time.frameCount;
            if (!CanControl() || pendingCamera != GameCamera.Instance || Mouse.current == null ||
                !lockedCharacter || pendingCamera.target != lockedCharacter)
            {
                StopRotation();
                return;
            }

            InputManager input = LevelManager.Instance.InputManager;
            if (!input || (!Tracking() && (input.AimScreenPoint - lastAim).sqrMagnitude > 0.01f))
            {
                pendingCamera = null;
                return;
            }

            Vector3 point = anchor;
            point.y = lockedCharacter.transform.position.y + 0.5f;
            Vector3 pixel = camera.WorldToScreenPoint(point);
            if (pixel.z <= 0f) return;
            Rect bounds = camera.pixelRect;
            lastAim = new Vector2(Mathf.Clamp(pixel.x, bounds.xMin, bounds.xMax - 1f),
                                  Mathf.Clamp(pixel.y, bounds.yMin, bounds.yMax - 1f));
            AimMousePosition.SetValue(input, lastAim, null);
            AimScreenPoint.SetValue(input, lastAim);
            input.SetMousePosition(lastAim);
            Mouse.current.WarpCursorPosition(lastAim);
            if (!rotatingCamera) StopRotation();
        }

        protected override void OnBeforeDeactivate()
        {
            Detach();
        }

        void OnDestroy()
        {
            Detach();
        }

        void Detach()
        {
            StopRotation();
            if (menu != null) menu.Disconnect();
            menu = null;
            SaveIfDirty();
            InputSystem.onAfterUpdate -= FilterMouseMotion;
            RenderPipelineManager.beginCameraRendering -= OnBeginRendering;
            Camera.onPreCull -= UpdateAnchor;
        }
    }
}
