using UnityEngine;

namespace PixelLight
{
    /// <summary>One tile of a map made of the four pictures. The object stands at the upper left corner. Walls, light and glow need nothing else.</summary>
    [AddComponentMenu("Pixel Light/Pixel Map"), ExecuteAlways, RequireComponent(typeof(MeshFilter), typeof(MeshRenderer)), RequireComponent(typeof(PixelBlock), typeof(PixelGlow))]
    public class PixelMap : MonoBehaviour
    {
        [Tooltip("lit, paint, form and haze of the same tile")] public Texture2D lit, paint, form, haze;
        public float pixelsPerUnit = 16;
        [Tooltip("Brightness of the finished colours, for example lower while the lamps are off"), Range(0, 1.5f)] public float gain = 1;
        [Tooltip("The colour of lit air under lamps")] public Color air = new Color(1, .66f, .34f);
        public int sortingOrder;
        Mesh mesh; Material material;

        void OnEnable() => Build();
        void OnDisable() { Kill(mesh); Kill(material); mesh = null; material = null; }
        static void Kill(Object o) { if (!o) return; if (Application.isPlaying) Destroy(o); else DestroyImmediate(o); }
        void OnValidate() { if (material) Apply(); }

        /// <summary>Call it after you have changed the pictures by script.</summary>
        public void Build()
        {
            if (!lit) return; if (!material) material = new Material(Shader.Find("PixelLight/Map")) { hideFlags = HideFlags.HideAndDontSave }; if (!mesh) mesh = new Mesh { hideFlags = HideFlags.HideAndDontSave };
            float w = lit.width / pixelsPerUnit, h = lit.height / pixelsPerUnit; mesh.Clear(); mesh.vertices = new[] { new Vector3(0, -h), new Vector3(0, 0), new Vector3(w, 0), new Vector3(w, -h) }; mesh.uv = new[] { new Vector2(0, 0), new Vector2(0, 1), new Vector2(1, 1), new Vector2(1, 0) }; mesh.triangles = new[] { 0, 1, 2, 0, 2, 3 };
            GetComponent<MeshFilter>().sharedMesh = mesh; GetComponent<MeshRenderer>().sharedMaterial = material; Apply();
        }

        void Apply()
        {
            material.SetTexture("_Lit", lit); material.SetTexture("_Paint", paint); material.SetTexture("_Form", form); material.SetTexture("_Haze", haze); material.SetFloat("_Gain", gain); material.SetColor("_Air", air); GetComponent<MeshRenderer>().sortingOrder = sortingOrder;
            var b = GetComponent<PixelBlock>(); b.picture = haze; b.channel = PixelBlock.From.Blue; b.size = new Vector2(lit.width, lit.height); b.enabled = haze;
        }
        void Update() { if (material) material.SetFloat("_Gain", gain); }
    }
}
