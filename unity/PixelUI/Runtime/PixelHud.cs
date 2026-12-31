using System;
using System.Collections.Generic;
using UnityEngine;

namespace PixelUI
{
    /// <summary>A big move on the combat screen. sign: cross, veil, anchor, throw, whirl or dive. keys: letters and digits, or ↔ ← → ↑ ↓.</summary>
    [Serializable]
    public struct PixelMove { public string sign, keys; public PixelMove(string sign, string keys) { this.sign = sign; this.keys = keys; } }

    /// <summary>
    /// The combat screen. Tell it what is so (Health, Gauge, BossHealth ...) and it draws the change by itself.
    /// Which of the three layouts is drawn is PixelChoices.Hud, and it can change at any moment.
    /// </summary>
    public sealed class PixelHud
    {
        public const int MaxHealth = 3, MaxGauge = 12, Full = 6;
        const int Long = 999;
        static readonly Color32 White = Pen.Hex(0xf6f7ff), Deep = Pen.Hex(0x0b0e20), Black = Pen.Hex(0x0b0e24), Paper1 = Pen.Hex(0x9f95b5), Paper2 = Pen.Hex(0xc4bbcc), Paper4 = Pen.Hex(0xf8f2ee), Red1 = Pen.Hex(0x8c2a58), Red2 = Pen.Hex(0xb5345a), Red3 = Pen.Hex(0xf58a78), KeyInk = Pen.Hex(0x2b2450), KeyInkOff = Pen.Hex(0x151a40), EdgeOff = Pen.Hex(0x8f86b4), EdgeOn = Pen.Hex(0xfbe08c);

        readonly PixelScreen ui; readonly Pen pen; bool dirty = true; Look look; int W, H;
        // what is so, and for how many steps of 40 ms
        int hp = MaxHealth, was = MaxHealth, gauge, tHp = Long, tFull = Long, tReady = Long, tUse = Long, tSkill = Long, skill = -1, n = -1;
        string bossName = "", bossStamp = ""; int boss, bossMax = 1, tBoss = -1, tGone, tHit = Long, hold; float lag; bool open; readonly int[] fall = new int[10];
        struct Torn { public int t; public float from, to; } readonly List<Torn> torn = new List<Torn>();
        string hintText, hintKeys; int hintX, hintY, hintAge; double seconds;
        PixelPerson person; PixelMove[] moves; bool visible = true, drawn;

        internal PixelHud(PixelScreen ui, Pen pen) { this.ui = ui; this.pen = pen; moves = Usual(person); }

        // ---------------------------------------------------------------- what the game says
        /// <summary>Whose colour and pictures. Sets the three moves of that person too.</summary>
        public PixelPerson Person { get => person; set { if (person == value) return; person = value; moves = Usual(value); look = null; dirty = true; } }
        /// <summary>Up to three big moves.</summary>
        public PixelMove[] Moves { get => moves; set { moves = value ?? new PixelMove[0]; look = null; dirty = true; } }
        public bool Visible { get => visible; set { visible = value; dirty = true; } }
        /// <summary>Only what is seen is heard: a game that sets everything up behind a menu makes no noise.</summary>
        void Hear(PixelSound s) { if (drawn) ui.Hear(s); }
        /// <summary>0 to 3.</summary>
        public int Health { get => hp; set { value = Mathf.Clamp(value, 0, MaxHealth); if (value == hp) return; was = hp; hp = value; tHp = 0; dirty = true; Hear(hp < was ? PixelSound.Tear : PixelSound.Stick); } }
        /// <summary>0 to 12: two moons, six steps each. One full moon pays for one big move.</summary>
        public int Gauge
        {
            get => gauge;
            set
            {
                value = Mathf.Clamp(value, 0, MaxGauge); if (value == gauge) return;
                if (value / Full > gauge / Full) tFull = 0; if (value / Full < gauge / Full) tUse = 0; if (gauge < Full && value >= Full) { tReady = 0; Hear(PixelSound.Ready); }
                gauge = value; dirty = true;
            }
        }
        /// <summary>A big move begins: its tag jumps. The gauge is yours to lower.</summary>
        public void Use(int move) { skill = move; tSkill = 0; dirty = true; Hear(PixelSound.Use); }
        /// <summary>Time to show. Set it every frame or whenever it changes.</summary>
        public double Seconds { get => seconds; set { if (Math.Floor(seconds * 100) != Math.Floor(value * 100)) dirty = true; seconds = Math.Max(0, value); } }

