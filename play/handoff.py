"""Hand the small Umbrella Courier over to a game project: pictures, timing, map parts and sounds in plain files that Unity can read.

    python play/handoff.py <project folder>        writes <project folder>/FromLab, and replaces what it wrote there before

Run export.py first if drawings changed. All points in the files are in game pixels, x to the right and y down; pictures are placed by their
top left corner. JsonUtility can read every file: no nested arrays, no missing fields.
"""
import json
import pathlib
import shutil
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
# clips that never end, with the first drawing of the part that repeats; clips whose drawing is not picked by time
LOOPS = dict(idle=0, walk=0, run=0, rest=0, bench=0, glide=0, guard=0, fall=6, drop=3)
PICK = dict(rise='speed', swing_f='angle', swing_b='angle')
EFFECTS = ('puff', 'puff_s', 'knock', 'knock_flat', 'glint', 'splash'); SHOTS = ('shot', 'shot_back')
LAYERS = [('sky', 0, .08), ('cranes', .15, .15), ('boxes', .45, .45), ('posts', .8, .8)]      # speed against the camera, x and y


def js(path, start): return json.loads(path.read_text(encoding='utf8').split(start, 1)[1].rstrip().rstrip(';'))


def save(path, data): path.parent.mkdir(parents=True, exist_ok=True); path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf8', newline='\n')


def courier(D, out):
    none = dict(sprite=-1, x=0, y=0); clips = []
    for name, draws in D['anim'].items():
        group = 'effect' if name in EFFECTS else 'shot' if name in SHOTS else 'drone' if name.startswith('drone') else 'courier'
        low = 1 if group in ('courier', 'effect') else 0                                     # the demo draws these one pixel lower
        part = lambda f, k: dict(sprite=f[k][0], x=f[k][1], y=f[k][2] + low) if k in f else dict(none)
        clips.append(dict(name=name, group=group, loopFrom=LOOPS.get(name, -1), pickedBy=PICK.get(name, 'time'), drawings=[dict(
            ms=f['ms'], dx=f.get('dx', 0), dy=f.get('dy', 0), right=part(f, 'r'), left=part(f, 'l'), back=part(f, 'b'), front=part(f, 'f'),
            feetX=f.get('feet', [0, 0])[0], feetY=f.get('feet', [0, 0])[1], angle=f.get('a', 0), hits=bool(f.get('on', 0))) for f in draws]))
    atlas = Image.open(HERE / 'atlas.png'); out.mkdir(parents=True, exist_ok=True); shutil.copy(HERE / 'atlas.png', out / 'courier_atlas.png')
    data = dict(atlas='courier_atlas.png', atlasWidth=atlas.width, atlasHeight=atlas.height, sprites=[dict(x=x, y=y, w=w, h=h) for x, y, w, h in D['sprites']], clips=clips)
    save(out / 'courier.json', data); return data, atlas.convert('RGBA')


