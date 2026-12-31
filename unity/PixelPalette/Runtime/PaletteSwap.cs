// Ported from Wet Pixels (palette.py, palette.gdshader): Copyright (c) 2026 Dead Internet Studios, MIT License, see LICENSE.md.
using System; using System.Collections.Generic; using System.Linq; using UnityEngine; using UnityEngine.Experimental.Rendering;

namespace PixelPalette
{
    /// <summary>Shows a sprite in the colours of another row of its table. Turn goes to a row in some seconds; row, from and arrived can also be set or animated by hand.</summary>
    [AddComponentMenu("Pixel Palette/Palette Swap"), DefaultExecutionOrder(9002), ExecuteAlways, DisallowMultipleComponent]
    public class PaletteSwap : MonoBehaviour
    {
        public enum Way { Everywhere, Up, Down, Right, Left, Picture }

        [Tooltip("One colour a column: the top row has the colours of the picture, every row below another set. An empty dot leaves the colour as it is")] public Texture2D table;
        [Tooltip("0: the picture as it is drawn. 1: the first row below it"), Min(0)] public int row;
        [Header("While it changes")]
        [Tooltip("The row the change comes from"), Min(0)] public int from;
        [Tooltip("How far the change has come. 1: it is over"), Range(0, 1)] public float arrived = 1;
        [Tooltip("Everywhere: all dots fade together. The others spread over the figure; Right and Left as in the picture, so they turn with Flip X. Picture: dark dots first")] public Way way;
        [Tooltip("1: every dot changes at once when it is reached. Higher: it fades, so colours appear that are not in the table. Not for Everywhere"), Range(1, 255)] public int softness = 1;
        [Tooltip("For the way Picture: a grey picture, as large as one drawing, in the order the change goes. Laid on the lower left corner of the drawing")] public Texture2D arrival;

        static readonly int Rows = Shader.PropertyToID("_PaletteRows"), Cell = Shader.PropertyToID("_PaletteCell"), Ways = Shader.PropertyToID("_PaletteWay"), KeysId = Shader.PropertyToID("_PaletteKeys"), Arrival = Shader.PropertyToID("_PaletteArrival"), Colours = Shader.PropertyToID("_PaletteColours");
        static readonly Dictionary<Texture2D, (Hash128 state, Texture2D keys)> made = new Dictionary<Texture2D, (Hash128, Texture2D)>(); static readonly HashSet<Texture> looked = new HashSet<Texture>();
        static readonly string[] plain = { "Sprites/Default", "Universal Render Pipeline/2D/Sprite-Lit-Default", "Universal Render Pipeline/2D/Sprite-Unlit-Default" };
        Renderer own; MaterialPropertyBlock with; float pace; bool held; Vector2 corner, size; (Texture2D, Texture2D, Vector4, Vector4, Vector4) shown;

        /// <summary>Goes to another row, in so many seconds of game time.</summary>
        public void Turn(int to, float seconds = 0) { if (arrived >= .5f) from = row; row = to; arrived = seconds > 0 ? 0 : 1; pace = seconds > 0 ? 1 / seconds : 0; held = false; Show(); }

        void Reset() => Dress(); void OnEnable() { if (Application.isPlaying) Dress(); shown = default; Show(); }
        void OnValidate() { held = false; if (isActiveAndEnabled) Show(); }
        void OnDisable() { if (!own) return; own.GetPropertyBlock(with); with.SetVector(Rows, Vector4.zero); own.SetPropertyBlock(with); }
        void LateUpdate() { if (pace > 0 && Application.isPlaying) { arrived = Mathf.MoveTowards(arrived, 1, Time.deltaTime * pace); if (arrived >= 1) pace = 0; } Show(); }

        /// <summary>Puts the shader of this package on a sprite that still has the plain one.</summary>
        void Dress() { if (TryGetComponent(out own) && own.sharedMaterial && plain.Contains(own.sharedMaterial.shader.name)) own.sharedMaterial = Resources.Load<Material>("PixelPalette/Palette"); }

