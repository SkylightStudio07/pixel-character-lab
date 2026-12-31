using System;
using UnityEngine;

namespace PixelUI
{
    /// <summary>How a run ended, for PixelResult.</summary>
    [Serializable]
    public class PixelRun
    {
        public string heading = ""; public double seconds;
        [Tooltip("What was counted: a name and a number each. Up to six")] public string[] names = new string[0], numbers = new string[0];
        [Tooltip("Stamps that are left, 0 to 3")] public int health = 3;
        [Tooltip("The clerk's stamp, two to four letters: a new record. Empty: none")] public string seal = "";
        [Tooltip("Lost: the paper is torn and the stamp is square")] public bool lost;
    }

    /// <summary>The end of a run: a receipt that is filled in line by line, with the stamps that are left and the clerk's stamp at the end.</summary>
    public sealed class PixelResult
    {
        static readonly Color32 Ink = Pen.Hex(0x2b2450), Faded = Pen.Hex(0x7d6f9c), Dots = Pen.Hex(0x9f95b5), White = Pen.Hex(0xf6f7ff); static readonly int[] Rise = { 220, 120, 54, 16, -5, 2, 0 }, Thump = { 0, 3, -1, 0 };
        readonly PixelScreen ui; readonly Pen pen; readonly TagList list = new TagList(); bool dirty = true, shown; int W, H, age; PixelRun run;
        internal PixelResult(PixelScreen ui, Pen pen) { this.ui = ui; this.pen = pen; }

        public bool IsOpen { get; private set; }
        public event Action<int> Chose;
        /// <summary>The clerk's stamp comes down: the moment for a sound.</summary>
        public event Action Sealed;

        public void Open(PixelRun run, params string[] items) { this.run = run ?? new PixelRun(); list.Set(items); IsOpen = true; age = 0; ui.Touch(); ui.Hear(PixelSound.Slide); }
        public void Close() { if (!IsOpen) return; IsOpen = false; ui.Touch(); }
        public void Move(int down) { if (!IsOpen || age < ListAt) return; if (list.Move(down)) ui.Hear(PixelSound.Move); dirty = true; }
        /// <summary>Picks a line. While the receipt is still being filled in, it is finished at once.</summary>
        public void Press() { if (!IsOpen) return; dirty = true; if (age < ListAt) { bool before = age < SealAt; age = ListAt; if (before) Seal(); } else if (list.Press()) ui.Hear(PixelSound.Press); }
        void Seal() { if (!HasSeal) return; ui.Hear(run.lost ? PixelSound.Returned : PixelSound.Seal); Sealed?.Invoke(); }
        void Fill() { for (int i = 0; i < Lines; i++) if (age == LineAt(i)) ui.Hear(PixelSound.Row); for (int i = 0; i < 3 && i < run.health; i++) if (age == StampAt(i)) ui.Hear(PixelSound.Stick); if (age == SealAt) Seal(); }

        int Lines => Math.Min(6, Math.Min(run.names?.Length ?? 0, run.numbers?.Length ?? 0));
        bool HasSeal => !string.IsNullOrEmpty(run.seal);
        const int TimeAt = 7, TimeSteps = 8; int LineAt(int i) => TimeAt + TimeSteps + 1 + i * 3; int StampAt(int i) => LineAt(Lines) + 1 + i * 2; int SealAt => StampAt(3) + 3; int ListAt => HasSeal ? SealAt + 6 : StampAt(3);
        internal void Touch() => dirty = true;
        internal void Step() { if (!IsOpen) return; age++; dirty = true; Fill(); if (list.Step()) Chose?.Invoke(list.selected); }