        /// <summary>The strip of the boss comes in. helmet: with the stamp of the diver.</summary>
        public void ShowBoss(string name, int max, bool helmet = true)
        {
            bossName = name; bossStamp = helmet ? "stamp_D" : ""; bossMax = Math.Max(1, max); boss = bossMax; lag = boss; tBoss = 0; tGone = 0; tHit = Long; open = false; torn.Clear(); for (int i = 0; i < 10; i++) fall[i] = Long; dirty = true; ui.Hear(PixelSound.Boss);
        }
        /// <summary>Lower it at a blow. At 0 the strip falls away by itself.</summary>
        public int BossHealth
        {
            get => tBoss < 0 ? 0 : boss;
            set
            {
                if (tBoss < 0) return; value = Mathf.Clamp(value, 0, bossMax); if (value == boss) return;
                if (value < boss)
                {
                    tHit = 0; hold = 7; Hear(PixelSound.Rip); torn.Add(new Torn { from = value / (float)bossMax, to = boss / (float)bossMax });
                    for (int i = 0; i < 10; i++) if (boss * 10 > i * bossMax && i * bossMax >= value * 10) fall[i] = 0;
                }
                else lag = Mathf.Max(lag, value);
                boss = value; tGone = boss == 0 ? 1 : 0; dirty = true;
            }
        }
        /// <summary>The boss can be hurt now: the strip shines.</summary>
        public bool BossOpen { get => open; set { if (open != value) dirty = true; open = value; } }
        public void HideBoss() { tBoss = -1; dirty = true; }

        /// <summary>A small tag that explains a key, its middle at a place on the screen in dots (see PixelScreen.Dots). Call it every frame while the person stands there.</summary>
        public void ShowHint(string keys, string text, Vector2 at)
        {
            int x = Mathf.RoundToInt(at.x), y = Mathf.RoundToInt(at.y); if (text != hintText || keys != hintKeys) { hintAge = 0; dirty = true; }
            if (x != hintX || y != hintY) dirty = true; hintKeys = keys; hintText = text; hintX = x; hintY = y;
        }
        public void HideHint() { if (hintText != null) dirty = true; hintText = null; }

        static PixelMove[] Usual(PixelPerson p) => p == PixelPerson.Captain ? new[] { new PixelMove("cross", "↔B"), new PixelMove("veil", "CB"), new PixelMove("anchor", "B") } : new[] { new PixelMove("throw", "↔B"), new PixelMove("whirl", "CB"), new PixelMove("dive", "B") };

        // ---------------------------------------------------------------- time
        internal void Step()
        {
            n++; Later(ref tHp); Later(ref tFull); Later(ref tReady); Later(ref tUse); Later(ref tSkill); Later(ref tHit); hintAge++; for (int i = 0; i < 10; i++) Later(ref fall[i]);
            for (int i = torn.Count - 1; i >= 0; i--) { var t = torn[i]; if (++t.t >= 22) torn.RemoveAt(i); else torn[i] = t; }
            if (tBoss >= 0) { tBoss++; if (tGone > 0) tGone++; hold--; if (hold < 0) lag = Mathf.Max(boss, lag - .015f * bossMax); }
            dirty = true;
        }
        static void Later(ref int t) { if (t < Long) t++; }
        internal void Touch() => dirty = true;