def level_map(D, out):
    sheet = Image.open(HERE / 'world.png').convert('RGBA'); out.mkdir(parents=True, exist_ok=True)
    text = subprocess.run(['node', '-e', 'const fs=require("fs");console.log(JSON.stringify(new Function(fs.readFileSync(process.argv[1],"utf8")+";return {FLOOR,LEVEL}")()))', str(HERE / 'level.js')], capture_output=True, check=True, text=True).stdout
    L = json.loads(text); F, L = L['FLOOR'], L['LEVEL']
    def tile(name, size=None):
        i, ox, oy = D['world'][name]; x, y, w, h = D['tiles'][i]; im = sheet.crop((x, y, x + w, y + h))
        if size: full = Image.new('RGBA', size); full.paste(im, (ox, oy)); im = full
        return im
    for name, w in (('sky', 320), ('cranes', 760), ('boxes', 1500), ('posts', 2400)): tile(name, (w, 180)).save(out / f'layer_{name}.png', optimize=True)
    tile('dock').save(out / 'dock.png'); tile('bench').save(out / 'bench.png'); tile('mailbox').save(out / 'mailbox.png')
    lamp = tile('lamp'); full = Image.new('RGBA', (lamp.width, lamp.height + 40)); full.paste(lamp, (0, 0)); d = ImageDraw.Draw(full); X = -D['world']['lamp'][1]
    d.rectangle([X - 17, lamp.height, X - 11, full.height], fill='#2a3768'); d.rectangle([X - 11, lamp.height, X - 11, full.height], fill='#3a4e8f'); full.save(out / 'lamp.png')      # its post goes on into the water
    for name in D['world']:
        if name.startswith(('crate', 'key_')): tile(name).save(out / f'{name}.png')
    boxes = [dict(x=x, y=F - 24 * (n + 1), w=w, h=24, picture=f'crate{w}_{tone}.png') for x, n, w, tone in L['crates']]
    for x, n, w, tone in L['crates']:                                                        # narrower ones: cut on the right, but with the dark edge
        big = tile(f'crate{72 if w > 58 else 58}_{tone}'); im = big.crop((0, 0, w, 24)); im.paste(big.crop((big.width - 2, 0, big.width, 24)), (w - 2, 0)); im.save(out / f'crate{w}_{tone}.png')
    props = [dict(picture='lamp.png', x=x + D['world']['lamp'][1], y=F + 1 + D['world']['lamp'][2]) for x in L['lamps']] + [dict(picture='bench.png', x=L['bench'] - 17, y=F - 15), dict(picture='mailbox.png', x=L['mailbox'] - 5, y=F - 19)]
    data = dict(screenWidth=320, screenHeight=180, floor=F, width=L['width'], startX=L['start'], ground=[{'from': a, 'to': b} for a, b in L['ground']], containers=boxes, rings=[dict(x=x, y=F + 1 - 80) for x in L['lamps']], props=props,
                drones=[dict(x=o['x'], y=o['y'], shoots=bool(o.get('shoots'))) for o in L['drones']], signs=[dict(x=s['x'], y=s['y'], keys=[f'key_{k}.png' for k in s['keys']]) for s in L['signs']], benchX=L['bench'], mailboxX=L['mailbox'],
                layers=[dict(picture=f'layer_{n}.png', speedX=x, speedY=y) for n, x, y in LAYERS], colours=[dict(name=k, hex=v) for k, v in D['colours'].items()])
    save(out / 'level.json', data); return data


