"""Second round: keep pixel-art-xl's 8x grid but get anime faces and a set pose.
  A) pixel-art-xl LoRA on anime SDXL checkpoints (WAI Illustrious, Animagine 4), text only, 2 seeds each.
  B) img2img: our Sol swordsman still (128 px, 8x nearest on white) through WAI + pixel-art-xl at two denoise levels.
Every result is reduced by exactly 8 (majority of 9 samples per 8x8 cell), white background cut, 24 colours.
usage: python gen/pixel_try.py generate | shrink        Results: gen/out/pixel-try/<case>/"""
import io, json, sys, time, urllib.parse, urllib.request, uuid
from collections import Counter
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lora_compare import CHAR, NEG, n, get, URL

HERE = Path(__file__).resolve().parent; OUT = HERE / 'out/pixel-try'; ROOT = HERE.parent
STILL = ROOT / 'characters/bunny-swordsman/sol/out/standing.png'
PIX = 'pixel\\pixel-art-xl.safetensors'


def text_graph(ckpt, seed, clip_skip, vae):
    g = {'1': n('CheckpointLoaderSimple', ckpt_name=ckpt),
         '2': n('LoraLoader', model=['1', 0], clip=['1', 1], lora_name=PIX, strength_model=1.0, strength_clip=1.0),
         '3': n('CLIPSetLastLayer', clip=['2', 1], stop_at_clip_layer=clip_skip),
         '4': n('CLIPTextEncode', clip=['3', 0], text='pixel art, masterpiece, best quality, anime, ' + CHAR),
         '5': n('CLIPTextEncode', clip=['3', 0], text=NEG),
         '6': n('EmptyLatentImage', width=1024, height=1024, batch_size=1),
         '7': n('KSampler', model=['2', 0], positive=['4', 0], negative=['5', 0], latent_image=['6', 0], seed=seed,
                steps=28, cfg=6., sampler_name='euler_ancestral', scheduler='normal', denoise=1.),
         '8': n('VAEDecode', samples=['7', 0], vae=['10', 0] if vae else ['1', 2]),
         '9': n('SaveImage', images=['8', 0], filename_prefix='pcl_pixel_try/x')}
    if vae: g['10'] = n('VAELoader', vae_name=vae)
    return g


def img_graph(upload, denoise, seed):
    g = text_graph('waiIllustriousSDXL_v170.safetensors', seed, -2, 'illustriousXLV10_v10.safetensors')
    g['11'] = n('LoadImage', image=upload)
    g['12'] = n('VAEEncode', pixels=['11', 0], vae=['10', 0])
    g['7']['inputs'].update(latent_image=['12', 0], denoise=denoise); del g['6']
    return g


WAI = ('waiIllustriousSDXL_v170.safetensors', -2, 'illustriousXLV10_v10.safetensors')
ANI = ('animagine-xl-4.0-opt.safetensors', -2, None)
CASES = {
    'wai-s1': lambda u: text_graph(*WAI[:1], 2026120801, *WAI[1:]),
    'wai-s2': lambda u: text_graph(*WAI[:1], 2026120802, *WAI[1:]),
    'animagine-s1': lambda u: text_graph(*ANI[:1], 2026120801, *ANI[1:]),
    'animagine-s2': lambda u: text_graph(*ANI[:1], 2026120802, *ANI[1:]),
    'img2img-d45': lambda u: img_graph(u, .45, 2026120801),
    'img2img-d60': lambda u: img_graph(u, .60, 2026120801),
}


def upload_still():
    s = Image.open(STILL).convert('RGBA'); w = Image.new('RGB', s.size, 'white'); w.paste(s, (0, 0), s)
    big = w.resize((1024, 1024), Image.NEAREST); buf = io.BytesIO(); big.save(buf, 'PNG')
    OUT.mkdir(parents=True, exist_ok=True); big.save(OUT / 'img2img-input.png')
    b = uuid.uuid4().hex; body = (f'--{b}\r\nContent-Disposition: form-data; name="image"; filename="pcl_swordsman_8x.png"\r\n'
                                  f'Content-Type: image/png\r\n\r\n').encode() + buf.getvalue() + \
        f'\r\n--{b}\r\nContent-Disposition: form-data; name="overwrite"\r\n\r\ntrue\r\n--{b}--\r\n'.encode()
    req = urllib.request.Request(URL + '/upload/image', body, {'Content-Type': f'multipart/form-data; boundary={b}'})
    with urllib.request.urlopen(req, timeout=30) as r: return json.loads(r.read())['name']