        // ---------------------------------------------------------------- pictures
        sealed class Look
        {
            public Part main, stampcard, mooncard, skillcard, hole; public Part[] stamps, fallStamp, halves, skilltags, moons; public Part[] sign, signOff, signShade;
        }
        static Part[] skilltagOff, bursts, fallBoss; static Part stampWhite, stampcardWhite, gap, ringOn, ringOff, ringWhite, skilltagWhite, clock5, clock6, keyOn, keyOff, keyShade, knob, pin, pinDone, label, hint, disc, mooncardOff, skillcardLit, skillcardOff, skillcardWhite, rag23, rag21, bosscardOn, bosscardOff, stripOn, stripOff, stripWhite, midOn, midOff, endOn, endOff;
        static readonly Dictionary<char, Part> glyphs = new Dictionary<char, Part>(); static Texture2D from;
        static void LoadShared()
        {
            if (from == Sheet.Texture && from) return; from = Sheet.Texture; glyphs.Clear();
            skilltagOff = Sheet.Row("skilltag_off_", 3); bursts = Sheet.Row("burst_", 7); fallBoss = Sheet.Row("fall_boss_", 4); stampWhite = Sheet.Get("stamp_white"); stampcardWhite = Sheet.Get("stampcard_white"); gap = Sheet.Get("gap"); ringOn = Sheet.Get("ring_on"); ringOff = Sheet.Get("ring_off"); ringWhite = Sheet.Get("ring_white"); skilltagWhite = Sheet.Get("skilltag_white");
            clock5 = Sheet.Get("clock_5"); clock6 = Sheet.Get("clock_6"); keyOn = Sheet.Get("key_on"); keyOff = Sheet.Get("key_off"); keyShade = Sheet.Get("key_shade"); knob = Sheet.Get("knob"); pin = Sheet.Get("pin"); pinDone = Sheet.Get("pin_done"); label = Sheet.Get("label_C"); hint = Sheet.Get("hint"); disc = Sheet.Get("disc"); mooncardOff = Sheet.Get("mooncard_off");
            skillcardLit = Sheet.Get("skillcard_lit"); skillcardOff = Sheet.Get("skillcard_off"); skillcardWhite = Sheet.Get("skillcard_white"); rag23 = Sheet.Get("rag_23"); rag21 = Sheet.Get("rag_21"); bosscardOn = Sheet.Get("bosscard_on"); bosscardOff = Sheet.Get("bosscard_off");
            stripOn = Sheet.Get("strip_on"); stripOff = Sheet.Get("strip_off"); stripWhite = Sheet.Get("strip_white"); midOn = Sheet.Get("stripmid_on"); midOff = Sheet.Get("stripmid_off"); endOn = Sheet.Get("stripend_on"); endOff = Sheet.Get("stripend_off");
            for (char c = '0'; c <= '9'; c++) glyphs[c] = Sheet.Get("glyph_" + c); for (char c = 'A'; c <= 'Z'; c++) glyphs[c] = Sheet.Get("glyph_" + c);
            glyphs['↔'] = Sheet.Get("glyph_move"); glyphs['←'] = Sheet.Get("glyph_left"); glyphs['→'] = Sheet.Get("glyph_right"); glyphs['↑'] = Sheet.Get("glyph_up"); glyphs['↓'] = Sheet.Get("glyph_down"); glyphs['↕'] = Sheet.Get("glyph_updown");
        }
        Look Load()
        {
            string w = person == PixelPerson.Captain ? "C" : "U"; var l = new Look { main = Sheet.Get("main_" + w), stampcard = Sheet.Get("stampcard_" + w), mooncard = Sheet.Get("mooncard_" + w), skillcard = Sheet.Get("skillcard_" + w), hole = Sheet.Get("hole_" + w), stamps = Sheet.Row($"stamp_{w}_", 3), skilltags = Sheet.Row($"skilltag_{w}_", 3), moons = Sheet.Row(w == "C" ? "moon_" : "brolly_", 7), fallStamp = new Part[12], halves = new Part[6] };
            for (int i = 0; i < 12; i++) l.fallStamp[i] = Sheet.Get($"fall_{w}_{i / 4}_{i % 4}"); for (int i = 0; i < 6; i++) l.halves[i] = Sheet.Get($"half_{w}_{i / 2}_{i % 2}");
            int m = Math.Min(3, moves.Length); l.sign = new Part[m]; l.signOff = new Part[m]; l.signShade = new Part[m]; for (int i = 0; i < m; i++) { l.sign[i] = Sheet.Get("icon_" + moves[i].sign); l.signOff[i] = Sheet.Get($"icon_{moves[i].sign}_off"); l.signShade[i] = Sheet.Get($"icon_{moves[i].sign}_shade"); }
            return l;
        }

