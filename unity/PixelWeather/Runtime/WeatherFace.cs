using UnityEngine; using UnityEngine.Rendering; using UnityEngine.Tilemaps;

namespace PixelWeather
{
    /// <summary>
    /// Tells the weather about one picture of the scene: what it is and where it stands. It works on every Renderer with a flat picture: sprites, meshes, tilemaps.
    /// Everything on the ground needs one, also the figures; what has none is painted over by the reflections.
    /// </summary>
    [AddComponentMenu("Pixel Weather/Weather Face"), ExecuteAlways, RequireComponent(typeof(Renderer)), DisallowMultipleComponent]
    public class WeatherFace : MonoBehaviour
    {
        /// <summary>Backdrop: far away. Ground: seen from above, takes water and snow. Standing: upright on the ground. Roof: flat and high up, keeps the rain off.</summary>
        public enum Kind { Backdrop, Ground, Standing, Roof }
        public Kind kind = Kind.Standing;
        [Tooltip("Standing: px from its pivot up to the line where it stands; 0 if the pivot is at the feet. Backdrop: px from its lower edge up to the line where the ground begins")] public int foot;
        [Tooltip("Px above the ground. Standing: how high it is in the air. Roof: height of its front edge")] public int height;
        [Tooltip("How much water it takes"), Range(0, 1)] public float wet = 1; [Tooltip("0: wet all over. 1: only in puddles"), Range(0, 1)] public float puddles = .6f; [Tooltip("The dark lines of the painting bend the reflections"), Range(0, 1)] public float relief = .3f; [Tooltip("How much snow stays on it"), Range(0, 1)] public float snow = 1;
        [Tooltip("How much of the mist lies in front of it"), Range(0, 1)] public float mist = 1;
        [Tooltip("Hides the sky and the lamps of the weather, and darkens the ground at its foot")] public bool stopsLight = true;
        [Tooltip("For scenes from the side: rain ends at its outline. If one thing has this, the whole scene counts as seen from the side")] public bool stopsRain;
        [Tooltip("Gives light back to things nearby (Pixel Sky > Bounce)")] public bool givesLight = true;
        [Tooltip("Colours of the picture that are cloth: they get dark when it rains on them. Up to 4")] public Color32[] cloth = new Color32[0]; [Tooltip("Seconds until it is wet, and until it is dry")] public float soak = 1.6f, dry = 3.8f;
        [Tooltip("A picture laid out like the sprite's texture. r: takes water, g: cloth, b: keeps snow")] public Texture2D mask;

        /// <summary>Water in the cloth: outside, in the folds, drops on it.</summary>
        public Vector3 Water { get; private set; }

        Renderer own; SpriteRenderer sprite; SortingGroup group; Tilemap tiles; Material material; int pass, paint; Vector2 raw; static int made; int number;
        internal RectInt Cut; internal Vector2Int Place; internal Vector2 At; internal float CutRow, CutHeight, Left, Row, Wide, High; internal int Top, Number;
        internal bool Flat => kind == Kind.Ground || kind == Kind.Roof; internal bool Still => kind == Kind.Ground || kind == Kind.Backdrop; internal bool HasCloth => cloth != null && cloth.Length > 0 || mask;

        void Awake() => number = made++;
        void OnEnable() { own = GetComponent<Renderer>(); sprite = own as SpriteRenderer; tiles = GetComponent<Tilemap>(); group = GetComponentInParent<SortingGroup>(); PixelSky.Add(this); }
        void OnDisable() => PixelSky.Remove(this);

        /// <summary>Where it is, in px of the weather. False if it is not near the screen.</summary>
        internal bool Measure(PixelSky w, RectInt around)
        {
            float p = w.pixelsPerUnit; var o = w.Origin; var b = own.bounds; if (tiles) { b = tiles.localBounds; b.SetMinMax(transform.TransformPoint(b.min), transform.TransformPoint(b.max)); }      // the bounds of its renderer are too large
            At = w.Plan(transform.position); At = new Vector2(Mathf.Round(At.x), Mathf.Round(At.y));
            int x0 = Mathf.FloorToInt(b.min.x * p - o.x + .02f), x1 = Mathf.CeilToInt(b.max.x * p - o.x - .02f), y0 = Mathf.FloorToInt(o.y - b.max.y * p + .02f), y1 = Mathf.CeilToInt(o.y - b.min.y * p - .02f);
            Left = x0; Wide = x1 - x0; High = y1 - y0; Top = y0; Row = Flat ? y1 + height : kind == Kind.Standing ? At.y - foot + height : y1 - foot;
            if (!own.enabled || sprite && !sprite.sprite) return false;
            int l = Mathf.Max(x0, around.x), r = Mathf.Min(x1, around.xMax), t = Mathf.Max(y0, around.y), d = Mathf.Min(y1, around.yMax); if (r <= l || d <= t) return false;
            Cut = new RectInt(l, t, r - l, d - t); CutHeight = Flat ? height : Row - d; CutRow = Flat ? d + height : Row; return true;
        }

