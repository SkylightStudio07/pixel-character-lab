using System;
using System.Collections.Generic;
using UnityEngine;

namespace PixelUI
{
    /// <summary>
    /// The dialogue window. Say a line, wait until the player went on, say the next one:
    /// <c>ui.Dialogue.Say(PixelPerson.Captain, "항구 경비대장", "..."); while (ui.Dialogue.Busy) yield return null;</c>
    /// Which of the three windows is drawn is PixelChoices.Dialogue, and it can change in the middle of a line.
    /// </summary>
    public sealed class PixelDialogue
    {
        // --- where a window puts what: windows.json, for a screen of 480 x 270
#pragma warning disable 0649
        [Serializable] class File { public int width, height; public Window[] windows; }
        [Serializable] class Window { public string name; public Side[] speakers; }
        [Serializable] class Side { public string person; public bool right; public LayerAt[] layers; public NameAt name; public TextAt text; public NextAt next; public ChoiceAt choice; }
        [Serializable] class LayerAt { public string sprite, anchor; public int x, y, w, h; [NonSerialized] public Part part, off; }
        [Serializable] class NameAt { public string sprite, icon, color; public int iconY, iconW, x, y, h, pad, textY; [NonSerialized] public Part part, sign; }
        [Serializable] class TextAt { public int x, y, line, width; public string color; }
        [Serializable] class NextAt { public string[] frames; public int each, x, y; public int[] dy; [NonSerialized] public Part[] parts; }
        [Serializable] class ChoiceAt { public int x, y, w, h, pitch, backX, backY, iconX, iconY, textX, textY; public string back; public StateAt on, off; public bool center, splash; [NonSerialized] public Part behind; }
        [Serializable] class StateAt { public string sprite, icon, color; public int dx, dy; [NonSerialized] public Part part, sign; }
#pragma warning restore 0649
        static File file; static Part[] splash; static Texture2D from;
        static Part Maybe(string s) => string.IsNullOrEmpty(s) ? null : Sheet.Get(s);
        static void Load()
        {
            if (file != null && from == Sheet.Texture && from) return; from = Sheet.Texture; file = JsonUtility.FromJson<File>(Resources.Load<TextAsset>("PixelUI/windows").text); splash = Sheet.Row("ledge_splash_", 3);
            foreach (var w in file.windows) foreach (var s in w.speakers)
            {
                foreach (var l in s.layers) { l.part = Sheet.Get(l.sprite); if (l.sprite.EndsWith("_on")) l.off = Sheet.Get(l.sprite.Substring(0, l.sprite.Length - 2) + "off"); }
                s.name.part = Maybe(s.name.sprite); s.name.sign = Maybe(s.name.icon); s.next.parts = Array.ConvertAll(s.next.frames, Sheet.Get); s.choice.behind = Maybe(s.choice.back); foreach (var o in new[] { s.choice.on, s.choice.off }) { o.part = Sheet.Get(o.sprite); o.sign = Maybe(o.icon); }
            }
        }

        sealed class Line { public PixelPerson who; public string name, text; public List<string> rows; public int page; }
        const int Rows = 2, Lead = 5, Slide = 7, Blink = 9;
        static readonly double[] In = { 1, .72, .45, .22, .06, -.012, 0 }, Away = { 0, .04, .2, .45, .75, 1.05, 1.1 };
        static readonly int[] NameDrop = { 0, -9, -4, 1, 0 }, FromSide = { 60, 18, -3, 0 }, FromBelow = { 8, 3, -1, 0 };
        readonly PixelScreen ui; readonly Pen pen; bool dirty = true, enter; int W, H, age, time, optionAge, chosenAge = -1, shown; double letters; Line now, old; string[] options; int selected;

        readonly Bust[] busts; int chat, ticked; internal bool example; void Hear(PixelSound s) { if (!example) ui.Hear(s); }
        internal PixelDialogue(PixelScreen ui, Pen pen, Bust[] busts = null) { this.ui = ui; this.pen = pen; this.busts = busts ?? new Bust[0]; }

        public bool IsOpen => now != null;
        /// <summary>True until the player has gone on after the line, or has picked an answer.</summary>
        public bool Busy { get; private set; }
        /// <summary>The answer that was picked, counted from 0.</summary>
        public int Picked { get; private set; } = -1;
        /// <summary>Letters still appear. For the sound of typing.</summary>
        public bool Typing => now != null && shown < PageLength;
        public PixelPerson Speaker => now?.who ?? default;
        /// <summary>A person starts a line.</summary>
        public event Action<PixelPerson> Spoke;

