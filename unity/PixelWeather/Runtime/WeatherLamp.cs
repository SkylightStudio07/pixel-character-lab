using UnityEngine;

namespace PixelWeather
{
    /// <summary>A lamp as the weather sees it: it lights drops and snow, and draws a band of light on wet ground. It does not light the picture; that is Pixel Light's work or already painted.</summary>
    [AddComponentMenu("Pixel Weather/Weather Lamp"), ExecuteAlways]
    public class WeatherLamp : MonoBehaviour
    {
        public Color colour = new Color(1, .72f, .4f); [Tooltip("In px")] public float radius = 150; public float strength = 1.5f; [Tooltip("Px above the ground")] public float height = 40;
        void OnEnable() => PixelSky.Add(this); void OnDisable() => PixelSky.Remove(this);

        internal bool Take(PixelSky w, RectInt seen, ref Vector4 where, ref Vector4 light)
        {
            var p = w.Plan(transform.position); float r = radius * 1.75f; if (radius <= 0 || strength <= 0 || p.x + r < seen.x || p.x - r > seen.xMax || p.y + r < seen.y || p.y - r > seen.yMax) return false;
            where = new Vector4(p.x, height / PixelSky.C, (p.y + height) / PixelSky.S, radius); light = new Vector4(colour.r * colour.r, colour.g * colour.g, colour.b * colour.b) * strength; return true;
        }
    }
}