        /// <summary>Above 0: this one is drawn later than f.</summary>
        internal int Behind(WeatherFace f)
        {
            int a = SortingLayer.GetLayerValueFromID(group ? group.sortingLayerID : own.sortingLayerID) - SortingLayer.GetLayerValueFromID(f.group ? f.group.sortingLayerID : f.own.sortingLayerID); if (a != 0) return a;
            a = (group ? group.sortingOrder : own.sortingOrder) - (f.group ? f.group.sortingOrder : f.own.sortingOrder); if (a != 0) return a;
            if (group && group == f.group) return own.sortingOrder != f.own.sortingOrder ? own.sortingOrder - f.own.sortingOrder : number - f.number; return Row != f.Row ? Row > f.Row ? 1 : -1 : number - f.number;
        }

        internal void Draw(CommandBuffer todo, RenderPipelineAsset pipeline)
        {
            if (material != own.sharedMaterial)
            {
                material = own.sharedMaterial; pass = 0; paint = 0; if (!material) return;
                if (pipeline) for (int i = 0; i < material.passCount; i++) { var tag = material.shader.FindPassTagValue(i, new ShaderTagId("LightMode")).name; if (tag == "" || tag == "SRPDefaultUnlit" || tag == "UniversalForward") { pass = i; break; } }       // the 2D lights of URP belong to the screen, so they cannot be used here
                paint = material.HasProperty(Id.MainTex) ? 0 : material.HasProperty(Id.BaseMap) ? Id.BaseMap : material.HasProperty(Id.Paint) ? Id.Paint : -1;
            }
            if (material) todo.DrawRenderer(own, material, 0, pass);
        }

        internal void DrawPaint(CommandBuffer todo, Material passes, Vector4[] clothes)
        {
            if (!material || paint == -1) return; int n = cloth == null ? 0 : Mathf.Min(cloth.Length, clothes.Length); for (int i = 0; i < n; i++) clothes[i] = (Color)cloth[i];
            var other = paint == 0 ? null : material.GetTexture(paint); todo.SetGlobalFloat(Id.Use, other ? 2 : sprite ? 1 : 0); if (other) todo.SetGlobalTexture(Id.PaintOf, other); else if (!sprite && material.mainTexture) todo.SetGlobalTexture(Id.MainTex, material.mainTexture);
            todo.SetGlobalFloat(Id.Masked, mask ? 1 : 0); if (mask) todo.SetGlobalTexture(Id.MaskOf, mask); todo.SetGlobalFloat(Id.Colours, n); if (n > 0) todo.SetGlobalVectorArray(Id.Clothes, clothes); todo.DrawRenderer(own, passes, 0, 0);
        }

        /// <summary>Two stores of water: the outside takes it up and dries fast, the folds slowly.</summary>
        internal void Soak(PixelSky w, float dt)
        {
            float rain = w.Open(new Vector2(At.x, Row), kind == Kind.Standing ? height + 8 : height, w.now.wind) ? w.now.rain : 0, up = 3 * rain / Mathf.Max(.01f, soak), down = 3 * (1 - rain) / Mathf.Max(.01f, dry), slow = .44f * up + .5f * down;
            raw.x = Mathf.Lerp(raw.x, up / (up + down), 1 - Mathf.Exp(-(up + down) * dt)); raw.y = Mathf.Lerp(raw.y, .44f * up / slow, 1 - Mathf.Exp(-slow * dt)); Water = new Vector3(Smooth(.08f, .88f, raw.x), Smooth(.2f, .93f, raw.y), Smooth(.015f, .7f, rain));
        }
        internal static float Smooth(float a, float b, float v) { v = Mathf.Clamp01((v - a) / (b - a)); return v * v * (3 - 2 * v); }

        void OnDrawGizmosSelected()       // the line where it touches the ground
        {
            var w = PixelSky.Current; if (!w || !own) return; Gizmos.color = Color.cyan; Gizmos.DrawLine(w.World(Left, Row), w.World(Left + Wide, Row)); if (Flat && height > 0) Gizmos.DrawLine(w.World(Left, Row - High), w.World(Left + Wide, Row - High));
        }
    }
}
