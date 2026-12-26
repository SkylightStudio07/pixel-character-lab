"""Ask other models to review a character. They only look and answer; they change nothing.

  px_review.py characters/<name> [--by neon astra] [--ref style.png] [--keep "..."] [--done "..."] [--clips walk glide] [--film skills.gif] [--dry]

Makes three pictures (standing pose with rulers, moves in order, film), writes one question and sends the same question to every
reviewer at the same time, each in a new conversation. Everything lands in refs/review/<name>-<number>/, which stays out of the
repository. A reviewer whose program is not installed is skipped.
  neon   agy, Gemini       astra  codex, GPT
"""
import argparse
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw

MOVES = 'run', 'attack1', 'jump', 'dash', 'hurt'
ROOT = Path(__file__).resolve().parent.parent
QUESTION = '''You review pixel art for a side-view action game. Look closely at the pictures in this folder, then answer in text only.
Do not edit or create files and do not run commands.

- stand.png: the standing pose, enlarged. The rulers count real pixels: x along the top, y down the left side.
- moves.png: {clips}; drawings in playing order, clip name and drawing number in the corner.
- film.png: moments of the demo film, at the size the player sees.
{ref}{keep}{done}
Answer in under 450 words:
1) Scores from 0 to 10, one line: face, hair, clothes, legs, silhouette at real size, colour harmony, motion poses, overall.
2) The changes that would help most, at most 5, strongest first. Each with the exact place (x and y from the rulers, or clip and drawing number), what a player would
   wrongly see there, and the exact fix in pixels and hex colours. Leave out matters of taste.
3) Pixels or small groups that read as dirt, with x and y.
4) Motion: neck pushed forward, shoulders too broad, a limb or the weapon that looks detached or like an extra limb. Name clip and drawing.
5) Film: does the character stand out from the background? If not, what should change?
If something is fine, say so. Do not invent faults to fill the list.'''


def flat(im, bg): o = Image.new('RGBA', im.size, bg); o.alpha_composite(im); return o


def frames(out, clip): return [Image.open(p).convert('RGBA') for p in sorted((out / clip).glob('[0-9]*.png'))]


