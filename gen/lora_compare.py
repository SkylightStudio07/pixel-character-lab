"""Generate the white bunny swordsman once with each local pixel LoRA recipe and shrink to 128 px for comparison.
usage: python gen/lora_compare.py generate   (one ComfyUI job at a time on 127.0.0.1:8189; skips cases with raw.png)
       python gen/lora_compare.py shrink     (raw.png -> cut out white bg -> fit char height to 84 px -> 32 colours -> 128x128)
Does not modify G:/Minimax. Results in gen/out/lora-compare/<case>/."""
import json, sys, time, urllib.parse, urllib.request
from collections import Counter
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent; OUT = HERE / 'out/lora-compare'; URL = 'http://127.0.0.1:8189'
SEED = 2026120801
CHAR = ('1girl, solo, full body, standing idle stance, three-quarter view facing right, '
        'white rabbit ears with pink inner ear, long pale silver-blue hair in two long twin tails, blue eyes, '
        'white blouse, navy blue short jacket, brown belt, dark brown trousers, white boots, '
        'holding a straight steel sword pointing down at her side, '
        'head and both feet visible, single character centered, empty margin, plain white background, simple background')
NEG = ('worst quality, low quality, blurry, jpeg artifacts, photo, realistic, 3d, render, smooth gradient, '
       'close up, portrait, cropped, multiple people, multiple views, sprite sheet, grid, text, watermark, shadow, floor')


def n(kind, **inputs): return dict(class_type=kind, inputs=inputs)


def sdxl(ckpt, lora, strength, trigger, clip_skip, steps, cfg, sampler):
    return {'1': n('CheckpointLoaderSimple', ckpt_name=ckpt),
            '2': n('LoraLoader', model=['1', 0], clip=['1', 1], lora_name=lora, strength_model=strength, strength_clip=strength),
            '3': n('CLIPSetLastLayer', clip=['2', 1], stop_at_clip_layer=clip_skip),
            '4': n('CLIPTextEncode', clip=['3', 0], text=trigger + ', ' + CHAR),
            '5': n('CLIPTextEncode', clip=['3', 0], text=NEG),
            '6': n('EmptyLatentImage', width=1024, height=1024, batch_size=1),
            '7': n('KSampler', model=['2', 0], positive=['4', 0], negative=['5', 0], latent_image=['6', 0], seed=SEED,
                   steps=steps, cfg=cfg, sampler_name=sampler, scheduler='normal', denoise=1.),
            '8': n('VAEDecode', samples=['7', 0], vae=['1', 2] if 'sd_xl' in ckpt else ['10', 0]),
            '10': n('VAELoader', vae_name='illustriousXLV10_v10.safetensors'),
            '9': n('SaveImage', images=['8', 0], filename_prefix='pcl_lora_compare/x')}


def anima(lora, strength, trigger):
    return {'1': n('UNETLoader', unet_name='anima_baseV10.safetensors', weight_dtype='default'),
            '2': n('CLIPLoader', clip_name='qwen_3_06b_base.safetensors', type='stable_diffusion'),
            '3': n('VAELoader', vae_name='qwen_image_vae.safetensors'),
            '11': n('LoraLoaderModelOnly', model=['1', 0], lora_name=lora, strength_model=strength),
            '4': n('CLIPTextEncode', clip=['2', 0], text=trigger + ', ' + CHAR),
            '5': n('CLIPTextEncode', clip=['2', 0], text=NEG),
            '6': n('EmptyLatentImage', width=1024, height=1024, batch_size=1),
            '7': n('KSampler', model=['11', 0], positive=['4', 0], negative=['5', 0], latent_image=['6', 0], seed=SEED,
                   steps=28, cfg=4., sampler_name='euler', scheduler='simple', denoise=1.),
            '8': n('VAEDecode', samples=['7', 0], vae=['3', 0]),
            '9': n('SaveImage', images=['8', 0], filename_prefix='pcl_lora_compare/x')}


CASES = {
    'pixel-art-xl': lambda: sdxl('sd_xl_base_1.0_0.9vae.safetensors', 'pixel\\pixel-art-xl.safetensors', 1.0,
                                 'pixel art, anime style', -1, 30, 7., 'euler_ancestral'),
    'pixel-style': lambda: sdxl('waiIllustriousSDXL_v170.safetensors', 'requested\\pixel style-000007.safetensors', .8,
                                'masterpiece, best quality, pixel style, pixel art', -2, 28, 5., 'euler_ancestral'),
    'rpg-sprite': lambda: sdxl('waiIllustriousSDXL_v170.safetensors', 'pixel\\rpg-turn-v21c.safetensors', .85,
                               'masterpiece, best quality, ROSPRITE, pixel art', -2, 28, 5., 'euler_ancestral'),
    'chibi-anima': lambda: anima('pixel\\chibi-anima-base-v1.safetensors', .7, 'masterpiece, best quality, pixel art'),
}