        /// <summary>A line. More than two rows are shown one page after the other. face: how the portrait looks while it says so, and afterwards.</summary>
        public void Say(PixelPerson who, string name, string text, PixelFace face = PixelFace.Calm)
        {
            enter = now == null || now.who != who; old = enter ? now : null; now = new Line { who = who, name = name, text = text }; options = null; chosenAge = -1; age = 0; shown = 0; letters = 0; Busy = true; Picked = -1; dirty = true; chat = 0; if (busts.Length > 0) busts[(int)who].Feel(face, true); Hear(enter ? PixelSound.Slide : PixelSound.Page); ticked = 0; Spoke?.Invoke(who);
        }
        /// <summary>Changes a portrait, also while the other one talks. A person who is not there yet comes in; before the first line, both come in together.</summary>
        public void Look(PixelPerson who, PixelFace face) { if (busts.Length > 0) busts[(int)who].Feel(face, now != null && now.who == who); }
        /// <summary>The portrait goes out at its side.</summary>
        public void Leave(PixelPerson who) { if (busts.Length > 0) busts[(int)who].Leave(); }
        /// <summary>Somebody else stands at this side from now on. Null: the portrait of the style again.</summary>
        public void Portrait(PixelPerson side, PixelPortrait portrait) { if (busts.Length > 0) busts[(int)side].Give(portrait); }
        /// <summary>Answers to the line that stands there now.</summary>
        public void Ask(params string[] answers) { if (now == null) throw new InvalidOperationException("Pixel UI: Say a line before you Ask"); options = answers; selected = 0; optionAge = 0; chosenAge = -1; Busy = true; Picked = -1; dirty = true; }
        /// <summary>The key that goes on: finishes the letters, turns the page, picks the answer, or ends the line.</summary>
        public void Next()
        {
            if (now == null || !Busy) return; dirty = true;
            if (options != null) { if (chosenAge < 0 && optionAge > options.Length * 2) { chosenAge = 0; Hear(PixelSound.Press); } return; }
            if (Typing) { if (age >= (enter ? Lead : 0)) { shown = PageLength; letters = shown; } return; }
            if (now.rows != null && (now.page + 1) * Rows < now.rows.Count) { now.page++; shown = 0; letters = 0; ticked = 0; Hear(PixelSound.Page); return; }
            Busy = false;
        }
        /// <summary>Up (-1) or down (1) among the answers.</summary>
        public void Move(int by) { if (options == null || chosenAge >= 0) return; if (options.Length > 1 && by % options.Length != 0) Hear(PixelSound.Move); selected = (selected + by % options.Length + options.Length) % options.Length; dirty = true; }
        public void Close() { now = old = null; options = null; Busy = false; dirty = true; foreach (var b in busts) b.Gone(); }

        int PageLength { get { if (now.rows == null) return now.text.Length; int n = 0; for (int i = now.page * Rows; i < Math.Min(now.rows.Count, (now.page + 1) * Rows); i++) n += now.rows[i].Length; return n; } }
        internal void Touch() { dirty = true; }
        /// <summary>Counts up while a mouth has something to say, -1 in the gaps between words and at the end.</summary>
        int Talk
        {
            get
            {
                if (chat > 0) return age / 3; if (!Typing || shown < 1 || options != null) return -1; int i = shown - 1; string s = now.text;
                if (now.rows != null) for (int r = now.page * Rows; r < now.rows.Count; r++) { s = now.rows[r]; if (i < s.Length) break; i -= s.Length; }
                return i < s.Length && " .…,!?".IndexOf(s[i]) < 0 ? age / 3 : -1;
            }
        }
        internal void Step()
        {
            if (now != null) { Letters(); for (int i = 0; i < busts.Length; i++) busts[i].Step((int)now.who == i, Talk); if (chat > 0) chat--; } else time++;
        }
        void Letters()
        {
            time++; age++; dirty = true; optionAge++;
            if (chosenAge >= 0 && ++chosenAge >= Blink) { Picked = selected; options = null; chosenAge = -1; Busy = false; }
            if (age < (enter ? Lead : 1) || !Typing) return; var s = PixelChoices.TextSpeed; if (s == TextSpeed.AtOnce) { shown = PageLength; chat = Math.Max(4, Math.Min(24, shown / 2)); return; }
            int at = Math.Min(shown, now.text.Length - 1); bool wide = now.text.Length > 0 && now.text[at] >= 0x1100; letters += (s == TextSpeed.Slow ? 1 / 3.0 : s == TextSpeed.Normal ? .5 : 1) * (wide ? 1 : 2); shown = Math.Min(PageLength, (int)letters);
            if (age >= ticked && Talk >= 0) { ticked = age + 2; ui.Hear(PixelSound.Letter); }
        }