        static int R(double v) => (int)Math.Round(v);
        static double Out(double t, double n = 7) { t = 1 - Math.Min(1, Math.Max(0, t / n)); return 1 - t * t * t; }
        static readonly int[] Shake = { 0, 2, -2, 1, -1 }, Jump = { 3, 7, 9, 8, 6, 5, 4, 3, 2, 1 }, Land = { 6, 2, -1, 0 }, Drop = { -8, -3, 1, 0 }, Stick = { -6, -2, 1, 0 }, Jag = { 0, 2, 1, 3, 2, 0, 1, 3, 1, 2, 0, 2, 3, 1, 0 };
        static int At(int[] a, int t) => a[Math.Min(a.Length - 1, Math.Max(0, t))];

        internal void Draw(int width, int height, bool show)
        {
            drawn = show && visible;
            if (!dirty && W == width && H == height && show == shown) return; W = width; H = height; shown = show; dirty = false; pen.Begin();
            if (show && visible)
            {
                LoadShared(); if (look == null) look = Load();
                switch (PixelChoices.Hud) { case HudLayout.Tag: DrawTag(); break; case HudLayout.Hanging: DrawHanging(); break; default: DrawBare(); break; }
            }
            pen.End();
        }
        bool shown;

        // --- shared
        internal static int KeysWidth(string keys) { LoadShared(); int w = 0; foreach (char c in keys) w += (glyphs.TryGetValue(char.ToUpperInvariant(c), out var g) ? g.w : 5) + 7; return w; }
        /// <summary>kind 0: can be used, 1: cannot, 2: with a shade behind.</summary>
        void Keys(int x, int y, string keys, int kind) => Keys(pen, x, y, keys, kind);
        internal static void Keys(Pen pen, int x, int y, string keys, int kind)
        {
            LoadShared();
            foreach (char c in keys)
            {
                glyphs.TryGetValue(char.ToUpperInvariant(c), out var g); int w = (g?.w ?? 5) + 6;
                if (kind == 2) pen.Put(keyShade, x + 1, y + 1, w, 13); pen.Put(kind == 1 ? keyOff : keyOn, x, y, w, 13); if (g != null) pen.Tint(g, x + 3, y + 2, kind == 1 ? KeyInkOff : KeyInk); x += w + 1;
            }
        }
        void Clock(int x, int y, bool shade)
        {
            int cs = (int)Math.Min(5999.99 * 100, Math.Floor(seconds * 100 + 1e-6)), s = cs / 100, m = s / 60; if (m >= 10) x = Digit(x, y, (char)('0' + m / 10), shade);
            x = Digit(x, y, (char)('0' + m % 10), shade); x = Digit(x, y, ':', shade); x = Digit(x, y, (char)('0' + s % 60 / 10), shade); x = Digit(x, y, (char)('0' + s % 10), shade); x = Digit(x, y, '.', shade); x = Digit(x, y, (char)('0' + cs % 100 / 10), shade); Digit(x, y, (char)('0' + cs % 10), shade);
        }
        bool LongClock => seconds >= 600;
        int Digit(int x, int y, char c, bool shade)
        {
            int w = char.IsDigit(c) ? 8 : 5, g = pen.Width(Face.Bold, Pen.One(c)); int X = x + ((w - g) >> 1); if (shade) pen.Letter(Face.Bold, X + 1, y + 1, c, Deep); pen.Letter(Face.Bold, X, y, c, White); return x + w;
        }
        void Moon(int x, int y, int i)
        {
            int k = Mathf.Clamp(gauge - Full * i, 0, Full); bool full = k == Full, fresh = full && tFull < 8 && i == gauge / Full - 1;
            if (fresh && tFull < 7) pen.Put(bursts[tFull], x - 9, y - 9); pen.Put(full ? fresh && tFull < 2 ? ringWhite : ringOn : ringOff, x, y); pen.Put(look.moons[k], x + 3, y + 3);
        }
        /// <summary>A stamp. A blow tears it off, healing slaps it on. flying: only what flies about, which is drawn last.</summary>
        void Stamp(int x, int y, int i, bool flying)
        {
            int t = tHp; if (i < hp && was <= i) t -= 2 * (i - was);
            if (i < hp && t >= 0)
            {
                if (flying) return;
                if (was <= i && t < 4) { if (t == 0) pen.Rect(x - 2, y - 2, 21, 24, White); else pen.Put(t == 1 ? stampWhite : look.stamps[i], x, y - (t == 2 ? 1 : 0)); return; }
                int dy = hp == 1 && n % 14 < 3 ? -1 : 0; if (dy != 0) pen.Put(gap, x, y); pen.Put(look.stamps[i], x, y + dy); return;
            }
            if (!flying) pen.Put(gap, x, y);
            if (was > i && i >= hp && t < 16)
            {
                if (t < 2) { pen.Put(stampWhite, x, y); return; }
                if (flying && (t < 11 || t % 2 == 1)) { int k = t - 1; pen.Put(look.halves[i * 2], x - R(k * .7), y + R(.34 * k * k - 1.1 * k) + 1); pen.Put(look.halves[i * 2 + 1], x + R(k * 1.2), y + R(.34 * k * k - 2.4 * k)); }
            }
        }
        void Label(int x, int y, string s) { int w = pen.Width(Face.Bold, s) + 18; pen.Put(label, x, y, w, 16); pen.Text(Face.Bold, x + 9, y + 2, s, White); }
        void Hint(bool paper)
        {
            if (hintText == null || !PixelChoices.Hints || ui.Covered) return; int kw = KeysWidth(hintKeys), w = kw + pen.Width(Face.Small, hintText) + (paper ? 27 : 6), x = R(Math.Min(Math.Max(hintX - w / 2.0, 6), W - 6 - w)), y = hintY + At(Land, hintAge);
            if (paper) { pen.Put(hint, x, y, w, 21); Keys(x + 17, y + 4, hintKeys, 0); pen.Text(Face.Small, x + 21 + kw, y + 4, hintText, White); }
            else { x += 2; Keys(x, y + 4, hintKeys, 0); pen.Text(Face.Small, x + kw + 5, y + 5, hintText, Deep); pen.Text(Face.Small, x + kw + 4, y + 4, hintText, White); }
        }
        int BossShake => PixelChoices.Shake && tHit < 5 ? Shake[tHit] : 0;
        bool Ready => gauge >= Full;

