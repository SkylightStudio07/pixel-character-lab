using System;
using UnityEngine;

namespace PixelUI
{
    /// <summary>What the menus share: a list of tags, one of them bright and pulled out.</summary>
    sealed class TagList
    {
        public const int Pitch = 24, Tall = 22; const int BlinkSteps = 5;
        static readonly Color32 Ink = Pen.Hex(0x2b2450), Pale = Pen.Hex(0xc9c2dc); static readonly int[] FromSide = { 60, 18, -3, 0 };
        public string[] items = new string[0]; public int selected, chosen = -1;
        public void Set(string[] items) { this.items = items ?? new string[0]; selected = 0; chosen = -1; }
        public bool Move(int down) { int before = selected; if (down != 0 && chosen < 0 && items.Length > 0) selected = (selected + Math.Sign(down) + items.Length) % items.Length; return selected != before; }
        public bool Press() { if (chosen >= 0 || items.Length == 0) return false; chosen = 0; return true; }
        /// <summary>True when the picked tag has finished blinking.</summary>
        public bool Step() { if (chosen < 0 || ++chosen < BlinkSteps) return false; chosen = -1; return true; }
        public void Draw(Pen pen, string who, int x, int y, int w, int age)
        {
            foreach (var s in items) w = Math.Max(w, pen.Width(Face.Small, s) + 34);
            for (int i = 0; i < items.Length; i++)
            {
                int t = age - i; if (t < 0) continue; bool on = i == selected && (chosen < 0 || chosen % 2 == 0); int X = x + FromSide[Math.Min(3, t)] - (i == selected ? 7 : 0), Y = y + i * Pitch;
                pen.Put(Sheet.Get(on ? "button_on" : "button_off"), X, Y, w, Tall); pen.Put(Sheet.Get(on ? "hole_" + who : "hole_off"), X + 7, Y + 8); pen.Text(Face.Small, X + 22, Y + 5, items[i], on ? Ink : Pale);
            }
        }
        static readonly int[] Stick = { -6, -2, 1, 0 };
        public static void Label(Pen pen, string part, int x, int y, string s, int age = 99) { if (age < 0) return; y += Stick[Math.Min(3, age)]; pen.Put(Sheet.Get(part), x, y, pen.Width(Face.Bold, s) + 18, 16); pen.Text(Face.Bold, x + 9, y + 2, s, Pen.Hex(0xf6f7ff)); }
        public static string Time(double seconds) { long cs = (long)Math.Floor(Math.Max(0, seconds) * 100 + 1e-6); return $"{cs / 6000}:{cs / 100 % 60:00}.{cs % 100:00}"; }
    }

    /// <summary>
    /// The title (a big parcel tag with the name of the game) and the pause. Chose tells which line was picked. The menu stays open until you close it,
    /// so that the settings or the leaderboard can lie on top and give it back.
    /// </summary>
    public sealed class PixelMenu
    {
        static readonly double[] In = { 1, .72, .45, .22, .06, -.012, 0 };
        readonly PixelScreen ui; readonly Pen pen; readonly TagList list = new TagList(); bool dirty = true, shown; int W, H, age; string name, below; Sprite logo;
        internal PixelMenu(PixelScreen ui, Pen pen) { this.ui = ui; this.pen = pen; }

        public bool IsOpen { get; private set; }
        public bool IsTitle { get; private set; }
        /// <summary>The line that was picked, counted from 0.</summary>
        public event Action<int> Chose;
        /// <summary>The key the title shows for yes, a letter or digit. Empty: no line about keys.</summary>
        public string YesKey = "Z";

        /// <summary>The title. logo: a picture of the name, at most about 340 x 40 dots. Without one the name is written, in larger dots than the game has; the two characters of this package have theirs.</summary>
        public void OpenTitle(string name, string below, string[] items, Sprite logo = null) { Open(name, items, true); this.below = below ?? ""; this.logo = logo; }
        /// <summary>The pause, over the game. Stop the game yourself (Time.timeScale = 0). The first line should go on with the game: the key that goes back picks it.</summary>
        public void OpenPause(string heading, params string[] items) => Open(heading, items, false);
        void Open(string name, string[] items, bool title) { this.name = name ?? ""; list.Set(items); IsTitle = title; IsOpen = true; age = 0; ui.Touch(); ui.Hear(PixelSound.Slide); }
        public void Close() { if (!IsOpen) return; IsOpen = IsTitle = false; ui.Touch(); }

