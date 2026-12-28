using UnityEngine;
using UnityEngine.Rendering;

namespace PixelLight
{
    /// <summary>
    /// Tells the glow about one renderer. Strength above 0: it shines. Strength 0: it does not, but it covers what shines behind it; give that to people and to things that stand in front of lamps.
    /// Works on a SpriteRenderer, on a mesh whose shader has a pass named "PixelGlow" (PixelLight/Map has one), and on any other mesh with colours in its vertices.
    /// </summary>
    [AddComponentMenu("Pixel Light/Pixel Glow"), ExecuteAlways, RequireComponent(typeof(Renderer))]
    public class PixelGlow : MonoBehaviour
    {
        [Range(0, 1)] public float strength = 1;
        [Tooltip("Multiply by the colour of the SpriteRenderer. Off if the shader uses that colour for something else")] public bool useColour = true;
        [Tooltip("World height below which nothing is drawn, for example the surface of water")] public float above = -1e6f;
        Renderer own; SpriteRenderer sprite; MeshFilter mesh; Material material; int pass, layer; static int made; int number;
        void Awake() => number = made++;
        void OnEnable() { own = GetComponent<Renderer>(); sprite = own as SpriteRenderer; mesh = GetComponent<MeshFilter>(); PixelLights.Add(this); }
        void OnDisable() => PixelLights.Remove(this);

        /// <summary>Above 0: this one is drawn later than g.</summary>
        internal int Behind(PixelGlow g)
        {
            if (own.sortingLayerID != g.own.sortingLayerID) return SortingLayer.GetLayerValueFromID(own.sortingLayerID) - SortingLayer.GetLayerValueFromID(g.own.sortingLayerID);
            return own.sortingOrder != g.own.sortingOrder ? own.sortingOrder - g.own.sortingOrder : number - g.number;
        }

        internal void Draw(CommandBuffer todo, Material passes, MaterialPropertyBlock with, RectInt area, float p)
        {
            if (!own.enabled) return;
            if (!sprite)
            {
                if (!mesh || !mesh.sharedMesh) return; var b = own.bounds; if (b.max.x * p <= area.xMin || b.min.x * p >= area.xMax || b.max.y * p <= area.yMin || b.min.y * p >= area.yMax) return;
                if (material != own.sharedMaterial) { material = own.sharedMaterial; pass = material ? material.FindPass("PixelGlow") : -1; }
                with.Clear(); with.SetFloat(Id.Low, above * p); with.SetFloat(Id.Strength, strength); if (pass >= 0) todo.DrawMesh(mesh.sharedMesh, transform.localToWorldMatrix, material, 0, pass, with); else todo.DrawMesh(mesh.sharedMesh, transform.localToWorldMatrix, passes, 0, 6, with); return;
            }
            var s = sprite.sprite; var c = useColour ? sprite.color : Color.white; if (!s || c.a <= 0 || s.packed && s.packingMode == SpritePackingMode.Tight) return;
            float u = s.pixelsPerUnit; var cut = s.textureRect; Vector2 from = (s.textureRectOffset - s.pivot) / u, size = cut.size / u; if (sprite.flipX) { from.x = -from.x; size.x = -size.x; } if (sprite.flipY) { from.y = -from.y; size.y = -size.y; }
            var m = transform.localToWorldMatrix; Vector2 o = m.MultiplyPoint3x4(from) * p, right = m.MultiplyVector(new Vector3(size.x, 0)) * p, up = m.MultiplyVector(new Vector3(0, size.y)) * p;
            float x0 = o.x + Mathf.Min(0, right.x) + Mathf.Min(0, up.x), x1 = o.x + Mathf.Max(0, right.x) + Mathf.Max(0, up.x), y0 = o.y + Mathf.Min(0, right.y) + Mathf.Min(0, up.y), y1 = o.y + Mathf.Max(0, right.y) + Mathf.Max(0, up.y); if (x1 <= area.xMin || x0 >= area.xMax || y1 <= area.yMin || y0 >= area.yMax) return;
            with.Clear(); with.SetFloat(Id.Low, above * p); with.SetVector(Id.Origin, o); with.SetVector(Id.Right, right); with.SetVector(Id.Up, up); with.SetVector(Id.Cut, new Vector4(cut.x, cut.y, cut.width, cut.height)); with.SetTexture(Id.Picture, s.texture); with.SetVector(Id.Tint, new Vector4(c.r * strength, c.g * strength, c.b * strength, c.a));
            todo.DrawProcedural(Matrix4x4.identity, passes, 5, MeshTopology.Triangles, 6, 1, with);
        }
    }
}
