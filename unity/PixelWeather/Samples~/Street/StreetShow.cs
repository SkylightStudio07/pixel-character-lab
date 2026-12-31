// Shows how a game drives the weather: Change, Gust, Step and Sweep. The courier walks and cuts by herself while the weather changes.
using System; using System.Collections; using UnityEngine;

namespace PixelWeather.Samples
{
    public class StreetShow : MonoBehaviour
    {
        public SpriteRenderer body; public Sprite[] idle, walk, cut; [Tooltip("Px a second")] public float speed = 38;
        public Weather rain = new Weather { rain = .85f, wet = 1, wind = .12f, mist = .12f }, after = new Weather { wet = 1, wind = .05f }, snow = new Weather { snow = .9f, cover = 1, wind = -.1f, mist = .2f }; [Tooltip("Row of the ground, where a dark object begins to cover her")] public int before = 306;

        const float Ppu = 16; float x, row;

        IEnumerator Start()
        {
            x = transform.position.x * Ppu; row = -transform.position.y * Ppu; float home = x, first = row; var sky = PixelSky.Current;
            while (true)
            {
                yield return Stand(1); sky.Change(rain, 9);
                yield return Go(420, first + 24); sky.Gust(-10, 260, .9f); yield return Stand(1.5f);        // comes from the left and passes her
                yield return Cut(); yield return Stand(.8f); yield return Cut();
                sky.Change(after, 4); yield return Stand(5);
                sky.Change(snow, 12); yield return Stand(4); yield return Go(home, first + 46); sky.Gust(60, -260, .8f); yield return Stand(3);
                yield return Go(home, first); sky.Change(default, 6); yield return Stand(6); foreach (var g in FindObjectsByType<WeatherGround>(FindObjectsSortMode.None)) g.Clear();
            }
        }

        IEnumerator Stand(float seconds) { for (float t = 0; t < seconds; t += Time.deltaTime) { Show(idle[(int)(t * 12.5f) % idle.Length]); yield return null; } }

        IEnumerator Go(float toX, float toRow)
        {
            int last = -1; if (toX != x) body.flipX = toX < x;
            for (float t = 0; x != toX || row != toRow; t += Time.deltaTime)
            {
                x = Mathf.MoveTowards(x, toX, speed * Time.deltaTime); row = Mathf.MoveTowards(row, toRow, 12 * Time.deltaTime); int k = (int)(t * 11.1f) % walk.Length, foot = k * 2 / walk.Length; Show(walk[k]);
                if (foot != last) { last = foot; int way = body.flipX ? -1 : 1; PixelSky.Step(At(x + 5 * way, row + 2 * foot), way); }        // every time a foot comes down
                yield return null;
            }
        }

        IEnumerator Cut()
        {
            float seconds = cut.Length / 18f; int way = body.flipX ? -1 : 1;
            for (float t = 0; t < seconds; t += Time.deltaTime)
            {
                Show(cut[(int)(t * 18)]); float a = (t / seconds - .2f) / .3f, b = a + Time.deltaTime / seconds / .3f;
                if (a > 0 && a < 1) PixelSky.Sweep(At(x + way * (60 * a - 12), row + 3), 1, At(x + way * (60 * b - 12), row + 3), 1, 1.4f);        // the way of the blade since the last picture, 1 px above the ground
                yield return null;
            }
        }

        static Vector2 At(float x, float row) => new Vector2(x, -row) / Ppu;
        void Show(Sprite s) { body.sprite = s; body.sortingOrder = row < before ? 40 : 72; transform.position = At(Mathf.Round(x), Mathf.Round(row)); }
    }
}
