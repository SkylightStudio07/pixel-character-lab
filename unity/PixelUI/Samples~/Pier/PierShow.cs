// A fight, a conversation and the settings, without a game behind them: the keys only change the numbers that a game would change.
// X cut the boss   C take a blow   V heal   B big move   T talk   Esc settings   Tab the other person   arrows, Enter: choose
using System.Collections;
using UnityEngine;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

namespace PixelUI.Samples
{
    public class PierShow : MonoBehaviour
    {
        public PixelScreen ui;
        const int BossMax = 30; int move; double started; bool talking;

        IEnumerator Start()
        {
            ui.Settings.Closed += () => Time.timeScale = 1; Meet(); yield return null;
            while (true)
            {
                yield return null;
                if (ui.Settings.IsOpen) { Choose(); continue; }
                if (Down(Key.Settings)) { Time.timeScale = 0; ui.Settings.Open(); continue; }
                if (talking) { Answer(); continue; }
                ui.Hud.Seconds = Time.timeAsDouble - started; Fight();
                if (Down(Key.Talk)) StartCoroutine(Talk());
            }
        }

        void Meet() { ui.Hud.Health = PixelHud.MaxHealth; ui.Hud.Gauge = 0; started = Time.timeAsDouble; ui.Hud.ShowBoss(Korean ? "심해의 잠수부" : "Deep-Sea Diver", BossMax); ui.Hud.ShowHint("X", Korean ? "베기 · 달이 찬다" : "Cut to fill the moon", new Vector2(ui.Width / 2, 250)); }

        void Fight()
        {
            var h = ui.Hud;
            if (Down(Key.Cut)) { Hurt(1); h.Gauge++; if (h.Gauge == PixelHud.Full) h.ShowHint("B", Korean ? "큰 기술" : "Big move", new Vector2(ui.Width / 2, 250)); else if (h.Gauge > 1) h.HideHint(); }
            if (Down(Key.Blow)) h.Health--; if (Down(Key.Heal)) h.Health++;
            if (Down(Key.Big) && h.Gauge >= PixelHud.Full) { h.Use(move); move = (move + 1) % 3; h.Gauge -= PixelHud.Full; Hurt(5); h.HideHint(); }
            h.BossOpen = h.Health == 1; if (Down(Key.Other)) h.Person = h.Person == PixelPerson.Captain ? PixelPerson.Courier : PixelPerson.Captain;
        }
        void Hurt(int by) { ui.Hud.BossHealth -= by; if (ui.Hud.BossHealth == 0) StartCoroutine(Again()); }
        IEnumerator Again() { yield return new WaitForSeconds(2.5f); if (ui.Hud.BossHealth == 0) Meet(); }

        // --- a conversation: one line after the other, then a question
        IEnumerator Talk()
        {
            talking = true; string captain = Korean ? "항구 경비대장" : "Harbour Captain", courier = Korean ? "우산 배달부" : "Umbrella Courier"; var d = ui.Dialogue;
            d.Say(PixelPerson.Captain, captain, Korean ? "이 시간에 배달이야? 부두는 벌써 닫았는데." : "A delivery at this hour? The pier's already closed."); while (d.Busy) yield return null;
            d.Say(PixelPerson.Courier, courier, Korean ? "급한 소포인데 어쩌죠..." : "It's an urgent one. What do I do?"); while (d.Busy) yield return null;
            if (Korean) d.Ask("소포를 보여 준다", "다른 길을 묻는다", "그냥 돌아간다"); else d.Ask("Show the parcel", "Ask for another way", "Go home"); while (d.Busy) yield return null;
            string[] say = Korean ? new[] { "정말 급한 거네. 불 켜 둘 테니까 다녀와.", "저쪽 길은 물에 잠겼어. 이쪽으로 와.", "그래. 발밑 조심하고." } : new[] { "That is urgent. Go on, I'll leave the light on.", "The road over there is flooded. Come this way.", "All right. Watch your step." };
            d.Say(PixelPerson.Captain, captain, say[d.Picked]); while (d.Busy) yield return null;
            d.Close(); talking = false;
        }
        void Answer() { if (Down(Key.Up)) ui.Dialogue.Move(-1); if (Down(Key.Downwards)) ui.Dialogue.Move(1); if (Down(Key.Yes) || Down(Key.Cut)) ui.Dialogue.Next(); }
        void Choose() { var s = ui.Settings; if (Down(Key.Up)) s.Move(0, -1); if (Down(Key.Downwards)) s.Move(0, 1); if (Down(Key.Left)) s.Move(-1, 0); if (Down(Key.Right)) s.Move(1, 0); if (Down(Key.Yes)) s.Press(); else if (Down(Key.Settings)) s.Close(); }

        static bool Korean => PixelChoices.Style.language == PixelLanguage.Korean;
        enum Key { Cut, Blow, Heal, Big, Talk, Settings, Other, Up, Downwards, Left, Right, Yes }
#if ENABLE_INPUT_SYSTEM
        static readonly UnityEngine.InputSystem.Key[] keys = { UnityEngine.InputSystem.Key.X, UnityEngine.InputSystem.Key.C, UnityEngine.InputSystem.Key.V, UnityEngine.InputSystem.Key.B, UnityEngine.InputSystem.Key.T, UnityEngine.InputSystem.Key.Escape, UnityEngine.InputSystem.Key.Tab, UnityEngine.InputSystem.Key.UpArrow, UnityEngine.InputSystem.Key.DownArrow, UnityEngine.InputSystem.Key.LeftArrow, UnityEngine.InputSystem.Key.RightArrow, UnityEngine.InputSystem.Key.Enter };
        static bool Down(Key k) => Keyboard.current != null && Keyboard.current[keys[(int)k]].wasPressedThisFrame;
#else
        static readonly KeyCode[] keys = { KeyCode.X, KeyCode.C, KeyCode.V, KeyCode.B, KeyCode.T, KeyCode.Escape, KeyCode.Tab, KeyCode.UpArrow, KeyCode.DownArrow, KeyCode.LeftArrow, KeyCode.RightArrow, KeyCode.Return };
        static bool Down(Key k) => Input.GetKeyDown(keys[(int)k]);
#endif
    }
}
