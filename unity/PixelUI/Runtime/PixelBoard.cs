using System;
using System.Collections.Generic;
using UnityEngine;

namespace PixelUI
{
    /// <summary>A line of the leaderboard. place 0: its place in the list.</summary>
    [Serializable]
    public struct PixelRecord { public string name; public double seconds; public int place; public PixelRecord(string name, double seconds, int place = 0) { this.name = name; this.seconds = seconds; this.place = place; } }

    /// <summary>
    /// The leaderboard: a ledger in which the player's own line is a bright tag that sticks out. The name is written right into that line.
    /// Where the records come from and where they are kept is up to the game.
    /// </summary>
    public sealed class PixelBoard
    {
        const int Shown = 8, Pitch = 22, Wide = 316; static readonly Color32 Ink = Pen.Hex(0x2b2450), White = Pen.Hex(0xf6f7ff), Pale = Pen.Hex(0xc9c2dc), Edge = Pen.Hex(0x8f86b4), Rule = Pen.Hex(0x322b58), Open_ = Pen.Hex(0x50477f), Dots = Pen.Hex(0x9f95b5), Deep = Pen.Hex(0x0b0e20);
        readonly PixelScreen ui; readonly Pen pen; bool dirty = true, visible, scrolled; int W, H, age, time, mine = -1, from, tab, most = 10; string heading = "", note = "", name = "", composing = ""; string[] tabs = new string[0]; IList<PixelRecord> records; readonly List<int> rows = new List<int>();
        internal PixelBoard(PixelScreen ui, Pen pen) { this.ui = ui; this.pen = pen; }

        public bool IsOpen { get; private set; }
        public bool Writing { get; private set; }
        /// <summary>Another tab was picked: give its records with Show.</summary>
        public event Action<int> Turned;
        /// <summary>The name is finished.</summary>
        public event Action<string> Wrote;
        public event Action Closed;

        /// <summary>Opens it empty, as long as the records are on their way.</summary>
        public void Open(string heading, params string[] tabs) { this.heading = heading ?? ""; this.tabs = tabs ?? new string[0]; tab = 0; records = null; mine = -1; Writing = false; note = ""; IsOpen = true; age = 0; ui.Touch(); ui.Hear(PixelSound.Slide); }
        /// <summary>The records, best first. mine: which of them is the player's, or -1. note: a line below, for example that there is no connection.</summary>
        public void Show(IList<PixelRecord> records, int mine = -1, string note = "") { this.records = records ?? new PixelRecord[0]; this.mine = mine < this.records.Count ? mine : -1; this.note = note ?? ""; from = 0; scrolled = false; Writing = false; age = Math.Min(age, 4); dirty = true; }
        /// <summary>The player writes the name into the own line. Pass the letters on with Type.</summary>
        public void Write(string start = "", int most = 10) { if (mine < 0) throw new InvalidOperationException("Pixel UI: Show the records with the player's own line before you Write"); name = start ?? ""; this.most = most; composing = ""; Writing = true; dirty = true; }
        /// <summary>Letters from the keyboard, as they come: Input.inputString or Keyboard.onTextInput. Backspace takes one away.</summary>
        public void Type(string letters) { if (!Writing || letters == null) return; string old = name; foreach (char c in letters) if (c == '\b') { if (name.Length > 0) name = name.Substring(0, name.Length - (name.Length > 1 && char.IsLowSurrogate(name[name.Length - 1]) ? 2 : 1)); } else if (!char.IsControl(c) && name.Length < most) name += c; if (name != old) Tick(); dirty = true; }
        int ticked = -1; void Tick() { if (ticked == time) return; ticked = time; ui.Hear(PixelSound.Letter); }
        /// <summary>The letter that is not finished yet, for Korean: Input.compositionString or Keyboard.onIMECompositionChange.</summary>
        public string Composing { get => composing; set { value = value ?? ""; if (composing == value) return; composing = value; if (value != "") Tick(); dirty = true; } }
        public void Close() { if (!IsOpen) return; IsOpen = Writing = false; ui.Touch(); ui.Hear(PixelSound.Back); Closed?.Invoke(); }

        public void Move(int across, int down)
        {
            if (!IsOpen || Writing) return; dirty = true;
            if (across != 0 && tabs.Length > 1) { tab = (tab + Math.Sign(across) + tabs.Length) % tabs.Length; records = null; mine = -1; note = ""; ui.Hear(PixelSound.Change); Turned?.Invoke(tab); }
            if (down != 0 && records != null && records.Count > Shown) { if (!scrolled) { scrolled = true; from = mine >= Shown ? Math.Max(0, mine - Shown / 2) : 0; } int before = from; from = Mathf.Clamp(from + Math.Sign(down), 0, records.Count - Shown); if (from != before) ui.Hear(PixelSound.Move); }
        }
        /// <summary>Finishes the name, or closes the board.</summary>
        public void Press() { if (!IsOpen) return; if (!Writing) { Close(); return; } if (composing != "" || name.Trim() == "") return; Writing = false; ui.Hear(PixelSound.Stick); name = name.Trim(); var r = records[mine]; r.name = name; if (records is PixelRecord[] a) a[mine] = r; else if (!records.IsReadOnly) records[mine] = r; dirty = true; Wrote?.Invoke(name); }
        internal void Back() { if (Writing) { Writing = false; dirty = true; } else Close(); }
        internal void Touch() => dirty = true;
        internal void Step() { if (!IsOpen) return; age++; time++; dirty = true; }

