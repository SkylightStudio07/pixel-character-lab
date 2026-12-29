using System;
using System.Collections.Generic;
using UnityEngine;

namespace PixelUI
{
    /// <summary>What the player can choose.</summary>
    public enum Choice { Hud, Dialogue, TextSpeed, Clock, Hints, Shake }

    /// <summary>What is chosen now. It takes effect at once and is kept for the next start. Your own settings screen can use this too.</summary>
    public static class PixelChoices
    {
        const int Count = 6;
        static PixelUIStyle style; static readonly int[] now = new int[Count]; static bool ready;
        /// <summary>Something was chosen, or the style was changed.</summary>
        public static event Action Changed;

        public static HudLayout Hud { get => (HudLayout)Get(Choice.Hud); set => Set(Choice.Hud, (int)value); }
        public static DialogueWindow Dialogue { get => (DialogueWindow)Get(Choice.Dialogue); set => Set(Choice.Dialogue, (int)value); }
        public static TextSpeed TextSpeed { get => (TextSpeed)Get(Choice.TextSpeed); set => Set(Choice.TextSpeed, (int)value); }
        public static bool Clock { get => Get(Choice.Clock) == 0; set => Set(Choice.Clock, value ? 0 : 1); }
        public static bool Hints { get => Get(Choice.Hints) == 0; set => Set(Choice.Hints, value ? 0 : 1); }
        public static bool Shake { get => Get(Choice.Shake) == 0; set => Set(Choice.Shake, value ? 0 : 1); }

        /// <summary>The style in use. Null: PixelUIStyle in a Resources folder of the project, and without that the one of this package.</summary>
        public static PixelUIStyle Style
        {
            get { if (!ready) Load(null); return style; }
            set { if (!ready || value != style) Load(value); }
        }

        static void Load(PixelUIStyle s)
        {
            style = s ? s : Resources.Load<PixelUIStyle>("PixelUIStyle"); if (!style) style = Resources.Load<PixelUIStyle>("PixelUI/Style"); if (!style) style = ScriptableObject.CreateInstance<PixelUIStyle>();
            ready = true;
            for (int i = 0; i < Count; i++)
            {
                var c = (Choice)i; int v = style.saveAs != "" ? PlayerPrefs.GetInt(Key(c), -1) : -1;
                now[i] = Array.IndexOf(Offered(c), v) >= 0 ? v : Default(c);
            }
            Changed?.Invoke();
        }
        static string Key(Choice c) => style.saveAs + "." + c;

        public static int Get(Choice c) { if (!ready) Load(null); return now[(int)c]; }
        /// <summary>Only what the style offers is taken.</summary>
        public static bool Set(Choice c, int value)
        {
            if (!ready) Load(null); if (Array.IndexOf(Offered(c), value) < 0) return false; if (now[(int)c] == value) return true;
            now[(int)c] = value; if (style.saveAs != "") PlayerPrefs.SetInt(Key(c), value);
            Changed?.Invoke(); return true;
        }
        /// <summary>Back to what the style says.</summary>
        public static void Reset()
        {
            if (!ready) Load(null);
            for (int i = 0; i < Count; i++) { now[i] = Default((Choice)i); if (style.saveAs != "") PlayerPrefs.DeleteKey(Key((Choice)i)); }
            Changed?.Invoke();
        }

        public static int Default(Choice c)
        {
            if (!ready) Load(null);
            switch (c) { case Choice.Hud: return (int)style.hud; case Choice.Dialogue: return (int)style.dialogue; case Choice.TextSpeed: return (int)style.textSpeed; default: var o = Switch(c); return o == Offer.AskOn || o == Offer.AlwaysOn ? 0 : 1; }
        }
        static Offer Switch(Choice c) => c == Choice.Clock ? style.clock : c == Choice.Hints ? style.hints : style.shake;

        /// <summary>The values the player may choose from, without doubles. The default always belongs to them. For a switch 0 is on and 1 is off.</summary>
        public static int[] Offered(Choice c)
        {
            if (!ready) Load(null); var l = new List<int>(); void Add(int v) { if (!l.Contains(v)) l.Add(v); }
            switch (c)
            {
                case Choice.Hud: if (style.huds != null) foreach (var v in style.huds) Add((int)v); break;
                case Choice.Dialogue: if (style.dialogues != null) foreach (var v in style.dialogues) Add((int)v); break;
                case Choice.TextSpeed: if (style.textSpeeds != null) foreach (var v in style.textSpeeds) Add((int)v); break;
                default: var o = Switch(c); if (o == Offer.AskOn || o == Offer.AskOff) { Add(0); Add(1); } break;
            }
            Add(Default(c)); return l.ToArray();
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Forget() { ready = false; style = null; Changed = null; }
    }
}
