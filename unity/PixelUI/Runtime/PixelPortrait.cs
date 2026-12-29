using System;
using System.Collections.Generic;
using UnityEngine;

namespace PixelUI
{
    /// <summary>What a portrait feels. Startled jumps a little.</summary>
    public enum PixelFace { Calm, Smile, Glad, Sly, Worried, Annoyed, Startled, Quiet }

    /// <summary>
    /// A person beside the dialogue window, in parts: sprites of one picture, each with its pivot where the upper left corner of the whole portrait would be.
    /// Names: body, and if there are any: behind (does not breathe), blush, eyes_..., mouth_..., brows_..., lock0_0 to lock0_4 (a loose lock of hair from left to right), lock1_0 and so on.
    /// eyes_half and eyes_closed are the blink. Create > Pixel UI > Portrait.
    /// </summary>
    [CreateAssetMenu(menuName = "Pixel UI/Portrait", fileName = "Portrait")]
    public class PixelPortrait : ScriptableObject
    {
        [Serializable] public class Look
        {
            public PixelFace face;
            [Tooltip("The part eyes_...")] public string eyes = "open";
            [Tooltip("The part brows_...")] public string brows = "calm";
            [Tooltip("The part mouth_... while the person is silent")] public string mouth = "shut";
            [Tooltip("The mouths while the person talks, one after the other")] public string[] talk = { "talk", "shut" };
            public bool blush;
            [Tooltip("Eyes that are closed anyway do not blink")] public bool still;
        }
        [Tooltip("All sprites of the picture")] public Sprite[] parts = new Sprite[0];
        [Tooltip("Of the whole portrait, in dots")] public Vector2Int size = new Vector2Int(200, 208);
        [Tooltip("Dots between the portrait and the edge of the screen")] public int margin = 8;
        [Tooltip("The rows above this one rise and fall by one dot. 0: no breathing")] public int breath = 200;
        [Tooltip("One line for a feeling. A feeling without a line looks like the first one")] public Look[] looks = { new Look() };

        internal sealed class Piece { public int sx, sy, w, h, x, y; }
        Dictionary<string, Piece> pieces; Texture2D sheet; Piece[][] locks;
        internal Texture2D Sheet { get { Load(); return sheet; } }
        internal Piece[][] Locks { get { Load(); return locks; } }
        internal Piece Get(string name) { Load(); return pieces.TryGetValue(name, out var p) ? p : null; }
        internal Look Find(PixelFace f) { foreach (var l in looks) if (l.face == f) return l; return looks.Length > 0 ? looks[0] : new Look(); }
        void OnEnable() => pieces = null;
        void OnValidate() => pieces = null;
        void Load()
        {
            if (pieces != null && sheet) return; pieces = new Dictionary<string, Piece>(); sheet = null;
            foreach (var s in parts)
            {
                if (!s) continue; if (!sheet) sheet = s.texture; else if (sheet != s.texture) { Debug.LogError($"Pixel UI: the parts of the portrait {name} are on more than one picture", this); continue; }
                var r = s.packed ? s.textureRect : s.rect; var o = s.packed ? s.textureRectOffset : Vector2.zero;
                pieces[s.name] = new Piece { sx = Mathf.RoundToInt(r.x), sy = Mathf.RoundToInt(sheet.height - r.yMax), w = Mathf.RoundToInt(r.width), h = Mathf.RoundToInt(r.height), x = Mathf.RoundToInt(o.x - s.pivot.x), y = Mathf.RoundToInt(s.pivot.y - o.y - r.height) };
            }
            var all = new List<Piece[]>(); for (int i = 0; pieces.ContainsKey($"lock{i}_0"); i++) { var l = new Piece[5]; for (int k = 0; k < 5; k++) l[k] = Get($"lock{i}_{k}"); all.Add(l); } locks = all.ToArray();
        }
    }

    /// <summary>One of the two places for a portrait: the captain's on the left, the courier's on the right. One step is 50 ms.</summary>
    sealed class Bust
    {
        const int Lit = 3, LeaveTime = 5; static readonly double[] In = { 1, .5, .24, .1, .03, -.01, 0 }; static readonly int[] Hop = { 0, 3, 5, 4, 1, 0 };
        readonly PixelPainter painter; readonly bool right; PixelPortrait art, given; PixelPortrait.Look look; PixelFace face; int time, age, light, blink, wait, hop; uint seed; bool here, leaving; string mouth;
        (Texture2D, PixelPortrait.Look, string, string, int, int, int, int, int, int) last; bool empty = true;