        // ---------------------------------------------------------------- one tag, stuck to the corner
        static readonly int[] SpotX = { 35, 54, 73 }, SpotY = { 9, 11, 8 };
        void DrawTag()
        {
            if (tBoss >= 0) BossStrip(); SkillTags(); Hint(true);
            pen.ox = PixelChoices.Shake && hp < was && tHp < 5 ? Shake[tHp] : 0; pen.Put(look.main, 6, 14);
            pen.Twine(20, 27, 8, 23, 1); pen.Twine(8, 23, -2, 21, 1); pen.Twine(20, 29, 9, 32, -1); pen.Twine(9, 32, -2, 31, -1);
            for (int i = 0; i < 2; i++) Moon(96 + i * 22, 19, i); for (int i = 0; i < 3; i++) Stamp(SpotX[i], SpotY[i], i, false); for (int i = 0; i < 3; i++) Stamp(SpotX[i], SpotY[i], i, true); pen.ox = 0;
            if (!PixelChoices.Clock) return; var c = LongClock ? clock6 : clock5; pen.Put(c, W - 8 - c.w, 12); Clock(W - c.w, 15, false);
        }
        double Rise(int late) => Ready ? Out(tReady - late, 5) : 1 - Out(tUse, 7);
        void SkillTags()
        {
            for (int i = 0; i < look.sign.Length; i++)
            {
                bool on = Ready, hit = skill == i && tSkill < 10, lit = on || hit; double r = Math.Max(0, Rise(i * 2)); int over = on && tReady < 20 ? R(3 * Math.Sin(Math.PI * Math.Min(1, Math.Max(0, (tReady - i * 2) / 8.0)))) : 0, up = 21 + R(26 * r) + over + (hit ? Jump[tSkill] : 0), x = W - 113 + i * 35, y = H - up;
                if (hit && tSkill < 2) { pen.Put(skilltagWhite, x, y); continue; }
                pen.Put(lit ? look.skilltags[i] : skilltagOff[i], x, y); pen.Put(lit ? look.sign[i] : look.signOff[i], x + 8, y + 14); Keys(x + 16 - KeysWidth(moves[i].keys) / 2, y + 32, moves[i].keys, lit ? 0 : 1);
            }
        }
        const int StripW = 300, StripH = 15;
        /// <summary>The strip between a and b (0 to 1). Where it was torn the edge is ragged.</summary>
        void Strip(int X0, int Y0, double a, double b, int dx, int dy, bool flat, bool lit)
        {
            int x0 = R(StripW * a), x1 = R(StripW * b), cap = a == 0 ? 40 : 0, w = x1 - x0 + cap; if (w < 2) return; bool ragged = b < 1 || a > 0; int X = X0 - cap + x0 + dx, Y = Y0 + dy; Part left = flat ? stripWhite : lit ? stripOn : stripOff, mid = lit ? midOn : midOff, end = lit ? endOn : endOff;
            for (int y = 0; y < StripH; y++)
            {
                int e = w - 1 - Jag[y], s = a > 0 ? Jag[(y + 4) % 15] : 0, z = ragged ? e + 1 : w, m = Math.Max(cap, s), c = Math.Min(cap, z); if (c > 0) pen.Cut(left, 0, y, c, 1, X, Y + y, c, 1);
                if (z > m)
                {
                    if (flat) pen.Rect(X + m, Y + y, z - m, 1, White); else pen.Cut(mid, 1, y, 1, 1, X + m, Y + y, z - m, 1);
                    if (!flat && a > 0 && s == 0 && y < 14 && (y < 5 || y > 9)) pen.Rect(X, Y + y, 1, 1, lit ? EdgeOn : EdgeOff);
                    if (!flat && lit && y >= 6 && y <= 8) for (int q = cap + (6 - x0 % 6) % 6; q < w - 2; q += 6) { int l = Math.Max(q, m), r = Math.Min(q + 3, z); pen.Rect(X + l, Y + y, r - l, 1, Red3); }
                    if (!flat && !ragged) pen.Cut(end, 0, y, 1, 1, X + w - 1, Y + y, 1, 1);
                }
                if (ragged && !flat && e >= cap && e >= s) { if (e - 2 >= s && e >= 2) pen.Rect(X + e - 2, Y + y, 1, 1, Paper2); int l = Math.Max(Math.Max(0, e - 1), s); pen.Rect(X + l, Y + y, e + 1 - l, 1, Paper4); }
            }
        }
        void BossStrip()
        {
            int X0 = W / 2 - 144, Y0 = H - 24, t = tBoss, gone = Fallen(14), sh = BossShake, a = X0 - 56, b = X0 + StripW + 18, y = Y0 + 7 + gone; double reach = Math.Min(1, (t + 1) / 6.0); if (gone > 200) return;
            int far = R((b - a) * reach); for (int x = a; x < a + far; x++) pen.Twine(x, y); pen.Put(knob, a - 3, y - 2); if (reach >= 1) pen.Put(knob, b - 2, y - 2);
            double v = boss / (double)bossMax, g = Math.Min(1, Math.Max(0, (t - 5) / 13.0)); if (t >= 5) Strip(X0, Y0, 0, g < 1 ? Math.Min(v, g) : v, sh, gone, false, open);
            if (reach >= 1 && g > .5) pen.Put(v > .5 ? pin : pinDone, X0 + StripW / 2 + (v > .5 ? sh : 0) - 3, y - 3);
            foreach (var p in torn) { int k = Math.Max(0, p.t - 1); if (p.t < 14 || p.t % 2 == 1) Strip(X0, Y0, p.from, p.to, R(k * .9), R(.36 * k * k - 1.6 * k), p.t < 2, false); }
            if (t < 9) return; int d = At(Stick, t - 9) + gone; Label(X0 + 2 + sh, Y0 - 13 + d, bossName); if (bossStamp != "") pen.Put(Sheet.Get(bossStamp), X0 - 22 + sh, Y0 - 11 + d);
        }
        int Fallen(int wait) { int g = Math.Min(60, Math.Max(0, tGone - wait)); return g * g; }

