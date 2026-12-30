using System;
using System.Globalization;
using System.IO;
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
        const float CenterRadius = 30f;
        const float RotationSeconds = 0.2f;
        const float NearRadius = 0.25f;
        const float MaxTrackingSpeed = 540f;
        const BindingFlags PrivateInstance = BindingFlags.NonPublic | BindingFlags.Instance;
        static readonly PropertyInfo AimMousePosition =
            typeof(InputManager).GetProperty("AimMousePosition", PrivateInstance);
        static readonly FieldInfo AimScreenPoint =
            typeof(InputManager).GetField("aimScreenPoint", PrivateInstance);
        static readonly FieldInfo MouseDelta =
            typeof(CharacterInputControl).GetField("mouseDelta", PrivateInstance);

        KeyCode rotate = KeyCode.Mouse2;
        KeyCode reset = KeyCode.W;
        KeyCode clockwise;
        KeyCode counterclockwise;
        float keyStep = 3f;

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
            LoadOptions();
            if (AimMousePosition == null || !AimMousePosition.CanWrite || AimScreenPoint == null ||
                MouseDelta == null || MouseDelta.FieldType != typeof(Vector2))
            {
                Debug.LogError("[HorizontalCameraRotation] Incompatible aim fields. Click rotation disabled.");
                rotate = KeyCode.None;
            }
            InputSystem.onAfterUpdate += FilterMouseMotion;
            RenderPipelineManager.beginCameraRendering += OnBeginRendering;
            Camera.onPreCull += UpdateAnchor;
            Debug.Log("[HorizontalCameraRotation] Ready");
        }

        void LoadOptions()
        {
            try
            {
                string folder = Path.GetDirectoryName(GetType().Assembly.Location);
                string[] settings = File.ReadAllLines(Path.Combine(folder, "Options.csv"))[1].Split(';');
                // Keep the original CSV layout. Click rotation needs no drag sensitivity.
                KeyCode button = ParseKey(settings[1]);
                float step = float.Parse(settings[2], CultureInfo.InvariantCulture);
                KeyCode right = ParseKey(settings[3]);
                KeyCode left = ParseKey(settings[4]);
                reset = ParseKey(settings[5]);
                rotate = button;
                keyStep = step;
                clockwise = right;
                counterclockwise = left;
            }
            catch (Exception error)
            {
                Debug.LogWarning("[HorizontalCameraRotation] Using default controls. " + error.Message);
            }
        }

        static KeyCode ParseKey(string value)
        {
            return (KeyCode)Enum.Parse(typeof(KeyCode), value.Trim(), true);
        }

        static bool CanControl()
        {
            return Application.isFocused && View.ActiveView == null && InputManager.InputActived;
        }

        // Discard physical motion before the game consumes it, only during a live lock.
        void FilterMouseMotion()
        {
            if (!rotatingCamera || InputState.currentUpdateType != InputUpdateType.Dynamic ||
                !Input.GetKey(rotate) || !CanControl() || rotatingCamera != GameCamera.Instance ||
                rotatingCamera.target != lockedCharacter) return;
            CharacterInputControl controls = CharacterInputControl.Instance;
            if (controls) MouseDelta.SetValue(controls, Vector2.zero);
        }

        void Update()
        {
            bool resetPressed = Input.GetKeyDown(reset) && Input.GetKey(KeyCode.LeftControl);
            bool pressed = rotate != KeyCode.None && Input.GetKeyDown(rotate);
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

            bool held = pressed || Input.GetKey(rotate);
            if (!held && initialTurnComplete)
            {
                StopRotation();
                return;
            }
            if (held)
            {
                Vector3 direction = anchor - lockedCharacter.transform.position;
                direction.y = 0f;
                // Inside the point, the bearing is undefined. Resume with the speed
                // limit even if the player crossed during the initial 0.2 seconds.
                if (direction.sqrMagnitude <= NearRadius * NearRadius)
                {
                    initialTurnComplete = true;
                    return;
                }
                Vector3 right = rig.renderCamera.transform.right;
                right.y = 0f;
                float error = Vector3.SignedAngle(alignLeft ? -right : right, direction, Vector3.up);
                if (initialTurnComplete)
                {
                    float limit = MaxTrackingSpeed * Time.unscaledDeltaTime;
                    rig.transform.eulerAngles += Vector3.up * Mathf.Clamp(error, -limit, limit);
                    return;
                }
                yawChange = appliedYaw + error;
            }

            // A quick release finishes only the original turn, with no further tracking.
            float progress = (Time.unscaledTime - rotationStart) / RotationSeconds;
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
            if ((aim - playerPixel).sqrMagnitude <= CenterRadius * CenterRadius) return false;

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
            int step = 0;
            if (clockwise != KeyCode.None && Input.GetKey(clockwise)) step++;
            if (counterclockwise != KeyCode.None && Input.GetKey(counterclockwise)) step--;
            if (step == 0 || !CanControl()) return;
            GameCamera rig = GameCamera.Instance;
            if (!rig) return;
            StopRotation();
            rig.transform.eulerAngles += Vector3.up * (step * keyStep);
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
            if (!input || (!Input.GetKey(rotate) && (input.AimScreenPoint - lastAim).sqrMagnitude > 0.01f))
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
            InputSystem.onAfterUpdate -= FilterMouseMotion;
            RenderPipelineManager.beginCameraRendering -= OnBeginRendering;
            Camera.onPreCull -= UpdateAnchor;
        }
    }
}
