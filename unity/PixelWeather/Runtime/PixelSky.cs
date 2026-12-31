// The weather of a scene. It draws every WeatherFace into a sheet of its own, works out rain, snow, water and reflections in one picture of game pixels,
// and lays that over the game with one quad. So it needs no renderer feature and works in every render pipeline.
// The rules of the weather are ported from Wet Pixels: Copyright (c) 2026 Dead Internet Studios, MIT License, see LICENSE.md.
using System; using System.Collections.Generic; using UnityEngine; using UnityEngine.Rendering;

namespace PixelWeather
{
    [Serializable] public struct Weather
    {
        [Range(0, 1)] public float rain, snow; [Tooltip("Water on the ground"), Range(0, 1)] public float wet; [Tooltip("Snow on the ground"), Range(0, 1)] public float cover;
        [Tooltip("Below 0 it blows to the left"), Range(-1, 1)] public float wind; [Range(0, 1)] public float mist;
    }

    [DefaultExecutionOrder(10010), AddComponentMenu("Pixel Weather/Pixel Sky"), ExecuteAlways, DisallowMultipleComponent, RequireComponent(typeof(MeshFilter), typeof(MeshRenderer))]
    public class PixelSky : MonoBehaviour
    {
        /// <summary>Things, lamps and patches of returned light in one picture. If there are more, the smallest are left out.</summary>
        public const int MostFaces = 32, MostLamps = 8, MostPatches = 64; const int Sheet = 2048, Patch = 96; internal const float S = .4472135955f, C = .894427191f, Slant = .48f;

        [Tooltip("The orthographic camera the picture is made for. Empty: Camera.main")] public Camera view;
        [Tooltip("The same number as in the import settings of the sprites")] public float pixelsPerUnit = 16;
        [Tooltip("The weather belongs to this object and moves with it, for example a layer of the background. Empty: to the world")] public Transform origin;
        public Weather now;
        [Tooltip("Light of the open sky on snow, drops and water. Snow gets about this bright")] public Color sky = new Color(.45f, .53f, .68f);
        [Tooltip("Light that comes back from lit things. 0 turns it off"), Range(0, 4)] public float bounce;
        [Tooltip("Darker where something touches the ground"), Range(0, 1)] public float contact = .6f;
        [Tooltip("Darker where things nearby hide the sky"), Range(0, 1)] public float skyShade; [Tooltip("How near, in px")] public float skyRadius = 48;
        [Tooltip("Steps of the light on snow and of its edge. 0 is smooth"), Range(0, 16)] public int steps = 8;
        [Tooltip("A gust about every so many seconds. 0: only those you call")] public float gustEvery;
        [Tooltip("Sorting order of the weather: above the game, below the texts")] public int order = 890; [Tooltip("Sorting layer of the weather")] public string layer = "Default";
        [Tooltip("So many px beyond the edge of the screen things still count")] public int margin = 64;

        public static PixelSky Current { get; private set; }

        struct Blow { public float x, speed, gain, rise, hold, fall; public double at; }
        static readonly List<WeatherFace> faces = new List<WeatherFace>(); static readonly List<WeatherLamp> lamps = new List<WeatherLamp>(); internal static readonly List<WeatherGround> Grounds = new List<WeatherGround>(); internal static readonly List<WeatherLeaf> Leaves = new List<WeatherLeaf>();
        internal readonly List<Vector4> Rings = new List<Vector4>(), Drops = new List<Vector4>(); readonly List<Blow> blows = new List<Blow>(); readonly List<WeatherFace> used = new List<WeatherFace>(), byHeight = new List<WeatherFace>();
        readonly Vector4[] f0 = new Vector4[MostFaces], f1 = new Vector4[MostFaces], f2 = new Vector4[MostFaces], f3 = new Vector4[MostFaces], f4 = new Vector4[MostFaces], l0 = new Vector4[MostLamps], l1 = new Vector4[MostLamps], rings = new Vector4[8], drops = new Vector4[16], patches = new Vector4[MostPatches * 3]; static readonly Vector4[] clothes = new Vector4[4];
        Weather from, to; double clock, start; float span, nextGust; int patchCount; Material passes, laid; CommandBuffer todo; RenderTexture lit, paint, mask, ceiling, strip, strip2, sum; Texture2D patchMap; Mesh corners; MeshRenderer quad; readonly RenderTargetIdentifier[] two = new RenderTargetIdentifier[2];

