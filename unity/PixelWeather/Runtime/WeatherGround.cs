// Water and snow on the ground that feet and blades disturb. Ported from Wet Pixels (stage_shallows.gd, stage_surface.gd): Copyright (c) 2026 Dead Internet Studios, MIT License, see LICENSE.md.
using UnityEngine;

namespace PixelWeather
{
    /// <summary>Put it beside a WeatherFace of the kind Ground or Roof. PixelSky.Step and PixelSky.Sweep leave their marks here.</summary>
    [AddComponentMenu("Pixel Weather/Weather Ground"), RequireComponent(typeof(WeatherFace)), DefaultExecutionOrder(9003), DisallowMultipleComponent]
    public class WeatherGround : MonoBehaviour
    {
        const int Most = 131072, TileX = 16, TileY = 8; const float Sleep = .0015f;
        [Tooltip("Part of the ground in px, from its left upper corner. Width 0: all of it")] public RectInt area;

        internal WeatherFace Face { get; private set; } internal RectInt Area { get; private set; } internal Texture2D Map { get; private set; }
        int stride, across, down; float late; bool dirty, still = true; float[] bed, ink, east, south; bool[] active, next, touched; byte[] open;      // ink: water pushed aside, foam, pressed snow, snow thrown up. open: 0 hole, 1 under a roof, 3 open

        void Start()
        {
            var w = PixelSky.Current; Face = GetComponent<WeatherFace>(); if (!w || !Face.Flat) { Debug.LogWarning("Weather Ground needs a Pixel Sky in the scene and a Weather Face of the kind Ground or Roof.", this); enabled = false; return; }
            PixelSky.MeasureAll(); int left = Mathf.RoundToInt(Face.Left), top = Face.Top + Face.height, wide = (int)Face.Wide, high = (int)Face.High; var a = area.width > 0 ? new RectInt(left + area.x, top + area.y, Mathf.Min(area.width, wide - area.x), Mathf.Min(area.height, high - area.y)) : new RectInt(left, top, wide, high);
            if (a.width * a.height > Most) { a.width = Most / a.height; Debug.LogWarning($"Weather Ground: only the first {a.width} px keep tracks. Use several pieces of ground, or set Area.", this); }
            Area = a; stride = a.width + 2; int n = stride * (a.height + 2); bed = new float[n]; ink = new float[4 * n]; east = new float[n]; south = new float[n]; open = new byte[a.width * a.height]; across = (a.width + TileX - 1) / TileX; down = (a.height + TileY - 1) / TileY; active = new bool[across * down]; next = new bool[across * down]; touched = new bool[across * down];
            var m = Face.mask && Face.mask.isReadable ? Face.mask : null;
            for (int y = 0; y < a.height; y++) for (int x = 0; x < a.width; x++)
            {
                var q = m ? m.GetPixelBilinear((a.x + x + .5f - left) / wide, 1 - (a.y + y + .5f - top) / high) : Color.white; bool free = w.Open(new Vector2(a.x + x + .5f, a.y + y + .5f), Face.height, 0); open[y * a.width + x] = (byte)(q.a < .5f ? 0 : free ? 3 : 1);
                if (q.a >= .5f && free) bed[(y + 1) * stride + x + 1] = Mathf.Max(.02f, Face.wet * q.r * Puddle(a.x + x + .5f, a.y + y + .5f, Face.puddles));
            }
            Map = new Texture2D(stride, a.height + 2, TextureFormat.RGBAFloat, false, true) { hideFlags = HideFlags.HideAndDontSave, filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp }; dirty = true;
        }

        void OnEnable() => PixelSky.Add(this); void OnDisable() => PixelSky.Remove(this); void OnDestroy() => PixelSky.Kill(Map);

        void LateUpdate()
        {
            if (!Map) return; late = Mathf.Min(late + Time.deltaTime, .1f); while (late >= 1 / 60f) { late -= 1 / 60f; Integrate(); } if (!dirty) return; dirty = false; Map.SetPixelData(ink, 0); Map.Apply(false);
        }

        /// <summary>Smooth ground again: no prints, still water.</summary>
        public void Clear() { if (ink == null) return; System.Array.Clear(ink, 0, ink.Length); Calm(); dirty = true; }