        void Show()
        {
            if (!own && !TryGetComponent(out own)) return; with ??= new MaterialPropertyBlock(); var keys = Keys(table); Vector4 rows = default, cell = default, to = default; var s = own is SpriteRenderer r ? r.sprite : null;
            if (s && looked.Add(s.texture) && GraphicsFormatUtility.IsCompressedFormat(s.texture.graphicsFormat)) Debug.LogWarning($"Pixel Palette: the picture {s.texture.name} is compressed, so its colours do not match the table. Set its Compression to None.", s.texture);
            if (keys)
            {
                bool all = way == Way.Everywhere || !s || s.packed && s.packingMode == SpritePackingMode.Tight || way == Way.Picture && !arrival; int last = keys.height - 1, span = all ? 256 : softness;
                rows = new Vector4(Mathf.Clamp(from, 0, last), Mathf.Clamp(row, 0, last), Mathf.Floor(Mathf.Clamp01(arrived) * (all ? 256 : 255 + span) + .5f), span); if (arrived >= 1) held = false;
                if (!all && arrived < 1)
                {
                    if (!held) { held = true; corner = -s.pivot; size = way == Way.Picture ? new Vector2(arrival.width, arrival.height) : s.rect.size; }      // stays with the first drawing, so that the edge does not jump while he moves
                    var at = s.textureRect.position - s.textureRectOffset + s.pivot + corner; cell = new Vector4(Mathf.Round(at.x), Mathf.Round(at.y), size.x, size.y);
                    to = way == Way.Up ? new Vector4(0, 1) : way == Way.Down ? new Vector4(0, -1, 1) : way == Way.Right ? new Vector4(1, 0) : way == Way.Left ? new Vector4(-1, 0, 1) : new Vector4(0, 0, 0, 1);
                }
            }
            var now = (keys, to.w > 0 ? arrival : null, rows, cell, to); if (now.Equals(shown)) return; shown = now;
            own.GetPropertyBlock(with); with.SetVector(Rows, rows); with.SetVector(Cell, cell); with.SetVector(Ways, to); if (keys) { with.SetTexture(KeysId, keys); with.SetFloat(Colours, keys.width); } if (to.w > 0) with.SetTexture(Arrival, arrival); own.SetPropertyBlock(with);
        }

        /// <summary>The table as the shader reads it: columns sorted by the colour in the top row, which is row 0 here, and empty dots filled. Made once for each table, and again when the table changes.</summary>
        static Texture2D Keys(Texture2D t)
        {
            if (!t) return null; var state = new Hash128(t.updateCount, (uint)t.width, (uint)t.height, 0);
#if UNITY_EDITOR
            state = t.imageContentsHash;
#endif
            if (made.TryGetValue(t, out var m)) { if (m.state == state) return m.keys; Kill(m.keys); } foreach (var gone in made.Keys.Where(k => !k).ToArray()) { Kill(made[gone].keys); made.Remove(gone); }
            made[t] = (state, null); if (!t.isReadable || GraphicsFormatUtility.IsCompressedFormat(t.graphicsFormat)) { Debug.LogError($"Pixel Palette: the table {t.name} cannot be read. Select it in the Project window and choose Assets > Pixel Palette > Use as Table.", t); return null; }
            int wide = t.width, high = t.height; var q = t.GetPixels32(); int Code(int x) { var c = q[(high - 1) * wide + x]; return c.r << 16 | c.g << 8 | c.b; }
            var columns = Enumerable.Range(0, wide).Where(x => q[(high - 1) * wide + x].a > 0).GroupBy(Code).OrderBy(g => g.Key).ToArray(); if (columns.Length == 0) return null;
            foreach (var g in columns) if (g.Count() > 1) Debug.LogWarning($"Pixel Palette: the colour #{g.Key:x6} is twice in the top row of {t.name}, columns {string.Join(" and ", g.Select(x => x + 1))}. The first one counts.", t);
            var keys = new Texture2D(columns.Length, high, TextureFormat.RGBA32, false, true) { name = t.name + " sorted", hideFlags = HideFlags.HideAndDontSave, filterMode = FilterMode.Point }; var o = new Color32[columns.Length * high];
            for (int y = 0; y < high; y++) for (int x = 0; x < columns.Length; x++) { int from = columns[x].First(); var c = q[(high - 1 - y) * wide + from]; o[y * columns.Length + x] = c.a > 0 ? c : q[(high - 1) * wide + from]; }
            keys.SetPixels32(o); keys.Apply(false); made[t] = (state, keys); return keys;
        }
        static void Kill(UnityEngine.Object o) { if (!o) return; if (Application.isPlaying) Destroy(o); else DestroyImmediate(o); }
    }
}