        /// <summary>One row if it fits. Otherwise break where a sentence ends, and if that does not fit, as evenly as possible. More rows only when two are not enough.</summary>
        List<string> Wrap(string text, int width)
        {
            var rows = new List<string>(); foreach (var part in text.Replace("\r", "").Split('\n')) rows.AddRange(WrapOne(part, width)); return rows;
        }
        IEnumerable<string> WrapOne(string text, int width)
        {
            int Size(string s) => pen.Width(Face.Body, s); if (Size(text) <= width) return new[] { text };
            string best = null; int cut = 0, worst = int.MaxValue; bool ends = false;
            for (int i = 1; i < text.Length - 1; i++)
            {
                if (text[i] != ' ') continue; int a = Size(text.Substring(0, i)), b = Size(text.Substring(i + 1)); if (a > width || b > width) continue; bool end = ".!?…".IndexOf(text[i - 1]) >= 0;
                if (end && !ends) { worst = int.MaxValue; ends = true; } if (ends && !end) continue; if (Math.Abs(a - b) < worst) { worst = Math.Abs(a - b); cut = i; best = text; }
            }
            if (best != null) return new[] { text.Substring(0, cut), text.Substring(cut + 1) };
            var l = new List<string> { "" }; foreach (var word in text.Split(' ')) { var n = l[l.Count - 1] == "" ? word : l[l.Count - 1] + " " + word; if (Size(n) <= width || l[l.Count - 1] == "") l[l.Count - 1] = n; else l.Add(word); } return l;
        }

        // ---------------------------------------------------------------- pictures
        internal void Draw(int width, int height, bool show = true)
        {
            for (int i = 0; i < busts.Length; i++) busts[i].Draw(width, height - 58, height - (PixelChoices.Dialogue == DialogueWindow.ParcelTag ? 58 : 70), show && now != null, ui.Covered);
            if (!dirty && W == width && H == height && show == visible) return; visible = show; bool resized = W != width; W = width; H = height; dirty = false; pen.Begin();
            if (now != null && show)
            {
                Load(); var kind = PixelChoices.Dialogue; if (kind != laidOut || resized) { if (now.rows != null && now.rows.Count > 0) now.rows = null; laidOut = kind; } if (now.rows == null) { bool all = shown >= now.text.Length; now.rows = Wrap(now.text, Speak(kind, now.who).text.width + W - file.width); if (now.page * Rows >= now.rows.Count) now.page = 0; if (all) shown = PageLength; shown = Math.Min(shown, PageLength); }
                int d = now.who == PixelPerson.Captain ? 1 : -1;
                if (kind == DialogueWindow.ParcelTag && enter && age < Slide)
                {
                    if (old != null) { if (old.rows == null) old.rows = Wrap(old.text, Speak(kind, old.who).text.width + W - file.width); pen.Layer(0); pen.ox = (int)(W * Away[age]) * d; Paint(kind, old, 99999, 99, false); }
                    pen.Layer(1); pen.ox = (int)(-W * In[age]) * d; Paint(kind, now, shown, age, false); pen.ox = 0;
                }
                else { pen.Layer(1); Paint(kind, now, shown, enter ? age : 99, !Typing && options == null && Busy); }
                if (options != null) { pen.Layer(2); Answers(kind, Speak(kind, now.who).choice); }
            }
            pen.End();
        }
        DialogueWindow laidOut; bool visible;
        static Side Speak(DialogueWindow kind, PixelPerson who) => file.windows[(int)kind].speakers[(int)who];