        // the same noise as in Weather.hlsl, for full puddles
        static float Hash(float x, float y) { float a = Frac(x * .1031f), b = Frac(y * .1030f), c = Frac(x * .0973f), d = a * (b + 33.33f) + b * (c + 33.33f) + c * (a + 33.33f); a += d; b += d; c += d; return Frac((a + b) * c); }
        static float Frac(float v) => v - Mathf.Floor(v);
        internal static float Mound(float x, float y) { float i = Mathf.Floor(x), j = Mathf.Floor(y), u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); return Mathf.Lerp(Mathf.Lerp(Hash(i, j), Hash(i + 1, j), u), Mathf.Lerp(Hash(i, j + 1), Hash(i + 1, j + 1), u), v); }
        static float Puddle(float x, float y, float only) => only <= 0 ? 1 : Mathf.Lerp(1, WeatherFace.Smooth(.27f, .41f, .66f * Mound(x * .019f + 7.7f, y * .071f + 7.7f) + .34f * Mound(x * .083f + 3.1f, y * .23f + 3.1f)), only);

        internal float Overlap(RectInt seen) => Map ? Mathf.Max(0, Mathf.Min(seen.xMax, Area.xMax) - Mathf.Max(seen.x, Area.x)) * (float)Mathf.Max(0, Mathf.Min(seen.yMax, Area.yMax - Face.height) - Mathf.Max(seen.y, Area.y - Face.height)) : 0;

        // ------------------------------------------------------------ what a leaf wants to know
        int Flag(int x, int y) { x -= Area.x; y -= Area.y; return x < 0 || y < 0 || x >= Area.width || y >= Area.height ? 0 : open[y * Area.width + x]; }
        int At(int x, int y) => (y - Area.y + 1) * stride + x - Area.x + 1;
        internal bool Solid(float x, float y) => Map && Flag(Mathf.FloorToInt(x), Mathf.FloorToInt(y)) != 0;
        internal float Height => Face.height;

        /// <summary>Depth of the water here and how it flows, in px a second.</summary>
        internal float Water(float x, float y, Weather now, out Vector2 flow)
        {
            flow = default; int a = Mathf.FloorToInt(x), b = Mathf.FloorToInt(y); if (!Map || Flag(a, b) == 0) return 0; int i = At(a, b); float much = now.wet * (1 - now.cover); if (bed[i] == 0) return 0;
            flow = new Vector2(east[i] + east[i - 1], south[i] + south[i - stride]) * (30 * much / Mathf.Max(.2f, bed[i] + ink[4 * i])); return Mathf.Max(0, bed[i] + ink[4 * i]) * much;
        }

        // ------------------------------------------------------------ marks. dx, dy: where the water is pushed to
        void Move(int i, int step, int reach, float volume)
        {
            int j = i; for (int k = 0; k < reach && bed[j + step] != 0; k++) j += step; if (i == j) return; ink[4 * i] -= volume; ink[4 * j] += volume; ink[4 * j + 1] = Mathf.Min(1, ink[4 * j + 1] + volume * 1.6f);
        }

        void Wake(int tx, int ty, bool[] list) { if (tx < 0 || ty < 0 || tx >= across || ty >= down) return; list[ty * across + tx] = true; }
        void WakeRound(int tx, int ty, bool[] list) { Wake(tx, ty, list); Wake(tx - 1, ty, list); Wake(tx + 1, ty, list); Wake(tx, ty - 1, list); Wake(tx, ty + 1, list); }

        float Press(int x, int y, float load, int dx, int dy, int reach, Weather now)
        {
            if (load <= 0 || Flag(x, y) != 3) return 0; int i = At(x, y), j = 4 * i + 2; float push = now.wet * (1 - now.cover) * load;
            if (push > .001f && bed[i] > 0)
            {
                float volume = (bed[i] + ink[4 * i]) * Mathf.Min(.9f, push); if (reach > 0) { Move(i, dx, reach, volume * .48f); Move(i, stride, 2, volume * .31f); Move(i, -stride, 2, volume * .21f); } else { int side = dx + stride * dy; Move(i, side, 2, volume * .56f); Move(i, -side, 2, volume * .44f); }
                WakeRound((x - Area.x) / TileX, (y - Area.y) / TileY, active); still = false; dirty = true;
            }
            if (now.cover < .01f) return 0; float pressure = Mathf.Min(1, load), before = ink[j], moved = Mathf.Max(0, pressure - before) + pressure * ink[j + 1]; ink[j] = Mathf.Max(before, pressure); ink[j + 1] *= 1 - pressure; dirty = true; return moved;
        }

