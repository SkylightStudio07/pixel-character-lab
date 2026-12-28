// Shows the state of the game: where the lens is, who is drawn in which order, the rope, the signs, the numbers. Also runs the last seconds backwards.
'use strict';
const VIEW = (() => {
const { pen, col } = PIC, A = DATA.anim, SP = DATA.sprites, clamp = G.clamp, KO = document.documentElement.lang === 'ko' ? '_ko' : '_en', TOUCH = matchMedia('(pointer: coarse)').matches;
let a = 0, cx = 0, cy = 0, fx = 0, fy = 0, dim = 0, shown = 0, rec = null, look = 0, back = 0, board = LEVEL.signs[0], faded = 0;
const mix = (o, n) => o + (n - o) * a, one = name => A[name][0].f;

/** How much of the stage fits: 560 to 720 pixels wide, 300 to 405 high. Whole dots for every pixel when that works out; between two sizes the larger one is drawn and shrunk evenly. */
function fit() {
  const r = window.devicePixelRatio || 1, w = Math.max(200, Math.round(innerWidth * r)), h = Math.max(160, Math.round(innerHeight * r)), tall = w / h < 1.3, lo = Math.max(w / 720, h / 405), hi = Math.min(w / (tall ? 420 : 560), h / 300); let z = Math.ceil(lo - 1e-6), s = z;
  if (z > hi) s = tall ? w / 420 : hi >= lo ? Math.max(lo, Math.min(hi, w / 640)) : hi; const W = Math.min(720, Math.floor(w / s + .01)), H = Math.min(405, Math.floor(h / s + .01)); z = Math.max(1, Math.ceil(s - 1e-6)); PIC.size(W, H, z);
  const c = PIC.gl.canvas, a = W * s / r + 'px', b = H * s / r + 'px', m = z === s ? 'pixelated' : 'auto'; if (c.style.width !== a) c.style.width = a; if (c.style.height !== b) c.style.height = b; if (c.style.imageRendering !== m) c.style.imageRendering = m;
}
/** A drawing of a clip on the screen. b: behind, f: in front, e: glowing. */
function put(i, x, y, mirror, alpha = 1, shine = 0, dark = 0) { pen.pic(i, x, y, mirror, alpha, shine, dark); if (rec) rec.push(i, x + cx, y + cy, mirror ? 1 : 0, alpha, shine, dark); }
function body(f, x, y, face, o = {}) {
  const { white = 0, dark = dim, alpha = 1, eye = 1 } = o, side = (s, shine) => s && put(s[0], face > 0 ? x + s[1] : x - s[1] - SP[s[0]][2] + 1, y + s[2], face < 0, alpha, shine, 0);
  side(f.b, .85); const s = face > 0 ? f.r : f.l; if (s) put(s[0], x + s[1], y + s[2], false, alpha, white || f.w ? .7 : 0, white || f.w ? 1 : dark); if (f.e) side(f.e, eye); side(f.f, .85);
}
const pic = (name, x, y, shine = 0, alpha = 1, mirror = false, dark = 0) => { const f = one(name); put(f[0], mirror ? x - f[1] - SP[f[0]][2] + 1 : x + f[1], y + f[2], mirror, alpha, shine, dark); return SP[f[0]][2]; };

function rope(x0, y0, x1, y1) { pen.line(x0, y0 + 1, x1, y1 + 1, col('#6a4a3a'), 1, .15); pen.line(x0, y0, x1, y1, col('#e0b060'), 1, .3); }
function place() {                                       // things of the stage that move or break
  const t = G.time, r0 = LEVEL.rings[0], r1 = LEVEL.rings[1];
  for (const [r, top, c] of [[r0, 216, '#6577b4'], [r1, 398, '#5a6aa6']]) { const on = G.p.state === 'swing' && G.p.ring === r, q = r.t === undefined ? 1e9 : t - r.t, s = q > 6000 ? 0 : 3 * Math.sin(q / 190) * Math.min(1, q / 200) * (on ? 1 : Math.max(0, 1 - (q - 900) / 2500)), x = Math.round(r.x + s) - cx, y = r.y - cy; r.sway = s; for (const o of [-5, 4]) pen.line(r.x + o - cx, top - cy, x + o, y - 22, col(c)); pic('block', x, y, .05); }
  if (!G.glass) pic('pane', 1796 - cx, 430 - cy, .1); if (G.door < 2) { pic('door', 2620 - cx, 534 - cy, 0, 1, false, dim); if (G.door === 1) { const k = .5 + .5 * Math.sin(t / 130); pen.rect(2617 - cx, 568 - cy, 3, 7, col('#5cd6c4', .5 + .5 * k), 1); } }
}
function hero() {
  const p = G.p, f = G.frame(p); let x = Math.round(mix(p.ox, p.x) - fx), y = Math.round(mix(p.oy, p.y) - fy); if (p.state === 'drown' && p.st > 20) return; if (p.blink > 0 && Math.floor(G.real / 55) % 2 && !['hurt', 'fallen'].includes(p.state)) return;
  if (p.state === 'swing') { const r = p.ring, s = p.sw; x = Math.round(s.X) - cx; y = Math.round(s.Y) - cy; rope(r.x + r.sway - cx, r.y - cy, x, y); pic('claw_up', Math.round(r.x + r.sway) - cx, r.y - cy, .15); body(f, x, y, p.face); return; }
  const o = p.rope; if (o && o.x !== undefined) { const h = G.headOf(p); rope(h[0] - cx, h[1] - cy, o.x - cx, o.y - cy); if (p.state === 'throwup') pic('claw_up', Math.round(o.x) - cx, Math.round(o.y) - cy, .15); else pic('claw', Math.round(o.x) - cx, Math.round(o.y) - cy, .15, 1, p.face < 0); }
  body(f, x, y, p.face, { white: p.state === 'hurt' && p.st < 60, dark: dim * .8 });
}
function actors() {
  rec = back ? null : []; dim = G.dim; if (back) return replay(); FX.show(cx, cy, 0, 20); place(); const lying = f => ['flat', 'drop', 'cut'].includes(f.state);
  const foe = f => { if (f.state === 'sunk') return; const x = Math.round(mix(f.ox, f.x)) - cx, y = Math.round(mix(f.oy, f.y)) - cy; if (x < -90 || x > PIC.W + 90) return; body(G.frame(f), x, y, f.face, { eye: f.alive ? 1 : .2 }); if (f.state === 'aim' && f.gun < 260 && f.gun > 0) { const q = G.frame(f).q || [28, -18], r = 2 + (f.gun % 90 < 45 ? 1 : 0); FX.star(x + f.face * q[0], y + q[1], r + 2, col('#ff8a32'), 3, 4); FX.star(x + f.face * q[0], y + q[1], r, col('#ffffff'), 3, 4); } };
  G.foes.filter(lying).forEach(foe); G.foes.filter(f => !lying(f)).forEach(foe);
  for (const d of G.drones) if (d.alive) { const x = Math.round(mix(d.ox, d.x)) - cx, y = Math.round(mix(d.oy, d.y)) - cy, k = A.drone[Math.floor(G.time / 20) % 3].f; put(k[0], x + k[1], y + k[2], false, 1, 0, dim); pic('drone_eye', x, y, 1); if (d.gun < 240 && d.on) { const r = d.gun % 80 < 40 ? 5 : 3; FX.star(x, y + 5, r, col('#ff5a6e'), 3, 4); FX.star(x, y + 5, r - 2, col('#ffffff'), 3, 4); } }
  const b = G.boss; if (b && b.state !== 'wait' && b.y < 668) body(G.frame(b), Math.round(mix(b.ox, b.x)) - cx, Math.round(mix(b.oy, b.y)) - cy, b.face, { white: b.flash > 0, eye: b.angry ? 1 : .8 });
  FX.show(cx, cy, 20, 40); FX.pieces(cx, cy); hero(); FX.show(cx, cy, 40, 64);
  for (const s of G.shots) { const x = mix(s.ox, s.x), y = mix(s.oy, s.y), v = Math.hypot(s.vx, s.vy); FX.bullet(x - cx, y - cy, s.vx / v, s.vy / v, Math.min(s.c === '#ff5a6e' ? 9 : 16, v * s.t / 1000), s.c); }
  FX.show(cx, cy, 64, 100); G.tape.push([fx, fy, rec]); if (G.tape.length > 900) G.tape.splice(0, 200); rec = null;
}
function replay() { const q = G.tape[clamp(Math.floor(look), 0, G.tape.length - 1)]; place(); if (!q) return; const r = q[2]; for (let i = 0; i < r.length; i += 7) pen.pic(r[i], r[i + 1] - cx, r[i + 2] - cy, r[i + 3] === 1, r[i + 4], r[i + 5], r[i + 6]); }

const ground = x => { let y; for (const s of G.solids) if (x > s.x && x < s.x + s.w && s.y > -100 && !(s.name === 'glass' && G.glass) && (y === undefined || s.y < y)) y = s.y; return y === undefined && x < 4000 ? (x > 1904 && x < 1978 ? 296 : 668) : y; };
function weather() {
  if (G.rain > 0) FX.rain(cx, cy, G.time, G.rain, ground); const W = PIC.W, dy = clamp(Math.round((cy - G.cam.home) * .3), -40, 40);
  for (const [i, ox, oy, x0, x1] of DATA.front) { const x = Math.round(((x0 + x1) / 2 - cx - W / 2) * 1.3 + W / 2 - (x1 - x0) / 2) + ox; if (x < W && x + SP[i][2] > 0) pen.pic(i, x, oy + (oy > 100 ? PIC.H - 360 : 0) - 40 - dy, false); }
}
function air(y) {                                        // far out over the sea
  FX.beam(604 - cx * .04, 214 + y - Math.round(-(cy - G.cam.home) * .04), (3.5 + 1.5 * Math.sin(G.time / 1700)), (G.sky ? .6 : .9) * (1 - look3()), G.time); if (G.sky) FX.moonlight(y, G.time);
  if (G.bolt > 0) { const q = 240 - G.bolt; if (q < 90 || (q > 120 && q < 170)) { const d = [-9, 12, -14, 6, 10, -12, -5, 11, -7, 8, -10, 5, -6], e = [13, 17, 11, 19]; let x = 452, v = y - 4, p = [[x, v]]; d.forEach((m, i) => { x += m; v += e[i % 4]; p.push([x, v]); }); for (const [w, c] of [[4, '#8f9fe8'], [2, '#ffffff']]) for (let i = 1; i < p.length; i++) pen.line(...p[i - 1], ...p[i], col(c), w, 1); } }
}
const look3 = () => G.inRoom(G.p) ? clamp((1 - G.gain) * .8, 0, .62) : 0;

// --- letters over the picture ---
function number(s, x, y, z = 'n', alpha = 1) { const w = z === 'n' ? 8 : 4; for (const ch of s) { const k = ch === ':' ? 'c' : ch === '.' ? 'd' : ch, f = one(z + k); pen.pic(f[0], x + f[1], y + f[2], false, alpha); x += ch === '.' || ch === ':' ? w * .75 : w; } return x; }
const clockText = ms => { const s = Math.floor(ms / 1000), c = String(Math.floor(ms % 1000 / 10)).padStart(2, '0'); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}.${c}`; };
const wide = (keys, text) => (TOUCH ? [] : keys).reduce((n, k) => n + SP[one('key_' + k)[0]][2] + 2, 0) + 3 + SP[one('t_' + text + KO)[0]][2];
function sign(keys, text, x, y, alpha, w = wide(keys, text)) {      // keys and words, centred; lines of one board share the width w
  const t = one('t_' + text + KO), ks = (TOUCH ? [] : keys).map(k => one('key_' + k)); x = Math.round(clamp(x - w / 2, 6, PIC.W - w - 6)); y = Math.round(y); for (const f of ks) { pen.pic(f[0], x, y, false, alpha); x += SP[f[0]][2] + 2; } pen.pic(t[0], x + 3 + t[1], y + 1 + t[2] - 0, false, alpha);
}
function title(word, x, y, alpha, reach = 1) { const f = one('w_' + word + KO), g = A['w_' + word + '2' + KO], w = SP[f[0]][2]; pen.some(f[0], x, y, Math.ceil(w * reach), alpha); if (g) { pen.rect(x, y + SP[f[0]][3] + 3, Math.ceil(w * reach), 1, col('#d3405a', alpha)); const h = g[0].f; pen.some(h[0], x, y + SP[f[0]][3] + 7, Math.ceil(SP[h[0]][2] * reach), alpha); } }
function over() {
  const W = PIC.W, H = PIC.H, p = G.p, t = G.time, b0 = G.boss; if (G.mode === 'title') return;
  if (!G.done && !G.scene) {
    for (let i = 0; i < 3; i++) { const f = one(i < p.hp ? 'pip' : 'pip_off'), jump = i === p.hp && G.hurtFlash > .5 ? 2 : 0; pen.pic(f[0], 10 + i * 12, 10 - jump, false); }
    const shy = p.deny > 0 ? [0, 1, 0, -1][Math.floor(p.deny / 30) % 4] * 2 : 0; for (let i = 0; i < G.MOONS; i++) { const n = clamp(p.moon - i * G.MOON, 0, G.MOON), f = one('luna' + n), x = 54 + i * 16 + shy, fresh = p.lit > 0 && i === Math.floor(p.moon / G.MOON) - 1; if (fresh) pen.disc(x + 6, 15, 7 + 5 * (1 - p.lit / 700), col('#c3d0f6', .8 * p.lit / 700), .8); pen.pic(f[0], x, 9, false, 1, n === G.MOON ? .35 + .25 * Math.sin(t / 260) : 0); }
    if (p.moon >= G.MOON && !TOUCH) pen.pic(one('key_B')[0], 57 + G.MOONS * 16, 8, false, p.state === 'skill' ? .4 : 1);
    number(clockText(G.clock), 10, 25, 'n', G.started || G.clock ? 1 : .5);
    if (!back) { const s = LEVEL.signs.reduce((q, s) => Math.abs(p.x - s.x) < Math.abs(p.x - q.x) ? s : q), d = Math.abs(p.x - s.x); if (s !== board) { faded = Math.max(0, faded - .12); if (faded === 0) board = s; } else faded = clamp(faded + (d < 130 && Math.abs(p.y - s.y - 80) < 130 && !(s.inside && !G.inRoom(p)) && !(b0 && b0.on) && !['swing', 'skill'].includes(p.state) ? .12 : -.12), 0, 1); if (faded > 0) { const X = board.x - cx, Y = board.y - cy; if (board.rows) { const all = [[[], board.text], ...board.rows], W0 = Math.max(...all.map(([k, n]) => wide(k, n))); all.forEach(([k, n], i) => sign(k, n, X, Y + i * 17, faded, W0)); } else sign(board.keys, board.text, X, Y, faded); }
      if (p.state === 'swing' && p.sw.t > 120) sign(['Z'], 'let', p.ring.x - cx, p.ring.y - 44 - cy, 1); if (G.door === 1 && G.inRoom(p)) sign(['X'], 'door', Math.min(2600 - cx, W - 60), 506 - cy, 1); if (G.boss && G.boss.state === 'kneel') sign(['X'], 'last', G.boss.x - cx, G.boss.y - 112 - cy, .75 + .25 * Math.sin(t / 90)); }
  }
  const b = G.boss; if (b && b.on && b.state !== 'kneel') { const w = Math.min(260, W - 80), x = Math.round((W - w) / 2), y = H - 20; shown += (b.hp - shown) * .08; pen.rect(x - 2, y - 2, w + 4, 9, col('#0b1030')); pen.rect(x - 1, y - 1, w + 2, 7, col('#33407a')); pen.rect(x, y, w, 5, col('#1c2752')); pen.rect(x, y, Math.round(w * shown / b.max), 5, col('#ffd0c0')); pen.rect(x, y, Math.round(w * b.hp / b.max), 5, col(b.open > 0 || b.state === 'stuck' ? '#ff8a4a' : '#d3405a')); pen.rect(x, y, Math.round(w * b.hp / b.max), 1, col('#ff8a9a')); pen.rect(x + w / 2, y, 1, 5, col('#0b1030')); } else shown = b ? b.max : 0;
  for (const s of G.words) { const q = t - s.t0, k = clamp(q / 180, 0, 1), o = clamp((s.ms - q) / 260, 0, 1); title(s.word, TOUCH ? 12 : 28, TOUCH ? 46 : H - 74, o, k); }
  if (G.card) { const q = G.real - G.card.t0, k = clamp(q / 160, 0, 1), y = Math.round(H * .30); pen.rect(0, y - 12, Math.round(W * k), 66, col('#0b1030', .55 * clamp((G.card.ms - q) / 200, 0, 1))); title('boss', Math.round(W * .1), y, clamp((G.card.ms - q) / 200, 0, 1), clamp((q - 60) / 200, 0, 1)); }
  if (G.done && G.over > 1300) { const q = clamp((G.over - 1300) / 260, 0, 1), f = one('w_end' + KO); pen.some(f[0], 30, Math.round(H * .2), Math.ceil(SP[f[0]][2] * q)); pen.rect(30, Math.round(H * .2) + SP[f[0]][3] + 4, Math.ceil(150 * q), 1, col('#d3405a')); number(clockText(G.stats.total), 30, Math.round(H * .2) + SP[f[0]][3] + 11, 'n', q); }
}

/** One picture. dt: real ms since the last one. */
function frame(dt) {
  const m = G.mode, t = G.time; a = m === 'back' || G.stop > 0 ? 1 : clamp(G.left / G.TICK, 0, 1); if (m === 'back') { if (!back) { back = 1; look = G.tape.length - 1; } const k = G.tape.length / 900; look -= dt * Math.max(.09, k) * (.35 + 1.5 * clamp((G.real - G.downAt) / 500, 0, 1)); if (look <= 0) { back = 0; look = 0; G.again(); a = 0; } } else back = 0;
  if (back) { const q = G.tape[clamp(Math.floor(look), 0, G.tape.length - 1)]; if (q) [fx, fy] = q; } else { fx = mix(G.cam.ox, G.cam.x); fy = mix(G.cam.oy, G.cam.y); } const [sx, sy] = back ? [0, 0] : FX.shaken(G.real); fx = clamp(fx, 0, DATA.size[0] - PIC.W); fy = clamp(fy, 0, DATA.size[1] - PIC.H); cx = Math.round(clamp(fx + sx, 0, DATA.size[0] - PIC.W)); cy = Math.round(clamp(fy + sy, 0, DATA.size[1] - PIC.H)); fx = cx + (fx - Math.round(fx)); fy = cy;
  const lights = []; for (const l of FX.lights) { const q = t - l.t0; if (q >= 0 && q < l.ms) lights.push([l.x, l.y, l.r, l.c, l.k * (1 - (q / l.ms) ** 1.5)]); } const p = G.p, b = G.boss; if (G.dim > .2) lights.push([p.x, p.y - 26, 74, '#8fa0ea', .55 * G.dim]); for (const s of G.shots) lights.push([s.x, s.y, 46, s.c, .6]); for (const d of G.drones) if (d.alive) lights.push([d.x, d.y, 44, '#ff5a6e', .45]); if (b && b.alive && b.y < 660 && b.state !== 'fall') lights.push([b.x + 14 * b.face, b.y - 62, b.angry ? 130 : 96, b.angry ? '#ff8a4a' : '#ffb45e', b.angry ? .8 : .55]);
  const s = clamp((.97 - G.rate) / .87, 0, 1) * .56, q = 240 - G.bolt, bolt = G.bolt > 0 ? (q < 40 ? 1 : q < 60 ? .3 : .9 * (1 - (q - 60) / 180)) : 0, z = G.zoom;
  PIC.shot({ cx, cy, t: back ? G.real : t, sky: G.sky, lamps: G.lamps.map(v => v ? 0 : 1), lights, gain: G.gain, bolt, dusk: look3(), rain: G.rain, tint: [.561, .627, .918, back ? 0 : s], home: G.cam.home, actors, weather, over, air, zoom: z && !back ? { z: PIC.Z + Math.max(1, Math.round(z.z * PIC.Z / 3)), x: z.x, y: z.y } : null, black: G.black, back, hurt: G.hurtFlash * .8, white: G.white * .85 });
}
return { fit, frame, clockText, get cx() { return cx; }, get cy() { return cy; } };
})();
