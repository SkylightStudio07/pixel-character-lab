// Everything that flashes, flies and falls: shapes with a birthday. FX.now is the clock of the game in ms; x and y are places in the stage.
'use strict';
const FX = (() => {
const { pen, col } = PIC, R = Math.PI / 180, hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }, clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const down = (a, l, x = 0, y = 0) => [x + Math.sin(a * R) * l, y + Math.cos(a * R) * l];
let draws = [], bits = [], lights = [], shakes = [];
const S = {
  now: 0, get lights() { return lights; }, get bits() { return bits; }, down, hash,
  clear() { draws = []; bits = []; lights = []; shakes = []; },
  tidy() { const t = S.now; draws = draws.filter(d => t < d.t0 + d.ms); bits = bits.filter(b => t < b.t0 + b.life); lights = lights.filter(l => t < l.t0 + l.ms); shakes = shakes.filter(s => t < s.t0 + s.ms); },

  // --- shapes, in screen places ---
  needle(x, y, a, length, width, core, edge, back = .3, shine = 1) {
    const [ux, uy] = down(a, 1), nx = -uy, ny = ux; for (const [w, l, c] of [[width, length, edge], [width - 2, length * .82, core]]) { if (w < 1) { pen.line(x - ux * l * back, y - uy * l * back, x + ux * l, y + uy * l, c, 1, shine); continue; } pen.fan([[-l * back, 0], [0, w / 2], [l, 0], [0, -w / 2]].map(([p, q]) => [Math.round(x + p * ux + q * nx), Math.round(y + p * uy + q * ny)]), c, shine); }
  },
  star(x, y, r, c, seed = 1, n = 9, shine = 1) { const p = [[Math.round(x), Math.round(y)]]; for (let i = 0; i <= n * 2; i++) { const k = i % (n * 2), h = ((k * 37 + seed * 53) % 17) / 17, q = down(360 * k / (n * 2) + seed * 11, r * (k % 2 ? .26 + .14 * h : .62 + .38 * h), x, y); p.push([Math.round(q[0]), Math.round(q[1])]); } pen.fan(p, c, shine); },
  arc(x, y, r, w, a0, a1, c, shine = 1) { const m = Math.max(6, Math.ceil(Math.abs(a1 - a0) / 9)), a = [], b = []; for (let i = 0; i <= m; i++) { const q = (a0 + (a1 - a0) * i / m) * R; a.push([x + r * Math.cos(q), y + r * Math.sin(q)]); b.push([x + (r - w) * Math.cos(q), y + (r - w) * Math.sin(q)]); } pen.band(a, b, c, shine); },

  // --- things with a birthday. z below 20 lies behind everybody, below 40 behind her, the rest in front ---
  draw(ms, f, z = 60, wait = 0) { draws.push({ t0: S.now + wait, ms, f, z }); },
  light(ms, x, y, r, c, k, wait = 0) { lights.push({ t0: S.now + wait, ms, x, y, r, c, k }); },
  shake(amp, ms = 160) { shakes.push({ t0: S.now, amp, ms }); },
  shaken(real) { let x = 0, y = 0; for (const s of shakes) { const a = S.now - s.t0; if (a < 0 || a >= s.ms) continue; const k = s.amp * (1 - a / s.ms); x += k * Math.sin(real * .11 + s.t0); y += k * Math.sin(real * .14 + s.t0 * 2 + 1); } return [x, y]; },
  bit(x, y, vx, vy, life, c, size = 2, floor = 600, g = 900, kind = 'tri', bounce = .3, wait = 0) { if (bits.length < 900) bits.push({ t0: S.now + wait, x, y, vx, vy, life, c, size, floor, g, kind, bounce }); },
  /** n pieces thrown from a point; aim 0 is to the right. */
  spray(x, y, n, speed, cs, o = {}) { const { aim = 0, spread = Math.PI, life = 700, up = 120, floor = 600, size = [1, 4], kind = 'tri' } = o; for (let i = 0; i < n; i++) { const a = aim + (Math.random() - .5) * 2 * spread, v = speed * (.35 + .65 * Math.random()); S.bit(x, y, Math.cos(a) * v, Math.sin(a) * v - up * Math.random(), life * (.6 + .6 * Math.random()), cs[i % cs.length], size[0] + Math.floor(Math.random() * (size[1] - size[0])), floor, 900, kind); } },

  /** The line that stays in the air after a cut. */
  cut(x, y, a, l = 260, w = 4, ms = 170, ground) {
    S.draw(ms, (age, cx, cy) => { const u = age / ms, n = l * (u < .5 ? 1 : 1.15), k = w * (u < .22 ? 1 : Math.max(.2, 1 - u)); let far = n * .5, near = n * .5; const uy = Math.cos(a * R); if (ground !== undefined) { if (uy > .05) far = Math.min(far, (ground - y) / uy); else if (uy < -.05) near = Math.min(near, (ground - y) / -uy); } S.needle(x - cx, y - cy, a, far, k + 2, col('#ffffff'), col('#ff3d5a'), near / far); }, 70); S.light(110, x, y, 170, '#ff8a9a', 1.1);
  },
  flash(x, y, way, big = 1, seed = 1) { S.draw(60, (age, cx, cy) => { const k = age < 30 ? 0 : 1, X = x - cx + way * 5, Y = y - cy; S.star(X, Y, [11, 6][k] * big, col('#ff9a4a'), seed); S.star(X, Y, [8, 3][k] * big, col('#fff2c9'), seed + 2); if (!k) S.needle(X, Y, 90 * way, 17 * big, 5, col('#fff2c9'), col('#ff9a4a'), .2); }, 66); S.light(70, x, y, 150 * big, '#ffb45e', 1.5); },
  spark(x, y, r = 10, c = '#d3405a') { const i = Math.floor(Math.random() * 9); S.draw(60, (age, cx, cy) => { S.star(x - cx, y - cy, r, col(c), i, 7); S.star(x - cx, y - cy, r * .7, col('#ffffff'), i + 2, 7); }, 66); },
  /** A line of light that runs from a to b and is gone. */
  streak(x0, y0, x1, y1, speed, c, wait = 0, l = 16) { const n = Math.hypot(x1 - x0, y1 - y0), ux = (x1 - x0) / n, uy = (y1 - y0) / n, ms = n / speed; S.draw(ms, (age, cx, cy) => S.bullet(x0 + ux * speed * age - cx, y0 + uy * speed * age - cy, ux, uy, Math.min(l, speed * age), c), 65, wait); return ms; },
  bullet(x, y, ux, uy, l, c) { const q = l * 2.2; pen.line(x - ux * q, y - uy * q, x, y, col(c, .47), 1, 1); pen.line(x - ux * l, y - uy * l, x, y, col(c), 2, 1); pen.line(x - ux * Math.min(7, l), y - uy * Math.min(7, l), x, y, col('#ffffff'), 2, 1); },
  /** Plays a clip of effects from the sheet once: its front (f) or its back (b). */
  clip(name, x, y, z = 60, way = 1, shine = .85, layer = 'f') { const c = DATA.anim[name], ms = c.reduce((a, d) => a + d.ms, 0); S.draw(ms, (age, cx, cy) => { let k = 0; while (k < c.length - 1 && age >= c[k].ms) age -= c[k++].ms; const f = c[k][layer]; if (f) { const w = DATA.sprites[f[0]][2]; pen.pic(f[0], Math.round(x) - cx + (way < 0 ? -f[1] - w + 1 : f[1]), Math.round(y) - cy + f[2], way < 0, 1, shine); } }, z); },
  puff(x, y, side = -1, big = 1) { S.draw(300, (age, cx, cy) => { age = Math.floor(age / 50) / 1.2; [[0, 3.4], [5, 2.6], [9, 1.8], [13, 1.1]].forEach(([dx, r], i) => { r = r * big * (1 - age / 5); if (r > .6) pen.disc(Math.round(x + side * (dx * big + age * 2.2 * (1 + i * .3))) - cx, Math.round(y - r - age * (.4 + .3 * i)) - cy, r, col(i % 2 ? '#b9bfe0' : '#f2f4ff'), .1, r * .8); }); }, 30); },
  boom(x, y, floor, big = 1) {
    S.clip('boom', x, y, 64, 1, 1); S.light(420, x, y, 260, '#ffb45e', 1.9); S.shake(4, 300); S.spray(x, y, 16, 340, ['#418189', '#2a5566', '#b9c6d8', '#ff5a6e'], { aim: -Math.PI / 2, life: 1100, up: 60, floor, size: [2, 5] }); S.spray(x, y, 16, 420, ['#ffd48a', '#ffffff', '#ff8a4a'], { aim: -Math.PI / 2, life: 380, up: 40, kind: 'spark' });
    for (let i = 0; i < 9; i++) { const a = i * 2.4; S.bit(x + 9 * Math.cos(a) * big, y + 7 * Math.sin(a) * big, 26 * Math.cos(a), -20 + 18 * Math.sin(a), 620 + 50 * i, ['#56607f', '#39415f', '#6a4058'][i % 3], [5, 7, 4][i % 3] * big, 9999, -60, 'smoke', .3, 60); }
  },
  show(cx, cy, from, to) { const t = S.now; for (const d of draws) { const a = t - d.t0; if (d.z >= from && d.z < to && a >= 0 && a < d.ms) d.f(a, cx, cy); } },
  pieces(cx, cy) {
    const W = PIC.W, H = PIC.H; for (const b of bits) {
      const age = S.now - b.t0; if (age < 0) continue; const a = age / 1000; let X = b.x + b.vx * a, Y = b.y + b.vy * a + b.g * a * a / 2;
      if (Y > b.floor - 1 && b.y <= b.floor) { const g = b.g, h = b.floor - 1 - b.y, T = (-b.vy + Math.sqrt(b.vy * b.vy + 2 * g * h)) / g, v = (b.vy + g * T) * b.bounce, q = a - T, T2 = 2 * v / g; X = b.x + b.vx * T + b.vx * .5 * Math.min(q, T2); Y = q < T2 ? Math.min(b.floor - 1, b.floor - 1 - v * q + g * q * q / 2) : b.floor - 1; }
      X = Math.round(X - cx); Y = Math.round(Y - cy); if (X < -9 || Y < -9 || X > W + 9 || Y > H + 9) continue; const k = 1 - age / b.life, s = b.size * (k > .4 ? 1 : .6), c = col(b.c);
      if (b.kind === 'dot' || (s < 1.2 && b.kind !== 'spark')) pen.rect(X, Y, s < 1.5 ? 1 : 2, s < 1.5 ? 1 : 2, c, .5); else if (b.kind === 'smoke') pen.disc(X, Y, b.size * (1.4 - k), col(b.c, .59 * k), 0); else if (b.kind === 'spark') pen.line(X, Y, X - b.vx * .03, Y - (b.vy + b.g * a) * .03, c, 1, .9);
      else { const q = (Math.floor(age / 60) + Math.floor(b.t0 + b.x)) & 3, o = [[-s, -s, s, 0, -1, s], [0, -s, s, s, -s, 1], [s, -s, 0, s, -s, -1], [s, 1, -s, s, 0, -s]][q]; pen.fan([[X + o[0], Y + o[1]], [X + o[2], Y + o[3]], [X + o[4], Y + o[5]]], c, .5); }
    }
  },

  // --- the sky ---
  beam(x, y, a, gain, t) { for (const [h, v] of [[5, 20], [2.25, 44]]) pen.fan([[x, y], [x + 760 * Math.cos(a - h * R), y + 380 * Math.sin(a - h * R)], [x + 760 * Math.cos(a + h * R), y + 380 * Math.sin(a + h * R)]], col('#c9d6ff', v * gain / 255), 0, 1); },
  moonlight(y0, t) { for (let i = 0; i < 44; i++) { const y = y0 + 254 + i * 3, w = 10 + i * 1.5, q = 330 + 7 * Math.sin(i * 1.7 + t / 420) + 4 * Math.sin(i * .6 - t / 300); if ((i * 7 + Math.floor(t / 260)) % 5) { const a = Math.round(q - w * (.4 + .6 * Math.abs(Math.sin(i * 2.1 + t / 500)))), b = Math.round(q + w * (.4 + .6 * Math.abs(Math.cos(i * 1.3 + t / 460)))); pen.rect(a, y, b - a + 1, 1, col(['#e4ebff', '#9db2ea', '#6f88cc'][i % 3])); } } },
  /** Three depths of slanted strokes, and drops that jump on whatever is on top. top(x): height of the ground there, or nothing. */
  rain(cx, cy, t, k, top) {
    const W = PIC.W, H = PIC.H, w = W + 120, h = H + 100; let i = 0; const roof = 430 - cy;
    for (const [n, v, l, c, a, par] of [[100, .42, 7, '#6074b2', .43, .5], [90, .62, 12, '#96ace2', .51, 1], [28, .95, 22, '#c4d4fa', .47, 1.3]]) for (let j = 0; j < Math.round(n * k * W / 640); j++) {
      const p = hash(++i), q = hash(i + .5), y = ((q * h + t * v * (.9 + .2 * hash(i + .25)) - cy * par) % h + h) % h - 50, x = ((p * w - t * v * .16 - cx * par) % w + w) % w - 60, X = x + cx, under = X > 1680 && X < 2660, y1 = under ? Math.min(y + l, roof) : y + l; if (y1 > y) pen.line(x, y, x - l * .17 * (y1 - y) / l, y1, col(c, a));
    }
    for (let i = 0; i < 46 * k; i++) { const s = hash(i + 900), T = 340, u = (t + s * T) % T, n = Math.floor((t + s * T) / T), x = Math.floor(hash(i * 3.7 + n * 1.3) * W), y = top(x + cx); if (u < 110 && y !== undefined) { const q = 1 + Math.floor(u / 37), Y = y - cy; for (const d of q === 1 ? [0] : [-q, q]) pen.rect(x + d, Y - (q === 2 ? 2 : 1), 1, 1, col('#aabeec')); } }
  },
};
return S;
})();