        void Bank(int x, int y, float amount) { if (amount <= 0 || Flag(x, y) != 3) return; int i = 4 * At(x, y); ink[i + 3] = Mathf.Min(1, ink[i + 3] + amount * (1 - ink[i + 2])); }

        internal void Land(float x, float y, float strength, Weather now) { if (Map) Press(Mathf.FloorToInt(x), Mathf.FloorToInt(y), strength, 1, 0, 1, now); }

        /// <summary>Heel and ball of the foot press one after the other; part of the snow goes past the edge of the print.</summary>
        internal void Step(Vector2 at, float strength, int facing, float size)
        {
            if (!Map || strength <= 0 || size <= 0 || !isActiveAndEnabled) return; at.y += Face.height; int x0 = Mathf.FloorToInt(at.x), y0 = Mathf.FloorToInt(at.y), side = facing < 0 ? -1 : 1; if (Flag(x0, y0) != 3) return;
            var now = PixelSky.Current.now; float force = Mathf.Min(2, strength), scale = Mathf.Clamp(size, .5f, 4); int radius = Mathf.CeilToInt(1.5f * scale), heel = Mathf.FloorToInt(2 * scale) + 1, toe = Mathf.FloorToInt(3 * scale) + 1; float moved = 0;
            for (int u = 1 - heel; u < toe; u++)
            {
                float x = u / scale, a = Mathf.Exp(-.72f * (x + 1.35f) * (x + 1.35f)), b = Mathf.Exp(-.37f * (x - 1.94f) * (x - 1.94f)), weight = force * Mathf.Min(1, .11f + .95f * Mathf.Max(a, b)), spread = 0; int cx = x0 + u * side, reach = Mathf.Max(2, u >= 0 ? toe - u : heel + u);
                for (int v = 1 - radius; v < radius; v++) spread += Press(cx, y0 + v, weight * Mathf.Max(0, 1 - (.37f + .05f * Mathf.Abs(x - 1)) * v * v / (scale * scale)), u >= 0 ? side : -side, 0, reach, now);
                moved += spread; Bank(cx, y0 + radius, spread * .165f); Bank(cx, y0 - radius, spread * .128f);
            }
            Bank(x0 + toe * side, y0, moved * .05f); Bank(x0 - heel * side, y0, moved * .022f);
        }

        /// <summary>x, row and height of both ends. Only what is less than 4 px above the ground touches it.</summary>
        internal void Sweep(Vector3 a, Vector3 b, float strength)
        {
            if (!Map || strength <= 0 || !isActiveAndEnabled) return; a.y += Face.height; b.y += Face.height; var d = b - a; if (d.sqrMagnitude < .0001f) return; Vector3 low = new Vector3(Area.x, Area.y, Face.height - 1), high = new Vector3(Area.xMax, Area.yMax, Face.height + 4); float start = 0, end = 1;
            for (int k = 0; k < 3; k++)
            {
                if (Mathf.Abs(d[k]) < .00001f) { if (a[k] < low[k] || a[k] >= high[k]) return; continue; } float u = (low[k] - a[k]) / d[k], v = (high[k] - a[k]) / d[k]; start = Mathf.Max(start, Mathf.Min(u, v)); end = Mathf.Min(end, Mathf.Max(u, v)); if (end < start) return;
            }
            var now = PixelSky.Current.now; int steps = Mathf.Max(1, Mathf.CeilToInt((end - start) * Mathf.Max(Mathf.Abs(d.x), Mathf.Abs(d.y)))), lastX = int.MinValue, lastY = 0; if (d.z < 0) { float s = start; start = end; end = s; } bool flat = Mathf.Abs(d.x) >= Mathf.Abs(d.y); int dx = flat ? 0 : 1, dy = flat ? 1 : 0;
            for (int n = 0; n <= steps; n++)
            {
                var p = a + d * Mathf.Lerp(start, end, n / (float)steps); int x = Mathf.FloorToInt(p.x), y = Mathf.FloorToInt(p.y); if (x == lastX && y == lastY || Flag(x, y) != 3) continue; lastX = x; lastY = y;
                float moved = Press(x, y, Mathf.Min(2, strength) * (1 - .24f * Mathf.Max(0, p.z - Face.height)), dx, dy, 0, now); Bank(x + dx, y + dy, moved * .31f); Bank(x - dx, y - dy, moved * .21f);
            }
        }

