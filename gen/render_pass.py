"""Render pass: run code-drawn 128 px frames through WAI + pixel-art-xl img2img (8x nearest on white), reduce by exactly 8,
clip to each input's silhouette, put the input's face back, and map every frame to ONE shared palette.
usage: python gen/render_pass.py <frames_dir> <out_dir> --denoise 0.45 --seed 2026120801 [--colours 28] [--only-shrink]
Frames are <frames_dir>/NN.png (128x128 RGBA). One ComfyUI job at a time; waits while the engine is busy; skips done frames.
Writes <out_dir>/raw/NN.png (1024), <out_dir>/NN.png (final), strip.png and anim.gif."""
import argparse, io, json, sys, time, urllib.parse, urllib.request, uuid
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lora_compare import get, URL
from pixel_try import img_graph, reduce8

ap = argparse.ArgumentParser(); ap.add_argument('frames'); ap.add_argument('out')
ap.add_argument('--denoise', type=float, default=.45); ap.add_argument('--seed', type=int, default=2026120801)
ap.add_argument('--colours', type=int, default=28); ap.add_argument('--prompt', default=None); ap.add_argument('--only-shrink', action='store_true')
A = ap.parse_args(); SRC = Path(A.frames); OUT = Path(A.out); (OUT / 'raw').mkdir(parents=True, exist_ok=True)
frames = sorted(p for p in SRC.glob('*.png') if p.stem.isdigit())


def upload(path):
    s = Image.open(path).convert('RGBA'); w = Image.new('RGB', s.size, 'white'); w.paste(s, (0, 0), s)
    buf = io.BytesIO(); w.resize((1024, 1024), Image.NEAREST).save(buf, 'PNG'); b = uuid.uuid4().hex
    body = (f'--{b}\r\nContent-Disposition: form-data; name="image"; filename="pcl_rp_{path.stem}.png"\r\n'
            'Content-Type: image/png\r\n\r\n').encode() + buf.getvalue() + \
        f'\r\n--{b}\r\nContent-Disposition: form-data; name="overwrite"\r\n\r\ntrue\r\n--{b}--\r\n'.encode()
    req = urllib.request.Request(URL + '/upload/image', body, {'Content-Type': f'multipart/form-data; boundary={b}'})
    with urllib.request.urlopen(req, timeout=30) as r: return json.loads(r.read())['name']


def run(path):
    raw = OUT / 'raw' / path.name
    if raw.exists(): return
    q = json.loads(get('/queue'))
    while q['queue_running'] or q['queue_pending']:
        print('engine busy, waiting', flush=True); time.sleep(20); q = json.loads(get('/queue'))
    g = img_graph(upload(path), A.denoise, A.seed); g['9']['inputs']['filename_prefix'] = 'pcl_render_pass/' + path.stem
    if A.prompt: g['4']['inputs']['text'] = 'pixel art, masterpiece, best quality, anime, ' + A.prompt
    req = urllib.request.Request(URL + '/prompt', json.dumps({'prompt': g}).encode(), {'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=30) as r: pid = json.loads(r.read())['prompt_id']
    t = time.monotonic()
    while True:
        time.sleep(3); h = json.loads(get('/history/' + pid))
        if pid in h:
            h = h[pid]
            if h.get('status', {}).get('status_str') == 'error': raise SystemExit('FAILED ' + path.name + ' ' + json.dumps(h['status'])[:600])
            if h.get('outputs'):
                raw.write_bytes(get('/view?' + urllib.parse.urlencode(h['outputs']['9']['images'][0])))
                print('done', path.name, round(time.monotonic() - t, 1), 's', flush=True); return


def skin(c): return c[3] and c[0] > 215 and 150 < c[1] < 225 and 130 < c[2] < 210 and c[0] - c[2] > 25


def face_box(im):
    """Box around the skin of the head (upper part of the sprite), grown 1 px; None if no face is visible."""
    p = im.load(); bb = im.getbbox(); top = bb[1]; pts = [(x, y) for y in range(top, top + 40) for x in range(128) if skin(p[x, y])]
    if len(pts) < 6: return None
    xs, ys = [a for a, _ in pts], [b for _, b in pts]
    return min(xs) - 1, min(ys) - 1, max(xs) + 2, max(ys) + 2


if not A.only_shrink:
    for f in frames: run(f)

done = []
for f in frames:
    src = Image.open(f).convert('RGBA'); r = reduce8(Image.open(OUT / 'raw' / f.name), colours=256, mask=src)
    box = face_box(src)
    if box:   # the model blurs small eyes: keep the drawn face
        sp, rp = src.load(), r.load()
        for y in range(box[1], box[3]):
            for x in range(box[0], box[2]):
                if sp[x, y][3]: rp[x, y] = sp[x, y]
    done.append(r)
# one palette for all frames so colours do not flicker between frames
W = 128; sheet = Image.new('RGB', (W * len(done), W), 'white')
for i, r in enumerate(done): b = Image.new('RGB', (W, W), 'white'); b.paste(r, (0, 0), r); sheet.paste(b, (i * W, 0))
pal = sheet.quantize(A.colours + 1, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
final = []
for i, r in enumerate(done):
    q = r.convert('RGB').quantize(palette=pal, dither=Image.Dither.NONE).convert('RGBA'); qp, rp = q.load(), r.load()
    for y in range(W):
        for x in range(W):
            if not rp[x, y][3]: qp[x, y] = (0, 0, 0, 0)
    q.save(OUT / frames[i].name); final.append(q)
BG = (146, 160, 211); st = Image.new('RGB', (len(final) * 260, 528), 'white'); dr = ImageDraw.Draw(st); gif = []
for i, (f, q) in enumerate(zip(frames, final)):
    for k, im in enumerate((Image.open(f).convert('RGBA'), q)):
        b = Image.new('RGB', (W, W), BG); b.paste(im, (0, 0), im); st.paste(b.resize((256, 256), Image.NEAREST), (i * 260, 16 + 256 * k))
        if k: gif.append(b.resize((512, 512), Image.NEAREST))
    dr.text((i * 260 + 2, 2), f.stem, fill='black')
st.save(OUT / 'strip.png')
gif[0].save(OUT / 'anim.gif', save_all=True, append_images=gif[1:], duration=83, loop=0)
print('wrote', OUT, '| shared palette colours:', len({c for q in final for c in q.getdata() if c[3]}))
