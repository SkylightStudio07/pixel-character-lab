// A small game around the UI, without a real game behind it: title, fight, conversation, pause, settings, result and leaderboard.
// In the fight:   X cut the boss   C take a blow   V heal   B big move   T talk   Tab the other person   Esc pause
// Everywhere else:   arrows, Z or Enter: choose   Esc: back
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
#if ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

namespace PixelUI.Samples
{
    public class PierShow : MonoBehaviour
    {
        public PixelScreen ui;
        const int BossMax = 30; int move, cuts, blows; bool fighting; Coroutine talk;
        readonly List<PixelRecord> all = new List<PixelRecord>(), own = new List<PixelRecord>(); PixelRecord last;

        void Start()
        {
            string[] names = Korean ? new[] { "파도", "moonhop", "등대지기", "새벽배송", "nightboat", "갈매기", "소금" } : new[] { "wave", "moonhop", "keeper", "earlybird", "nightboat", "seagull", "salt" }; double[] times = { 11.24, 13.87, 15.02, 20.91, 29.15, 41.2, 64.73 };
            for (int i = 0; i < names.Length; i++) all.Add(new PixelRecord(names[i], times[i]));
            ui.Menu.Chose += AfterMenu; ui.Result.Chose += AfterResult; ui.Board.Turned += tab => ui.Board.Show(tab == 0 ? all : own);
            ui.Board.Wrote += name => { last.name = name; own.Add(last); own.Sort((a, b) => a.seconds.CompareTo(b.seconds)); }; ui.Board.Closed += () => all.RemoveAll(r => r.name == "");
            Listen(); Title();
        }

        void Title()
        {
            Leave(); bool captain = ui.Hud.Person == PixelPerson.Captain;
            if (Korean) ui.Menu.OpenTitle(captain ? "항구 경비대장" : "우산 배달부", captain ? "제4부두 야간 경비" : "비 오는 밤의 마지막 소포", new[] { "시작하기", "순위표", "환경설정", "끝내기" });
            else ui.Menu.OpenTitle(captain ? "Harbour Captain" : "Umbrella Courier", captain ? "Night watch at Pier 4" : "The last parcel of a rainy night", new[] { "Start", "Leaderboard", "Settings", "Quit" });
        }
        void AfterMenu(int line)
        {
            if (ui.Menu.IsTitle) { if (line == 0) Begin(); else if (line == 1) Ledger(); else if (line == 2) ui.Settings.Open(); else Application.Quit(); }
            else if (line == 0) { ui.Menu.Close(); Time.timeScale = 1; } else if (line == 1) Begin(); else if (line == 2) ui.Settings.Open(); else Title();
        }
        void Ledger() { if (Korean) ui.Board.Open("순위표", "전체 기록", "내 기록"); else ui.Board.Open("Leaderboard", "All", "Mine"); ui.Board.Show(all); }

