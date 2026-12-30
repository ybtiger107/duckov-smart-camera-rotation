using System;
using System.Collections.Generic;
using System.Reflection;
using Duckov.Modding;
using SodaCraft.Localizations;
using UnityEngine;

namespace HorizontalCameraRotation
{
    // Only use the active mod's public API. Never load or reference ModSetting.dll directly.
    internal sealed class SettingsMenu
    {
        readonly ModInfo owner;
        readonly CameraOptions options;
        readonly Action changed;
        readonly List<Action> restore = new List<Action>();
        Duckov.Modding.ModBehaviour provider;
        Type api;
        bool connected;

        public SettingsMenu(ModInfo owner, CameraOptions options, Action changed)
        {
            this.owner = owner;
            this.options = options;
            this.changed = changed;
        }

        public void Connect()
        {
            connected = true;
            ModManager.OnModStatusChanged += Refresh;
            Refresh();
        }

        public void Disconnect()
        {
            connected = false;
            ModManager.OnModStatusChanged -= Refresh;
            // Queue removal after any registrations waiting for the main menu.
            if (provider)
            {
                try { Call("RemoveMod", owner, null); }
                catch (Exception e) { Warn(e); }
            }
            provider = null;
            restore.Clear();
        }

        void Refresh()
        {
            try
            {
                Duckov.Modding.ModBehaviour current;
                if (!ModManager.IsModActive(new ModInfo { name = "ModSetting" }, out current)) current = null;
                if (ReferenceEquals(current, provider)) return;
                provider = current;
                restore.Clear();
                if (!provider) return;
                api = provider.GetType();
                Register();
                Debug.Log("[Smart Camera Rotation] ModSetting connected");
            }
            catch (Exception e) { Warn(e); }
        }

        static void Warn(Exception e)
        {
            Debug.LogWarning("[Smart Camera Rotation] ModSetting: " + e.GetBaseException().Message);
        }

        void Call(string method, params object[] args)
        {
            api.InvokeMember(method, BindingFlags.Public | BindingFlags.Static | BindingFlags.InvokeMethod,
                null, null, args);
        }

        Action<T> Bind<T>(string key, Action<T> set, T defaultValue)
        {
            var source = provider;
            restore.Add(delegate
            {
                set(defaultValue);
                try
                {
                    api.GetMethod("SetValue").MakeGenericMethod(typeof(T))
                        .Invoke(null, new object[] { owner, key, defaultValue, null });
                }
                catch (Exception e) { Warn(e); }
            });
            return delegate(T value)
            {
                if (!connected || !source || source != provider) return;
                set(value);
                changed();
            };
        }

        void Key(string key, string label, KeyCode value, KeyCode fallback, Action<KeyCode> set,
                 bool allowClear = false)
        {
            // ModSetting's clear button assigns this per-row value, independently of Restore All.
            Call("AddKeybindingWithDefault", owner, key, label, value,
                allowClear ? KeyCode.None : fallback, Bind(key, set, fallback));
        }

        void Slider(string key, string label, float value, float min, float max, int decimals,
                    float fallback, Action<float> set)
        {
            Call("AddSlider", owner, key, label, value, new Vector2(min, max),
                Bind(key, set, fallback), decimals, 6);
        }

        static string Label(string en, string ko, string zh, string ja)
        {
            switch (LocalizationManager.CurrentLanguage)
            {
                case SystemLanguage.Korean: return ko;
                case SystemLanguage.Chinese:
                case SystemLanguage.ChineseSimplified: return zh;
                case SystemLanguage.Japanese: return ja;
                default: return en;
            }
        }

        void Register()
        {
            var defaults = new CameraOptions();
            Call("AddToggle", owner, "Enabled", Label("Enable camera controls", "카메라 조작 사용", "启用相机控制", "カメラ操作を有効化"),
                options.Enabled, Bind<bool>("Enabled", v => options.Enabled = v, defaults.Enabled));
            Key("Rotate", Label("Align / hold to track", "수평 정렬 및 추적 키", "水平对齐 / 按住追踪", "水平揃え / 長押しで追跡"),
                options.Rotate, defaults.Rotate, v => options.Rotate = v);
            Slider("RotationSeconds", Label("Rotation time (s)", "회전 시간 (초)", "旋转时间（秒）", "回転時間（秒）"),
                options.RotationSeconds, 0f, 1f, 2, defaults.RotationSeconds, v => options.RotationSeconds = v);
            Call("AddToggle", owner, "TrackWhileHeld", Label("Track point while held", "누르는 동안 지점 추적", "按住时追踪固定点", "長押し中に地点を追跡"),
                options.TrackWhileHeld, Bind<bool>("TrackWhileHeld", v => options.TrackWhileHeld = v, defaults.TrackWhileHeld));
            Key("ResetModifier", Label("Reset modifier", "시점 초기화 보조키", "视角重置组合键", "視点リセットの修飾キー"),
                options.ResetModifier, defaults.ResetModifier, v => options.ResetModifier = v, true);
            Key("Reset", Label("Reset camera", "시점 초기화 키", "重置视角", "視点リセット"),
                options.Reset, defaults.Reset, v => options.Reset = v);

            Slider("CenterRadius", Label("Center dead zone (px)", "중앙 무시 반경 (px)", "中心死区（像素）", "中央の無効範囲（px）"),
                options.CenterRadius, 0f, 150f, 0, defaults.CenterRadius, v => options.CenterRadius = v);
            Slider("MaxTrackingSpeed", Label("Tracking speed limit (°/s)", "최대 추적 속도 (°/초)", "最大追踪速度（°/秒）", "最大追跡速度（°/秒）"),
                options.MaxTrackingSpeed, 90f, 1080f, 0, defaults.MaxTrackingSpeed, v => options.MaxTrackingSpeed = v);
            Slider("NearRadius", Label("Minimum distance", "최소 추적 거리", "最小追踪距离", "最小追跡距離"),
                options.NearRadius, 0.1f, 2f, 2, defaults.NearRadius, v => options.NearRadius = v);
            Key("Clockwise", Label("Rotate clockwise", "시계 방향 회전", "顺时针旋转", "時計回り"),
                options.Clockwise, defaults.Clockwise, v => options.Clockwise = v);
            Key("Counterclockwise", Label("Rotate counterclockwise", "반시계 방향 회전", "逆时针旋转", "反時計回り"),
                options.Counterclockwise, defaults.Counterclockwise, v => options.Counterclockwise = v);
            Slider("KeyStep", Label("Keyboard rotation step (°)", "키보드 회전 각도 (°)", "键盘旋转步长（°）", "キー回転量（°）"),
                options.KeyStep, 0.1f, 30f, 1, defaults.KeyStep, v => options.KeyStep = v);

            Call("AddButton", owner, "Restore", Label("Restore all defaults", "모든 설정 기본값 복원", "恢复全部默认设置", "すべて初期値に戻す"),
                Label("Reset", "복원", "重置", "リセット"), (Action)RestoreDefaults);
            if (api.GetMethod("AddGroup") != null)
                Call("AddGroup", owner, "Advanced", Label("Advanced", "고급 설정", "高级设置", "詳細設定"),
                    new List<string> { "CenterRadius", "MaxTrackingSpeed", "NearRadius", "Clockwise", "Counterclockwise", "KeyStep" },
                    1f, false, false);
        }

        void RestoreDefaults()
        {
            if (!connected || !provider) return;
            foreach (var reset in restore) reset();
            changed();
        }
    }
}
