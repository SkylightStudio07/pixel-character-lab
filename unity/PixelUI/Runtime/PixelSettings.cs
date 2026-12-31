using System;
using System.Collections.Generic;
using UnityEngine;

namespace PixelUI
{
    /// <summary>
    /// The settings. They lie in the middle, which the combat screen leaves free, so that the player sees the real screen change while choosing.
    /// Only what the style offers is in them.
    /// </summary>
    public sealed class PixelSettings
    {
        struct Row { public Choice what; public int[] values; public bool button, back; }
        const int Wide = 300, Tall = 22, Pitch = 24, Stub = 128;
        static readonly Color32 White = Pen.Hex(0xf6f7ff), Ink = Pen.Hex(0x2b2450), Pale = Pen.Hex(0xc9c2dc), Dim = Pen.Hex(0x6f6690), Edge = Pen.Hex(0x8f86b4), Low = Pen.Hex(0x5f5686), Paper1 = Pen.Hex(0x9f95b5);
        static readonly int[] FromSide = { 60, 18, -3, 0 }, Stick = { -6, -2, 1, 0 }, Nudge = { 3, 1, -1, 0 };
        readonly PixelScreen ui; readonly Pen pen; readonly PixelDialogue preview; readonly List<Row> rows = new List<Row>(); bool dirty = true; int W, H, age, time, selected, nudge = 99, way = 1;

        internal PixelSettings(PixelScreen ui, Pen pen, Pen previewPen) { this.ui = ui; this.pen = pen; preview = new PixelDialogue(ui, previewPen) { example = true }; }

        public bool IsOpen { get; private set; }
        /// <summary>An example of the dialogue window is shown just now.</summary>
        public bool Previewing => IsOpen && preview.IsOpen;
        /// <summary>The player has closed them. Go on with the game.</summary>
        public event Action Closed;

        /// <summary>Stop the game yourself (Time.timeScale = 0).</summary>
        public void Open()
        {
            if (IsOpen) return; IsOpen = true; ui.Touch(); age = 0; nudge = 99; selected = 0; rows.Clear();
            for (int i = 0; i < 6; i++) { var v = PixelChoices.Offered((Choice)i); if (v.Length > 1) rows.Add(new Row { what = (Choice)i, values = v }); }
            if (rows.Count > 0) rows.Add(new Row { button = true, back = true }); rows.Add(new Row { button = true }); Example(false); dirty = true; ui.Hud.Touch(); ui.Hear(PixelSound.Slide);
        }
        public void Close() { if (!IsOpen) return; IsOpen = false; preview.Close(); ui.Touch(); ui.Hear(PixelSound.Back); Closed?.Invoke(); }
        /// <summary>The arrow keys: across changes the value, down goes to the next line.</summary>
        public void Move(int across, int down)
        {
            if (!IsOpen) return; dirty = true; if (down != 0) { int before = selected; selected = (selected + Math.Sign(down) + rows.Count) % rows.Count; if (selected != before) ui.Hear(PixelSound.Move); nudge = 99; Example(false); }
            if (across != 0) Change(Math.Sign(across));
        }
        /// <summary>The key that says yes: the next value, or the button.</summary>
        public void Press() { if (!IsOpen) return; var r = rows[selected]; if (!r.button) Change(1); else if (r.back) { PixelChoices.Reset(); dirty = true; ui.Hear(PixelSound.Press); } else Close(); }
        void Change(int by)
        {
            var r = rows[selected]; if (r.button) return; int i = Array.IndexOf(r.values, PixelChoices.Get(r.what)); PixelChoices.Set(r.what, r.values[(i + by + r.values.Length) % r.values.Length]); nudge = 0; way = by; dirty = true; ui.Hear(PixelSound.Change); Example(true);
        }
        void Example(bool again)
        {
            var r = rows[selected]; bool want = !r.button && (r.what == Choice.Dialogue || r.what == Choice.TextSpeed); if (!want) { preview.Close(); return; } if (preview.IsOpen && !again) return;
            bool c = ui.Hud.Person == PixelPerson.Captain; preview.Close(); preview.Say(ui.Hud.Person, Korean ? c ? "항구 경비대장" : "우산 배달부" : c ? "Harbour Captain" : "Umbrella Courier", Korean ? "대화창은 이렇게 보입니다. 글자 속도도 여기서 확인할 수 있습니다." : "This is what a conversation looks like. You can try the text speed here, too.");
        }