def generate():
    up = upload_still()
    for name, make in CASES.items():
        d = OUT / name; d.mkdir(parents=True, exist_ok=True)
        if (d / 'raw.png').exists(): print('skip', name); continue
        q = json.loads(get('/queue'))
        while q['queue_running'] or q['queue_pending']:
            print('engine busy, waiting', flush=True); time.sleep(20); q = json.loads(get('/queue'))
        g = make(up); g['9']['inputs']['filename_prefix'] = 'pcl_pixel_try/' + name
        (d / 'workflow.json').write_text(json.dumps(g, indent=1))
        req = urllib.request.Request(URL + '/prompt', json.dumps({'prompt': g}).encode(), {'Content-Type': 'application/json'})
        with urllib.request.urlopen(req, timeout=30) as r: pid = json.loads(r.read())['prompt_id']
        t = time.monotonic(); print('submitted', name, flush=True)
        while True:
            time.sleep(4); h = json.loads(get('/history/' + pid))
            if pid in h:
                h = h[pid]
                if h.get('status', {}).get('status_str') == 'error': print('FAILED', name, json.dumps(h['status'])[:800]); break
                if h.get('outputs'):
                    (d / 'raw.png').write_bytes(get('/view?' + urllib.parse.urlencode(h['outputs']['9']['images'][0])))
                    print('done', name, round(time.monotonic() - t, 1), 's', flush=True); break


def reduce8(raw, colours=24, mask=None):
    im = raw.convert('RGB'); p = im.load(); o = Image.new('RGB', (im.width // 8, im.height // 8)); op = o.load()
    for gy in range(o.height):
        for gx in range(o.width):
            op[gx, gy] = Counter(p[gx * 8 + dx, gy * 8 + dy] for dx in (2, 4, 6) for dy in (2, 4, 6)).most_common(1)[0][0]
    o = o.quantize(colours, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB')
    W, H = o.size; op = o.load(); bg = set(); st = [(x, y) for x in range(W) for y in (0, H - 1)] + [(x, y) for y in range(H) for x in (0, W - 1)]
    while st:
        q = st.pop()
        if q in bg or not (min(op[q]) > 215 and max(op[q]) - min(op[q]) < 24): continue
        bg.add(q); x, y = q; st += [(a, b) for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if 0 <= a < W and 0 <= b < H]
    r = o.convert('RGBA'); rp = r.load()
    for q in bg: rp[q] = (0, 0, 0, 0)
    if mask is not None:   # img2img: the input's silhouette, grown 1 px for the new outline, bounds the result
        mp = mask.load(); keep = {(x, y) for x in range(W) for y in range(H) if mp[x, y][3]}
        keep |= {(x + dx, y + dy) for x, y in keep for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
        for y in range(H):
            for x in range(W):
                if (x, y) not in keep: rp[x, y] = (0, 0, 0, 0); continue
                # background white the model painted into hair/body gaps: where the input was not white, take the input colour
                c, m = rp[x, y], mp[x, y]
                if c[3] and not m[3] and min(c[:3]) > 200: rp[x, y] = (0, 0, 0, 0); continue   # bg white in the 1 px ring
                if c[3] and min(c[:3]) > 215 and m[3] and min(m[:3]) < 200: rp[x, y] = m[:3] + (255,)
    return r


def shrink():
    BG = (146, 160, 211); tiles = []
    for name in CASES:
        d = OUT / name
        if not (d / 'raw.png').exists(): continue
        mask = Image.open(STILL).convert('RGBA') if name.startswith('img2img') else None
        s = reduce8(Image.open(d / 'raw.png'), mask=mask); s.save(d / 'sprite-128.png'); tiles.append((name, s))
    still = Image.open(STILL).convert('RGBA'); tiles.insert(0, ('input (sol still)', still))
    sh = Image.new('RGB', (len(tiles) * 388, 412), 'white'); dr = ImageDraw.Draw(sh)
    for i, (name, s) in enumerate(tiles):
        b = Image.new('RGB', s.size, BG); b.paste(s, (0, 0), s); bb = s.getbbox() or (0, 0, 128, 128)
        c = b.crop((max(0, bb[0] - 2), max(0, bb[1] - 2), min(128, bb[2] + 2), min(128, bb[3] + 2)))
        z = min(384 // c.width, 384 // c.height); c = c.resize((c.width * z, c.height * z), Image.NEAREST)
        sh.paste(c, (i * 388 + (384 - c.width) // 2, 24)); dr.text((i * 388 + 4, 4), f'{name}  {len(set(s.getdata()))}c', fill='black')
    sh.save(OUT / 'compare.png'); print('wrote', OUT / 'compare.png')


if __name__ == '__main__':
    {'generate': generate, 'shrink': shrink}[sys.argv[1]]()
