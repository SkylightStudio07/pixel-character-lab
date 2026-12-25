"""Measure pixel sprites and compare one against a reference range.

  px_measure.py range <out.json> <png|glob> ...        percentiles of every metric over a reference set
  px_measure.py check <range.json> <png> [...]         flag metrics outside the reference p10..p90

Only numbers are kept from the references, never pixels.
"""
import glob, json, sys
from collections import Counter
from math import sqrt
from pathlib import Path
from PIL import Image

N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def lum(c):
    return .299 * c[0] + .587 * c[1] + .114 * c[2]


def sat(c):
    return (max(c) - min(c)) / max(1, max(c))


def measure(path):
    im = Image.open(path).convert('RGBA')
    box = im.getchannel('A').point(lambda a: 255 * (a > 127)).getbbox()
    im = im.crop(box); W, H = im.size; px = im.load()
    g = {(x, y): px[x, y][:3] for y in range(H) for x in range(W) if px[x, y][3] > 127}
    area = len(g); cols = Counter(g.values())
    # same-colour clusters
    seen, clusters = set(), []
    for p in g:
        if p in seen: continue
        st, n, c = [p], 0, g[p]; seen.add(p)
        while st:
            x, y = st.pop(); n += 1
            for dx, dy in N4:
                q = (x + dx, y + dy)
                if q not in seen and g.get(q) == c: seen.add(q); st.append(q)
        clusters.append(n)
    # silhouette edge, holes, separate bits
    per = sum((x + dx, y + dy) not in g for x, y in g for dx, dy in N4)
    out, st = {(-1, -1)}, [(-1, -1)]
    while st:
        x, y = st.pop()
        for dx, dy in N4:
            q = (x + dx, y + dy)
            if -1 <= q[0] <= W and -1 <= q[1] <= H and q not in out and q not in g: out.add(q); st.append(q)
    holes = sum((x, y) not in g and (x, y) not in out for y in range(H) for x in range(W))
    # contrast across colour borders inside the sprite
    diffs = [abs(lum(c) - lum(g[(x + dx, y + dy)])) for (x, y), c in g.items() for dx, dy in ((1, 0), (0, 1))
             if (x + dx, y + dy) in g and g[(x + dx, y + dy)] != c]
    runs, gaps = [], 0
    for y in range(H):
        row, k = [g.get((x, y)) for x in range(W)], 0
        segs = sum(row[x] is not None and (x == 0 or row[x - 1] is None) for x in range(W)); gaps += segs > 1
        while k < W:
            j = k
            while j < W and row[j] == row[k]: j += 1
            if row[k] is not None: runs.append(j - k)
            k = j
    edge = [p for p in g if any((p[0] + dx, p[1] + dy) not in g for dx, dy in N4)]
    inner = [p for p in g if p not in set(edge)] or edge
    share = lambda f: sum(n for c, n in cols.items() if f(c)) / area
    top = cols.most_common()
    return dict(
        height=H, width=W, area=area, colours=len(cols),
        fill=area / (W * H),                                # how much of the box is solid
        edge_complexity=per / sqrt(area),                   # spiky / open silhouette = high
        holes=holes, split_rows=gaps / H,                   # background seen through the figure
        clusters_per_100px=100 * len(clusters) / area,
        orphan_share=sum(n == 1 for n in clusters) / area,  # single stray pixels
        big_shape_share=sum(sorted(clusters)[-5:]) / area,  # five largest flat shapes
        run_mean=sum(runs) / len(runs),
        border_contrast=sum(diffs) / max(1, len(diffs)),
        soft_borders=sum(d < 25 for d in diffs) / max(1, len(diffs)),
        light=share(lambda c: lum(c) > 170), mid=share(lambda c: 70 <= lum(c) <= 170), dark=share(lambda c: lum(c) < 70),
        saturated=share(lambda c: sat(c) > .6 and lum(c) > 40),
        top3_share=sum(n for _, n in top[:3]) / area,
        edge_darker=sum(lum(g[p]) for p in inner) / len(inner) - sum(lum(g[p]) for p in edge) / len(edge),
    )


def pct(v, q):
    v = sorted(v); k = (len(v) - 1) * q; i = int(k)
    return v[i] + (v[min(i + 1, len(v) - 1)] - v[i]) * (k - i)


def main():
    mode, ref, *args = sys.argv[1:]
    files = [f for a in args for f in sorted(glob.glob(a))]
    rows = [measure(f) for f in files]
    if mode == 'range':
        r = {k: [pct([m[k] for m in rows], q) for q in (.1, .5, .9)] for k in rows[0]}
        Path(ref).write_text(json.dumps(dict(count=len(rows), metrics=r), indent=1))
        for k, (a, b, c) in r.items(): print(f'{k:20} {a:8.2f} {b:8.2f} {c:8.2f}')
        return
    r = json.loads(Path(ref).read_text())['metrics']
    for f, m in zip(files, rows):
        print('==', f)
        for k, v in m.items():
            a, b, c = r[k]
            print(f'{k:20} {v:8.2f}   ref {a:7.2f} .. {b:7.2f} .. {c:7.2f}  {"LOW" if v < a else "HIGH" if v > c else ""}')


if __name__ == '__main__':
    main()