        public Bust(PixelPainter painter, bool right) { this.painter = painter; this.right = right; seed = right ? 7u : 3u; }
        /// <summary>Null: the one of the style.</summary>
        public void Give(PixelPortrait p) { if (p == given) return; given = p; if (here) { var f = face; here = false; Feel(f, light == Lit); } }
        public void Feel(PixelFace f, bool speaks)
        {
            var s = PixelChoices.Style; var p = given; if (!p && s.portraits) { p = right ? s.courier : s.captain; if (!p) p = Resources.Load<PixelPortrait>(right ? "PixelUI/Courier" : "PixelUI/Captain"); } if (!p) { here = false; return; }
            bool fresh = !here || leaving || p != art; art = p; var l = p.Find(f); if (!fresh && f == face) return;
            if (fresh) { here = true; leaving = false; age = 0; light = speaks ? Lit : 0; blink = 0; wait = Pause(); hop = 0; } else { blink = l.still || look.still || f == PixelFace.Startled ? 0 : 2; wait = Pause(); if (f == PixelFace.Startled) hop = 1; }
            face = f; look = l; mouth = l.mouth;
        }
        public void Leave() { if (!here || leaving) return; leaving = true; age = 0; }
        public void Gone() { here = false; light = 0; }
        int Pause() { seed = seed * 1103515245u + 12345u; int r = (int)(seed >> 16 & 0x7fff); return r % 7 == 0 ? 6 : 45 + r % 50; }

        /// <summary>speaks: it is this person's line. talk: which mouth, or -1 while no letter appears.</summary>
        public void Step(bool speaks, int talk)
        {
            if (!here) return; time++; age++; if (leaving && age >= LeaveTime) { here = false; return; }
            light = Math.Max(0, Math.Min(Lit, light + (speaks ? 1 : -1))); if (hop > 0 && ++hop >= Hop.Length) hop = 0;
            if (blink > 0) { if (++blink > 4) { blink = 0; wait = Pause(); } } else if (!look.still && --wait <= 0) blink = 1;
            mouth = speaks && talk >= 0 && look.talk != null && look.talk.Length > 0 ? look.talk[talk % look.talk.Length] : look.mouth;
        }

        /// <summary>floor: the row of the screen where the portrait ends. cut: nothing is drawn below this row.</summary>
        public void Draw(int W, int floor, int cut, bool show, bool covered)
        {
            if (!show || !here) { if (!empty) { painter.Clear(); painter.SetVerticesDirty(); empty = true; } return; }
            string eyes = blink == 0 ? look.eyes : blink == 2 || blink == 3 ? "closed" : "half"; int side = right ? 1 : -1, out_ = art.size.x + art.margin, k = Math.Min(age, In.Length - 1);
            int x = (right ? W - art.margin - art.size.x : art.margin) + side * (Lit - light + (int)Math.Round(out_ * (leaving ? age / (double)LeaveTime : In[k]))), y = floor - art.size.y - Hop[hop], up = art.breath > 0 && (time + (right ? 0 : 9)) / 22 % 2 == 1 ? 1 : 0, sway = 0;
            var locks = art.Locks; for (int i = 0; i < locks.Length; i++) sway = sway * 5 + 2 + (int)Math.Round(1.6 * Math.Sin(2 * Math.PI * (time / 72.0 + i % 6 * .17 + (right ? 0 : .4))));
            double lit = light / (double)Lit, r = .5 + .5 * lit, b = .66 + .34 * lit; if (covered) { r *= .55; b *= .65; } var c = new Color32((byte)Math.Round(255 * r), (byte)Math.Round(255 * r), (byte)Math.Round(255 * b), 255);
            var now = (art.Sheet, look, eyes, mouth, x, y, up, sway, c.r << 8 | c.b, cut); if (!empty && now.Equals(last)) return; last = now; empty = false;
            if (painter.sheet != art.Sheet) { painter.sheet = art.Sheet; painter.SetMaterialDirty(); } painter.Clear();
            void Put(PixelPortrait.Piece p, int breath)
            {
                if (p == null) return; int split = breath > 0 ? art.breath : 0;
                void Rows(int from, int to, int dy) { from = Math.Max(from, p.y); to = Math.Min(Math.Min(to, p.y + p.h), cut - y - dy); if (to > from) painter.Add(x + p.x, y + from + dy, p.w, to - from, p.sx, p.sy + from - p.y, p.w, to - from, c); }
                if (split > 0) { Rows(int.MinValue, split, 1); Rows(split + 1, int.MaxValue, 0); } else Rows(int.MinValue, int.MaxValue, 0);
            }
            Put(art.Get("behind"), 0); Put(art.Get("body"), up); if (look.blush) Put(art.Get("blush"), up); Put(art.Get("eyes_" + eyes) ?? art.Get("eyes_" + look.eyes), up); Put(art.Get("mouth_" + mouth), up); Put(art.Get("brows_" + look.brows), up);
            for (int i = locks.Length - 1, s = sway; i >= 0; i--) { order[i % order.Length] = s % 5; s /= 5; }
            for (int i = 0; i < locks.Length; i++) Put(locks[i][order[i % order.Length]], up);
            painter.SetVerticesDirty();
        }
        readonly int[] order = new int[12];
    }
}
