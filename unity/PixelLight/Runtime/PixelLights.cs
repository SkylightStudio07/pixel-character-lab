// The light of a scene: collects the lamps, works out the shadows of the walls and the glow, and hands both to the shaders.
// It draws into small textures of its own before the camera does, so it needs no renderer feature and works in every render pipeline.
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace PixelLight
{
    [DefaultExecutionOrder(10000), AddComponentMenu("Pixel Light/Pixel Lights"), ExecuteAlways, DisallowMultipleComponent, RequireComponent(typeof(MeshFilter), typeof(MeshRenderer))]
    public class PixelLights : MonoBehaviour
    {
        /// <summary>Lights in one picture. If there are more on the screen, the smallest are left out.</summary>
        public const int Most = 16;
        const int Angles = 1024, Cell = 4;                                  // directions of a shadow; the glow is worked out on cells of 4 x 4 px

        [Tooltip("The orthographic camera the picture is made for. Empty: Camera.main")] public Camera view;
        [Tooltip("The same number as in the import settings of the sprites")] public float pixelsPerUnit = 16;
        [Tooltip("Steps between dark and bright. 0 is smooth"), Range(0, 16)] public int steps = 8;
        public bool shadows = true;
        [Tooltip("So many px deep the face of a wall or floor takes light"), Range(1, 16)] public int wallDepth = 10;
        [Tooltip("Strength of the glow. 0 turns it off"), Range(0, 2)] public float glow = .85f;
        [Tooltip("Rings the glow is cut into. 0 is smooth"), Range(0, 16)] public int glowSteps = 8;
        [Tooltip("Sorting order of the glow: above the game, below the texts")] public int glowOrder = 900;
        [Tooltip("Sorting layer of the glow")] public string glowLayer = "Default";
        [Tooltip("So many px beyond the edge of the screen walls still throw shadows. As large as the largest radius is always enough")] public int margin = 200;

        public static PixelLights Current { get; private set; }

        struct One { public Vector2 at; public float radius, strength; public Color colour; public bool shadow; public float Weight => radius * strength * colour.maxColorComponent; }
        static readonly List<One> flashes = new List<One>(); static readonly List<PixelLamp> lamps = new List<PixelLamp>(); static readonly List<PixelBlock> blocks = new List<PixelBlock>(); static readonly List<PixelGlow> glows = new List<PixelGlow>();
        readonly One[] used = new One[Most]; readonly Vector4[] at = new Vector4[Most], colours = new Vector4[Most]; int count;
        Material passes; MaterialPropertyBlock with; CommandBuffer todo; RenderTexture walls, shadow, shine; MeshRenderer sheet; Material laid; Mesh corners;

        internal static void Add(PixelLamp l) => lamps.Add(l); internal static void Remove(PixelLamp l) => lamps.Remove(l);
        internal static void Add(PixelBlock b) => blocks.Add(b); internal static void Remove(PixelBlock b) => blocks.Remove(b);
        internal static void Add(PixelGlow g) => glows.Add(g); internal static void Remove(PixelGlow g) => glows.Remove(g);
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Fresh() => flashes.Clear();      // the other lists keep themselves in order

        /// <summary>The one of this scene; makes it if there is none.</summary>
        public static PixelLights For(Camera camera, float pixelsPerUnit = 16)
        {
            var l = Current ? Current : FindAnyObjectByType<PixelLights>(); if (!l) l = new GameObject("Pixel lights").AddComponent<PixelLights>();
            Current = l; if (camera) l.view = camera; l.pixelsPerUnit = pixelsPerUnit; return l;
        }

        /// <summary>A light for the next picture only: a shot, a slash, a bullet on its way. Call it again for every picture it lasts.</summary>
        /// <param name="at">world position</param>
        /// <param name="radius">in game pixels, like everything else here</param>
        /// <param name="strength">1 is a strong lamp</param>
        public static void Flash(Vector2 at, float radius, float strength, Color colour, bool shadow = true) { if (radius > 0 && strength > 0) flashes.Add(new One { at = at, radius = radius, strength = strength, colour = colour, shadow = shadow }); }

        void OnEnable() { Current = this; }
        void OnDisable()
        {
            if (Current == this) Current = null; Shader.SetGlobalFloat(Id.Count, 0); if (sheet) sheet.enabled = false;
            if (walls) RenderTexture.ReleaseTemporary(walls); if (shadow) RenderTexture.ReleaseTemporary(shadow); if (shine) RenderTexture.ReleaseTemporary(shine); walls = shadow = shine = null;
            Kill(passes); Kill(laid); Kill(corners); passes = laid = null; corners = null; todo?.Release(); todo = null;
        }
        static void Kill(Object o) { if (!o) return; if (Application.isPlaying) Destroy(o); else DestroyImmediate(o); }
        void LateUpdate() => Refresh();

        /// <summary>Runs by itself after every LateUpdate. Call it yourself only if you move the camera later than that, or render by hand.</summary>
        public void Refresh()
        {
            var cam = view ? view : Camera.main; if (!cam) { flashes.Clear(); return; }
            if (!passes)
            {
                passes = new Material(Resources.Load<Shader>("PixelLight/Passes")) { hideFlags = HideFlags.HideAndDontSave }; with = new MaterialPropertyBlock(); todo = new CommandBuffer { name = "Pixel light" };
                if (QualitySettings.activeColorSpace == ColorSpace.Linear) Debug.LogWarning("Pixel Light: the numbers are made for Project Settings > Player > Color Space = Gamma. In Linear the light looks too strong.");
            }
            float p = pixelsPerUnit, h = cam.orthographicSize * 2 * p, w = h * cam.aspect; Vector2 c = (Vector2)cam.transform.position * p; var screen = Rect.MinMaxRect(c.x - w / 2, c.y - h / 2, c.x + w / 2, c.y + h / 2);
            Choose(screen, p); todo.Clear();
            Shader.SetGlobalFloat(Id.Ppu, p); Shader.SetGlobalFloat(Id.Steps, steps); Shader.SetGlobalFloat(Id.Depth, wallDepth); Shader.SetGlobalFloat(Id.Count, count); Shader.SetGlobalVectorArray(Id.At, at); Shader.SetGlobalVectorArray(Id.Colour, colours);
            Shadows(screen, p); Glow(screen, p); Graphics.ExecuteCommandBuffer(todo);
        }

        /// <summary>Lights whose circle touches the screen; the largest if there are too many.</summary>
        void Choose(Rect screen, float p)
        {
            count = 0; foreach (var f in flashes) Take(f, screen, p); flashes.Clear();
            foreach (var l in lamps) if (l.radius > 0 && l.strength > 0) Take(new One { at = l.transform.position, radius = l.radius, strength = l.strength, colour = l.colour, shadow = l.shadow }, screen, p);
            for (int i = 0; i < count; i++) { var u = used[i]; at[i] = new Vector4(u.at.x, u.at.y, u.radius, u.strength); colours[i] = new Vector4(u.colour.r, u.colour.g, u.colour.b, shadows && u.shadow ? 1 : 0); }
        }

        void Take(One l, Rect screen, float p)
        {
            l.at *= p; float x = Mathf.Clamp(l.at.x, screen.xMin, screen.xMax), y = Mathf.Clamp(l.at.y, screen.yMin, screen.yMax); if ((new Vector2(x, y) - l.at).sqrMagnitude >= l.radius * l.radius) return;
            if (count < Most) { used[count++] = l; return; }
            int low = 0; for (int i = 1; i < Most; i++) if (used[i].Weight < used[low].Weight) low = i; if (used[low].Weight < l.Weight) used[low] = l;
        }

        /// <summary>Whole cells in the world, so nothing trembles when the camera moves.</summary>
        static RectInt Cells(Rect r, int more) { int x = Mathf.FloorToInt((r.xMin - more) / Cell) * Cell, y = Mathf.FloorToInt((r.yMin - more) / Cell) * Cell; return new RectInt(x, y, Mathf.CeilToInt((r.xMax + more - x) / Cell) * Cell, Mathf.CeilToInt((r.yMax + more - y) / Cell) * Cell); }

        static void Keep(ref RenderTexture t, int w, int h, RenderTextureFormat format, FilterMode filter)
        {
            if (t && (t.width != w || t.height != h || t.format != format || !t.IsCreated())) { RenderTexture.ReleaseTemporary(t); t = null; }
            if (!t) { t = RenderTexture.GetTemporary(w, h, 0, format, RenderTextureReadWrite.Linear); t.filterMode = filter; t.wrapMode = TextureWrapMode.Clamp; }
        }

        /// <summary>1. what stops light, one dot for each game pixel; 2. for every light and direction the way to the first wall.</summary>
        void Shadows(Rect screen, float p)
        {
            bool any = false; for (int i = 0; i < count; i++) any |= colours[i].w > 0; if (!any) return;
            var area = Cells(screen, margin); var place = new Vector4(area.x, area.y, area.width, area.height);
            Keep(ref walls, area.width, area.height, RenderTextureFormat.R8, FilterMode.Point); Keep(ref shadow, Angles, Most, RenderTextureFormat.ARGB32, FilterMode.Point); Shader.SetGlobalTexture(Id.Walls, walls); Shader.SetGlobalTexture(Id.Shadow, shadow); Shader.SetGlobalVector(Id.WallsArea, place);
            todo.SetRenderTarget(walls); todo.ClearRenderTarget(false, true, Color.clear); todo.SetGlobalVector(Id.Area, place);
            foreach (var b in blocks)
            {
                var r = b.Pixels(p); if (r.xMax <= area.xMin || r.yMax <= area.yMin || r.xMin >= area.xMax || r.yMin >= area.yMax) continue;
                with.Clear(); with.SetVector(Id.Origin, new Vector4(r.x, r.y)); with.SetVector(Id.Right, new Vector4(r.width, 0)); with.SetVector(Id.Up, new Vector4(0, r.height)); if (b.picture) { with.SetTexture(Id.Picture, b.picture); with.SetVector(Id.Cut, new Vector4(0, 0, b.picture.width, b.picture.height)); with.SetVector(Id.Channel, b.Mask); }
                todo.DrawProcedural(Matrix4x4.identity, passes, b.picture ? 0 : 1, MeshTopology.Triangles, 6, 1, with);
            }
            todo.SetRenderTarget(shadow); todo.DrawProcedural(Matrix4x4.identity, passes, 2, MeshTopology.Triangles, 3);
        }

        /// <summary>What shines, with everything in front of it covering it; made small, blurred, and laid over the picture.</summary>
        void Glow(Rect screen, float p)
        {
            if (!sheet) sheet = GetComponent<MeshRenderer>(); sheet.enabled = glow > 0; if (glow <= 0) return;
            var area = Cells(screen, 16); int w = area.width / Cell, h = area.height / Cell; todo.GetTemporaryRT(Id.Bright, area.width, area.height, 0, FilterMode.Bilinear, RenderTextureFormat.ARGB32, RenderTextureReadWrite.Linear); todo.SetRenderTarget(Id.Bright); todo.ClearRenderTarget(false, true, Color.clear); todo.SetGlobalVector(Id.Area, new Vector4(area.x, area.y, area.width, area.height));
            for (int i = 1; i < glows.Count; i++) { var g = glows[i]; int k = i; while (k > 0 && glows[k - 1].Behind(g) > 0) { glows[k] = glows[k - 1]; k--; } glows[k] = g; }      // nearly sorted from the last picture
            foreach (var g in glows) g.Draw(todo, passes, with, area, p);
            var fine = glowSteps > 0 && SystemInfo.SupportsRenderTextureFormat(RenderTextureFormat.ARGBHalf) ? RenderTextureFormat.ARGBHalf : RenderTextureFormat.ARGB32; Keep(ref shine, w, h, fine, FilterMode.Bilinear);      // with 8 bits the faint outer rings would change their hue from dot to dot
            todo.SetGlobalVector(Id.Way, new Vector4(0, 0, 1f / area.width, 1f / area.height)); todo.SetGlobalTexture(Id.Source, Id.Bright); todo.SetRenderTarget(shine); todo.DrawProcedural(Matrix4x4.identity, passes, 3, MeshTopology.Triangles, 3);
            todo.GetTemporaryRT(Id.Half, w, h, 0, FilterMode.Bilinear, fine, RenderTextureReadWrite.Linear); todo.SetGlobalVector(Id.Way, new Vector4(1, 0, 1f / w, 1f / h)); todo.SetGlobalTexture(Id.Source, shine); todo.SetRenderTarget(Id.Half); todo.DrawProcedural(Matrix4x4.identity, passes, 4, MeshTopology.Triangles, 3);
            todo.SetGlobalVector(Id.Way, new Vector4(0, 1, 1f / w, 1f / h)); todo.SetGlobalTexture(Id.Source, Id.Half); todo.SetRenderTarget(shine); todo.DrawProcedural(Matrix4x4.identity, passes, 4, MeshTopology.Triangles, 3); todo.ReleaseTemporaryRT(Id.Half); todo.ReleaseTemporaryRT(Id.Bright);
            if (!laid)
            {
                laid = new Material(Resources.Load<Shader>("PixelLight/Glow")) { hideFlags = HideFlags.HideAndDontSave }; corners = new Mesh { hideFlags = HideFlags.HideAndDontSave, vertices = new[] { new Vector3(0, 0), new Vector3(0, 1), new Vector3(1, 1), new Vector3(1, 0) }, triangles = new[] { 0, 1, 2, 0, 2, 3 } };
                corners.bounds = new Bounds(Vector3.zero, Vector3.one * 1e6f); GetComponent<MeshFilter>().sharedMesh = corners; sheet.sharedMaterial = laid;        // the shader puts it on the screen, wherever this object is
            }
            sheet.sortingLayerName = glowLayer; sheet.sortingOrder = glowOrder;
            laid.SetTexture(Id.Shine, shine); laid.SetVector(Id.ShineArea, new Vector4(area.x, area.y, area.width, area.height)); laid.SetFloat(Id.Strength, glow); laid.SetFloat(Id.Rings, glowSteps);
        }
    }

    static class Id
    {
        static int P(string s) => Shader.PropertyToID(s);
        public static readonly int Count = P("_PixelLightCount"), At = P("_PixelLightAt"), Colour = P("_PixelLightColour"), Steps = P("_PixelLightSteps"), Depth = P("_PixelLightDepth"), Walls = P("_PixelLightWalls"), WallsArea = P("_PixelLightWallsArea"), Low = P("_Low"), Ppu = P("_PixelLightPpu"), Shadow = P("_PixelLightShadow"), Area = P("_PixelLightArea"),
            Bright = P("_PixelLightBright"), Half = P("_PixelLightHalf"), Source = P("_PixelLightSource"), Way = P("_PixelLightWay"), Origin = P("_Origin"), Right = P("_Right"), Up = P("_Up"), Cut = P("_Cut"), Picture = P("_Picture"), Channel = P("_Channel"), Tint = P("_Tint"), Strength = P("_Strength"), Shine = P("_Shine"), ShineArea = P("_ShineArea"), Rings = P("_Rings");
    }
}