def get(path):
    with urllib.request.urlopen(URL + path, timeout=30) as r: return r.read()


def generate():
    for name, make in CASES.items():
        d = OUT / name; d.mkdir(parents=True, exist_ok=True)
        if (d / 'raw.png').exists(): print('skip', name); continue
        q = json.loads(get('/queue'))
        while q['queue_running'] or q['queue_pending']:   # never queue behind or beside someone else's job
            print('engine busy, waiting', flush=True); time.sleep(20); q = json.loads(get('/queue'))
        g = make(); g['9']['inputs']['filename_prefix'] = 'pcl_lora_compare/' + name
        (d / 'workflow.json').write_text(json.dumps(g, indent=1))
        req = urllib.request.Request(URL + '/prompt', json.dumps({'prompt': g}).encode(), {'Content-Type': 'application/json'})
        with urllib.request.urlopen(req, timeout=30) as r: pid = json.loads(r.read())['prompt_id']
        t = time.monotonic(); print('submitted', name, pid, flush=True)
        while True:
            time.sleep(5); h = json.loads(get('/history/' + pid))
            if pid in h:
                h = h[pid]
                if h.get('status', {}).get('status_str') == 'error': print('FAILED', name, json.dumps(h['status'])[:800]); break
                if h.get('outputs'):
                    img = h['outputs']['9']['images'][0]
                    (d / 'raw.png').write_bytes(get('/view?' + urllib.parse.urlencode(img)))
                    print('done', name, round(time.monotonic() - t, 1), 's', flush=True); break


def shrink():
    tiles = []
    for name in CASES:
        d = OUT / name
        if not (d / 'raw.png').exists(): continue
        im = Image.open(d / 'raw.png').convert('RGB'); W, H = im.size; px = im.load()
        # cut out the white background connected to the border
        bg = set(); stack = [(x, y) for x in range(W) for y in (0, H - 1)] + [(x, y) for y in range(H) for x in (0, W - 1)]
        def white(c): return min(c) > 225 and max(c) - min(c) < 18
        while stack:
            p = stack.pop()
            if p in bg: continue
            if not white(px[p]): continue
            bg.add(p); x, y = p
            stack += [(a, b) for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if 0 <= a < W and 0 <= b < H]
        rgba = im.convert('RGBA'); ap = rgba.load()
        for p in bg: ap[p] = (0, 0, 0, 0)
        bb = rgba.getbbox(); cut = rgba.crop(bb)
        z = (bb[3] - bb[1]) / 84                                  # sprite pixels: character 84 px tall like ours
        w, h = max(1, round(cut.width / z)), 84
        q = cut.convert('RGB').quantize(32, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB')
        qp = q.load(); cp = cut.load(); out = Image.new('RGBA', (128, 128)); op = out.load()
        ox, oy = (128 - w) // 2, 128 - 8 - h
        for gy in range(h):
            for gx in range(w):
                cells = [(int((gx + fx) * z), int((gy + fy) * z)) for fx in (.25, .5, .75) for fy in (.25, .5, .75)]
                cells = [c for c in cells if c[0] < cut.width and c[1] < cut.height]
                fg = [qp[c] for c in cells if cp[c][3]]
                if len(fg) >= 5 and 0 <= ox + gx < 128: op[ox + gx, oy + gy] = Counter(fg).most_common(1)[0][0] + (255,)
        out.save(d / 'sprite-128.png'); tiles.append((name, out, im))
    BG = (146, 160, 211); s = Image.new('RGB', (len(tiles) * 516, 540), 'white'); dr = ImageDraw.Draw(s)
    for i, (name, spr, raw) in enumerate(tiles):
        b = Image.new('RGB', (128, 128), BG); b.paste(spr, (0, 0), spr)
        s.paste(b.resize((512, 512), Image.NEAREST), (i * 516, 24)); dr.text((i * 516 + 4, 4), name, fill='black')
        raw.resize((160, 160)).save(OUT / f'{name}-raw-thumb.png')
    s.save(OUT / 'compare.png'); print('wrote', OUT / 'compare.png')


if __name__ == '__main__':
    {'generate': generate, 'shrink': shrink}[sys.argv[1]]()
