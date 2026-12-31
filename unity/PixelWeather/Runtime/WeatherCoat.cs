// Ported from Wet Pixels (drift.py, drift.gdshader): Copyright (c) 2026 Dead Internet Studios, MIT License, see LICENSE.md.
using System.Collections.Generic; using UnityEngine;

namespace PixelWeather
{
    /// <summary>Snow you have painted yourself, finished and at its thickest, on a sprite of its own over the thing it lies on. It grows with Weather.cover from the first dots, and its painted edge moves along.
    /// Also good for icicles, frost or moss. Give it a Weather Face too, with Snow 0.</summary>
    [AddComponentMenu("Pixel Weather/Weather Coat"), DefaultExecutionOrder(9004), RequireComponent(typeof(SpriteRenderer)), DisallowMultipleComponent]
    public class WeatherCoat : MonoBehaviour
    {
        [Tooltip("Where the first snow lands: x and y in px from the lower left corner of the sprite, z when it starts, 1 to 255; 10 is about one px of growth. Empty: along the upper edge")] public Vector3Int[] pins = new Vector3Int[0];
        [Tooltip("What one px of growth costs. The higher, the slower it goes that way"), Range(1, 255)] public int up = 8; [Range(1, 255)] public int down = 12, left = 10, right = 10;
        [Tooltip("Weather.cover at which the first dot lies, and at which it is complete")] public Vector2 cover = new Vector2(.05f, 1);

        /// <summary>0 nothing, 255 all of it.</summary>
        public int Level { get; private set; } = -1;
        SpriteRenderer own; MaterialPropertyBlock with; Texture2D timing; Sprite last;

        void OnDisable() { if (own) own.SetPropertyBlock(null); last = null; Level = -1; } void OnDestroy() => PixelSky.Kill(timing);

        void LateUpdate()
        {
            var w = PixelSky.Current; if (!w) return; if (!own) { own = GetComponent<SpriteRenderer>(); with = new MaterialPropertyBlock(); } var s = own.sprite; if (!s) return;
            int level = Mathf.RoundToInt(255 * Mathf.Clamp01((w.now.cover - cover.x) / Mathf.Max(.001f, cover.y - cover.x))); if (level == Level && s == last) return;
            own.GetPropertyBlock(with);
            if (s != last)
            {
                last = s; var c = s.textureRect; int wide = (int)c.width, high = (int)c.height; PixelSky.Kill(timing); timing = new Texture2D(wide, high, TextureFormat.RGBA32, false, true) { hideFlags = HideFlags.HideAndDontSave, filterMode = FilterMode.Point };
                timing.SetPixels32(Pack(Spread(Cover(s, wide, high), wide, high), wide, high)); timing.Apply(false); with.SetTexture(Id.Timing, timing); with.SetVector(Id.Cell, new Vector4(c.x, c.y, wide, high));
            }
            Level = level; with.SetFloat(Id.Coat, level + 1); own.SetPropertyBlock(with);
        }

        /// <summary>The dots of the sprite that are painted. Read from the graphics card, so the texture needs no Read/Write.</summary>
        static bool[] Cover(Sprite s, int wide, int high)
        {
            var rt = RenderTexture.GetTemporary(s.texture.width, s.texture.height, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.Linear); var was = RenderTexture.active; Graphics.Blit(s.texture, rt); RenderTexture.active = rt;
            var t = new Texture2D(rt.width, rt.height, TextureFormat.RGBA32, false); t.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0); RenderTexture.active = was; RenderTexture.ReleaseTemporary(rt); int x = (int)s.textureRect.x, y = (int)s.textureRect.y, all = t.width;
            var q = t.GetPixels32(); PixelSky.Kill(t); var b = new bool[wide * high]; for (int i = 0; i < b.Length; i++) b[i] = q[(y + i / wide) * all + x + i % wide].a > 127; return b;
        }

        /// <summary>When the snow reaches each dot: it grows from the pins inside the painted outline, never across a gap.</summary>
        int[] Spread(bool[] on, int wide, int high)
        {
            const int Ring = 1024; var at = new int[on.Length]; var todo = new List<int>[Ring]; for (int k = 0; k < Ring; k++) todo[k] = new List<int>(); int open = 0, most = 1;
            void Put(int i, int t) { if (at[i] != 0 && at[i] <= t) return; at[i] = t; todo[t % Ring].Add(i); open++; }
            foreach (var p in pins) if (p.x >= 0 && p.y >= 0 && p.x < wide && p.y < high && on[p.y * wide + p.x]) Put(p.y * wide + p.x, Mathf.Clamp(p.z, 1, 255)); else Debug.LogWarning($"Weather Coat: the pin {p.x}, {p.y} is outside the painted snow.", this);
            if (pins.Length == 0) for (int i = 0; i < on.Length; i++) if (on[i] && (i + wide >= on.Length || !on[i + wide])) Put(i, 1 + (int)(90 * WeatherGround.Mound(i % wide * .11f, i / wide * .3f)));
            int across(int dx, int dy) { int a = dx < 0 ? left : right, b = dy > 0 ? up : down, large = Mathf.Max(a, b), small = Mathf.Min(a, b); return dx == 0 ? b : dy == 0 ? a : large + (2 * small + 2) / 5; }
            for (int t = 1; open > 0; t++)
            {
                var now = todo[t % Ring]; for (int n = 0; n < now.Count; n++)
                {
                    int i = now[n]; open--; if (at[i] != t) continue; most = t; int x = i % wide, y = i / wide;
                    for (int dy = -1; dy <= 1; dy++) for (int dx = -1; dx <= 1; dx++) if ((dx != 0 || dy != 0) && x + dx >= 0 && y + dy >= 0 && x + dx < wide && y + dy < high && on[i + dy * wide + dx]) Put(i + dy * wide + dx, t + across(dx, dy));
                }
                now.Clear();
            }
            if (most > 255) for (int i = 0; i < at.Length; i++) if (at[i] > 0) at[i] = 1 + (at[i] - 1) * 254 / (most - 1);      // the last dot always comes at 255
            return at;
        }

        /// <summary>r: when; g, b: painted dots above and below it in one piece; a: painted.</summary>
        static Color32[] Pack(int[] at, int wide, int high)
        {
            var q = new Color32[at.Length]; for (int i = 0; i < q.Length; i++) if (at[i] > 0) q[i] = new Color32((byte)at[i], 0, 0, 255);
            for (int i = wide; i < q.Length; i++) { int k = q.Length - 1 - i; if (q[i].a > 0 && q[i - wide].a > 0) q[i].b = (byte)Mathf.Min(255, q[i - wide].b + 1); if (q[k].a > 0 && q[k + wide].a > 0) q[k].g = (byte)Mathf.Min(255, q[k + wide].g + 1); }
            return q;
        }
    }
}