        static bool Korean => PixelChoices.Style.language == PixelLanguage.Korean;
        static readonly string[] LabelsK = { "전투 화면", "대화창", "글자 속도", "시간 표시", "키 안내", "맞을 때 흔들림" }, LabelsE = { "Combat screen", "Dialogue window", "Text speed", "Show the time", "Show key hints", "Shake at a blow" };
        static readonly string[][] ValuesK = { new[] { "붙인 꼬리표", "매단 꼬리표", "바탕 없음" }, new[] { "소포 꼬리표", "뱃전 등", "빗물 턱" }, new[] { "느리게", "보통", "빠르게", "한 번에" }, new[] { "켜기", "끄기" } }, ValuesE = { new[] { "Single tag", "Hanging tags", "No paper" }, new[] { "Parcel tag", "Ship lamps", "Rain ledge" }, new[] { "Slow", "Normal", "Fast", "All at once" }, new[] { "On", "Off" } };
        /// <summary>The name of a line and of a value, for a settings screen of your own.</summary>
        public static string Label(Choice c) => (Korean ? LabelsK : LabelsE)[(int)c];
        public static string Label(Choice c, int value) => (Korean ? ValuesK : ValuesE)[Math.Min(3, (int)c)][value];

        internal void Touch() { dirty = true; preview.Touch(); }
        internal void Step() { time++; if (!IsOpen) return; age++; if (nudge < 99) nudge++; dirty = true; preview.Step(); }

        internal void Draw(int width, int height)
        {
            preview.Draw(width, height); if (!dirty && W == width && H == height) return; W = width; H = height; dirty = false; pen.Begin(); if (IsOpen) Paint(); pen.End();
        }
        void Paint()
        {
            string p = ui.Hud.Person == PixelPerson.Captain ? "C" : "U"; Color32 mark = Pen.Hex(p == "C" ? 0x8c2a58 : 0x1b6c7a); int X = W / 2 - 150, Y = 84 + (H - 360) / 2; string title = Korean ? "환경설정" : "Settings";
            if (age >= 1) { int d = Stick[Math.Min(3, age - 1)]; pen.Put(Sheet.Get("label_" + p), X + 14, Y - 22 + d, pen.Width(Face.Bold, title) + 18, 16); pen.Text(Face.Bold, X + 23, Y - 20 + d, title, White); }
            for (int i = 0; i < rows.Count; i++)
            {
                int t = age - 1 - i; if (t < 0) continue; var r = rows[i]; bool on = i == selected; int x = X + FromSide[Math.Min(3, t)] - (on ? 7 : 0), y = Y + i * Pitch + (r.button ? 6 : 0); var col = on ? Ink : Pale;
                if (r.button) pen.Put(Sheet.Get(on ? "button_on" : "button_off"), x, y, 150, Tall); else pen.Put(Sheet.Get(on ? "row_on" : "row_off"), x, y, Wide, Tall);
                pen.Put(Sheet.Get(on ? "hole_" + p : "hole_off"), x + 7, y + 8); pen.Text(Face.Small, x + 22, y + 5, r.button ? r.back ? Korean ? "처음 설정으로" : "Use the defaults" : Korean ? "닫기" : "Close" : Label(r.what), col); if (r.button) continue;
                int now = PixelChoices.Get(r.what), n = r.values.Length > 2 ? r.values.Length : 0, cx = x + Wide - Stub / 2, push = on ? Nudge[Math.Min(3, nudge)] * way : 0; var s = Label(r.what, now); pen.Text(Face.Small, cx - pen.Width(Face.Small, s) / 2 + push, y + (n > 0 ? 3 : 5), s, col);
                var arrow = Sheet.Get("arrow"); int beat = on && time % 20 < 10 ? 1 : 0; pen.Tint(arrow, x + Wide - Stub + 8 - beat, y + 7, on ? mark : Dim); pen.Tint(arrow, x + Wide - 12 + beat, y + 7, on ? mark : Dim, true);
                for (int j = 0; j < n; j++) { bool here = r.values[j] == now; pen.Rect(cx - (n * 7 - 2) / 2 + j * 7, y + (here ? 17 : 18), 5, here ? 2 : 1, here ? on ? mark : Edge : on ? Paper1 : Low); }
            }
        }
    }
}