        internal static void Add(WeatherFace f) => faces.Add(f); internal static void Remove(WeatherFace f) => faces.Remove(f); internal static void Add(WeatherLamp l) => lamps.Add(l); internal static void Remove(WeatherLamp l) => lamps.Remove(l); internal static void Add(WeatherGround g) => Grounds.Add(g); internal static void Remove(WeatherGround g) => Grounds.Remove(g);

        /// <summary>The one of this scene; makes it if there is none.</summary>
        public static PixelSky For(Camera camera, float pixelsPerUnit = 16)
        {
            var w = Current ? Current : FindAnyObjectByType<PixelSky>(); if (!w) w = new GameObject("Pixel sky").AddComponent<PixelSky>();
            Current = w; if (camera) w.view = camera; w.pixelsPerUnit = pixelsPerUnit; return w;
        }

        // ------------------------------------------------------------ for the game
        /// <summary>Changes the weather over so many seconds. Rain, snow, wind and mist come in the first half; water and snow on the ground take the whole time.</summary>
        public void Change(Weather weather, float seconds) { from = now; to = weather; start = clock; span = seconds; if (seconds <= 0) now = weather; }

        /// <summary>A gust that travels over the scene. speed in px a second, below 0 to the left; gain 1 is a storm; rise, hold and fall in seconds.</summary>
        /// <param name="fromX">world x where it starts</param>
        public void Gust(float fromX, float speed = 240, float gain = .6f, float rise = .5f, float hold = .6f, float fall = 1.4f) { if (speed != 0) blows.Add(new Blow { x = fromX * pixelsPerUnit - Origin.x, speed = speed, gain = gain, rise = Mathf.Max(.001f, rise), hold = hold, fall = Mathf.Max(.001f, fall), at = clock }); }

        /// <summary>A foot comes down here, in world units. Puddles splash, snow keeps the print, leaves fly up. facing: 1 right, -1 left; size 1 is a sole of about 5 px.</summary>
        public static void Step(Vector2 at, int facing = 1, float strength = 1, float size = 1)
        {
            var w = Current; if (!w) return; var p = w.Plan(at); foreach (var l in Leaves) l.Toss(new Vector3(p.x, p.y, 0), new Vector2(facing < 0 ? -1 : 1, 0), strength); foreach (var g in Grounds) g.Step(p, strength, facing, size);
        }

        /// <summary>A blade or a body passes over the ground from a to b: places on the ground in world units, heights above it in px.</summary>
        public static void Sweep(Vector2 a, float heightA, Vector2 b, float heightB, float strength = 1)
        {
            var w = Current; if (!w) return; Vector2 p = w.Plan(a), q = w.Plan(b); foreach (var l in Leaves) l.Sweep(new Vector3(p.x, p.y, heightA), new Vector3(q.x, q.y, heightB), strength); foreach (var g in Grounds) g.Sweep(new Vector3(p.x, p.y, heightA), new Vector3(q.x, q.y, heightB), strength);
        }

        /// <summary>Wind at a world x with all gusts, -1 to 1.</summary>
        public static float Wind(float worldX) { var w = Current; return w ? Mathf.Clamp(w.now.wind + w.Gusts(worldX * w.pixelsPerUnit - w.Origin.x), -1, 1) : 0; }

        /// <summary>Rain that arrives at this place on the ground, so many px above it: 0 under a roof.</summary>
        public static float Rain(Vector2 at, float height = 0) { var w = Current; return w ? w.Open(w.Plan(at), height, w.now.wind) ? w.now.rain : 0 : 0; }

        // ------------------------------------------------------------ inside: x and rows in px, rows count down
        internal Vector2 Origin { get { if (!origin) return default; var o = origin.position * pixelsPerUnit; return new Vector2(Mathf.Round(o.x), Mathf.Round(o.y)); } }
        internal Vector2 Plan(Vector2 world) { var o = Origin; return new Vector2(world.x * pixelsPerUnit - o.x, o.y - world.y * pixelsPerUnit); }
        internal Vector2 World(float x, float row) { var o = Origin; return new Vector2((x + o.x) / pixelsPerUnit, (o.y - row) / pixelsPerUnit); }
        internal double Clock => clock;
        internal static void MeasureAll() { foreach (var f in faces) f.Measure(Current, default); }

        internal float Gusts(float x)
        {
            float sum = 0; foreach (var b in blows) { float way = (x - b.x) / b.speed; if (way < 0) continue; float age = (float)(clock - b.at) - way; if (age > 0) sum += b.gain * Mathf.Sign(b.speed) * Mathf.Clamp01(Mathf.Min(age / b.rise, (b.rise + b.hold + b.fall - age) / b.fall)); }
            return sum;
        }