        // ---------------------------------------------------------------- hung on a string
        double Swing(int i, double kick = 0) { double t = hp < was ? tHp : 99; return .035 * Math.Sin(n * .16 + i * 1.1) + (t < 40 && PixelChoices.Shake ? .42 * Math.Exp(-t / 9) * Math.Cos(t * .62 + i * .5) : 0) + kick; }
        static int Rope(int x, int a, int b, int y0, int y1, int sag) { double t = (x - a) / (double)(b - a); return R(y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)); }
        struct Falling { public Part p; public int t, x, y, w, h; } readonly List<Falling> falling = new List<Falling>();
        void DrawHanging()
        {
            falling.Clear(); int Y(int x) => Rope(x, 0, 170, 6, 3, 7); for (int x = 0; x < 171; x++) pen.Twine(x, Y(x)); pen.Put(knob, 168, 1);
            for (int i = 0; i < 3; i++)
            {
                int x = 10 + i * 26, y = Y(x + 11), t = tHp; double th = Swing(i); bool on = i < hp; if (on && was <= i) t -= 2 * (i - was); on = on && t >= 0;
                if (on)
                {
                    bool fresh = was <= i && t < 3; if (fresh) y -= t == 0 ? 0 : t == 1 ? 3 : 1; if (hp == 1 && n % 14 < 3) th += .12;
                    pen.Lean(th, y); pen.Put(fresh ? stampcardWhite : look.stampcard, x, y); if (!fresh) pen.Put(look.stamps[i], x + 3, y + 9); pen.Straight();
                }
                else
                {
                    pen.Lean(th, y); pen.Put(rag23, x, y); pen.Straight(); int k = t > 3 ? t / 4 % 4 : 0;
                    if (was > i && hp <= i && t < 22) falling.Add(new Falling { p = look.fallStamp[i * 4 + k], t = t, x = x + R(t * 1.6), y = y + R(.42 * t * t - 1.5 * t) + 10 });
                }
            }
            for (int i = 0; i < 2; i++)
            {
                int x = 93 + i * 32, y = Y(x + 13); double th = Swing(i + 3, tFull < 30 ? .3 * Math.Exp(-tFull / 7.0) * Math.Cos(tFull * .7) : 0); pen.Lean(th, y); pen.Put(gauge - Full * i >= Full ? look.mooncard : mooncardOff, x, y); pen.Straight(); Moon(x + 4 + R(th * 19), y + 10, i);
            }
            int a = W - 104; int Z(int x) => Rope(x, a, W, 3, 6, 6); for (int x = a; x < W; x++) pen.Twine(x, Z(x)); pen.Put(knob, a - 3, 1);
            for (int i = 0; i < look.sign.Length; i++)
            {
                int x = W - 99 + i * 33, y = Z(x + 13); bool hit = skill == i && tSkill < 16; double th = Swing(i + 6, hit ? .5 * Math.Exp(-tSkill / 6.0) * Math.Cos(tSkill * .7) : 0); bool white = hit && tSkill < 2;
                pen.Lean(th, y); pen.Put(white ? skillcardWhite : Ready ? look.skillcard : hit ? skillcardLit : skillcardOff, x, y); if (!white) pen.Put(Ready || hit ? look.sign[i] : look.signOff[i], x + 6, y + 10); pen.Straight();
                Keys(x + 13 + R(th * 30) - (KeysWidth(moves[i].keys) - 1) / 2, y + 32, moves[i].keys, Ready ? 0 : 1);
            }
            if (PixelChoices.Clock) Clock(W - 165 - (LongClock ? 8 : 0), 9, true); if (tBoss >= 0) BossCards();
            foreach (var f in falling) if (f.t < 2) pen.Rect(f.x, f.y, f.p.w, f.p.h, White); else pen.Put(f.p, f.x, f.y);
            Hint(true);
        }
        void BossCards()
        {
            int a = W / 2 - 124, b = a + 256, t = tBoss, gone = Fallen(12); if (gone > 400) return; pen.oy = -(gone / 3); int Y(int x) => Rope(x, a, b, 3, 3, 9); double reach = Math.Min(1, (t + 1) / 6.0), v = boss * 10.0 / bossMax; int far = R((b - a) * reach); for (int x = a; x < a + far; x++) pen.Twine(x, Y(x)); pen.Put(knob, a - 2, 1); if (reach >= 1) pen.Put(knob, b - 3, 1);
            for (int i = 0; i < 10; i++)
            {
                int k = t - 5 - i; if (k < 0) continue; int x = a + 8 + i * 24, y = Y(x + 10) + At(Drop, k); double f = Math.Min(1, Math.Max(0, v - i)), th = .03 * Math.Sin(n * .14 + i * .8) + (tHit < 30 && PixelChoices.Shake ? .35 * Math.Exp(-tHit / 7.0) * Math.Cos(tHit * .7 + i * .4) : 0); pen.Lean(th, y);
                if (f == 0) pen.Put(rag21, x, y);
                else { int w = R(15 * f); pen.Put(open ? bosscardOn : bosscardOff, x, y); pen.Rect(x + 3, y + 10, w, 9, Red2); pen.Rect(x + 3, y + 10, w, 1, Red3); pen.Rect(x + 3, y + 18, w, 1, Red1); if (i >= 5) pen.Rect(x + 3, y + 13, w, 3, Red3); }
                pen.Straight(); int l = fall[i]; if (l < 18) falling.Add(new Falling { p = fallBoss[l > 3 ? l / 4 % 4 : 0], t = l, x = x + R(l * 1.2), y = Y(x + 10) + R(.42 * l * l - 1.2 * l) + 11 });
            }
            pen.oy = 0; if (t > 8) Label((a + b) / 2 - (pen.Width(Face.Bold, bossName) + 18) / 2, 40 + gone, bossName);
        }

