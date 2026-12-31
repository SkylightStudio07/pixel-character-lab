using System;
using UnityEngine;

namespace PixelUI
{
    /// <summary>
    /// The whole UI: title, combat screen, dialogue window, pause, settings, result and leaderboard. Add it to an empty object. It makes its own canvas,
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
        /// <summary>The title and the pause.</summary>
        public PixelMenu Menu { get; private set; }
        public PixelResult Result { get; private set; }
        public PixelBoard Board { get; private set; }
        /// <summary>Size of the screen in dots.</summary>
        public int Width { get; private set; } = 640;
        public int Height { get; private set; } = 360;
        public int Scale { get; private set; } = 1;

        /// <summary>The moment for a sound. The package plays none itself.</summary>
        public event Action<PixelSound> Heard;
        internal void Hear(PixelSound s) => Heard?.Invoke(s);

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
            shade = P("shade", 1); Hud = new PixelHud(this, P("combat", 1)) { Person = person }; var busts = new[] { new Bust(Pen.Painter(canvas.transform, "left portrait"), false), new Bust(Pen.Painter(canvas.transform, "right portrait"), true) }; Dialogue = new PixelDialogue(this, P("dialogue", 3), busts); Menu = new PixelMenu(this, P("menu", 1)); Result = new PixelResult(this, P("result", 1)); Board = new PixelBoard(this, P("leaderboard", 1)); Settings = new PixelSettings(this, P("settings", 1), P("preview", 3)); dim = false; dimW = 0;
            PixelChoices.Changed += Touch; Fit(); Redraw();
        }
        static Font Letters(string name) => Resources.Load<Font>("PixelUI/" + name);
        internal void Touch() { Hud?.Touch(); Dialogue?.Touch(); Settings?.Touch(); Menu?.Touch(); Result?.Touch(); Board?.Touch(); }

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
        public void Step(int hud, int windows) { for (int i = 0; i < hud; i++) Hud.Step(); for (int i = 0; i < windows; i++) { if (!Covered) Dialogue.Step(); Menu.Step(); Result.Step(); Board.Step(); Settings.Step(); } }
        /// <summary>Draws what has changed. LateUpdate does it.</summary>
        public void Redraw()
        {
            if (dim != Covered || dimW != Width || dimH != Height) { dim = Covered; dimW = Width; dimH = Height; shade.Begin(); if (dim) shade.Rect(0, 0, Width, Height, Pen.Hex(0x0b0e20, 115)); shade.End(); }
            bool list = !Settings.IsOpen && !Board.IsOpen;
            Hud.Draw(Width, Height, !Dialogue.IsOpen && !Settings.Previewing && !Menu.IsTitle && !Result.IsOpen && !Board.IsOpen); Dialogue.Draw(Width, Height, !Menu.IsTitle && !Result.IsOpen && !Board.IsOpen && !Settings.IsOpen); Menu.Draw(Width, Height, list && !Result.IsOpen); Result.Draw(Width, Height, list); Board.Draw(Width, Height, !Settings.IsOpen); Settings.Draw(Width, Height);
        }

        // ---------------------------------------------------------------- keys: they go to whatever lies on top
        /// <summary>Something lies over the game: pause, result, leaderboard or settings. The combat screen and a conversation behind it wait.</summary>
        public bool Covered => Settings.IsOpen || Board.IsOpen || Result.IsOpen || Menu.IsOpen && !Menu.IsTitle;
        /// <summary>The keys belong to the UI just now, not to the figure.</summary>
        public bool Busy => Covered || Menu.IsOpen || Dialogue.IsOpen;
        /// <summary>The arrow keys. across: -1 left, 1 right. down: -1 up, 1 down.</summary>
        public void Move(int across, int down) { if (Settings.IsOpen) Settings.Move(across, down); else if (Board.IsOpen) Board.Move(across, down); else if (Result.IsOpen) Result.Move(down); else if (Menu.IsOpen) Menu.Move(down); else if (Dialogue.IsOpen && down != 0) Dialogue.Move(down); }
        /// <summary>The key that says yes.</summary>
        public void Press() { if (Settings.IsOpen) Settings.Press(); else if (Board.IsOpen) Board.Press(); else if (Result.IsOpen) Result.Press(); else if (Menu.IsOpen) Menu.Press(); else Dialogue.Next(); }
        /// <summary>The key that goes back: closes the settings or the leaderboard, and in the pause picks the first line. False if there was nothing to go back from.</summary>
        public bool Back() { if (Settings.IsOpen) Settings.Close(); else if (Board.IsOpen) Board.Back(); else if (Menu.IsOpen && !Menu.IsTitle && !Result.IsOpen) Menu.Back(); else return false; return true; }

        /// <summary>A place in the world as dots from the upper left corner, for PixelHud.ShowHint.</summary>
        public Vector2 Dots(Camera cam, Vector3 world) { var v = cam.WorldToViewportPoint(world); return new Vector2(v.x * Width, (1 - v.y) * Height); }
    }
}