        internal void Draw(int width, int height, bool show) { if (!dirty && W == width && H == height && visible == show) return; W = width; H = height; visible = show; dirty = false; pen.Begin(); if (IsOpen && show) Paint(); pen.End(); }
        static readonly int[] Rise = { 60, 24, 6, -2, 0 }, FromSide = { -60, -18, 3, 0 };
        void Paint()
        {
            bool ko = PixelChoices.Style.language == PixelLanguage.Korean; string p = ui.Hud.Person == PixelPerson.Captain ? "C" : "U"; int n = records?.Count ?? 0, gap = -1; rows.Clear();
            if (n <= Shown) for (int i = 0; i < n; i++) rows.Add(i); else if (!scrolled && mine >= Shown) { int a = Math.Min(mine - 1, n - 4); for (int i = 0; i < 4; i++) rows.Add(i); for (int i = 0; i < 4; i++) rows.Add(Math.Max(4, a) + i); if (rows[4] > 4) gap = 4; } else for (int i = 0; i < Shown; i++) rows.Add(from + i);
            int x = W / 2 - 158, y = 62 + (H - 360) / 2, h = Math.Max(3, rows.Count) * Pitch + 20 + (gap >= 0 ? 10 : 0); pen.oy = Rise[Math.Min(4, age)]; pen.Put(Sheet.Get("sheet"), x, y, Wide, h); TagList.Label(pen, "label_" + p, x + 12, y - 8, heading);
            int X = x + Wide - 10; for (int i = tabs.Length - 1; i >= 0; i--) { int w = pen.Width(Face.Small, tabs[i]) + 16; bool on = i == tab; X -= w; pen.Put(Sheet.Get(on ? "tab_on" : "tab_off"), X, y - (on ? 17 : 14), w, 0); pen.Text(Face.Small, X + 8, y - (on ? 13 : 12), tabs[i], on ? White : Edge); if (on) pen.Rect(X + 1, y, w - 2, 2, Open_); X -= 3; }
            if (n == 0) { string s = records == null ? ko ? "기록을 불러오는 중" : "Loading" : ko ? "아직 기록이 없습니다" : "No times yet"; pen.Text(Face.Small, x + (Wide - pen.Width(Face.Small, s)) / 2, y + h / 2 - 7, s, Pale); }
            for (int i = 0; i < rows.Count; i++)
            {
                int t = age - 4 - i / 2; if (t < 0) break; int k = rows[i], Y = y + 12 + i * Pitch + (gap >= 0 && i >= gap ? 10 : 0); var r = records[k]; bool me = k == mine; int place = r.place > 0 ? r.place : k + 1; X = x;
                if (i == gap) for (int q = x + 14; q < x + Wide - 14; q += 8) pen.Rect(q, Y - 8, 4, 1, Edge);
                if (me) { X += FromSide[Math.Min(3, t)] - 7; pen.Put(Sheet.Get("button_on"), X, Y - 2, Wide + 7, 22); pen.Put(Sheet.Get("hole_" + p), X + 7, Y + 6); X += 7; }
                var c = me ? Ink : White; if (place <= 3) pen.Put(Sheet.Get("rank_" + (place - 1)), X + 17, Y + 1); else { var s = place.ToString(); pen.Digits(X + 26 - 4 * s.Length, Y + 3, s, me ? Ink : Pale); }
                string who = me && Writing ? name : r.name ?? ""; pen.Text(Face.Small, X + 48, Y + 4, who, c);
                if (me && Writing)
                {
                    var mark = Pen.Hex(p == "C" ? 0xb5345a : 0x2aa9a5); for (int q = X + 48; q < X + 178; q += 4) pen.Rect(q, Y + 17, 2, 1, Dots); int nw = pen.Width(Face.Small, who); if (composing != "") { pen.Text(Face.Small, X + 48 + nw, Y + 4, composing, mark); int cw = pen.Width(Face.Small, composing); pen.Rect(X + 48 + nw, Y + 17, cw, 1, mark); nw += cw; }
                    if (time % 20 < 12) pen.Rect(X + 49 + nw, Y + 4, 1, 12, mark);
                }
                var at = TagList.Time(r.seconds); pen.Digits(X + Wide - 16 - Pen.DigitsWidth(at), Y + 3, at, c); if (!me && i + 1 < rows.Count && rows[i + 1] != mine && i + 1 != gap) pen.Rect(x + 12, Y + Pitch - 3, Wide - 24, 1, Rule);
            }
            if (n > Shown && !Writing) { if (scrolled && from > 0) pen.Tint(Sheet.Get("glyph_up"), x + Wide / 2 - 2, y + 3, Edge); if (from + Shown < n || !scrolled) pen.Tint(Sheet.Get("glyph_down"), x + Wide / 2 - 2, y + h - 9, Edge); }
            var below = Writing ? ko ? "이름을 쓰고 Enter를 누르세요" : "Write your name and press Enter" : note; if (below != "") { pen.Text(Face.Small, x + 3, y + h + 7, below, Deep); pen.Text(Face.Small, x + 2, y + h + 6, below, Pale); } pen.oy = 0;
        }
    }
}
