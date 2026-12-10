"""Asuna (Blue Archive) INARI / SANABI flat-plane idle sprite — Neon (Round 6).

Round 6 overhaul (addressing USER-FEEDBACK #8: "던파식 고밀도 도트" -> clean SANABI/INARI planes):
  - Strictly 2 tones per material (3 tones for hair only), 17 colors total.
  - Zero white/cyan single-pixel highlights, zero automatic rim light, zero high-frequency noise.
  - Cute 3/4 right-facing face (~3.5 heads, head ~14px, total ~50px, foot y=60, center x≈32):
    both eyes clearly visible and gazing right (left white sclera + dark plum lash/pupil +
    1px pure-white catchlight dot + flat blue iris) on a clean unbroken peach face with soft blush.
  - Back hair simplified into 3 large, smooth, flowing flat-shaded masses (outer S-wave,
    recessed inner drape, far right framing lock) — no ragged sawtooth spikes.
  - Thin, simple 1px halo ring and small understated cyan hair ribbon.
  - Natural contrapposto leg stance and matched near/far arm lengths.

Run with no arguments to generate `out/standing.png` (64x64 RGBA, binary alpha)
and `out/review.png` (dark #1a1420 & light #bee2fb backgrounds at 8x, 2x, and 1x).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import Callable
from PIL import Image

HERE = Path(__file__).resolve().parent
C = 64

# Strictly 2 tones per material (3 tones for hair only) — 17 colors total!
PAL = {
    # Hair (3 clean flat tones)
    "H1": "#dfd0bc",  # lit crown & outer wave plane
    "H2": "#b9a38c",  # flat base hair body
    "H3": "#836e66",  # flat recessed / shadow hair
    # Skin (2 clean flat tones + soft blush)
    "S1": "#ffe6d4",  # clean flat face
    "S2": "#e7b09a",  # flat shadow under bangs, neck, upper thighs
    "SB": "#f59aa6",  # soft pink cheek blush
    # Dark maid cloth (2 clean flat tones, lifted cleanly above #1a1420)
    "K1": "#3c3854",  # flat dark dress base
    "K2": "#242136",  # flat shadow pleats, far sleeve, shoes
    # White maid cloth (2 clean flat tones)
    "W1": "#fffaf0",  # warm flat white
    "W2": "#cfd5e6",  # cool flat shadow / far limb plane
    # Cyan C&C accent (2 clean flat tones)
    "T1": "#38c4e8",  # flat cyan
    "T2": "#1b7da1",  # flat shaded teal
    # Eyes (clean SANABI x anime 3/4 eyes)
    "EL": "#21192c",  # dark plum-black upper lash & pupil
    "E1": "#257bb8",  # clean flat blue iris
    "EW": "#ffffff",  # pure white sclera & 1px catchlight dot
    # Halo (thin simple 2-tone ring)
    "A1": "#47d0f2",
    "A2": "#a2f0ff",
}
RGBA = {k: tuple(bytes.fromhex(v[1:])) + (255,) for k, v in PAL.items()}


@dataclass
class Cell:
    mat: str
    col: str
    z: float
    part: str
    group: str
    u: float = 0.0
    t: float = 0.0


@dataclass
class HairLock:
    name: str
    pts: list[tuple[float, float]]
    r_fn: Callable[[float], float]
    z: float
    group: str  # "hair_front" or "hair_back"
    base_col: str = "H2"


class Buffer:
    def __init__(self, w: int = C, h: int = C):
        self.w = w
        self.h = h
        self.cells: list[list[Cell | None]] = [[None] * w for _ in range(h)]

    def get(self, x: int, y: int) -> Cell | None:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.cells[y][x]
        return None

    def put(self, x: int, y: int, cell: Cell) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            cur = self.cells[y][x]
            if cur is None or cell.z >= cur.z:
                self.cells[y][x] = cell


# ---------------------------------------------------------------------------
# Parametric Geometry Primitives
# ---------------------------------------------------------------------------

def eval_bezier(pts: list[tuple[float, float]], t: float) -> tuple[float, float]:
    if len(pts) == 3:
        (x0, y0), (x1, y1), (x2, y2) = pts
        mt = 1.0 - t
        return (
            mt * mt * x0 + 2 * mt * t * x1 + t * t * x2,
            mt * mt * y0 + 2 * mt * t * y1 + t * t * y2,
        )
    elif len(pts) == 4:
        (x0, y0), (x1, y1), (x2, y2), (x3, y3) = pts
        mt = 1.0 - t
        return (
            mt**3 * x0 + 3 * mt**2 * t * x1 + 3 * mt * t**2 * x2 + t**3 * x3,
            mt**3 * y0 + 3 * mt**2 * t * y1 + 3 * mt * t**2 * y2 + t**3 * y3,
        )
    else:
        (x0, y0), (x1, y1) = pts
        return (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)


def taper(r_root: float, r_mid: float, r_tip: float, t: float, split: float = 0.60) -> float:
    if t <= split:
        k = t / split
        return r_root + (r_mid - r_root) * k
    k = (t - split) / (1.0 - split)
    return r_mid * (1.0 - k * k) + r_tip * (k * k)


def draw_strand(
    buf: Buffer,
    pts: list[tuple[float, float]],
    r_fn: Callable[[float], float],
    z: float,
    part: str,
    group: str,
    mat: str = "hair",
    col: str = "H2",
    samples: int = 40,
) -> None:
    poly = [eval_bezier(pts, i / samples) for i in range(samples + 1)]
    ts = [i / samples for i in range(samples + 1)]
    rs = [r_fn(t) for t in ts]
    max_r = max(rs) + 1.5

    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    x0 = max(0, int(math.floor(min(xs) - max_r)))
    x1 = min(C - 1, int(math.ceil(max(xs) + max_r)))
    y0 = max(0, int(math.floor(min(ys) - max_r)))
    y1 = min(C - 1, int(math.ceil(max(ys) + max_r)))

    for y in range(y0, y1 + 1):
        py = y + 0.5
        for x in range(x0, x1 + 1):
            px = x + 0.5
            best_d2 = 1e9
            best_t = 0.0
            best_u = 0.0
            best_r = 0.0

            for k in range(samples):
                ax, ay = poly[k]
                bx, by = poly[k + 1]
                vx, vy = bx - ax, by - ay
                seg_l2 = vx * vx + vy * vy
                if seg_l2 < 1e-9:
                    proj = 0.0
                else:
                    proj = max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy) / seg_l2))
                cx, cy = ax + vx * proj, ay + vy * proj
                dx, dy = px - cx, py - cy
                d2 = dx * dx + dy * dy
                if d2 < best_d2:
                    best_d2 = d2
                    t_here = ts[k] + (ts[k + 1] - ts[k]) * proj
                    r_here = rs[k] + (rs[k + 1] - rs[k]) * proj
                    best_t = t_here
                    best_r = r_here
                    cross = vx * dy - vy * dx
                    sign = -1.0 if cross >= 0 else 1.0
                    best_u = sign * (math.sqrt(d2) / max(r_here, 1e-4))

            if best_d2 <= best_r * best_r:
                buf.put(x, y, Cell(mat=mat, col=col, z=z, part=part, group=group, u=best_u, t=best_t))


def draw_hair_lock(buf: Buffer, lock: HairLock) -> None:
    draw_strand(
        buf=buf,
        pts=lock.pts,
        r_fn=lock.r_fn,
        z=lock.z,
        part=lock.name,
        group=lock.group,
        mat="hair",
        col=lock.base_col,
        samples=40,
    )


def draw_ellipse(
    buf: Buffer,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    z: float,
    part: str,
    group: str,
    mat: str,
    col: str,
    y_max: float = 1e9,
) -> None:
    ix0 = max(0, int(math.floor(cx - rx - 1)))
    ix1 = min(C - 1, int(math.ceil(cx + rx + 1)))
    iy0 = max(0, int(math.floor(cy - ry - 1)))
    iy1 = min(C - 1, int(math.ceil(cy + ry + 1)))
    for y in range(iy0, iy1 + 1):
        py = y + 0.5
        if py > y_max:
            continue
        for x in range(ix0, ix1 + 1):
            px = x + 0.5
            nx = (px - cx) / rx
            ny = (py - cy) / ry
            if nx * nx + ny * ny <= 1.0:
                buf.put(x, y, Cell(mat=mat, col=col, z=z, part=part, group=group, u=nx, t=(ny + 1.0) * 0.5))


def draw_capsule(
    buf: Buffer,
    p0: tuple[float, float],
    p1: tuple[float, float],
    r0: float,
    r1: float,
    z: float,
    part: str,
    group: str,
    mat: str,
    col: str,
) -> None:
    draw_strand(buf, [p0, p1], lambda t: r0 + (r1 - r0) * t, z, part, group, mat, col, samples=16)


def point_in_poly(px: float, py: float, poly: list[tuple[float, float]]) -> bool:
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > py) != (y2 > py):
            xin = x1 + (py - y1) * (x2 - x1) / (y2 - y1)
            if px < xin:
                inside = not inside
    return inside


def draw_poly(
    buf: Buffer,
    poly: list[tuple[float, float]],
    z: float,
    part: str,
    group: str,
    mat: str,
    col: str,
) -> None:
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    cx = (min(xs) + max(xs)) * 0.5
    half_w = max(0.5, (max(xs) - min(xs)) * 0.5)
    min_y, max_y = min(ys), max(ys)
    h = max(1.0, max_y - min_y)

    for y in range(max(0, int(math.floor(min_y))), min(C, int(math.ceil(max_y)) + 1)):
        py = y + 0.5
        for x in range(max(0, int(math.floor(min(xs)))), min(C, int(math.ceil(max(xs))) + 1)):
            px = x + 0.5
            if point_in_poly(px, py, poly):
                u = (px - cx) / half_w
                t = (py - min_y) / h
                buf.put(x, y, Cell(mat=mat, col=col, z=z, part=part, group=group, u=u, t=t))


def draw_glyph(
    buf: Buffer,
    x0: int,
    y0: int,
    rows: list[str],
    cmap: dict[str, tuple[str, str]],
    z: float,
    part: str,
    group: str,
) -> None:
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in (".", " "):
                continue
            mat, col = cmap[ch]
            buf.put(x0 + i, y0 + j, Cell(mat=mat, col=col, z=z, part=part, group=group))


# ---------------------------------------------------------------------------
# Character Parts (~3.5 heads, 50px tall, clean 3/4 facing RIGHT, foot y=60)
# ---------------------------------------------------------------------------

def render_halo() -> Image.Image:
    """Thin, clean, simple 1px oval cyan halo ring hovering above crown."""
    im = Image.new("RGBA", (C, C))
    px = im.load()
    cx, cy = 32.0, 6.5
    rx, ry = 6.6, 1.85
    steps = 72
    for i in range(steps):
        ang = 2.0 * math.pi * i / steps
        x = int(round(cx + rx * math.cos(ang)))
        y = int(round(cy + ry * math.sin(ang)))
        if 0 <= x < C and 0 <= y < C:
            px[x, y] = RGBA["A2"] if (y <= 6 and x <= 32) else RGBA["A1"]
    return im


def get_back_hair_locks() -> list[HairLock]:
    """Three large, smooth, clean back-hair masses (NO jagged sawtooth tips!)."""
    return [
        # 1. Broad inner drape behind neck, back, and skirt (flat H3 shadow mass)
        HairLock(
            name="back_mass_inner",
            pts=[(29.2, 17.5), (26.6, 29.5), (25.0, 40.5), (22.4, 46.8)],
            r_fn=lambda t: taper(3.8, 4.0, 0.75, t, split=0.68),
            z=11.0,
            group="hair_back",
            base_col="H3",
        ),
        # 2. Primary sweeping outer S-wave cascade (large clean H2 mass + broad H1 top edge)
        HairLock(
            name="back_mass_main",
            pts=[(26.8, 14.2), (22.2, 23.0), (21.2, 33.8), (17.8, 44.6)],
            r_fn=lambda t: taper(3.2, 3.4, 0.65, t, split=0.62),
            z=15.0,
            group="hair_back",
            base_col="H2",
        ),
        # 3. Clean far-side framing hair draping behind right cheek & shoulder (flat H3)
        HairLock(
            name="back_mass_far",
            pts=[(38.4, 17.5), (40.4, 25.0), (40.6, 34.0), (39.8, 42.2)],
            r_fn=lambda t: taper(1.7, 1.8, 0.55, t, split=0.65),
            z=13.0,
            group="hair_back",
            base_col="H3",
        ),
    ]


def build_hair_back(buf: Buffer) -> None:
    for lock in get_back_hair_locks():
        draw_hair_lock(buf, lock)


def build_body(buf: Buffer) -> None:
    """Clean 2-tone maid outfit with contrapposto legs and matched near/far arm lengths."""
    # --- FAR ARM (matched ~9.5px length, flat W2 shadow plane) ---
    draw_ellipse(buf, 36.2, 28.6, 1.75, 1.85, z=23.0, part="sleeve_far", group="arm_far", mat="dark", col="K2")
    draw_capsule(buf, (36.6, 29.8), (37.8, 34.0), 1.15, 1.02, z=22.0, part="arm_far_upper", group="arm_far", mat="white", col="W2")
    draw_capsule(buf, (37.8, 34.0), (39.6, 38.2), 1.00, 0.90, z=22.2, part="arm_far_fore", group="arm_far", mat="white", col="W2")

    # --- LEGS & SHOES (contrapposto stance, soles cleanly at y=60!) ---
    # Far leg (stepped half a step forward-right, flat W2 stocking)
    draw_capsule(buf, (34.2, 45.0), (35.2, 47.4), 1.50, 1.42, z=24.0, part="thigh_far", group="leg_far", mat="skin", col="S2")
    draw_capsule(buf, (34.8, 47.4), (35.6, 47.7), 1.44, 1.42, z=24.6, part="garter_far", group="leg_far", mat="cyan", col="T2")
    draw_strand(
        buf,
        [(35.2, 47.8), (36.0, 53.0), (36.4, 58.2)],
        lambda t: 1.40 - 0.18 * t,
        z=24.2,
        part="stocking_far",
        group="leg_far",
        mat="white",
        col="W2",
        samples=18,
    )
    draw_poly(
        buf,
        [(35.2, 58.0), (37.6, 58.0), (40.2, 59.3), (40.2, 60.5), (35.2, 60.5)],
        z=25.0,
        part="shoe_far",
        group="leg_far",
        mat="dark",
        col="K2",
    )

    # Near leg (weight-bearing back-left leg, crisp flat W1/W2)
    draw_capsule(buf, (30.4, 45.0), (30.0, 47.4), 1.60, 1.48, z=26.0, part="thigh_near", group="leg_near", mat="skin", col="S1")
    draw_capsule(buf, (29.6, 47.4), (30.4, 47.7), 1.50, 1.48, z=26.6, part="garter_near", group="leg_near", mat="cyan", col="T1")
    draw_strand(
        buf,
        [(30.0, 47.8), (29.8, 53.0), (29.6, 58.2)],
        lambda t: 1.46 - 0.18 * t,
        z=26.2,
        part="stocking_near",
        group="leg_near",
        mat="white",
        col="W1",
        samples=18,
    )
    draw_poly(
        buf,
        [(28.4, 58.0), (31.0, 58.0), (33.6, 59.3), (33.6, 60.5), (28.4, 60.5)],
        z=27.0,
        part="shoe_near",
        group="leg_near",
        mat="dark",
        col="K1",
    )

    # --- FLARED MAID SKIRT & APRON (broad clean 2-tone planes!) ---
    # White petticoat hem peeking neatly below skirt
    draw_poly(
        buf,
        [(25.2, 43.4), (40.2, 43.4), (40.6, 45.2), (24.8, 45.2)],
        z=31.0,
        part="skirt_frill",
        group="skirt",
        mat="white",
        col="W1",
    )
    # Main dark flared bell skirt
    draw_poly(
        buf,
        [(29.4, 35.0), (36.6, 35.0), (39.4, 38.8), (41.0, 43.8), (24.4, 43.8), (26.2, 38.8)],
        z=32.0,
        part="skirt",
        group="skirt",
        mat="dark",
        col="K1",
    )
    # Clean 1px cyan skirt stripe
    draw_strand(
        buf,
        [(24.8, 42.7), (32.8, 43.1), (40.6, 42.7)],
        lambda t: 0.54,
        z=32.8,
        part="skirt_stripe",
        group="skirt",
        mat="cyan",
        col="T1",
        samples=28,
    )
    # Clean curved white front apron
    draw_poly(
        buf,
        [(32.6, 35.0), (36.8, 35.0), (39.2, 39.2), (39.4, 42.4), (32.2, 42.4), (32.2, 38.8)],
        z=33.5,
        part="apron",
        group="apron",
        mat="white",
        col="W1",
    )

    # --- NECK, BODICE, COLLAR & SIMPLE CHEST BOW ---
    draw_capsule(buf, (32.6, 24.0), (32.6, 26.6), 1.55, 1.50, z=33.0, part="neck", group="neck", mat="skin", col="S2")

    draw_poly(
        buf,
        [(29.2, 26.4), (36.4, 26.4), (37.4, 29.8), (36.6, 35.2), (29.4, 35.2), (28.8, 29.8)],
        z=34.0,
        part="bodice",
        group="bodice",
        mat="dark",
        col="K1",
    )
    draw_poly(
        buf,
        [(32.6, 26.4), (36.6, 26.6), (37.0, 31.6), (32.8, 31.6)],
        z=34.8,
        part="collar",
        group="bodice",
        mat="white",
        col="W1",
    )
    # Simple clean 3x2 cyan chest bow
    bow_cmap = {"t": ("cyan", "T1"), "d": ("cyan", "T2")}
    draw_glyph(
        buf,
        34,
        26,
        [
            "ttt",
            ".d.",
        ],
        bow_cmap,
        z=36.0,
        part="chest_bow",
        group="chest_bow",
    )

    # --- NEAR ARM (matched ~9.5px length, clean 2-tone white glove) ---
    draw_capsule(buf, (29.4, 29.8), (28.2, 33.8), 1.22, 1.10, z=43.0, part="arm_near_upper", group="arm_near", mat="white", col="W1")
    draw_capsule(buf, (28.2, 33.8), (30.4, 38.2), 1.10, 0.96, z=43.4, part="arm_near_fore", group="arm_near", mat="white", col="W1")
    draw_ellipse(buf, 29.5, 28.6, 2.05, 1.95, z=44.2, part="sleeve_near", group="arm_near", mat="dark", col="K1")


def build_head_and_face(buf: Buffer) -> None:
    """Cute SANABI-clean 3/4 right-facing face with BOTH eyes visible and gazing right."""
    # Soft rounded 3/4 face (clean flat S1 plane, smooth chin, no profile beak!)
    draw_ellipse(buf, 34.0, 20.4, 5.2, 4.4, z=38.0, part="face_skin", group="face", mat="skin", col="S1")
    draw_ellipse(buf, 34.2, 21.4, 5.0, 3.2, z=38.2, part="face_skin", group="face", mat="skin", col="S1")

    # Cute 3/4 right-facing eyes (y=19..21):
    # Near eye (3x3: left white sclera W, dark pupil L, 1px white catchlight W, flat blue iris 1)
    # + 2px clean bridge + Far eye (2x3: dark pupil L, 1px white catchlight W, flat blue iris 1)
    eye_cmap = {
        "L": ("eye", "EL"),
        "1": ("eye", "E1"),
        "W": ("eye", "EW"),
    }
    draw_glyph(
        buf,
        31,
        19,
        [
            "LLL..LL",
            "WLW..LW",
            "W11..11",
        ],
        eye_cmap,
        z=55.0,
        part="eyes",
        group="face_detail",
    )

    # Clean soft pink cheek blush (no harsh dark mouth pixel!)
    blush_cmap = {"b": ("blush", "SB")}
    draw_glyph(buf, 30, 22, ["bb.....b"], blush_cmap, z=54.5, part="blush", group="face_detail")


def get_front_hair_locks() -> list[HairLock]:
    """Clean front hair locks: 3 simple bangs + 1 smooth cheek-framing side lock."""
    return [
        HairLock(
            name="bang_R",
            pts=[(36.0, 14.0), (37.8, 16.0), (38.8, 18.2)],
            r_fn=lambda t: taper(1.40, 1.10, 0.42, t, split=0.55),
            z=47.5,
            group="hair_front",
            base_col="H2",
        ),
        HairLock(
            name="bang_mid",
            pts=[(33.6, 13.6), (34.6, 16.0), (35.0, 18.6)],
            r_fn=lambda t: taper(1.60, 1.25, 0.42, t, split=0.55),
            z=49.0,
            group="hair_front",
            base_col="H2",
        ),
        HairLock(
            name="bang_L",
            pts=[(30.8, 13.8), (31.0, 16.0), (31.0, 18.4)],
            r_fn=lambda t: taper(1.60, 1.30, 0.45, t, split=0.55),
            z=48.0,
            group="hair_front",
            base_col="H2",
        ),
        HairLock(
            name="side_lock_near",
            pts=[(28.4, 15.8), (28.8, 22.8), (29.4, 29.5), (28.8, 34.4)],
            r_fn=lambda t: taper(1.75, 1.55, 0.48, t, split=0.60),
            z=50.5,
            group="hair_front",
            base_col="H2",
        ),
    ]


def build_hair_front(buf: Buffer) -> None:
    draw_ellipse(
        buf,
        32.8,
        17.0,
        7.0,
        4.6,
        z=45.0,
        part="hair_crown",
        group="hair_front",
        mat="hair",
        col="H2",
        y_max=18.2,
    )
    draw_ellipse(
        buf,
        28.2,
        18.2,
        3.1,
        3.8,
        z=46.0,
        part="hair_temple",
        group="hair_front",
        mat="hair",
        col="H2",
    )
    for lock in get_front_hair_locks():
        draw_hair_lock(buf, lock)


def build_accessories(buf: Buffer) -> None:
    """Simple curved maid headdress, tiny 2x2 earpiece, and thin understated cyan ribbon."""
    # 1. Clean curved white maid headdress
    draw_strand(
        buf,
        [(26.8, 15.6), (29.8, 11.4), (35.8, 11.4), (38.6, 14.4)],
        lambda t: 1.25 if 0.15 <= t <= 0.85 else 0.95,
        z=57.0,
        part="headdress_lace",
        group="headdress",
        mat="white",
        col="W1",
        samples=32,
    )
    # Thin 1px cyan headband under the lace
    draw_strand(
        buf,
        [(27.2, 16.4), (30.2, 12.6), (35.8, 12.6), (38.4, 15.2)],
        lambda t: 0.54,
        z=58.0,
        part="headdress_band",
        group="headdress",
        mat="cyan",
        col="T1",
        samples=32,
    )

    # 2. Tiny clean 2x2 C&C earpiece
    ear_cmap = {"W": ("earpiece", "W1"), "w": ("earpiece", "W2"), "T": ("earpiece", "T1")}
    draw_glyph(
        buf,
        27,
        20,
        [
            "WW",
            "Tw",
        ],
        ear_cmap,
        z=59.0,
        part="earpiece",
        group="earpiece",
    )

    # 3. Thin, simple cyan hair ribbon (small knot + 1 thin short tail!)
    draw_ellipse(buf, 25.4, 15.4, 0.95, 0.85, z=58.6, part="ribbon_knot", group="ribbon", mat="cyan", col="T1")
    draw_strand(
        buf,
        [(25.0, 16.0), (23.4, 18.2), (22.8, 20.0)],
        lambda t: 0.52,
        z=58.4,
        part="ribbon_tail",
        group="ribbon",
        mat="cyan",
        col="T2",
    )


# ---------------------------------------------------------------------------
# Flat 2-Tone (3-Tone Hair) Shading Pass — Zero Auto-Rim, Zero Single-Pixel Noise
# ---------------------------------------------------------------------------

def shade_buffer(buf: Buffer) -> None:
    """Assign strictly 2 flat planes per material (3 for hair)."""
    snap = [[buf.cells[y][x] for x in range(C)] for y in range(C)]

    for y in range(C):
        for x in range(C):
            c = snap[y][x]
            if c is None:
                continue

            # --- HAIR (strictly 3 flat tones: H1, H2, H3) ---
            if c.mat == "hair":
                if c.group == "hair_back":
                    if c.part in ("back_mass_inner", "back_mass_far"):
                        c.col = "H3"
                    elif c.part == "back_mass_main":
                        # Clean broad H2 body + broad smooth H1 lit band along upper-outer curve
                        c.col = "H1" if (0.08 <= c.t <= 0.62 and c.u < -0.35) else "H2"
                else:
                    # Front hair: clean flat H2 + one broad H1 lit band on upper crown
                    c.col = "H1" if (14 <= y <= 16 and 29 <= x <= 37) else "H2"
                    if c.part == "side_lock_near" and c.u > 0.25 and c.t < 0.65:
                        c.col = "H1"

            # --- SKIN (strictly 2 flat tones: S1, S2) ---
            elif c.mat == "skin":
                if c.part == "face_skin":
                    c.col = "S1"
                    if y > 0 and snap[y - 1][x] is not None and snap[y - 1][x].mat == "hair":
                        c.col = "S2"
                elif c.part in ("neck", "thigh_far"):
                    c.col = "S2"
                elif c.part == "thigh_near":
                    c.col = "S2" if y <= 45 else "S1"

            # --- DARK MAID CLOTH (strictly 2 flat tones: K1, K2) ---
            elif c.mat == "dark":
                if c.part == "skirt":
                    # 3 clean broad shadow pleats (no 1px noise!)
                    ang = math.atan2((x + 0.5) - 33.0, max(1.0, (y + 0.5) - 34.5))
                    pleat = math.sin(ang * 7.5)
                    c.col = "K2" if (pleat < -0.35 or x <= 26) else "K1"
                elif c.part == "bodice":
                    c.col = "K2" if x <= 30 else "K1"
                elif c.part == "sleeve_near":
                    c.col = "K2" if c.t > 0.68 else "K1"
                elif c.part in ("sleeve_far", "shoe_far"):
                    c.col = "K2"
                elif c.part == "shoe_near":
                    c.col = "K2" if y >= 60 else "K1"

            # --- WHITE MAID CLOTH (strictly 2 flat tones: W1, W2) ---
            elif c.mat == "white":
                if c.part == "apron":
                    c.col = "W2" if x <= 33 else "W1"
                elif c.part == "skirt_frill":
                    c.col = "W2" if x <= 30 else "W1"
                elif c.part == "collar":
                    c.col = "W2" if x <= 33 else "W1"
                elif c.part == "headdress_lace":
                    c.col = "W2" if x <= 29 else "W1"
                elif c.part.startswith("arm_near"):
                    c.col = "W2" if c.u < -0.25 else "W1"
                elif c.part.startswith("arm_far"):
                    c.col = "W2"
                elif c.part == "stocking_near":
                    c.col = "W2" if c.u < -0.25 else "W1"
                elif c.part == "stocking_far":
                    c.col = "W2"

            # --- CYAN ACCENT (strictly 2 flat tones: T1, T2) ---
            elif c.mat == "cyan":
                if c.part in ("skirt_stripe", "headdress_band"):
                    c.col = "T2" if x <= 29 else "T1"


def composite_flat(buf: Buffer) -> Image.Image:
    """Pure lineless flat-plane composition: NO rim light, NO black outline, only minimal part cast shadow."""
    out = Image.new("RGBA", (C, C))
    px = out.load()

    cols: list[list[str | None]] = [
        [buf.cells[y][x].col if buf.cells[y][x] is not None else None for x in range(C)]
        for y in range(C)
    ]

    # Minimal clean cast shadows ONLY where same-tone parts overlap (zero outlines, zero confetti!)
    for y in range(C):
        for x in range(C):
            c = buf.cells[y][x]
            if c is None or c.mat in ("eye", "blush") or c.group == "chest_bow":
                continue

            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nb = buf.get(x + dx, y + dy)
                if nb is None or nb.z <= c.z or nb.mat in ("eye", "blush"):
                    continue

                # Front side lock over back hair -> clean H3 shadow edge
                if nb.group == "hair_front" and c.group == "hair_back":
                    cols[y][x] = "H3"
                    break
                # Near arm over apron/bodice -> clean 2nd-tone shadow separation
                if nb.group == "arm_near" and c.group in ("bodice", "apron", "skirt"):
                    cols[y][x] = "W2" if c.mat == "white" else "K2"
                    break
                # Headdress band over hair below -> clean H3 shadow
                if nb.part == "headdress_band" and c.mat == "hair" and dy == -1:
                    cols[y][x] = "H3"
                    break

    for y in range(C):
        for x in range(C):
            key = cols[y][x]
            if key is not None:
                px[x, y] = RGBA[key]

    return out


def build_sprite() -> Image.Image:
    buf = Buffer(C, C)
    build_hair_back(buf)
    build_body(buf)
    build_head_and_face(buf)
    build_hair_front(buf)
    build_accessories(buf)
    shade_buffer(buf)

    char_layer = composite_flat(buf)
    halo_layer = render_halo()

    final = Image.new("RGBA", (C, C))
    final.alpha_composite(halo_layer)
    final.alpha_composite(char_layer)
    return final


def save_review(sprite: Image.Image, path: Path) -> None:
    """Save 8x, 2x, and 1x previews on BOTH dark (#1a1420) and light (#bee2fb) backgrounds."""
    dark_bg = (0x1A, 0x14, 0x20, 255)
    light_bg = (190, 226, 251, 255)
    scale = 8
    panel_w = C * scale
    pad_bottom = C * 2 + 24

    sheet = Image.new("RGBA", (panel_w * 2, panel_w + pad_bottom), dark_bg)
    for idx, bg in enumerate((dark_bg, light_bg)):
        ox = idx * panel_w
        panel_bg = Image.new("RGBA", (panel_w, panel_w + pad_bottom), bg)
        sheet.paste(panel_bg, (ox, 0))

        tile = Image.new("RGBA", (C, C), bg)
        tile.alpha_composite(sprite)

        sheet.alpha_composite(tile.resize((panel_w, panel_w), Image.Resampling.NEAREST), (ox, 0))
        sheet.alpha_composite(tile, (ox + panel_w // 2 - C - 24, panel_w + 44))
        sheet.alpha_composite(
            tile.resize((C * 2, C * 2), Image.Resampling.NEAREST),
            (ox + panel_w // 2 + 12, panel_w + 12),
        )

    sheet.convert("RGB").save(path)


def main() -> None:
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    sprite = build_sprite()
    sprite.save(out / "standing.png")
    save_review(sprite, out / "review.png")

    pixels = list(sprite.getdata())
    opaque = [p for p in pixels if p[3] > 0]
    alphas = sorted({p[3] for p in pixels})
    bbox = sprite.getbbox()
    w = (bbox[2] - bbox[0]) if bbox else 0
    h = (bbox[3] - bbox[1]) if bbox else 0
    print(f"bbox={bbox} size={w}x{h} colors={len(set(opaque))} alphas={alphas}")


if __name__ == "__main__":
    main()
