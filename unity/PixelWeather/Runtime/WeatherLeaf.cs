// Ported from Wet Pixels (stage_drift.gd): Copyright (c) 2026 Dead Internet Studios, MIT License, see LICENSE.md.
using UnityEngine;

namespace PixelWeather
{
    /// <summary>A loose leaf or scrap of paper: falls, lies, floats on puddles, and flies up under a foot, a blade or the wind. It moves this object. Without a Weather Ground it lies on the line where it starts.</summary>
    [AddComponentMenu("Pixel Weather/Weather Leaf"), DefaultExecutionOrder(9001), DisallowMultipleComponent]
    public class WeatherLeaf : MonoBehaviour
    {
        [Tooltip("Px above the ground at the start")] public int height; [Tooltip("Px a second")] public float fall = 20; [Tooltip("How strongly the wind takes it")] public float windGain = 1;
        [Tooltip("Pictures while it is in the air, 10 a second")] public Sprite[] flying; [Tooltip("Picture when it lies")] public Sprite lying;

        Vector3 at, speed; float seed, clock, held, wet, late; bool lies, ready; SpriteRenderer sprite; WeatherFace face; WeatherGround ground;       // at: x, row, height
        void OnEnable() => PixelSky.Leaves.Add(this); void OnDisable() => PixelSky.Leaves.Remove(this);

        void LateUpdate()
        {
            var w = PixelSky.Current; if (!w) return;
            if (!ready) { ready = true; var p = w.Plan(transform.position); at = new Vector3(p.x, p.y + height, height); seed = Mathf.Abs(at.x * 7 + at.y * 13) % 701 * .037f; sprite = GetComponent<SpriteRenderer>(); face = GetComponent<WeatherFace>(); foreach (var g in PixelSky.Grounds) if (g.Solid(at.x, at.y)) ground = g; float low = Floor; lies = at.z <= low; if (lies) at.z = low; }
            late = Mathf.Min(late + Time.deltaTime, .1f); while (late >= 1 / 60f) { late -= 1 / 60f; Go(w, 1 / 60f); }
            int z = Mathf.RoundToInt(at.z); var q = w.World(Mathf.Floor(at.x), Mathf.Floor(at.y) - z); transform.position = new Vector3(q.x, q.y, transform.position.z); if (face) face.height = z;
            if (sprite) { var s = lies || flying == null || flying.Length == 0 ? lying : flying[(int)(clock * 10) % flying.Length]; if (s) sprite.sprite = s; }
        }

        float Floor => ground ? ground.Height : 0; bool Solid(float x, float y) => !ground || ground.Solid(x, y);

        internal void Sweep(Vector3 a, Vector3 b, float strength) { var d = b - a; if (d.sqrMagnitude < .0001f) return; var up = new Vector3(0, Floor, Floor); Toss(a + d * Mathf.Clamp01(Vector3.Dot(at - up - a, d) / d.sqrMagnitude), new Vector2(d.x, d.y).normalized, strength); }

        internal void Toss(Vector3 from, Vector2 way, float strength)
        {
            var d = at - from - new Vector3(0, Floor, Floor); float far = new Vector3(d.x, d.y * 2, d.z).magnitude; if (far >= 10 || strength <= 0) return; float force = Mathf.Sqrt(Mathf.Min(2, strength)) * (1 - WeatherFace.Smooth(1, 10, far)) * (1 - .52f * wet); if (force < .04f) return;
            var o = new Vector2(d.x, d.y).normalized; speed = new Vector3(Mathf.Clamp(speed.x + force * (way.x * 42 + o.x * 26), -108, 108), Mathf.Clamp(speed.y + force * (way.y * 16 + o.y * 12), -30, 30), Mathf.Max(speed.z, force * 54)); lies = false; held = 0;
        }

        void Go(PixelSky w, float dt)
        {
            clock += dt; var now = w.now; Vector2 flow = default; float water = ground ? ground.Water(at.x, at.y, now, out flow) : 0, rain = w.Open(new Vector2(at.x, at.y), at.z, now.wind) ? now.rain : 0, afloat = lies ? water : 0, goal = Mathf.Max(rain, Mathf.Min(1, afloat * 2));
            wet = Mathf.Lerp(wet, goal, 1 - Mathf.Exp(-dt * (goal > wet ? 3.4f : .38f))); float phase = seed + clock * (3.2f + .013f * fall), breeze = Mathf.Clamp(now.wind + w.Gusts(at.x), -1, 1) * windGain * (.83f + .24f * Mathf.Sin(.71f * phase) + .15f * Mathf.Sin(1.47f * phase));
            if (lies)
            {
                held += dt; float grip = .64f + .75f * wet + .8f * now.cover;
                if (held > .4f && Mathf.Abs(breeze) > grip && afloat < .15f) { speed.z = Mathf.Min(32, 12 + Mathf.Abs(breeze) * 13); lies = false; }
                else { var drift = (flow * .82f + new Vector2(6 * breeze, .55f * Mathf.Sin(phase))) * (Mathf.Min(1, afloat * 2) * (1 - now.cover)); float drag = 1 - Mathf.Exp(-dt * (afloat > .08f ? 5 : 17)); speed.x = Mathf.Lerp(speed.x, drift.x, drag); speed.y = Mathf.Lerp(speed.y, drift.y, drag); }
            }
            if (!lies)
            {
                float broad = Mathf.Abs(Mathf.Cos(phase)), end = fall * (1.38f - .38f * broad + .36f * wet), carry = breeze * (30 + 10 * broad) + 10 * Mathf.Sin(phase), low = Floor;
                speed = new Vector3(Mathf.Lerp(speed.x, carry, 1 - Mathf.Exp(-dt * (2 + broad))), Mathf.Lerp(speed.y, 3 * Mathf.Sin(phase * .71f), 1 - Mathf.Exp(-dt * 2)), Mathf.Lerp(speed.z, -end, 1 - Mathf.Exp(-dt * 3.1f))); at.z += speed.z * dt;
                if (at.z <= low) { at.z = low; lies = true; held = 0; if (ground) ground.Land(at.x, at.y, Mathf.Min(.25f, Mathf.Abs(speed.z) * .005f), now); speed *= .32f; speed.z = 0; }
            }
            int steps = Mathf.Max(1, Mathf.CeilToInt(Mathf.Max(Mathf.Abs(speed.x), Mathf.Abs(speed.y)) * dt));      // one px at a time, so an edge stops it
            for (int k = 0; k < steps; k++) { float x = at.x + speed.x * dt / steps; if (Solid(x, at.y)) at.x = x; else speed.x *= -.18f; float y = at.y + speed.y * dt / steps; if (Solid(at.x, y)) at.y = y; else speed.y *= -.18f; }
        }
    }
}
