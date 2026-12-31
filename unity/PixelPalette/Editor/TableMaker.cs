using System.Collections.Generic; using System.IO; using System.Linq; using UnityEditor; using UnityEngine; using UnityEngine.Experimental.Rendering;

namespace PixelPalette
{
    /// <summary>Assets > Pixel Palette: makes the table for the selected pictures, or sets up a picture you drew as a table.</summary>
    public static class TableMaker
    {
        const string Menu = "Assets/Pixel Palette/"; static Texture2D[] Selected => Selection.GetFiltered<Texture2D>(SelectionMode.Assets);
        [MenuItem(Menu + "Make Table", true)] static bool CanMake() => Selected.Length > 0; [MenuItem(Menu + "Use as Table", true)] static bool CanUse() => Selected.Length > 0;
        [MenuItem(Menu + "Use as Table")] static void Use() { foreach (var t in Selected) Settle(AssetDatabase.GetAssetPath(t)); }
        [MenuItem(Menu + "Make Table")] static void MakeSelected() { var t = Make(Selected); if (t) { Selection.activeObject = t; EditorGUIUtility.PingObject(t); } }

        /// <summary>One table for all these pictures, beside the first one: its colours in the top row and the same again below, for you to change. If the table is there already, it only gets the colours it does not have yet, on the right.</summary>
        public static Texture2D Make(params Texture2D[] pictures)
        {
            pictures = pictures.OrderBy(AssetDatabase.GetAssetPath).ToArray(); var first = AssetDatabase.GetAssetPath(pictures[0]); string path = Path.Combine(Path.GetDirectoryName(first), Path.GetFileNameWithoutExtension(first) + "_table.png").Replace('\\', '/');
            var found = new HashSet<int>(); foreach (var p in pictures) { if (AssetDatabase.GetAssetPath(p) == path) continue; if (GraphicsFormatUtility.IsCompressedFormat(p.graphicsFormat)) { Debug.LogError($"Pixel Palette: {p.name} is compressed. Set its Compression to None and try again.", p); return null; } foreach (var c in Read(p)) if (c.a > 0) found.Add(c.r << 16 | c.g << 8 | c.b); }
            var old = new Texture2D(2, 2); bool there = File.Exists(path) && old.LoadImage(File.ReadAllBytes(path)); int wide = there ? old.width : 0, high = there ? Mathf.Max(2, old.height) : 2; var was = there ? old.GetPixels32() : new Color32[0]; for (int x = 0; x < wide; x++) { var c = was[(old.height - 1) * wide + x]; if (c.a > 0) found.Remove(c.r << 16 | c.g << 8 | c.b); }
            if (wide + found.Count > 4096) { Debug.LogError($"Pixel Palette: {found.Count} colours. A table holds up to 4096.", pictures[0]); return null; }
            if (found.Count > 0)
            {
                var add = found.Select(k => new Color32((byte)(k >> 16), (byte)(k >> 8), (byte)k, 255)).OrderBy(Family).ThenBy(c => 299 * c.r + 587 * c.g + 114 * c.b).ToArray(); int all = wide + add.Length, up = there ? high - old.height : 0; var q = new Color32[all * high];
                for (int y = 0; y < high; y++) for (int x = 0; x < all; x++) q[y * all + x] = x >= wide ? add[x - wide] : y < up ? default : was[(y - up) * wide + x];
                var t = new Texture2D(all, high, TextureFormat.RGBA32, false); t.SetPixels32(q); File.WriteAllBytes(path, t.EncodeToPNG()); Object.DestroyImmediate(t); AssetDatabase.ImportAsset(path);
            }
            Object.DestroyImmediate(old); Settle(path); Debug.Log($"Pixel Palette: {path}, {(there ? $"{found.Count} new colours" : $"{found.Count} colours")}. Row 1 is there for you to change; for more rows, make the canvas higher at the bottom."); return AssetDatabase.LoadAssetAtPath<Texture2D>(path);
        }

        /// <summary>The import settings a table needs.</summary>
        public static void Settle(string path)
        {
            if (!(AssetImporter.GetAtPath(path) is TextureImporter i)) return; i.textureType = TextureImporterType.Default; i.textureShape = TextureImporterShape.Texture2D; i.sRGBTexture = true; i.alphaIsTransparency = false; i.alphaSource = TextureImporterAlphaSource.FromInput; i.isReadable = true; i.mipmapEnabled = false;
            i.npotScale = TextureImporterNPOTScale.None; i.filterMode = FilterMode.Point; i.wrapMode = TextureWrapMode.Clamp; i.maxTextureSize = 4096; i.textureCompression = TextureImporterCompression.Uncompressed; foreach (var n in new[] { "Standalone", "Android", "iPhone", "WebGL" }) i.ClearPlatformTextureSettings(n); i.SaveAndReimport();
        }

        static float Family(Color32 c) { Color.RGBToHSV(c, out float h, out float s, out _); return s < .12f ? -1 : Mathf.Floor(Mathf.Repeat(h + 1 / 24f, 1) * 12); }      // greys first, then one hue after the other, each from dark to light
        static Color32[] Read(Texture2D t)
        {
            var rt = RenderTexture.GetTemporary(t.width, t.height, 0, RenderTextureFormat.ARGB32, GraphicsFormatUtility.IsSRGBFormat(t.graphicsFormat) ? RenderTextureReadWrite.sRGB : RenderTextureReadWrite.Linear); var was = RenderTexture.active; Graphics.Blit(t, rt); RenderTexture.active = rt;
            var o = new Texture2D(t.width, t.height, TextureFormat.RGBA32, false); o.ReadPixels(new Rect(0, 0, t.width, t.height), 0, 0); RenderTexture.active = was; RenderTexture.ReleaseTemporary(rt); var q = o.GetPixels32(); Object.DestroyImmediate(o); return q;
        }
    }
}