        void Paint(DialogueWindow kind, Line l, int upTo, int t, bool more)
        {
            var s = Speak(kind, l.who); int dw = W - file.width, dh = H - file.height, side = s.right ? dw : 0; bool lit = kind != DialogueWindow.ShipLamps || t > 3 && t != 5; double reach = kind == DialogueWindow.RainLedge ? Math.Min(1, (t + 1) / 7.0) : 1;
            foreach (var a in s.layers)
            {
                if (!lit && a.sprite.StartsWith("plate_glow")) continue; var p = lit || a.off == null ? a.part : a.off; int x = a.x + (a.anchor == "right" ? dw : 0), w = a.w > 0 ? a.w : p.w; if (a.anchor == "stretch") w += dw;
                if (kind == DialogueWindow.RainLedge && a.anchor != "stretch") { int g = (int)(w * reach); if (g > 0) pen.Cut(p, 0, 0, p.w, p.h, s.right ? x + w - g : x, a.y + dh, g, p.h); }
                else pen.Put(p, x, a.y + dh, w, a.h);
            }
            var n = s.name; int tw = pen.Width(Face.Bold, l.name), nw = tw + 2 * n.pad + n.iconW, nx = n.x + side - (s.right ? nw : 0), ny = dh + (kind == DialogueWindow.ShipLamps ? NameDrop[Math.Min(4, t)] : 0);
            if (kind == DialogueWindow.ParcelTag || kind == DialogueWindow.ShipLamps && t > 0 || kind == DialogueWindow.RainLedge && t > 2) { if (n.part != null) pen.Put(n.part, nx, n.y + ny, nw, n.h); if (n.sign != null) pen.Put(n.sign, nx, n.iconY + ny); pen.Text(Face.Bold, nx + n.pad + n.iconW, n.textY + ny, l.name, Pen.Hex(n.color)); }
            var ink = Pen.Hex(s.text.color); for (int i = 0; i < Rows && l.page * Rows + i < l.rows.Count; i++) { var r = l.rows[l.page * Rows + i]; if (upTo <= 0) break; pen.Text(Face.Body, s.text.x, s.text.y + dh + i * s.text.line, upTo >= r.Length ? r : r.Substring(0, upTo), ink); upTo -= r.Length; }
            if (more) { int i = time / s.next.each % s.next.parts.Length; pen.Put(s.next.parts[i], s.next.x + (s.next.x > file.width / 2 ? dw : 0), s.next.y + s.next.dy[i] + dh); }
            if (kind == DialogueWindow.RainLedge) for (int k = 0; k < W / 52; k++) { int f = (time + k * 7 % 24) % (15 + k * 5 % 11); if (f < 6) pen.Put(splash[f / 2], 4 + (k * 197 + 61 * ((time + k * 7 % 24) / (15 + k * 5 % 11))) % (W - 12), 193 + dh); }
        }

        void Answers(DialogueWindow kind, ChoiceAt c)
        {
            int dx = (W - file.width) / 2, dy = H - file.height; if (c.behind != null) { int rows = options.Length * c.pitch + 3; pen.Put(c.behind, c.backX + dx, c.backY + dy, 0, 0); if (rows > c.behind.h) pen.Cut(c.behind, 0, 1, c.behind.w, 1, c.backX + dx, c.backY + dy + c.behind.h, c.behind.w, rows - c.behind.h); }
            for (int i = 0; i < options.Length; i++)
            {
                bool on = i == selected; int t = optionAge - i * 2; if (t < 0 || chosenAge >= 0 && !on || chosenAge >= 0 && chosenAge / 2 % 2 == 1) continue; var s = on ? c.on : c.off; int x = c.x + s.dx + dx, y = c.y + i * c.pitch + dy;
                if (kind == DialogueWindow.ParcelTag) x += FromSide[Math.Min(3, t)]; if (kind == DialogueWindow.ShipLamps) y += FromBelow[Math.Min(3, t)];
                int w = c.w, tw = pen.Width(Face.Small, options[i]); if (!c.center) { w = Math.Max(w, tw + c.textX + 12); foreach (var o in options) w = Math.Max(w, pen.Width(Face.Small, o) + c.textX + 12); } var col = Pen.Hex(s.color);
                if (kind == DialogueWindow.RainLedge) { int g = (int)(58 * Math.Min(1, (t + 1) / 4.0)); pen.Cut(s.part, 58 - g, 0, 2 * g, s.part.h, x + 58 - g, y + s.dy, 2 * g, s.part.h); } else pen.Put(s.part, x, y + s.dy, w, c.h);
                if (s.sign != null) pen.Put(s.sign, x + c.iconX, y + c.iconY); pen.Text(Face.Small, x + c.textX - (c.center ? tw / 2 : 0), y + c.textY, options[i], col);
                if (on && c.splash) { pen.Put(splash[time / 4 % 3], x + 4, y + 12); pen.Put(splash[(time / 4 + 1) % 3], x + 106, y + 12); }
            }
        }
    }
}
