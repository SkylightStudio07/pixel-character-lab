"""Turn a build.py that draws with dot.Sprite into a layered studio page.
usage: python studio/export.py characters/asuna-bunny  ->  studio/asuna-bunny.html (+ .studio.json)
Each sp.part() becomes one layer (pixels + ring rule). Layer names come from NAMES in the build module if present."""
import importlib.util, json, sys
from contextlib import contextmanager
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'characters/asuna/claude'))
import dot


def export(char_dir):
    char_dir = Path(char_dir).resolve(); name = char_dir.name
    spec = importlib.util.spec_from_file_location('charbuild', char_dir / 'build.py'); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    hexs = lambda c: '#%02x%02x%02x' % tuple(c[:3]); layers = []
    orig = dot.Sprite.part

    @contextmanager
    def part(self, ink=None, soft=None, over=(), dy=0):
        self.cur = {}; self.dy = dy
        yield self
        cur = self.cur
        smap = {self.pal[k]: self.pal[v] for k, v in soft.items()} if isinstance(soft, dict) else ({self.pal[c]: self.pal[soft] for c in over} if soft else None)
        layers.append(dict(name='', ink=hexs(self.pal[ink]) if ink else None, soft={hexs(k): hexs(v) for k, v in smap.items()} if smap else None,
                           px={f'{x},{y}': hexs(c) for (x, y), c in cur.items()}))
        self.cur = None; self.dy = 0
        with orig(self, ink=ink, soft=soft, over=over, dy=0) as s: s.cur.update(cur)     # keep the real canvas in step
    dot.Sprite.part = part
    try: img = mod.draw()
    finally: dot.Sprite.part = orig
    names = getattr(mod, 'NAMES', [])
    for i, L in enumerate(layers): L['name'] = names[i] if i < len(names) else f'part {i + 1}'
    split = getattr(mod, 'SPLIT', {})            # {layer name: {new name: [palette keys]}} -> pull features out into their own layers
    out = []
    for L in layers:
        out.append(L)
        for new, keys in split.get(L['name'], {}).items():
            cols = {mod.PAL[k] for k in keys}; px = {k: c for k, c in L['px'].items() if c in cols}
            base = max(set(L['px'].values()) - cols, key=list(L['px'].values()).count)      # e.g. skin under the eye
            for k in px: L['px'][k] = base
            out.append(dict(name=new, ink=None, soft=None, px=px))
    doc = dict(name=name, size=dot.SIZE, bg='#92a0d3', palette=mod.PAL, layers=out)
    data = json.dumps(doc, ensure_ascii=False)
    here = Path(__file__).resolve().parent
    html = (here / 'template.html').read_text(encoding='utf-8').replace('__CORE__', (here / 'core.js').read_text(encoding='utf-8')).replace('__DATA__', data).replace('__NAME__', name)
    (here / f'{name}.html').write_text(html, encoding='utf-8'); (here / f'{name}.studio.json').write_text(data, encoding='utf-8')
    img.save(here / f'{name}.expected.png'); print(name, len(out), 'layers ->', here / f'{name}.html')


if __name__ == '__main__': export(sys.argv[1])