        // --- the fight
        void Leave() { if (talk != null) StopCoroutine(talk); talk = null; ui.Dialogue.Close(); ui.Hud.HideHint(); ui.Hud.HideBoss(); ui.Result.Close(); Time.timeScale = 1; fighting = false; }
        void Begin() { Leave(); ui.Menu.Close(); var h = ui.Hud; h.Health = PixelHud.MaxHealth; h.Gauge = 0; h.Seconds = 0; cuts = blows = 0; fighting = true; h.ShowBoss(Korean ? "심해의 잠수부" : "Deep-Sea Diver", BossMax); h.ShowHint("X", Korean ? "베기 · 달이 찬다" : "Cut to fill the moon", new Vector2(ui.Width / 2, 250)); }
        void Fight()
        {
            var h = ui.Hud; h.Seconds += Time.deltaTime;
            if (Down(Key.Cut)) { h.BossHealth--; cuts++; h.Gauge++; if (h.Gauge == PixelHud.Full) h.ShowHint("B", Korean ? "큰 기술" : "Big move", new Vector2(ui.Width / 2, 250)); else if (h.Gauge > 1) h.HideHint(); }
            if (Down(Key.Blow)) { h.Health--; blows++; } if (Down(Key.Heal)) h.Health++;
            if (Down(Key.Big) && h.Gauge >= PixelHud.Full) { h.Use(move); move = (move + 1) % 3; h.Gauge -= PixelHud.Full; h.BossHealth -= 5; h.HideHint(); }
            h.BossOpen = h.Health == 1; if (Down(Key.Other)) h.Person = h.Person == PixelPerson.Captain ? PixelPerson.Courier : PixelPerson.Captain;
            if (h.BossHealth == 0 || h.Health == 0) { fighting = false; StartCoroutine(End(h.BossHealth == 0)); }
        }
        IEnumerator End(bool won)
        {
            yield return new WaitForSeconds(1.5f); var h = ui.Hud; bool best = won && own.TrueForAll(r => r.seconds > h.Seconds);
            var run = new PixelRun { heading = Korean ? won ? "임무 완료" : "임무 실패" : won ? "Job done" : "Job failed", seconds = h.Seconds, names = Korean ? new[] { "벤 횟수", "맞은 횟수" } : new[] { "Cuts", "Blows taken" }, numbers = new[] { cuts.ToString(), blows.ToString() }, health = h.Health, seal = won ? best ? Korean ? "새 기록" : "BEST" : "" : Korean ? "반송" : "RETURN", lost = !won };
            if (won) ui.Result.Open(run, Korean ? new[] { "순위표에 올리기", "다시 하기", "제목으로" } : new[] { "Post your time", "Again", "Title" }); else ui.Result.Open(run, Korean ? new[] { "다시 하기", "제목으로" } : new[] { "Again", "Title" });
        }
        void AfterResult(int line)
        {
            if (ui.Hud.Health == 0) line++; if (line == 1) { Begin(); return; } if (line == 2) { Title(); return; }
            Title(); last = new PixelRecord("", ui.Hud.Seconds); int at = all.FindIndex(r => r.seconds > last.seconds); if (at < 0) at = all.Count; all.Insert(at, last); Ledger(); ui.Board.Show(all, at); ui.Board.Write();
        }

        // --- a conversation: one line after the other, then a question
        IEnumerator Talk()
        {
            string captain = Korean ? "항구 경비대장" : "Harbour Captain", courier = Korean ? "우산 배달부" : "Umbrella Courier"; var d = ui.Dialogue;
            d.Say(PixelPerson.Captain, captain, Korean ? "이 시간에 배달이야? 부두는 벌써 닫았는데." : "A delivery at this hour? The pier's already closed.", PixelFace.Annoyed); while (d.Busy) yield return null;
            d.Say(PixelPerson.Courier, courier, Korean ? "급한 소포인데 어쩌죠..." : "It's an urgent one. What do I do?", PixelFace.Worried); d.Look(PixelPerson.Captain, PixelFace.Calm); while (d.Busy) yield return null;
            if (Korean) d.Ask("소포를 보여 준다", "다른 길을 묻는다", "그냥 돌아간다"); else d.Ask("Show the parcel", "Ask for another way", "Go home"); while (d.Busy) yield return null;
            string[] say = Korean ? new[] { "잠깐, 이거 내 앞으로 온 소포잖아!", "저쪽 길은 물에 잠겼어. 이쪽으로 와.", "그래. 발밑 조심하고." } : new[] { "Wait, this one is for me!", "The road over there is flooded. Come this way.", "All right. Watch your step." };
            string[] answer = Korean ? new[] { "네? 그럼 배달 끝났네요!", "고맙습니다!", "네, 안녕히 계세요." } : new[] { "Really? Then I'm done for today!", "Thank you!", "I will. Good night." }; int i = d.Picked;
            d.Say(PixelPerson.Captain, captain, say[i], new[] { PixelFace.Startled, PixelFace.Smile, PixelFace.Quiet }[i]); while (d.Busy) yield return null;
            d.Say(PixelPerson.Courier, courier, answer[i], new[] { PixelFace.Glad, PixelFace.Glad, PixelFace.Smile }[i]); d.Look(PixelPerson.Captain, PixelFace.Sly); while (d.Busy) yield return null;
            d.Close(); talk = null;
        }

