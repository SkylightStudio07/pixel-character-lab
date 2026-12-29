using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace PixelUI
{
    /// <summary>One part on the sheet, in dots from the upper left corner, and the borders that do not stretch.</summary>
    sealed class Part { public int x, y, w, h, l, t, r, b; }

    /// <summary>All parts of the UI, on one picture.</summary>
    static class Sheet
    {
        static readonly Dictionary<string, Part> parts = new Dictionary<string, Part>(); static Texture2D texture;
        public static Texture2D Texture { get { if (!texture) Load(); return texture; } }
        static void Load()
        {
            parts.Clear();
            foreach (var s in Resources.LoadAll<Sprite>("PixelUI/parts"))
            {
                texture = s.texture; var r = s.rect; var b = s.border;
                parts[s.name] = new Part { x = (int)r.x, y = (int)(texture.height - r.yMax), w = (int)r.width, h = (int)r.height, l = (int)b.x, b = (int)b.y, r = (int)b.z, t = (int)b.w };
            }
            if (!texture) throw new InvalidOperationException("Pixel UI: Resources/PixelUI/parts.png was not found");
        }
        public static Part Get(string name) { if (!texture) Load(); if (parts.TryGetValue(name, out var p)) return p; throw new ArgumentException("Pixel UI: there is no part called " + name); }
        public static bool Has(string name) { if (!texture) Load(); return parts.ContainsKey(name); }
        public static Part[] Row(string name, int n) { var a = new Part[n]; for (int i = 0; i < n; i++) a[i] = Get(name + i); return a; }
    }

    /// <summary>Huge: the small one three times as large, for a title without a picture of its own.</summary>
    enum Face { Body, Bold, Small, Huge }

    /// <summary>Draws parts of the sheet, whole dots only. Made by PixelScreen.</summary>
    [AddComponentMenu(""), RequireComponent(typeof(CanvasRenderer))]
    sealed class PixelPainter : MaskableGraphic
    {
        struct Quad { public float x, y, w, h, u, v, uw, vh; public Color32 c; }
        readonly List<Quad> quads = new List<Quad>(256);
        /// <summary>Another picture than the sheet of the UI: a portrait.</summary>
        public Texture2D sheet;
        public override Texture mainTexture => sheet ? sheet : Sheet.Texture;
        public int Count => quads.Count;
        public void Clear() => quads.Clear();
        public void Add(int x, int y, int w, int h, float sx, float sy, float sw, float sh, Color32 c)
        {
            if (w <= 0 || h <= 0) return; var t = mainTexture; float W = t.width, H = t.height;
            quads.Add(new Quad { x = x, y = -y, w = w, h = h, u = sx / W, v = 1 - sy / H, uw = sw / W, vh = sh / H, c = c });
        }
        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear();
            for (int i = 0; i < quads.Count; i++)
            {
                var q = quads[i]; int n = i * 4;
                vh.AddVert(new Vector3(q.x, q.y), q.c, new Vector2(q.u, q.v)); vh.AddVert(new Vector3(q.x + q.w, q.y), q.c, new Vector2(q.u + q.uw, q.v));
                vh.AddVert(new Vector3(q.x + q.w, q.y - q.h), q.c, new Vector2(q.u + q.uw, q.v - q.vh)); vh.AddVert(new Vector3(q.x, q.y - q.h), q.c, new Vector2(q.u, q.v - q.vh));
                vh.AddTriangle(n, n + 1, n + 2); vh.AddTriangle(n, n + 2, n + 3);
            }
        }
    }

    /// <summary>Writes in one font at one size, letters on whole dots. Made by PixelScreen.</summary>
    [AddComponentMenu(""), RequireComponent(typeof(CanvasRenderer))]
    sealed class PixelWriter : MaskableGraphic
    {
        struct Run { public int x, y; public string s; public Color32 c; }
        readonly List<Run> runs = new List<Run>(16); readonly System.Text.StringBuilder all = new System.Text.StringBuilder();
        Font font; int size, ascent; bool filling;
        public void Use(Font f, int size, int ascent) { font = f; this.size = size; this.ascent = ascent; }
        public override Texture mainTexture { get { var t = font ? font.material.mainTexture : null; if (t && t.filterMode != FilterMode.Point) t.filterMode = FilterMode.Point; return t ? t : base.mainTexture; } }
        public int Count => runs.Count;
        public void Clear() => runs.Clear();
        public void Add(int x, int y, string s, Color32 c) { if (!string.IsNullOrEmpty(s)) runs.Add(new Run { x = x, y = y, s = s, c = c }); }
        public int Width(string s) { font.RequestCharactersInTexture(s, size); int w = 0; foreach (char ch in s) if (font.GetCharacterInfo(ch, out var i, size)) w += i.advance; return w; }
        protected override void OnEnable() { base.OnEnable(); Font.textureRebuilt += Rebuilt; }
        protected override void OnDisable() { Font.textureRebuilt -= Rebuilt; base.OnDisable(); }
        void Rebuilt(Font f) { if (f != font || filling || !this) return; if (CanvasUpdateRegistry.IsRebuildingGraphics() || CanvasUpdateRegistry.IsRebuildingLayout()) UpdateGeometry(); else SetAllDirty(); }
        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear(); if (!font || runs.Count == 0) return;
            all.Clear(); foreach (var r in runs) all.Append(r.s); filling = true; font.RequestCharactersInTexture(all.ToString(), size); filling = false; int n = 0;
            foreach (var r in runs)
            {
                int x = r.x, y = -(r.y + ascent);
                foreach (char ch in r.s)
                {
                    if (!font.GetCharacterInfo(ch, out var i, size)) continue;
                    if (i.glyphWidth > 0 && i.glyphHeight > 0)
                    {
                        vh.AddVert(new Vector3(x + i.minX, y + i.maxY), r.c, i.uvTopLeft); vh.AddVert(new Vector3(x + i.maxX, y + i.maxY), r.c, i.uvTopRight); vh.AddVert(new Vector3(x + i.maxX, y + i.minY), r.c, i.uvBottomRight); vh.AddVert(new Vector3(x + i.minX, y + i.minY), r.c, i.uvBottomLeft);
                        vh.AddTriangle(n, n + 1, n + 2); vh.AddTriangle(n, n + 2, n + 3); n += 4;
                    }
                    x += i.advance;
                }
            }
        }
    }

    /// <summary>Draws with the upper left corner as 0, 0 and y downwards. Letters lie on the parts of their layer.</summary>
    sealed class Pen
    {
        static readonly Color32 White = new Color32(255, 255, 255, 255); static readonly string[] one = new string[128];
        readonly PixelPainter[] parts; readonly PixelWriter[,] words; readonly GameObject root; readonly Part dot = Sheet.Get("dot"); int layer; bool leaning; double lean; int leanFrom;
        /// <summary>Added to every place.</summary>
        public int ox, oy;

        public Pen(Transform parent, string name, int layers, Font[] fonts)
        {
            root = Make(parent, name).gameObject; parts = new PixelPainter[layers]; words = new PixelWriter[layers, 4];
            for (int i = 0; i < layers; i++)
            {
                parts[i] = Make(root.transform, "parts").gameObject.AddComponent<PixelPainter>(); parts[i].raycastTarget = false;
                for (int f = 0; f < 4; f++) { var w = words[i, f] = Make(root.transform, ((Face)f).ToString()).gameObject.AddComponent<PixelWriter>(); w.raycastTarget = false; int size = f == 0 ? 15 : f == 3 ? 36 : 12; w.Use(fonts[Math.Min(f, 2)], size, f == 0 ? BodyAscent : SmallAscent * size / 12); }
            }
        }
        public const int BodyAscent = 15, SmallAscent = 12;
        public static PixelPainter Painter(Transform parent, string name) { var p = Make(parent, name).gameObject.AddComponent<PixelPainter>(); p.raycastTarget = false; return p; }
        static RectTransform Make(Transform parent, string name)
        {
            var r = (RectTransform)new GameObject(name, typeof(RectTransform)) { hideFlags = HideFlags.DontSave, layer = parent.gameObject.layer }.transform;
            r.SetParent(parent, false); r.anchorMin = Vector2.zero; r.anchorMax = Vector2.one; r.pivot = new Vector2(0, 1); r.offsetMin = r.offsetMax = Vector2.zero; return r;
        }
        public void Begin() { foreach (var p in parts) p.Clear(); foreach (var w in words) w.Clear(); layer = 0; ox = oy = 0; leaning = false; }
        public void End() { foreach (var p in parts) p.SetVerticesDirty(); foreach (var w in words) w.SetAllDirty(); }
        public void Layer(int i) => layer = i;
        /// <summary>What follows hangs from the row y: the further down a row, the further it leans.</summary>
        public void Lean(double th, int y) { leaning = true; lean = th; leanFrom = y; }
        public void Straight() => leaning = false;
        int Shift(int y) => (int)Math.Round(Math.Max(-8, Math.Min(8, lean * (y - leanFrom))));

        void Quad(int x, int y, int w, int h, float sx, float sy, float sw, float sh, Color32 c)
        {
            x += ox; y += oy; if (!leaning) { parts[layer].Add(x, y, w, h, sx, sy, sw, sh, c); return; }
            int from = 0, d = Shift(y - oy); float step = sh / h;
            for (int r = 1; r <= h; r++) { int e = r < h ? Shift(y - oy + r) : int.MinValue; if (e == d) continue; parts[layer].Add(x + d, y + from, w, r - from, sx, sy + from * step, sw, (r - from) * step, c); from = r; d = e; }
        }
        public void Put(Part p, int x, int y) => Quad(x, y, p.w, p.h, p.x, p.y, p.w, p.h, White);
        public void Tint(Part p, int x, int y, Color32 c, bool mirror = false) => Quad(x, y, p.w, p.h, mirror ? p.x + p.w : p.x, p.y, mirror ? -p.w : p.w, p.h, c);
        /// <summary>Coloured and stretched sideways between its borders.</summary>
        public void Tint(Part p, int x, int y, int w, Color32 c) { Quad(x, y, p.l, p.h, p.x, p.y, p.l, p.h, c); Quad(x + p.l, y, w - p.l - p.r, p.h, p.x + p.l, p.y, p.w - p.l - p.r, p.h, c); Quad(x + w - p.r, y, p.r, p.h, p.x + p.w - p.r, p.y, p.r, p.h, c); }
        /// <summary>A piece of a part, stretched to w x h.</summary>
        public void Cut(Part p, int sx, int sy, int sw, int sh, int x, int y, int w, int h) => Quad(x, y, w, h, p.x + sx, p.y + sy, sw, sh, White);
        /// <summary>In nine pieces: the borders keep their size.</summary>
        public void Put(Part p, int x, int y, int w, int h)
        {
            if (w <= 0) w = p.w; if (h <= 0) h = p.h; if (w == p.w && h == p.h) { Put(p, x, y); return; }
            int mw = p.w - p.l - p.r, mh = p.h - p.t - p.b;
            for (int j = 0; j < 3; j++) for (int i = 0; i < 3; i++)
                Quad(x + (i == 0 ? 0 : i == 1 ? p.l : w - p.r), y + (j == 0 ? 0 : j == 1 ? p.t : h - p.b), i == 0 ? p.l : i == 1 ? w - p.l - p.r : p.r, j == 0 ? p.t : j == 1 ? h - p.t - p.b : p.b, p.x + (i == 0 ? 0 : i == 1 ? p.l : p.w - p.r), p.y + (j == 0 ? 0 : j == 1 ? p.t : p.h - p.b), i == 0 ? p.l : i == 1 ? mw : p.r, j == 0 ? p.t : j == 1 ? mh : p.b, White);
        }
        public void Rect(int x, int y, int w, int h, Color32 c) { if (w > 0 && h > 0) Quad(x, y, w, h, dot.x + 1, dot.y + 1, 2, 2, c); }
        Image picture;
        /// <summary>A picture that is not on the sheet, one dot for one of its pixels. Null: none. Lies on everything of this pen.</summary>
        public void Picture(Sprite s, int x, int y)
        {
            if (!picture) { if (!s) return; picture = Make(root.transform, "picture").gameObject.AddComponent<Image>(); picture.raycastTarget = false; var t = picture.rectTransform; t.anchorMin = t.anchorMax = new Vector2(0, 1); }
            picture.enabled = s; if (!s) return; picture.sprite = s; picture.rectTransform.sizeDelta = s.rect.size; picture.rectTransform.anchoredPosition = new Vector2(x + ox, -y - oy);
        }
        /// <summary>A time in letters of one width, so that it does not tremble. Returns its width.</summary>
        public static int DigitsWidth(string s) { int w = 0; foreach (char c in s) w += c >= '0' && c <= '9' ? 8 : 5; return w; }
        public void Digits(int x, int y, string s, Color32 c) { foreach (char ch in s) { int w = ch >= '0' && ch <= '9' ? 8 : 5; Letter(Face.Bold, x + ((w - Width(Face.Bold, One(ch))) >> 1), y, ch, c); x += w; } }
        public int Width(Face f, string s) => words[0, (int)f].Width(s);
        public void Text(Face f, int x, int y, string s, Color32 c) => words[layer, (int)f].Add(x + ox, y + oy, s, c);
        public void Letter(Face f, int x, int y, char ch, Color32 c) => Text(f, x, y, One(ch), c);
        public static string One(char ch) => ch < 128 ? one[ch] ?? (one[ch] = ch.ToString()) : ch.ToString();

        // --- twine: two dots thick, light and dark strands
        static readonly Color32 T0 = Hex(0xd6b98c), T1 = Hex(0x8f6a5c), T2 = Hex(0x6f4a52);
        public void Twine(int x, int y) { Rect(x, y, 1, 1, ((x + ox + y + oy) & 3) < 3 ? T0 : T1); Rect(x, y + 1, 1, 1, T2); }
        public void Twine(int x0, int y0, int x1, int y1, double sag)
        {
            int n = Math.Max(1, Math.Max(Math.Abs(x1 - x0), Math.Abs(y1 - y0)));
            for (int i = 0; i <= n; i++) { double t = i / (double)n; Twine((int)Math.Round(x0 + (x1 - x0) * t), (int)Math.Round(y0 + (y1 - y0) * t + sag * 4 * t * (1 - t))); }
        }
        public static Color32 Hex(int v, int a = 255) => new Color32((byte)(v >> 16), (byte)(v >> 8), (byte)v, (byte)a);
        public static Color32 Hex(string s) => Hex(Convert.ToInt32(s.Substring(1), 16));
    }
}