        public void Move(int down) { if (!IsOpen) return; if (list.Move(down)) ui.Hear(PixelSound.Move); dirty = true; }
        public void Press() { if (!IsOpen) return; if (list.Press()) ui.Hear(PixelSound.Press); dirty = true; }
        internal void Back() { if (list.chosen >= 0) return; list.selected = 0; if (list.Press()) ui.Hear(PixelSound.Back); dirty = true; }
        internal void Touch() => dirty = true;
        internal void Step() { if (!IsOpen) return; age++; dirty = true; if (list.Step()) Chose?.Invoke(list.selected); }

        internal void Draw(int width, int height, bool show)
        {
            if (!dirty && W == width && H == height && shown == show) return; W = width; H = height; shown = show; dirty = false; pen.Begin(); if (!(IsOpen && show && IsTitle)) pen.Picture(null, 0, 0);
            if (IsOpen && show) { string p = ui.Hud.Person == PixelPerson.Captain ? "C" : "U"; if (IsTitle) Title(p); else { int y = H / 2 - list.items.Length * TagList.Pitch / 2 + 6, x = W / 2 - 75; TagList.Label(pen, "label_" + p, x + 14, y - 22, name, age - 1); list.Draw(pen, p, x, y, 150, age - 1); } }
            pen.End();
        }
        void Title(string p)
        {
            var own = logo ? null : Own(); int nameWidth = logo ? (int)logo.rect.width : own != null ? own.w : pen.Width(Face.Huge, name) + 3, w = Math.Max(300, nameWidth + 132), y = 46 + (H - 360) / 4; const int x = 26, h = 78;
            pen.ox = (int)(-(w + x) * In[Math.Min(6, age)]); pen.Put(Sheet.Get("titletag_" + p), x, y, w, h);
            if (own != null) pen.Put(own, x + 40, y + 14); else if (!logo) { pen.Text(Face.Huge, x + 42, y + 14, name, Pen.Hex(p == "C" ? 0xb5345a : 0x2aa9a5)); pen.Text(Face.Huge, x + 40, y + 12, name, Pen.Hex(0x2b2450)); }
            pen.Picture(logo, x + 40, y + 14); pen.Text(Face.Small, x + 40, y + h - 17, below, Pen.Hex(0x7d6f9c)); int m = y + h / 2; pen.Twine(x + 21, m - 1, x + 4, m - 9, 2); pen.Twine(x + 4, m - 9, -2, m - 13, 2); pen.Twine(x + 21, m + 1, x + 4, m + 8, -2); pen.Twine(x + 4, m + 8, -2, m + 5, -2); pen.ox = 0;
            list.Draw(pen, p, x + 18, y + h + 18, 150, age - 6); if (string.IsNullOrEmpty(YesKey) || age < 8) return;
            bool ko = PixelChoices.Style.language == PixelLanguage.Korean; int X = W - 8; X = Tip(X, YesKey, ko ? "확인" : "OK"); Tip(X, "↕", ko ? "고르기" : "Choose");
        }
        int Tip(int right, string keys, string s)
        {
            var c = Pen.Hex(0xf6f7ff); int x = right - pen.Width(Face.Small, s), y = H - 20; pen.Text(Face.Small, x + 1, y + 1, s, Pen.Hex(0x0b0e20)); pen.Text(Face.Small, x, y, s, c); x -= 3 + PixelHud.KeysWidth(keys); PixelHud.Keys(pen, x, y, keys, 0); return x - 12;
        }
        Part Own() { switch (name) { case "항구 경비대장": return Sheet.Get("logo_ko_C"); case "우산 배달부": return Sheet.Get("logo_ko_U"); case "Harbour Captain": return Sheet.Get("logo_en_C"); case "Umbrella Courier": return Sheet.Get("logo_en_U"); default: return null; } }
    }
}