        // ------------------------------------------------------------ the water flows back. Every edge gives one cell what it takes from the other, so none is lost.
        void Calm() { for (int i = 0; i < ink.Length; i += 4) ink[i] = ink[i + 1] = 0; System.Array.Clear(east, 0, east.Length); System.Array.Clear(south, 0, south.Length); System.Array.Clear(active, 0, active.Length); still = true; }

        void Integrate()
        {
            if (still) return; bool any = false; System.Array.Clear(next, 0, next.Length);
            for (int ty = 0; ty < down; ty++) for (int tx = 0; tx < across; tx++) if (active[ty * across + tx]) Pressure(tx, ty);
            for (int ty = 0; ty < down; ty++) for (int tx = 0; tx < across; tx++) if (active[ty * across + tx] && Transport(tx, ty) > Sleep) { WakeRound(tx, ty, next); any = true; }
            if (any) { var t = active; active = next; next = t; } else Calm(); dirty = true;
        }

        void Bounds(int tx, int ty, out int x0, out int x1, out int y0, out int y1) { x0 = tx * TileX + 1; x1 = Mathf.Min(x0 + TileX, Area.width + 1); y0 = ty * TileY + 1; y1 = Mathf.Min(y0 + TileY, Area.height + 1); }
        bool Stirred(int tx, int ty) => tx >= 0 && ty >= 0 && tx < across && ty < down && active[ty * across + tx];

        void Pressure(int tx, int ty)
        {
            Bounds(tx, ty, out int x0, out int x1, out int y0, out int y1);
            for (int y = y0; y < y1; y++) for (int i = y * stride + x0; i < y * stride + x1; i++)
            {
                if (bed[i] == 0) continue; float level = ink[4 * i], has = Mathf.Max(0, bed[i] + level), drag = .83f + .093f * bed[i];
                if (bed[i + 1] > 0) { float right = ink[4 * i + 4]; east[i] = Mathf.Clamp(east[i] * drag + .202f * (level - right), -.23f * Mathf.Max(0, bed[i + 1] + right), .23f * has); }
                if (bed[i + stride] > 0) { float front = ink[4 * (i + stride)]; south[i] = Mathf.Clamp(south[i] * drag + .082f * (level - front), -.23f * Mathf.Max(0, bed[i + stride] + front), .23f * has); }
            }
            if (!Stirred(tx - 1, ty)) for (int y = y0; y < y1; y++) east[y * stride + x0 - 1] = 0; if (!Stirred(tx + 1, ty)) for (int y = y0; y < y1; y++) east[y * stride + x1 - 1] = 0;
            if (!Stirred(tx, ty - 1)) for (int x = x0; x < x1; x++) south[(y0 - 1) * stride + x] = 0; if (!Stirred(tx, ty + 1)) for (int x = x0; x < x1; x++) south[(y1 - 1) * stride + x] = 0;
        }

        float Transport(int tx, int ty)
        {
            Bounds(tx, ty, out int x0, out int x1, out int y0, out int y1); float peak = 0;
            for (int y = y0; y < y1; y++) for (int i = y * stride + x0; i < y * stride + x1; i++)
            {
                if (bed[i] == 0) continue; int j = 4 * i; float change = east[i - 1] + south[i - stride] - east[i] - south[i]; ink[j] += change; ink[j + 1] = Mathf.Min(1, ink[j + 1] * .865f + Mathf.Max(0, change - .09f) * .52f);
                peak = Mathf.Max(peak, Mathf.Max(Mathf.Abs(ink[j]), ink[j + 1])); peak = Mathf.Max(peak, Mathf.Max(Mathf.Abs(east[i]), Mathf.Abs(south[i])));
            }
            return peak;
        }
    }
}
