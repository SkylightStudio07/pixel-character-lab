using UnityEngine;

namespace PixelLight
{
    /// <summary>Something that stops light. Without a picture it is a box, good for a door that can open; with a picture everything above one half in the channel stops light.</summary>
    [AddComponentMenu("Pixel Light/Pixel Block"), ExecuteAlways]
    public class PixelBlock : MonoBehaviour
    {
        public enum From { Red, Green, Blue, Alpha }
        [Tooltip("Width and height in game pixels. The object stands at the upper left corner")] public Vector2 size = new Vector2(16, 64);
        [Tooltip("Optional: the shape, one dot for each game pixel")] public Texture2D picture;
        public From channel = From.Alpha;
        void OnEnable() => PixelLights.Add(this);
        void OnDisable() => PixelLights.Remove(this);
        internal Vector4 Mask => new Vector4(channel == From.Red ? 1 : 0, channel == From.Green ? 1 : 0, channel == From.Blue ? 1 : 0, channel == From.Alpha ? 1 : 0);
        internal Rect Pixels(float p) { Vector2 at = transform.position * p; float x = Mathf.Round(at.x), y = Mathf.Round(at.y); return new Rect(x, y - size.y, size.x, size.y); }
        void OnDrawGizmosSelected() { var r = Pixels(PixelLights.Current ? PixelLights.Current.pixelsPerUnit : 16); float p = PixelLights.Current ? PixelLights.Current.pixelsPerUnit : 16; Gizmos.color = Color.red; Gizmos.DrawWireCube(r.center / p, r.size / p); }
    }
}