        internal void Draw(int width, int height, bool show) { if (!dirty && W == width && H == height && shown == show) return; W = width; H = height; shown = show; dirty = false; pen.Begin(); if (IsOpen && show) Paint(); pen.End(); }
        void Paint()
        {
            string p = ui.Hud.Person == PixelPerson.Captain ? "C" : "U"; int n = Lines; const int w = 196; int h = 122 + n * 18, x = W / 2 - 164, y = H / 2 - h / 2 - 4, seal = age - SealAt;
            pen.oy = Rise[Math.Min(6, age)] + (HasSeal && seal >= 0 ? Thump[Math.Min(3, seal)] : 0); pen.Put(Sheet.Get(run.lost ? "slip_lost" : "slip"), x, y, w, h); int tw = pen.Width(Face.Bold, run.heading) + 18; if (run.lost) { pen.Put(Sheet.Get("label_S"), x + 12, y - 6, tw, 16); pen.Text(Face.Bold, x + 21, y - 4, run.heading, White); } else TagList.Label(pen, "label_" + p, x + 12, y - 6, run.heading);
            if (age >= TimeAt) Big(x + w / 2, y + 20, TagList.Time(run.seconds * Math.Min(1, (age - TimeAt) / (double)TimeSteps)), run.lost ? Faded : Ink);
            for (int X = x + 12; X < x + w - 12; X += 4) { pen.Rect(X, y + 53, 2, 1, Dots); pen.Rect(X, y + 63 + n * 18, 2, 1, Dots); }
            for (int i = 0; i < n && age >= LineAt(i); i++)
            {
                string a = run.names[i], b = run.numbers[i]; int Y = y + 60 + i * 18, aw = pen.Width(Face.Small, a), bw = pen.Width(Face.Small, b); pen.Text(Face.Small, x + 14, Y, a, Ink); for (int X = x + 20 + aw; X < x + w - 20 - bw; X += 4) pen.Rect(X, Y + 10, 1, 1, Dots); if (age > LineAt(i)) pen.Text(Face.Small, x + w - 14 - bw, Y, b, Ink);
            }
            int S = y + 73 + n * 18; for (int i = 0; i < 3; i++) { int X = x + 16 + i * 21, t = age - StampAt(i); if (t < 0) continue; if (i >= run.health) pen.Put(Sheet.Get("gap_paper"), X, S); else if (t == 0) pen.Rect(X - 2, S - 2, 21, 24, White); else pen.Put(Sheet.Get($"stamp_{p}_{i}"), X, S); }
            if (HasSeal && seal >= 0)
            {
                var c = run.lost ? Pen.Hex(0x5f5686) : Pen.Hex(p == "C" ? 0xb5345a : 0x2aa9a5); int sw = pen.Width(Face.Bold, run.seal), up = seal == 0 ? -5 : 0;
                if (run.lost) { int W2 = sw + 16, X = x + w - 44 - W2, Y = S - 2 + up; pen.Tint(Sheet.Get("sealsquare"), X, Y, W2, c); pen.Text(Face.Bold, X + (W2 - sw + 1) / 2, Y + 6, run.seal, c); }
                else { int X = x + w - 62, Y = S - 11 + up; pen.Tint(Sheet.Get("sealround"), X, Y, c); pen.Text(Face.Bold, X + (51 - sw + 1) / 2, Y + 19, run.seal, c); }
            }
            pen.oy = 0; if (age >= ListAt) list.Draw(pen, p, x + w + 22, y + h - list.items.Length * TagList.Pitch - 14, 130, age - ListAt);
        }
        void Big(int middle, int y, string s, Color32 c)
        {
            int w = 0; foreach (char ch in s) w += Digit(ch).w; int x = middle - w / 2; foreach (char ch in s) { var d = Digit(ch); pen.Tint(d, x, y, c); x += d.w; }
        }
        static readonly Part[] digits = new Part[12]; static Texture2D from;
        static Part Digit(char c) { if (from != Sheet.Texture || !from) { from = Sheet.Texture; for (int i = 0; i < 10; i++) digits[i] = Sheet.Get("big_" + i); digits[10] = Sheet.Get("big_colon"); digits[11] = Sheet.Get("big_dot"); } return digits[c == ':' ? 10 : c == '.' ? 11 : c - '0']; }
    }
}
