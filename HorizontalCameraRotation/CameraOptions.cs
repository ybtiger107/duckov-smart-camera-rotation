using System;
using System.Globalization;
using System.IO;
using Newtonsoft.Json;
using Newtonsoft.Json.Converters;
using UnityEngine;

namespace HorizontalCameraRotation
{
    internal sealed class CameraOptions
    {
        public bool Enabled = true;
        public KeyCode Rotate = KeyCode.Mouse2;
        public KeyCode ResetModifier = KeyCode.LeftControl;
        public KeyCode Reset = KeyCode.W;
        public float RotationSeconds = 0.2f;
        public bool TrackWhileHeld = true;
        public float CenterRadius = 30f;
        public float MaxTrackingSpeed = 540f;
        public float NearRadius = 0.25f;
        public KeyCode Clockwise = KeyCode.None;
        public KeyCode Counterclockwise = KeyCode.None;
        public float KeyStep = 3f;

        static string FilePath
        {
            get { return Path.Combine(Application.persistentDataPath, "SmartCameraRotation.json"); }
        }

        static float Limit(float value, float min, float max, float fallback)
        {
            return float.IsNaN(value) || float.IsInfinity(value) ? fallback : Mathf.Clamp(value, min, max);
        }

        public void Validate()
        {
            RotationSeconds = Limit(RotationSeconds, 0f, 1f, 0.2f);
            CenterRadius = Limit(CenterRadius, 0f, 150f, 30f);
            MaxTrackingSpeed = Limit(MaxTrackingSpeed, 90f, 1080f, 540f);
            NearRadius = Limit(NearRadius, 0.1f, 2f, 0.25f);
            KeyStep = Limit(KeyStep, 0.1f, 30f, 3f);
            if (!Enum.IsDefined(typeof(KeyCode), Rotate)) Rotate = KeyCode.Mouse2;
            if (!Enum.IsDefined(typeof(KeyCode), Reset)) Reset = KeyCode.W;
            if (!Enum.IsDefined(typeof(KeyCode), ResetModifier)) ResetModifier = KeyCode.LeftControl;
            if (!Enum.IsDefined(typeof(KeyCode), Clockwise)) Clockwise = KeyCode.None;
            if (!Enum.IsDefined(typeof(KeyCode), Counterclockwise)) Counterclockwise = KeyCode.None;
        }

        static KeyCode ParseKey(string value)
        {
            return (KeyCode)Enum.Parse(typeof(KeyCode), value.Trim(), true);
        }

        public static CameraOptions Load()
        {
            try
            {
                if (File.Exists(FilePath))
                {
                    var saved = JsonConvert.DeserializeObject<CameraOptions>(File.ReadAllText(FilePath));
                    if (saved == null) throw new InvalidDataException("Empty settings");
                    saved.Validate();
                    return saved;
                }

                var options = new CameraOptions();
                string folder = Path.GetDirectoryName(typeof(CameraOptions).Assembly.Location);
                string csv = Path.Combine(folder, "Options.csv");
                if (File.Exists(csv))
                {
                    string[] row = File.ReadAllLines(csv)[1].Split(';');
                    options.Rotate = ParseKey(row[1]);
                    options.KeyStep = float.Parse(row[2], CultureInfo.InvariantCulture);
                    options.Clockwise = ParseKey(row[3]);
                    options.Counterclockwise = ParseKey(row[4]);
                    options.Reset = ParseKey(row[5]);
                    options.Validate();
                }
                options.Save();
                return options;
            }
            catch (Exception error)
            {
                Debug.LogWarning("[Smart Camera Rotation] Using defaults. " + error.Message);
                return new CameraOptions();
            }
        }

        public void Save()
        {
            try
            {
                string path = FilePath;
                string temp = path + ".tmp";
                File.WriteAllText(temp, JsonConvert.SerializeObject(this, Formatting.Indented, new StringEnumConverter()));
                if (File.Exists(path)) File.Replace(temp, path, path + ".bak");
                else File.Move(temp, path);
            }
            catch (Exception error)
            {
                Debug.LogWarning("[Smart Camera Rotation] Settings not saved. " + error.Message);
            }
        }
    }
}