        /// <summary>No roof above this place. The wind lets the rain in from the side.</summary>
        internal bool Open(Vector2 p, float height, float wind)
        {
            foreach (var f in faces) { if (!f.Flat || f.height <= height) continue; float u = p.x - wind * Slant * (f.height - height) - f.Left, v = p.y - f.Row + f.High; if (u >= 0 && u < f.Wide && v >= 0 && v < f.High) return false; }
            return true;
        }

        void OnEnable() { Current = this; to = now; }
        void OnDisable()
        {
            if (Current == this) Current = null; if (quad) quad.enabled = false; Drop(ref lit); Drop(ref paint); Drop(ref mask); Drop(ref ceiling); Drop(ref strip); Drop(ref strip2); Drop(ref sum);
            Kill(passes); Kill(laid); Kill(corners); Kill(patchMap); passes = laid = null; corners = null; patchMap = null; todo?.Release(); todo = null;
        }
        internal static void Kill(UnityEngine.Object o) { if (!o) return; if (Application.isPlaying) Destroy(o); else DestroyImmediate(o); }
        static void Drop(ref RenderTexture t) { if (t) RenderTexture.ReleaseTemporary(t); t = null; }
        static RenderTexture Keep(ref RenderTexture t, int w, int h, RenderTextureFormat format)
        {
            if (t && (t.width != w || t.height != h || !t.IsCreated())) Drop(ref t);
            if (!t) { t = RenderTexture.GetTemporary(w, h, 0, format, RenderTextureReadWrite.Linear); t.filterMode = FilterMode.Point; t.wrapMode = TextureWrapMode.Clamp; }
            return t;
        }

        void LateUpdate()
        {
            if (Application.isPlaying) Go(Time.deltaTime); Refresh();
        }

        void Go(float dt)
        {
            clock += dt; for (int i = blows.Count - 1; i >= 0; i--) { var b = blows[i]; if (clock - b.at > b.rise + b.hold + b.fall + 4000 / Mathf.Abs(b.speed)) blows.RemoveAt(i); }
            if (span > 0)
            {
                float t = Mathf.Clamp01((float)(clock - start) / span), slow = Mathf.SmoothStep(0, 1, t), fast = Mathf.SmoothStep(0, 1, t / .48f); if (t >= 1) span = 0;
                now = new Weather { rain = Mathf.Lerp(from.rain, to.rain, fast), snow = Mathf.Lerp(from.snow, to.snow, fast), wind = Mathf.Lerp(from.wind, to.wind, fast), mist = Mathf.Lerp(from.mist, to.mist, fast), wet = Mathf.Lerp(from.wet, to.wet, slow), cover = Mathf.Lerp(from.cover, to.cover, slow) };
            }
            foreach (var f in faces) if (f.HasCloth) f.Soak(this, dt);
            var cam = view ? view : Camera.main; if (gustEvery <= 0 || !cam) return; nextGust -= dt; if (nextGust > 0) return;
            nextGust = gustEvery * UnityEngine.Random.Range(.6f, 1.4f); float way = now.wind < 0 ? -1 : 1, half = cam.orthographicSize * cam.aspect; Gust(cam.transform.position.x - way * (half + 2), way * UnityEngine.Random.Range(180f, 300f), UnityEngine.Random.Range(.25f, .6f));
        }

