// A guard carries a lantern through a dark store, opens the shutter to a lit workshop, runs back and cuts.
// It shows the four things a game does with Pixel Light: carry a lamp, open a door, let a slash light the room, and let a figure cover what glows behind it.
// The room itself (PixelMap), the lamps and the camera stand in the scene; this script only moves things.
using System;
using System.Collections;
using UnityEngine;

namespace PixelLight.Samples
{
    public class RoomShow : MonoBehaviour
    {
        [Serializable]
        public class Drawing
        {
            [Tooltip("The pivot of every sprite is the point between the feet")] public Sprite back, body, front;
            public float seconds;
            [Tooltip("Way since the start of the clip, in game pixels")] public float forward;
            [Tooltip("How brightly this drawing lights the room, 0 to 1")] public float flash;
            [Tooltip("Where the lantern hangs, in game pixels from the feet")] public Vector2 lantern;
        }
        [Serializable] public class Clip { public string name; public Drawing[] drawings; }

        public Clip[] clips;
        [Header("The figure: slash behind her, herself, slash in front of her")] public SpriteRenderer back; public SpriteRenderer body, front;
        [Tooltip("The lantern. A child of it carries the PixelLamp")] public Transform lantern;
        [Header("The shutter: a sprite and a PixelBlock on one object")] public Texture2D slats; public SpriteRenderer shutter; public PixelBlock door;
        [Header("Game pixels per second")] public float walk = 54; public float run = 170;
        [Tooltip("Colour, radius and strength of the light a cut throws")] public Color cutColour = new Color(1, .45f, .55f); public float cutRadius = 300, cutStrength = 1.5f;

        const float Ppu = 16; float x, floor; Sprite[] cuts;

        IEnumerator Start()
        {
            x = transform.position.x * Ppu; floor = transform.position.y; float home = x;
            cuts = new Sprite[slats.height + 1]; for (int h = 1; h < cuts.Length; h++) cuts[h] = Sprite.Create(slats, new Rect(0, 0, slats.width, h), new Vector2(0, 1), Ppu, 0, SpriteMeshType.FullRect);
            while (true)
            {
                yield return Stand("wait", .5f);
                yield return Go("walk", 352, walk);
                StartCoroutine(Shutter(0, .8f)); yield return Stand("wait", 1.3f);
                yield return Go("walk", 470, walk);
                StartCoroutine(Shutter(slats.height, .5f)); yield return Stand("wait", 1);
                StartCoroutine(Shutter(0, .4f)); yield return Stand("rest", .6f);
                yield return Go("run", 262, run);
                StartCoroutine(Shutter(slats.height, .4f)); yield return Once("stop");
                yield return Once("cross"); yield return Once("cross_end"); yield return Stand("rest", .5f);
                yield return Go("run", home, run); yield return Once("stop");
            }
        }

        Clip Find(string name) => Array.Find(clips, c => c.name == name);

        /// <summary>Repeats a clip on the spot.</summary>
        IEnumerator Stand(string name, float seconds) { var c = Find(name); for (float t = 0; t < seconds; t += Time.deltaTime) { Show(At(c, t, true), x); yield return null; } }

        /// <summary>Repeats a clip on the way to another place.</summary>
        IEnumerator Go(string name, float to, float speed) { var c = Find(name); for (float t = 0; x != to; t += Time.deltaTime) { x = Mathf.MoveTowards(x, to, speed * Time.deltaTime); Show(At(c, t, true), x); yield return null; } }

        IEnumerator Once(string name)
        {
            var c = Find(name); float whole = 0; foreach (var d in c.drawings) whole += d.seconds;
            for (float t = 0; t < whole; t += Time.deltaTime) { Show(At(c, t, false), x); yield return null; }
            x += c.drawings[c.drawings.Length - 1].forward;
        }

        static Drawing At(Clip c, float t, bool again)
        {
            float whole = 0; foreach (var d in c.drawings) whole += d.seconds; if (again) t %= whole;
            foreach (var d in c.drawings) { if (t < d.seconds) return d; t -= d.seconds; }
            return c.drawings[c.drawings.Length - 1];
        }

        void Show(Drawing d, float at)
        {
            transform.position = new Vector3(Mathf.Round(at + d.forward) / Ppu, floor); back.sprite = d.back; body.sprite = d.body; front.sprite = d.front;      // whole game pixels
            lantern.localPosition = d.lantern / Ppu;
            // A light for this picture only. It has to be given again for every picture it lasts.
            if (d.flash > 0) { var where = d.front ? front : back; PixelLights.Flash(where.bounds.center, cutRadius, cutStrength * d.flash, cutColour); }
        }

        /// <summary>Rolls the shutter up or down. The PixelBlock keeps the size of what can be seen, so the light comes in below it.</summary>
        IEnumerator Shutter(int height, float seconds)
        {
            int from = shutter.enabled ? Mathf.RoundToInt(door.size.y) : 0;
            for (float t = 0; t < 1;)
            {
                t = Mathf.Min(1, t + Time.deltaTime / seconds); int h = Mathf.RoundToInt(Mathf.Lerp(from, height, t));
                shutter.enabled = door.enabled = h > 0; if (h > 0) { shutter.sprite = cuts[h]; door.size = new Vector2(slats.width, h); }
                yield return null;
            }
        }
    }
}
