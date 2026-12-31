// Ported from Wet Pixels (stage_field.py, wind.py, stage_drape.gd, hinge.gdshader): Copyright (c) 2026 Dead Internet Studios, MIT License, see LICENSE.md.
using UnityEngine;

namespace PixelWeather
{
    /// <summary>Moves a sprite in the wind, always by whole px. It answers gusts like a spring, so it swings back after them.</summary>
    [AddComponentMenu("Pixel Weather/Weather Sway"), DefaultExecutionOrder(9000), RequireComponent(typeof(SpriteRenderer)), DisallowMultipleComponent]
    public class WeatherSway : MonoBehaviour
    {
        /// <summary>Shift: moves as one piece, for tufts of leaves on layers of their own. Cloth: the lower rows stream out, for banners and scarves. Tilt: turns round the point it hangs on, for signs and lanterns.</summary>
        public enum Kind { Shift, Cloth, Tilt }
        public Kind kind;
        [Tooltip("Shift: px it goes in full wind to the right, one after the other")] public Vector2Int[] path = { new Vector2Int(1, 0), new Vector2Int(2, 0), new Vector2Int(2, -1), new Vector2Int(1, 0) }; [Tooltip("Shift: seconds for each")] public float hold = .1f;
        [Tooltip("Cloth: so many rows at the top stay where they are")] public int pin = 2; [Tooltip("Cloth: px the lowest row goes in full wind")] public int reach = 8;
        [Tooltip("Tilt: degrees in full wind")] public float degrees = 14; [Tooltip("Tilt: the point it hangs on, in px from the pivot")] public Vector2 hangs;
        [Tooltip("Swings a second")] public float swings = .9f; [Tooltip("0: swings on for long. 1: not at all"), Range(.05f, .99f)] public float damping = .25f; [Tooltip("How strongly the wind takes it")] public float gain = 1; [Tooltip("How much less a wet one moves"), Range(0, 1)] public float wetWeight = .4f;

        SpriteRenderer own; WeatherFace face; MaterialPropertyBlock with; Texture2D map; float[] rows; float x, v, late, seed; Vector3 home; Vector2 moved; bool ready; Sprite last;

        void OnDisable() { if (!ready) return; if (kind == Kind.Shift) transform.localPosition -= (Vector3)moved; moved = default; own.SetPropertyBlock(null); last = null; }
        void OnDestroy() => PixelSky.Kill(map);

        void LateUpdate()
        {
            var w = PixelSky.Current; if (!w) return; if (!ready) { ready = true; own = GetComponent<SpriteRenderer>(); face = GetComponent<WeatherFace>(); with = new MaterialPropertyBlock(); seed = Mathf.Abs(transform.position.x * 3.7f + transform.position.y * 1.3f) % 1; if (kind != Kind.Shift && own.sprite && own.sprite.packed && own.sprite.packingMode == SpritePackingMode.Tight) Debug.LogWarning("Weather Sway: Cloth and Tilt need sprites that are not packed tightly.", this); }
            float p = w.pixelsPerUnit, push = w.Gusts(w.Plan(transform.position).x), freq = 6.2831853f * swings, a = damping * freq, d = freq * Mathf.Sqrt(1 - damping * damping), h = 1 / 30f, fade = Mathf.Exp(-a * h), c = Mathf.Cos(d * h), s = Mathf.Sin(d * h) / d;
            late = Mathf.Min(late + Time.deltaTime, .2f); while (late >= h) { late -= h; float off = x - push, to = push + fade * ((c + a * s) * off + s * v); v = fade * (-freq * freq * s * off + (c - a * s) * v); x = to; }
            float air = Mathf.Clamp(w.now.wind + x, -1, 1), side = air < 0 ? -1 : 1, force = Mathf.Min(1, Mathf.Abs(air) * gain) * (1 - wetWeight * (face ? face.Water.x : 0)), clock = (float)(w.Clock % 3600);
            if (kind == Kind.Shift)
            {
                force = Mathf.Floor(.5f + force * 3) / 3; var o = path.Length > 0 ? path[(int)(clock / Mathf.Max(.01f, hold) + seed * path.Length) % path.Length] : default; var to = new Vector2(Mathf.Floor(o.x * force * side + .5f), Mathf.Floor(o.y * force + .5f)) / p;
                var scale = transform.parent ? transform.parent.lossyScale : Vector3.one; to = new Vector2(to.x / scale.x, to.y / scale.y); transform.localPosition += (Vector3)(to - moved); moved = to; return;
            }
            var sprite = own.sprite; if (!sprite) return; var cell = sprite.textureRect; int high = (int)cell.height;
            if (kind == Kind.Cloth)
            {
                if (rows == null || rows.Length != high) { rows = new float[high]; PixelSky.Kill(map); map = new Texture2D(1, high, TextureFormat.RFloat, false, true) { hideFlags = HideFlags.HideAndDontSave, filterMode = FilterMode.Point }; last = null; }
                float phase = Mathf.Floor((clock + seed * 3) / .06f) * .54f; int prior = 0;      // neighbouring rows differ by 1 px at most, so a thread never tears
                for (int k = 0; k < high; k++)
                {
                    if (k >= pin) { float u = (k - pin + 1f) / (high - pin), wave = .16f * Mathf.Sin(phase - 4.7f * u) + .085f * Mathf.Sin(phase * 1.7f - 7 * u); int goal = Mathf.Min(reach, Mathf.FloorToInt(.5f + force * reach * u * (.78f + .22f * u + wave) + 1e-7f)) * (int)side; prior = Mathf.Clamp(goal, prior - 1, prior + 1); }
                    rows[high - 1 - k] = prior;
                }
                map.SetPixelData(rows, 0); map.Apply(false);
            }
            own.GetPropertyBlock(with); if (sprite != last) { last = sprite; with.SetVector(Id.Cell, new Vector4(cell.x, cell.y, cell.width, cell.height)); with.SetFloat(Id.Cloth, kind == Kind.Cloth ? 1 : 0); if (map) with.SetTexture(Id.Rows, map); }
            with.SetFloat(Id.Flip, own.flipX ? -1 : 1); if (kind == Kind.Tilt) { float turn = Mathf.Round(degrees * force * side * 2) / 2 * Mathf.Deg2Rad; var q = sprite.pivot - sprite.textureRectOffset; with.SetVector(Id.Tilt, new Vector4(Mathf.Tan(turn / 2), Mathf.Sin(turn), q.x + (own.flipX ? -hangs.x : hangs.x), q.y + hangs.y)); }
            own.SetPropertyBlock(with);
        }
    }
}