        /// <summary>Runs by itself after every LateUpdate. Call it yourself only if you move the camera later than that, or render by hand.</summary>
        public void Refresh()
        {
            var cam = view ? view : Camera.main; if (!cam || !isActiveAndEnabled) return;
            if (!passes)
            {
                passes = new Material(Resources.Load<Shader>("PixelWeather/Passes")) { hideFlags = HideFlags.HideAndDontSave }; todo = new CommandBuffer { name = "Pixel weather" }; patchMap = new Texture2D(MostPatches, 3, TextureFormat.RGBAFloat, false, true) { hideFlags = HideFlags.HideAndDontSave, filterMode = FilterMode.Point };
                if (QualitySettings.activeColorSpace == ColorSpace.Linear) Debug.LogWarning("Pixel Weather: the numbers are made for Project Settings > Player > Color Space = Gamma. In Linear the colours come out wrong.");
            }
            float p = pixelsPerUnit, h = cam.orthographicSize * 2 * p, w = h * cam.aspect; Vector2 o = Origin, c = (Vector2)cam.transform.position * p - o;
            var seen = new RectInt(Mathf.FloorToInt(c.x - w / 2 + .01f), Mathf.FloorToInt(-c.y - h / 2 + .01f), Mathf.CeilToInt(w - .01f) + 1, Mathf.CeilToInt(h - .01f) + 1); var around = new RectInt(seen.x - margin, seen.y - margin, seen.width + 2 * margin, seen.height + 2 * margin);
            Choose(around); todo.Clear(); Sheets(around, o, p); Numbers(seen, around, c, w, h); Patches(around);
            if (passes.GetVector(Id.More).y > .5f && now.rain + now.snow + now.cover > 0) { Keep(ref ceiling, around.width + 2 * (Mathf.FloorToInt(Slant * around.height) + 2), 1, RenderTextureFormat.RFloat); passes.SetTexture(Id.Ceiling, ceiling); todo.SetRenderTarget(ceiling); todo.DrawProcedural(Matrix4x4.identity, passes, 1, MeshTopology.Triangles, 3); }
            else passes.SetTexture(Id.Ceiling, Texture2D.blackTexture);
            if (patchCount > 0)
            {
                Keep(ref strip, MostPatches, 2, RenderTextureFormat.ARGBHalf); Keep(ref strip2, MostPatches, 2, RenderTextureFormat.ARGBHalf);
                todo.SetRenderTarget(strip); todo.DrawProcedural(Matrix4x4.identity, passes, 2, MeshTopology.Triangles, 3); todo.SetGlobalTexture(Id.Strip, strip); todo.SetRenderTarget(strip2); todo.DrawProcedural(Matrix4x4.identity, passes, 3, MeshTopology.Triangles, 3); todo.SetGlobalTexture(Id.Strip, strip2);
            }
            Keep(ref sum, seen.width, seen.height, RenderTextureFormat.ARGB32); todo.SetRenderTarget(sum); todo.DrawProcedural(Matrix4x4.identity, passes, 4, MeshTopology.Triangles, 3); Graphics.ExecuteCommandBuffer(todo); Rings.Clear(); Drops.Clear(); Lay(seen, o, p);
        }

        /// <summary>Things near the screen, from the back to the front.</summary>
        void Choose(RectInt around)
        {
            used.Clear(); foreach (var f in faces) if (f.Measure(this, around)) used.Add(f);
            while (used.Count > MostFaces) { int low = 0; for (int i = 1; i < used.Count; i++) if (used[i].Cut.width * used[i].Cut.height < used[low].Cut.width * used[low].Cut.height) low = i; used.RemoveAt(low); }
            for (int i = 1; i < used.Count; i++) { var f = used[i]; int k = i; while (k > 0 && used[k - 1].Behind(f) > 0) { used[k] = used[k - 1]; k--; } used[k] = f; }
        }

        /// <summary>Every thing by itself, dot for dot: 1. as it looks, with its own material; 2. its paint and how it takes the weather.</summary>
        void Sheets(RectInt around, Vector2 o, float p)
        {
            byHeight.Clear(); byHeight.AddRange(used); for (int i = 1; i < byHeight.Count; i++) { var f = byHeight[i]; int k = i; while (k > 0 && byHeight[k - 1].Cut.height < f.Cut.height) { byHeight[k] = byHeight[k - 1]; k--; } byHeight[k] = f; }
            int x = 0, y = 0, high = 0; foreach (var f in byHeight) { if (x + f.Cut.width > Sheet) { x = 0; y += high; high = 0; } f.Place = new Vector2Int(x, y); x += f.Cut.width; high = Mathf.Max(high, f.Cut.height); }
            int tall = Mathf.Max(lit ? lit.height : 256, Mathf.CeilToInt((y + high) / 256f) * 256); Keep(ref lit, Sheet, tall, RenderTextureFormat.ARGB32); Keep(ref paint, Sheet, tall, RenderTextureFormat.ARGB32); Keep(ref mask, Sheet, tall, RenderTextureFormat.ARGB32);
            var look = Matrix4x4.Scale(new Vector3(1, 1, -1)); var way = GraphicsSettings.currentRenderPipeline;
            for (int k = 0; k < 2; k++)
            {
                if (k == 0) todo.SetRenderTarget(lit); else { two[0] = paint; two[1] = mask; todo.SetRenderTarget(two, new RenderTargetIdentifier(paint)); }
                todo.ClearRenderTarget(false, true, Color.clear);
                foreach (var f in used)
                {
                    var r = f.Cut; float left = (r.x + o.x) / p, top = (o.y - r.y) / p; todo.SetViewport(new Rect(f.Place.x, f.Place.y, r.width, r.height)); todo.SetViewProjectionMatrices(look, Matrix4x4.Ortho(left, left + r.width / p, top - r.height / p, top, -1000, 1000));
                    if (k == 0) f.Draw(todo, way); else f.DrawPaint(todo, passes, clothes);
                }
            }
        }

