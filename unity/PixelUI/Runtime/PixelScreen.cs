using System;
using UnityEngine;

namespace PixelUI
{
    /// <summary>
    /// The whole UI: combat screen, dialogue window and settings. Add it to an empty object. It makes its own canvas,
    /// one dot of the UI being a whole number of screen pixels, for a game of 640 x 360 dots or a little more.
    /// </summary>
    [AddComponentMenu("Pixel UI/Pixel Screen"), DefaultExecutionOrder(-50)]
    public class PixelScreen : MonoBehaviour
    {
        [Tooltip("Empty: PixelUIStyle in a Resources folder, and without that the one of this package")] public PixelUIStyle style;
        [Tooltip("Empty: over everything. A camera: drawn by it, for games that render into a small picture first")] public Camera drawnBy;
        [Tooltip("Screen pixels for one dot. 0: as many as fit 640 x 360")] public int scale;
        public int sortingOrder = 1000;
        public PixelPerson person = PixelPerson.Captain;

        /// <summary>Made in OnEnable. Use them from Start on.</summary>
        public PixelHud Hud { get; private set; }
        public PixelDialogue Dialogue { get; private set; }
        public PixelSettings Settings { get; private set; }
        /// <summary>Size of the screen in dots.</summary>
        public int Width { get; private set; } = 640;
        public int Height { get; private set; } = 360;
        public int Scale { get; private set; } = 1;

        const float HudStep = .04f, WindowStep = .05f;
        Canvas canvas; Pen shade; float hudTime, windowTime; bool dim; int dimW, dimH;

        void OnEnable() => Build();
        void OnDisable() { PixelChoices.Changed -= Touch; if (canvas) { if (Application.isPlaying) Destroy(canvas.gameObject); else DestroyImmediate(canvas.gameObject); } canvas = null; }

        /// <summary>Makes everything anew. Called by OnEnable; call it yourself only after you gave another style or camera.</summary>
        public void Build()
        {
            OnDisable(); if (style) PixelChoices.Style = style; var s = PixelChoices.Style;
            canvas = new GameObject("Pixel UI", typeof(RectTransform)) { hideFlags = HideFlags.DontSave, layer = gameObject.layer }.AddComponent<Canvas>(); canvas.transform.SetParent(transform, false);
            canvas.renderMode = drawnBy ? RenderMode.ScreenSpaceCamera : RenderMode.ScreenSpaceOverlay; canvas.worldCamera = drawnBy; if (drawnBy) canvas.planeDistance = drawnBy.nearClipPlane + .1f; canvas.sortingOrder = sortingOrder; canvas.vertexColorAlwaysGammaSpace = true;
            var fonts = new[] { s.body ? s.body : Letters("Galmuri14"), s.bold ? s.bold : Letters("Galmuri11-Bold"), s.small ? s.small : Letters("Galmuri11") }; Pen P(string n, int layers) => new Pen(canvas.transform, n, layers, fonts);
            shade = P("shade", 1); Hud = new PixelHud(this, P("combat", 1)) { Person = person }; Dialogue = new PixelDialogue(this, P("dialogue", 3)); Settings = new PixelSettings(this, P("settings", 1), P("preview", 3)); dim = false; dimW = 0;
            PixelChoices.Changed += Touch; Fit(); Redraw();
        }
        static Font Letters(string name) => Resources.Load<Font>("PixelUI/" + name);
        void Touch() { Hud?.Touch(); Dialogue?.Touch(); Settings?.Touch(); }

        void Fit()
        {
            var r = canvas.pixelRect; if (r.width < 1 || r.height < 1) return; int s = scale > 0 ? scale : Mathf.Max(1, Mathf.FloorToInt(Mathf.Min(r.width / 640, r.height / 360)));
            Scale = s; canvas.scaleFactor = s; Width = Mathf.CeilToInt(r.width / s); Height = Mathf.CeilToInt(r.height / s);
        }

        void LateUpdate()
        {
            hudTime += Time.deltaTime; windowTime += Time.unscaledDeltaTime; int a = Mathf.FloorToInt(hudTime / HudStep), b = Mathf.FloorToInt(windowTime / WindowStep); hudTime -= a * HudStep; windowTime -= b * WindowStep;
            Step(Mathf.Min(a, 10), Mathf.Min(b, 10)); Fit(); Redraw();
        }

        /// <summary>Lets time pass by hand: steps of 40 ms for the combat screen, of 50 ms for the windows. For replays and tests.</summary>
        public void Step(int hud, int windows) { for (int i = 0; i < hud; i++) Hud.Step(); for (int i = 0; i < windows; i++) { Dialogue.Step(); Settings.Step(); } }
        /// <summary>Draws what has changed. LateUpdate does it.</summary>
        public void Redraw()
        {
            if (dim != Settings.IsOpen || dimW != Width || dimH != Height) { dim = Settings.IsOpen; dimW = Width; dimH = Height; shade.Begin(); if (dim) shade.Rect(0, 0, Width, Height, Pen.Hex(0x0b0e20, 115)); shade.End(); }
            Hud.Draw(Width, Height, !Dialogue.IsOpen && !Settings.Previewing); Dialogue.Draw(Width, Height); Settings.Draw(Width, Height);
        }

        /// <summary>A place in the world as dots from the upper left corner, for PixelHud.ShowHint.</summary>
        public Vector2 Dots(Camera cam, Vector3 world) { var v = cam.WorldToViewportPoint(world); return new Vector2(v.x * Width, (1 - v.y) * Height); }
    }
}
