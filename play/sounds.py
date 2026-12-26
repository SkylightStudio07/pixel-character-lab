"""Cut the raw sounds and pack them for the page.

    python play/sounds.py <folder with raw .wav>    cut, filter and level the raw sounds into play/sound/*.mp3, then pack
    python play/sounds.py                           only pack play/sound/*.mp3 into play/sound.js

A page opened from the disk may not fetch files, so sound.js holds the mp3 files as text. Needs ffmpeg on the PATH for the first form.
The raw sounds were generated with Stable Audio 3 Medium.
"""
import base64
import json
import pathlib
import subprocess
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT, SR = HERE / 'sound', 44100
# name: from s, to s, low cut Hz, fade out s, loudest 20 ms in dB (steps and swings are heard often, so they are quieter in the game too)
CUT = dict(open=(.295, .50, 90, .06, -13), step=(0, .082, 120, .04, -15), slash=(.02, .27, 260, .10, -14), hook=(.085, .85, 300, .45, -16), break_=(0, .62, 120, .35, -13),
           block=(0, .16, 110, .06, -12), splash=(0, 1.25, 110, .5, -13), shot=(0, .42, 200, .25, -17), post=(.62, 1.40, 150, .12, -13))
LOOP = dict(harbour=(.5, 12.5, 1.2, 160, -30))         # from, to, overlap of the end with the start, low cut, average dB
MARGIN = .25                                           # the loop is stored with this much of itself on both sides, so mp3 padding cannot be heard


def read(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, '<f4').astype(float)


def low_cut(x, hz):
    """Remove what lies under hz, with a soft edge one octave wide."""
    f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(np.fft.rfft(x) * np.clip(np.log2(np.maximum(f, 1) / (hz / 2)), 0, 1), len(x))


def write(name, x, rate):
    OUT.mkdir(exist_ok=True); x = np.clip(x, -.98, .98)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-map_metadata', '-1', '-fflags', '+bitexact', '-b:a', rate, str(OUT / f'{name}.mp3')], input=x.astype('<f4').tobytes(), check=True)


def cut(folder):
    for key, (a, b, hz, fade, level) in CUT.items():
        name = key.rstrip('_'); x = low_cut(read(folder / f'{name}.wav'), hz)[int(a * SR):int(b * SR)]; n = int(fade * SR); x[-n:] *= np.linspace(1, 0, n) ** 1.5; x[:44] *= np.linspace(0, 1, 44)
        w = SR // 50; loud = max(np.sqrt((x[i:i + w] ** 2).mean()) for i in range(0, len(x) - w // 2, w // 2)); x *= 10 ** (level / 20) / loud; top = abs(x).max()
        if top > .9: x = np.tanh(x / .9 * 1.1) * .9 / np.tanh(1.1 * max(1, top / .9)) if top < 3 else x / top * .9      # round off the highest peaks instead of clipping them
        write(name, x, '96k'); print(f'{name:8} {len(x) / SR:.2f} s, peak {abs(x).max():.2f}')
    for name, (a, b, over, hz, level) in LOOP.items():
        x = low_cut(read(folder / f'{name}.wav'), hz); n, o = int((b - a) * SR), int(over * SR); s = int(a * SR); y = x[s:s + n].copy(); t = np.linspace(0, np.pi / 2, o)
        y[:o] = y[:o] * np.sin(t) + x[s + n:s + n + o] * np.cos(t); y *= 10 ** (level / 20) / np.sqrt((y ** 2).mean()); m = int(MARGIN * SR)
        write(name, np.concatenate([y[-m:], y, y[:m]]), '64k'); print(f'{name:8} {n / SR:.2f} s loop, step at the join {abs(y[0] - y[-1]):.4f}, usual step {np.abs(np.diff(y)).mean():.4f}')


def pack():
    files = {p.stem: base64.b64encode(p.read_bytes()).decode() for p in sorted(OUT.glob('*.mp3'))}
    loops = {k: [MARGIN, MARGIN + v[1] - v[0]] for k, v in LOOP.items()}
    (HERE / 'sound.js').write_text('// Made by sounds.py from sound/*.mp3.\nconst SOUND = ' + json.dumps(dict(files=files, loops=loops)) + ';\n', encoding='utf8', newline='\n')
    print(len(files), 'sounds, sound.js', (HERE / 'sound.js').stat().st_size // 1024, 'KB')


if __name__ == '__main__':
    if len(sys.argv) > 1: cut(pathlib.Path(sys.argv[1]))
    pack()