        void Numbers(RectInt seen, RectInt around, Vector2 middle, float w, float h)
        {
            float horizon = float.MaxValue, front = float.MinValue; bool side = false; int track = -1; WeatherGround ground = null; float most = 0;
            foreach (var g in Grounds) { float a = g.Overlap(seen); if (g.isActiveAndEnabled && a > most) { most = a; ground = g; } }
            for (int i = 0; i < used.Count; i++)
            {
                var f = used[i]; if (f.kind == WeatherFace.Kind.Ground && f.height == 0) { horizon = Mathf.Min(horizon, f.Row - f.High); front = Mathf.Max(front, f.Row); } side |= f.stopsRain; if (ground && f == ground.Face) track = i; f.Number = i; bool still = f.Still || i == track;
                f0[i] = new Vector4(f.Cut.x, f.CutRow, f.CutHeight, (int)f.kind); f1[i] = new Vector4(f.Cut.width, f.Cut.height, f.Place.x, f.Place.y); f2[i] = new Vector4(f.wet, f.puddles, f.relief, f.snow);
                f3[i] = new Vector4(still ? 0 : f.At.x, still ? 0 : f.At.y, (f.stopsLight ? 1 : 0) + (f.stopsRain ? 2 : 0), f.mist); f4[i] = new Vector4(f.Water.x, f.Water.y, f.Water.z, f.HasCloth ? 1 : 0);
            }
            if (horizon > front) { horizon = Mathf.Ceil(seen.yMax / 235f) * 235; front = horizon + 60; }      // no ground: everything falls through the picture; 235 is 5 falls, so nothing jumps when the camera climbs
            int n = 0; foreach (var l in lamps) if (l.Take(this, seen, ref l0[n], ref l1[n]) && ++n == MostLamps) break;
            for (int i = 0; i < Rings.Count; i++) { var r = Rings[i]; int k = i; while (k > 0 && Rings[k - 1].z > r.z) { Rings[k] = Rings[k - 1]; k--; } Rings[k] = r; }
            int rs = Mathf.Min(Rings.Count, 8), ds = Mathf.Min(Drops.Count, 16); for (int i = 0; i < rs; i++) rings[i] = Rings[i]; for (int i = 0; i < ds; i++) drops[i] = Drops[i];
            passes.SetVectorArray(Id.Face0, f0); passes.SetVectorArray(Id.Face1, f1); passes.SetVectorArray(Id.Face2, f2); passes.SetVectorArray(Id.Face3, f3); passes.SetVectorArray(Id.Face4, f4); passes.SetVectorArray(Id.Lamp0, l0); passes.SetVectorArray(Id.Lamp1, l1); passes.SetVectorArray(Id.Rings, rings); passes.SetVectorArray(Id.Drops, drops);
            passes.SetVector(Id.Out, new Vector4(seen.x, seen.y, seen.width, seen.height)); passes.SetVector(Id.Around, new Vector4(around.x, around.y, around.width, around.height)); passes.SetVector(Id.Now, new Vector4(now.rain, now.snow, now.wet, now.cover)); passes.SetVector(Id.Air, new Vector4(now.wind, now.mist, horizon, front));
            passes.SetVector(Id.Sky, new Vector4(sky.r * sky.r, sky.g * sky.g, sky.b * sky.b, (float)(clock % 3600))); passes.SetVector(Id.How, new Vector4(bounce, contact, skyShade, skyRadius)); passes.SetVector(Id.Many, new Vector4(used.Count, n, 0, rs)); passes.SetVector(Id.More, new Vector4(ds, side ? 1 : 0, track, steps));
            passes.SetTexture(Id.Lit, lit); passes.SetTexture(Id.Paint, paint); passes.SetTexture(Id.Mask, mask); passes.SetTexture(Id.Tracks, ground && track >= 0 ? ground.Map : Texture2D.blackTexture); if (ground && track >= 0) passes.SetVector(Id.TracksArea, new Vector4(ground.Area.x, ground.Area.y, ground.Area.width, ground.Area.height));
        }

