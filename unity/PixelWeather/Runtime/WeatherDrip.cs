// Ported from Wet Pixels (stage_field.gd): Copyright (c) 2026 Dead Internet Studios, MIT License, see LICENSE.md.
using System.Collections.Generic; using UnityEngine;

namespace PixelWeather
{
    /// <summary>Drops from this point, for eaves, awnings and branches. Where one lands on wet ground it leaves a ring and moves the water a little.</summary>
    [AddComponentMenu("Pixel Weather/Weather Drip"), DefaultExecutionOrder(9002)]
    public class WeatherDrip : MonoBehaviour
    {
        [Tooltip("Px above the ground")] public float height = 40; [Tooltip("Seconds between two drops")] public float every = 1.1f; [Tooltip("Size of the ring")] public float size = 1.5f; [Tooltip("Also when the ground is dry")] public bool always;
        readonly List<float> falling = new List<float>(); readonly List<Vector2> rings = new List<Vector2>(); float wait = -1;      // rings: age, x of its place

        void LateUpdate()
        {
            var w = PixelSky.Current; if (!w) return; float dt = Time.deltaTime, whole = Mathf.Sqrt(height / 150); var p = w.Plan(transform.position); float x = Mathf.Floor(p.x + .01f), row = p.y + height; if (wait < 0) wait = Mathf.Abs(x * .618f) % 1 * every;
            if (always || w.now.wet > .05f) { wait -= dt; if (wait <= 0) { wait += Mathf.Max(.05f, every); falling.Add(0); } }
            for (int i = falling.Count - 1; i >= 0; i--)
            {
                float t = falling[i] += dt; if (t < whole) { w.Drops.Add(new Vector4(x, Mathf.Floor(p.y + 150 * t * t), row)); continue; }
                falling.RemoveAt(i); rings.Add(new Vector2(0, x)); foreach (var g in PixelSky.Grounds) if (g.Solid(x, row)) g.Land(x, row, .08f * size, w.now);
            }
            for (int i = rings.Count - 1; i >= 0; i--) { var r = rings[i]; w.Rings.Add(new Vector4(r.y, row, r.x * 1000, size)); r.x += dt; if (r.x >= .8f) rings.RemoveAt(i); else rings[i] = r; }
        }
    }
}