def stand(out, bg, z=16, m=34):
    im = frames(out, 'idle')[0]; b = im.getbbox(); x0, y0, x1, y1 = b[0] - 3, b[1] - 3, b[2] + 3, min(im.height, b[3] + 2)
    o = Image.new('RGB', (m + (x1 - x0) * z, m + (y1 - y0) * z), (12, 14, 24)); o.paste(flat(im, bg).crop((x0, y0, x1, y1)).resize(((x1 - x0) * z, (y1 - y0) * z), 0).convert('RGB'), (m, m)); d = ImageDraw.Draw(o)
    for x in range(-(-x0 // 5) * 5, x1, 5): d.text((m + (x - x0) * z, 10), str(x), fill='white'); d.line([m + (x - x0) * z, 24, m + (x - x0) * z, m], fill='white')
    for y in range(-(-y0 // 5) * 5, y1, 5): d.text((4, m + (y - y0) * z), str(y), fill='white'); d.line([26, m + (y - y0) * z, m, m + (y - y0) * z], fill='white')
    return o


def moves(out, bg, clips, z=4):
    rows = []
    for clip in clips:
        all_ = [(i, f) for i, f in enumerate(frames(out, clip)) if f.getbbox()]; keep = all_[:8] if clip in MOVES else [all_[round(i * (len(all_) - 1) / 13)] for i in range(14)] if len(all_) > 14 else all_       # a long clip: 14 drawings spread over it
        got = [f for _, f in keep]; b = [f.getbbox() for f in got]; W, H = max(q[2] - q[0] for q in b) + 6, max(q[3] - q[1] for q in b) + 10; w, h = W * z, H * z      # each drawing is cut out where it stands, so jumps stay small
        cols = max(1, min(len(got), 1800 // w)); r = Image.new('RGB', (cols * w, -(-len(got) // cols) * h)); d = ImageDraw.Draw(r)
        for i, f in enumerate(got): at = (i % cols * w, i // cols * h); x, y = (b[i][0] + b[i][2] - W) // 2, b[i][3] + 3 - H; c = Image.new('RGBA', (W, H), bg); c.alpha_composite(f, (max(0, -x), max(0, -y)), (max(0, x), max(0, y))); r.paste(c.resize((w, h), 0).convert('RGB'), at); d.text((at[0] + 5, at[1] + 3), f'{clip} #{keep[i][0]}', fill='white')
        rows.append(r)
    o = Image.new('RGB', (max(r.width for r in rows), sum(r.height + 6 for r in rows)), (12, 14, 24)); y = 0
    for r in rows: o.paste(r, (0, y)); y += r.height + 6
    return o


def film(out, name):
    g = Image.open(out / name); o = Image.new('RGB', (g.width * 2, g.height * (2 if name == 'scene.gif' else 3)))
    for i, u in enumerate((.05, .5, .62, .97) if name == 'scene.gif' else (.05, .2, .4, .55, .7, .85)): g.seek(int(u * (g.n_frames - 1))); o.paste(g.convert('RGB'), (i % 2 * g.width, i // 2 * g.height))
    return o


def find(who):
    if who == 'neon': return shutil.which('agy')
    base = Path(os.environ.get('LOCALAPPDATA', '')) / 'OpenAI/Codex/bin'
    return shutil.which('codex') or next(map(str, sorted(base.glob('*/codex.exe'), key=lambda p: -p.stat().st_mtime)), None)


def ask(who, d, text, minutes):
    exe = find(who); dst = d / f'{who}.txt'
    if not exe: return f'{who}: program not found, skipped'
    if who == 'neon': cmd, stdin = [exe, '-p', text, '--model', 'gemini-4-neon-high', '--mode', 'plan', '--sandbox', '--add-dir', str(d)], None
    else: cmd, stdin = [exe, 'exec', '--ephemeral', '--sandbox', 'read-only', '--skip-git-repo-check', '-C', str(d), *[a for p in sorted(d.glob('*.png')) for a in ('-i', str(p))], '-o', str(dst), '-'], text
    try: r = subprocess.run(cmd, input=stdin, stdin=None if stdin else subprocess.DEVNULL, capture_output=True, text=True, encoding='utf8', errors='replace', cwd=d, timeout=minutes * 60)
    except subprocess.TimeoutExpired: return f'{who}: no answer after {minutes} minutes'
    if who == 'neon': dst.write_text(r.stdout, encoding='utf8')
    if r.returncode or not dst.exists() or not dst.read_text(encoding='utf8').strip(): return f'{who}: failed ({r.returncode})\n{r.stderr[-800:]}'
    return f'{who}: {dst}\n\n{dst.read_text(encoding="utf8").strip()}\n'


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8'); a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('folder'); a.add_argument('--by', nargs='+', choices=('neon', 'astra'), default=['neon']); a.add_argument('--ref', help='a picture of the wanted style, for comparison only')
    a.add_argument('--clips', nargs='+', default=MOVES, help='clips to show; default: ' + ' '.join(MOVES)); a.add_argument('--film', default='scene.gif', help='scene.gif or skills.gif')
    a.add_argument('--keep', default='', help='what is on purpose'); a.add_argument('--done', default='', help='what changed since the last review'); a.add_argument('--bg', default='1c2752', help='background colour of the pictures')
    a.add_argument('--minutes', type=float, default=9); a.add_argument('--dry', action='store_true', help='only make the pictures and the question'); a = a.parse_args()
    here = Path(a.folder).resolve(); out = here / 'out'; base = ROOT / 'refs/review'; n = 1
    while (base / f'{here.name}-{n}').exists(): n += 1
    d = base / f'{here.name}-{n}'; d.mkdir(parents=True); bg = tuple(int(a.bg[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
    stand(out, bg).save(d / 'stand.png'); moves(out, bg, a.clips).save(d / 'moves.png')
    if (out / a.film).exists(): film(out, a.film).save(d / 'film.png')
    if a.ref: Image.open(a.ref).convert('RGB').save(d / 'reference.png')
    text = QUESTION.format(clips=', '.join(a.clips), ref='- reference.png: the wanted level and style. For comparison only; never ask to copy its character.\n' if a.ref else '', keep=f'\nKept on purpose, do not mention: {a.keep}\n' if a.keep else '', done=f'\nChanged since the last review: {a.done}\n' if a.done else '')
    (d / 'prompt.txt').write_text(text, encoding='utf8'); print(d)
    if not a.dry:
        with ThreadPoolExecutor() as pool:
            for r in pool.map(lambda w: ask(w, d, text, a.minutes), a.by): print('\n' + r)