        // --- keys
        void Update()
        {
            if (ui.Board.Writing) { Letters(); if (Down(Key.Enter)) ui.Press(); else if (Down(Key.Back)) ui.Back(); return; }   // first the letters, then Enter
            if (ui.Busy)
            {
                if (Down(Key.Up)) ui.Move(0, -1); if (Down(Key.Downwards)) ui.Move(0, 1); if (Down(Key.Left)) ui.Move(-1, 0); if (Down(Key.Right)) ui.Move(1, 0);
                if (Down(Key.Yes) || Down(Key.Enter)) ui.Press(); else if (Down(Key.Back) && !ui.Back() && ui.Dialogue.IsOpen) Pause();
            }
            else if (fighting) { if (Down(Key.Back)) Pause(); else if (Down(Key.Talk)) talk = StartCoroutine(Talk()); else Fight(); }
        }
        void Pause() { Time.timeScale = 0; if (Korean) ui.Menu.OpenPause("일시정지", "계속하기", "처음부터 다시", "환경설정", "제목으로"); else ui.Menu.OpenPause("Paused", "Go on", "Start over", "Settings", "Title"); }

        static bool Korean => PixelChoices.Style.language == PixelLanguage.Korean;
        enum Key { Cut, Blow, Heal, Big, Talk, Back, Other, Up, Downwards, Left, Right, Yes, Enter }
#if ENABLE_INPUT_SYSTEM
        static readonly UnityEngine.InputSystem.Key[] keys = { UnityEngine.InputSystem.Key.X, UnityEngine.InputSystem.Key.C, UnityEngine.InputSystem.Key.V, UnityEngine.InputSystem.Key.B, UnityEngine.InputSystem.Key.T, UnityEngine.InputSystem.Key.Escape, UnityEngine.InputSystem.Key.Tab, UnityEngine.InputSystem.Key.UpArrow, UnityEngine.InputSystem.Key.DownArrow, UnityEngine.InputSystem.Key.LeftArrow, UnityEngine.InputSystem.Key.RightArrow, UnityEngine.InputSystem.Key.Z, UnityEngine.InputSystem.Key.Enter };
        static bool Down(Key k) => Keyboard.current != null && Keyboard.current[keys[(int)k]].wasPressedThisFrame;
        Keyboard board;
        void Listen() { board = Keyboard.current; if (board == null) return; board.onTextInput += Typed; board.onIMECompositionChange += Composed; }
        void OnDestroy() { if (board == null) return; board.onTextInput -= Typed; board.onIMECompositionChange -= Composed; }
        void Typed(char c) => ui.Board.Type(c.ToString());
        void Composed(UnityEngine.InputSystem.LowLevel.IMECompositionString s) { if (ui.Board.Writing) ui.Board.Composing = s.ToString(); }
        void Letters() => board?.SetIMEEnabled(true);
#else
        static readonly KeyCode[] keys = { KeyCode.X, KeyCode.C, KeyCode.V, KeyCode.B, KeyCode.T, KeyCode.Escape, KeyCode.Tab, KeyCode.UpArrow, KeyCode.DownArrow, KeyCode.LeftArrow, KeyCode.RightArrow, KeyCode.Z, KeyCode.Return };
        static bool Down(Key k) => Input.GetKeyDown(keys[(int)k]);
        void Listen() { }
        void Letters() { Input.imeCompositionMode = IMECompositionMode.On; ui.Board.Type(Input.inputString); ui.Board.Composing = Input.compositionString; }
#endif
    }
}