        // ---------------------------------------------------------------- no paper behind
        void DrawBare()
        {
            for (int i = 0; i < 3; i++) pen.Rect(12 + i * 19, 10, 17, 20, Deep); for (int i = 0; i < 3; i++) Stamp(10 + i * 19, 8, i, false);
            for (int i = 0; i < 2; i++) { pen.Put(disc, 73 + i * 23, 8); Moon(74 + i * 23, 9, i); }
            for (int i = 0; i < 3; i++) Stamp(10 + i * 19, 8, i, true); if (PixelChoices.Clock) Clock(W - 63 - (LongClock ? 8 : 0), 10, true);
            if (Ready || tUse < 14) for (int i = 0; i < look.sign.Length; i++)
            {
                bool hit = skill == i && tSkill < 14; if (!Ready && !hit) continue; int x = W - 110 + i * 36, y = H - 38 - (hit ? R(5 * Math.Sin(Math.PI * Math.Min(1, tSkill / 10.0))) : 0) + R(10 * (1 - Out(tReady, 5)));
                pen.Put(look.signShade[i], x + 8, y + 1); pen.Put(look.sign[i], x + 7, y); int w = KeysWidth(moves[i].keys) - 1; if (Ready) Keys(x + 14 - w / 2, y + 18, moves[i].keys, 2);
            }
            int gone = Fallen(12); if (tBoss >= 0 && gone <= 200)
            {
                int sh = BossShake, x = W / 2 - 130 + sh, y = H - 20 + gone, w = 260; double v = boss / (double)bossMax, l = lag / bossMax, g = tBoss < 20 ? Math.Max(0, Math.Min(1, (tBoss - 6) / 14.0)) : 1; int V = R(w * Math.Min(v, g)), L = R(w * Math.Min(l, g));
                pen.Rect(x - 1, y - 1, w + 3, 8, Deep); pen.Rect(x, y, w, 5, Black); pen.Rect(x, y, L, 5, Paper4); pen.Rect(x, y, V, 5, Red2); pen.Rect(x, y, V, 1, Red3); pen.Rect(x, y + 4, V, 1, Red1); if (V > 1) pen.Rect(x + V - 1, y, 1, 5, White); if (open) for (int i = 0; i < V; i += 6) pen.Rect(x + i, y + 1, 3, 3, Red3);
                pen.Put(boss * 2 <= bossMax ? pinDone : pin, x + w / 2 - 3, y); pen.Text(Face.Bold, x + 1, y - 16, bossName, Deep); pen.Text(Face.Bold, x, y - 17, bossName, White);
            }
            Hint(false);
        }
    }
}