def sounds(out):
    """mp3 back to wav: a loop in a wav file has no gap. The silence in front is cut off, as in audio.js."""
    out.mkdir(parents=True, exist_ok=True); loops = js(HERE / 'sound.js', 'const SOUND = ')['loops']; rate = 44100
    for p in sorted((HERE / 'sound').glob('*.mp3')):
        x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-ac', '1', '-ar', str(rate), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, '<f4')
        if p.stem in loops: a, b = loops[p.stem]; x = x[round(a * rate):round(b * rate)]
        else: x = x[max(0, int(np.argmax(abs(x) >= .01)) - 88):]
        with wave.open(str(out / f'{p.stem}.wav'), 'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(rate); f.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
    code = (HERE / 'audio.js').read_text(encoding='utf8'); body = code.split('const MIX = ', 1)[1].split('\n};', 1)[0] + '}'
    mix = json.loads(subprocess.run(['node', '-e', 'console.log(JSON.stringify(eval("("+process.argv[1]+")")))', body], capture_output=True, check=True, text=True).stdout)
    save(out / 'sound_mix.json', dict(events=[dict(name=k, parts=[dict(file=f'{a}.wav', volume=v, speed=s) for a, v, s in lines]) for k, lines in mix.items()]))


def compose(data, atlas, clip, k, face=1):
    """One drawing as the game shows it -> pieces (x, y, picture), measured from the point she stands on. This is the rule in HANDOFF.md."""
    f = clip['drawings'][k]; pic = lambda q: atlas.crop((lambda s: (s['x'], s['y'], s['x'] + s['w'], s['y'] + s['h']))(data['sprites'][q['sprite']])); out = []
    for layer in ('back', 'right' if face > 0 else 'left', 'front'):
        q = f[layer]
        if q['sprite'] < 0: continue
        im = pic(q)
        if face < 0 and layer in ('back', 'front'): out.append((1 - q['x'] - im.width, q['y'], im.transpose(Image.FLIP_LEFT_RIGHT)))
        else: out.append((q['x'], q['y'], im))
    return out


def preview(data, atlas, path, z=2, wide=1500):
    """Every drawing of every clip with its name, on the night colour."""
    rows = []
    for clip in data['clips']:
        cells = [compose(data, atlas, clip, k) for k in range(len(clip['drawings']))]; every = [b for c in cells for b in c] or [(0, 0, Image.new('RGBA', (1, 1)))]
        a, b = min(x for x, y, i in every) - 2, max(x + i.width for x, y, i in every) + 2; t, u = min(y for x, y, i in every) - 2, max(y + i.height for x, y, i in every) + 2; per = max(1, wide // ((b - a) * z)); n = -(-len(cells) // per)
        im = Image.new('RGBA', ((b - a) * min(per, len(cells)), (u - t) * n), '#25325f')
        for k, c in enumerate(cells): [im.alpha_composite(i, (k % per * (b - a) + x - a, k // per * (u - t) + y - t)) for x, y, i in c]
        ms = sum(f['ms'] for f in clip['drawings']); rows.append((f"{clip['name']}   {len(cells)} drawings, {ms} ms" + (f", repeats from {clip['loopFrom']}" if clip['loopFrom'] >= 0 else '') + (f", picked by {clip['pickedBy']}" if clip['pickedBy'] != 'time' else ''), im.resize((im.width * z, im.height * z), Image.NEAREST)))
    sheet = Image.new('RGB', (max(i.width for _, i in rows) + 20, sum(i.height + 26 for _, i in rows)), '#141a3e'); d = ImageDraw.Draw(sheet); y = 0
    for text, im in rows: d.text((10, y + 7), text, fill='#eef3ff'); sheet.paste(im, (10, y + 22)); y += im.height + 26
    path.parent.mkdir(parents=True, exist_ok=True); sheet.save(path, optimize=True)


def main(project):
    out = project / 'FromLab'; D = js(HERE / 'data.js', 'const DATA = ')
    for part in ('Courier', 'Map', 'Sound', 'Preview', 'WebDemo', 'Check'):                  # only the folders this script writes
        if (out / part).exists(): shutil.rmtree(out / part)
    data, atlas = courier(D, out / 'Courier'); level_map(D, out / 'Map'); sounds(out / 'Sound'); preview(data, atlas, out / 'Preview/clips.png')
    shutil.copy(HERE.parent / 'docs/play.gif', out / 'Preview/play.gif'); (out / 'WebDemo').mkdir()
    page = (HERE / 'courier.html').read_text(encoding='utf8')                                 # alone here, so without the way back to the other game
    (out / 'WebDemo/index.html').write_text(''.join(s for s in page.splitlines(True) if '<a id="home"' not in s), encoding='utf8', newline='\n')
    for f in ('game.js', 'level.js', 'audio.js', 'board.js', 'data.js', 'sound.js', 'atlas.png', 'world.png'): shutil.copy(HERE / f, out / 'WebDemo' / f)
    shutil.copytree(HERE / 'check', out / 'Check'); shutil.copy(HERE.parent / 'LICENSE', out / 'LICENSE.txt')
    print(len(data['clips']), 'clips,', sum(len(c['drawings']) for c in data['clips']), 'drawings,', sum(1 for p in out.rglob('*') if p.is_file()), 'files,', sum(p.stat().st_size for p in out.rglob('*') if p.is_file()) // 1024, 'KB in', out)


if __name__ == '__main__': main(pathlib.Path(sys.argv[1]))