        /// <summary>Things that give light back, in pieces of 96 px that stay where they are when the camera moves.</summary>
        void Patches(RectInt around)
        {
            patchCount = 0; if (bounce > 0) foreach (var f in used)
            {
                if (!f.givesLight || f.Cut.width <= 0) continue; int left = Mathf.RoundToInt(f.Left), upper = f.Top; bool flat = f.Flat;
                for (int y = upper + (f.Cut.y - upper) / Patch * Patch; y < f.Cut.yMax; y += Patch) for (int x = left + (f.Cut.x - left) / Patch * Patch; x < f.Cut.xMax; x += Patch)
                {
                    int x0 = Mathf.Max(x, f.Cut.x), x1 = Mathf.Min(x + Patch, f.Cut.xMax), y0 = Mathf.Max(y, f.Cut.y), y1 = Mathf.Min(y + Patch, f.Cut.yMax); if (x1 <= x0 || y1 <= y0 || patchCount == MostPatches) continue;
                    patches[patchCount] = new Vector4((x0 + x1) * .5f, f.CutHeight, f.CutRow, f.Cut.yMax - (y0 + y1) * .5f); patches[MostPatches + patchCount] = new Vector4((x1 - x0) * (y1 - y0) / (flat ? S : C), f.Number, (int)f.kind, 0); patches[2 * MostPatches + patchCount++] = new Vector4(f.Place.x + x0 - f.Cut.x, f.Place.y + f.Cut.yMax - y1, x1 - x0, y1 - y0);
                }
            }
            var m = passes.GetVector(Id.Many); m.z = patchCount; passes.SetVector(Id.Many, m); passes.SetTexture(Id.Patches, patchMap); if (patchCount > 0) { patchMap.SetPixelData(patches, 0); patchMap.Apply(false); }
        }

        void Lay(RectInt seen, Vector2 o, float p)
        {
            if (!laid)
            {
                laid = new Material(Resources.Load<Shader>("PixelWeather/Overlay")) { hideFlags = HideFlags.HideAndDontSave }; corners = new Mesh { hideFlags = HideFlags.HideAndDontSave, vertices = new[] { new Vector3(0, 0), new Vector3(0, 1), new Vector3(1, 1), new Vector3(1, 0) }, triangles = new[] { 0, 1, 2, 0, 2, 3 } };
                corners.bounds = new Bounds(Vector3.zero, Vector3.one * 1e6f); GetComponent<MeshFilter>().sharedMesh = corners; quad = GetComponent<MeshRenderer>(); quad.sharedMaterial = laid;       // the shader puts it on the screen, wherever this object is
            }
            quad.enabled = true; quad.sortingLayerName = layer; quad.sortingOrder = order; laid.SetTexture(Id.Sum, sum); laid.SetVector(Id.Place, new Vector4(seen.x + o.x, o.y - seen.yMax, seen.width, seen.height)); laid.SetFloat(Id.Ppu, p);
        }
    }

    static class Id
    {
        static int P(string s) => Shader.PropertyToID(s);
        public static readonly int Face0 = P("_Face0"), Face1 = P("_Face1"), Face2 = P("_Face2"), Face3 = P("_Face3"), Face4 = P("_Face4"), Lamp0 = P("_Lamp0"), Lamp1 = P("_Lamp1"), Rings = P("_Rings"), Drops = P("_Drops"), Out = P("_Out"), Around = P("_Around"), Now = P("_Now"), Air = P("_Air"), Sky = P("_Sky"), How = P("_How"), Many = P("_Many"), More = P("_More"),
            Lit = P("_Lit"), Paint = P("_Paint"), Mask = P("_Mask"), Patches = P("_Patches"), Strip = P("_Strip"), Ceiling = P("_Ceiling"), Tracks = P("_TrackMap"), TracksArea = P("_Tracks"), Sum = P("_Weather"), Place = P("_Place"), Ppu = P("_Ppu"),
            PaintOf = P("_WeatherPaint"), MaskOf = P("_WeatherMask"), Masked = P("_WeatherMasked"), Use = P("_WeatherUse"), Clothes = P("_WeatherClothes"), Colours = P("_WeatherColours"), Cell = P("_WeatherCell"), Tilt = P("_WeatherTilt"), Flip = P("_WeatherFlip"), Rows = P("_WeatherRows"), Cloth = P("_WeatherCloth"), Coat = P("_WeatherCoat"), Timing = P("_WeatherTiming"), MainTex = P("_MainTex"), BaseMap = P("_BaseMap");
    }
}
