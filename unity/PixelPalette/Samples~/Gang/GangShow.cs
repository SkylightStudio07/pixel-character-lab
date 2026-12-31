// Four smugglers from one sprite sheet, each in a row of its own of the same table. Hit and Freeze show how a game calls PaletteSwap.
using System.Collections; using UnityEngine;

namespace PixelPalette.Samples
{
    public class GangShow : MonoBehaviour
    {
        const int Ice = 4, White = 5; const float Ppu = 16;

        public PaletteSwap[] gang; public Sprite[] idle, run, hit; [Tooltip("Px a second")] public float speed = 120;
        int[] coat; float[] place; Sprite[][] clip; float[] rate, since; bool[] still;

        IEnumerator Hit(int i)
        {
            var g = gang[i]; Play(i, hit, .11f); g.way = PaletteSwap.Way.Everywhere;
            g.Turn(White); yield return new WaitForSeconds(.08f); g.Turn(coat[i], .16f);                 // white at once, then back in .16 seconds
            yield return new WaitForSeconds(.36f); Play(i, idle, .13f);
        }

        IEnumerator Freeze(int i)
        {
            var g = gang[i]; g.way = PaletteSwap.Way.Up; g.Turn(Ice, .6f); yield return new WaitForSeconds(.4f); still[i] = true;          // from the feet up
            yield return new WaitForSeconds(1.6f); g.way = PaletteSwap.Way.Down; g.Turn(coat[i], .5f); yield return new WaitForSeconds(.3f); still[i] = false;
        }

        IEnumerator Start()
        {
            int n = gang.Length; coat = new int[n]; place = new float[n]; clip = new Sprite[n][]; rate = new float[n]; since = new float[n]; still = new bool[n]; for (int i = 0; i < n; i++) { coat[i] = gang[i].row; place[i] = gang[i].transform.position.x * Ppu; }
            while (true)
            {
                yield return Run(-280, 0); yield return new WaitForSeconds(.8f);
                for (int i = 0; i < n; i++) { StartCoroutine(Hit(i)); yield return new WaitForSeconds(.4f); } yield return new WaitForSeconds(.8f);
                for (int i = 0; i < n; i++) { StartCoroutine(Freeze(i)); yield return new WaitForSeconds(.2f); } yield return new WaitForSeconds(2.6f);
                yield return Run(0, 320);
            }
        }

        IEnumerator Run(float from, float to)
        {
            for (int i = 0; i < gang.Length; i++) { Play(i, run, .06f); since[i] = i * .13f; } for (float x = from; x < to; x += speed * Time.deltaTime) { Stand(x); yield return null; }
            Stand(to); for (int i = 0; i < gang.Length; i++) { Play(i, idle, .13f); since[i] = i * .31f; }
        }

        void Stand(float x) { for (int i = 0; i < gang.Length; i++) { var p = gang[i].transform.position; p.x = Mathf.Round(place[i] + x) / Ppu; gang[i].transform.position = p; } }
        void Play(int i, Sprite[] c, float seconds) { clip[i] = c; rate[i] = seconds; since[i] = 0; }
        void LateUpdate() { for (int i = 0; i < gang.Length; i++) { if (clip[i] == null) continue; if (!still[i]) since[i] += Time.deltaTime; gang[i].GetComponent<SpriteRenderer>().sprite = clip[i][(int)(since[i] / rate[i]) % clip[i].Length]; } }
    }
}
