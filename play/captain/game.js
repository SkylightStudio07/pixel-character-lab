// Harbour Captain: a stage for the browser. One step is 10 ms. Drawings and places come from data.js and level.js, the picture is made in view.js.
'use strict';
const G = (() => {
const TICK = 10, F = DATA.floor, SEA = DATA.sea, A = DATA.anim, clamp = (v, a, b) => Math.max(a, Math.min(b, v)), near = (a, b, d) => Math.abs(a - b) <= d, toward = (v, to, by) => v < to ? Math.min(to, v + by) : Math.max(to, v - by), pick = a => a[Math.floor(luck() * a.length)];
let luck = Math.random;             // what the rules leave to chance: rests, the diver's choice. Sounds and sparks ask Math.random themselves, so a test can put its own numbers here
const RUN = 205, ACCEL = 1700, BRAKE = 2100, AIR = 1150, JUMP = 352, UP = 900, DOWN = 1150, FALL = 430, HALF = 6, TALL = 36;       // 69 px high, 150 px far
const MOON = 6, MOONS = 2;          // a big move costs one full moon. A fallen enemy and a parry fill two sixths, a blow on the diver one; two full moons can be kept
const COYOTE = 90, BUFFER = 140, WINDOW = 210, PENALTY = 3000;       // WINDOW: ms a parry waits for the blow; PENALTY: ms for every smuggler left behind

// --- input ------------------------------------------------------------------------------------------------------------
const held = {}, since = {}, press = k => { if (!held[k]) { held[k] = true; since[k] = 0; } }, release = k => { held[k] = false; };
const pressed = (k, within = BUFFER) => since[k] !== undefined && since[k] <= within, use = (...ks) => ks.forEach(k => since[k] = undefined), dir = () => (held.right ? 1 : 0) - (held.left ? 1 : 0);
const hooks = {}, sound = (n, v = 1, rate = 1, x) => hooks.sound && hooks.sound(n, v, rate, x);

// --- the world --------------------------------------------------------------------------------------------------------
let p, foes, drones, shots, boss, lamps, door, glass, sky, rain, wet, time = 0, clock = 0, started = false, done = false, over = 0, stop = 0, check = 0, mode = 'title', timers = [], ricochet = 0, cleared = 0, words = [], scene = null, crash = 0, bolt = 0, struckOnce = false;
let rate = 1, slowRate = 1, slowLeft = 0, zoom = null, real = 0, left = 0, gain = 1, dim = 0, glare = 0, hurtFlash = 0, white = 0, black = 1; const cam = { x: 0, y: 0, X: 0, Y: 0, ox: 0, oy: 0 };
const after = (ms, f) => timers.push({ at: time + ms, f });
const slow = (r, ms) => { if (r <= slowRate || slowLeft <= 0) { slowRate = r; slowLeft = ms; rate = Math.min(rate, r * 1.5); } }, close = (z, ms, x, y) => { zoom = { z, left: ms, x, y }; };
const solids = LEVEL.solids.map(s => ({ ...s })), named = n => solids.find(s => s.name === n), gone = s => s.name === 'glass' ? glass : s.name === 'door' ? door > 1 : false;
const inside = (x, y, half = HALF, tall = TALL) => solids.find(s => !s.thin && !gone(s) && x + half > s.x && x - half < s.x + s.w && y > s.y && y - tall < s.y + s.h);
const floorAt = (x, y, half = HALF) => solids.find(s => !gone(s) && x + half > s.x && x - half < s.x + s.w && Math.abs(y - s.y) < 1);
const below = (x, y) => { let b; for (const s of solids) if (!gone(s) && x > s.x && x < s.x + s.w && s.y >= y - 2 && (b === undefined || s.y < b)) b = s.y; return b; };        // the next floor under a point
const roomAt = x => x > 1708 && x < 2620, inRoom = b => roomAt(b.x) && b.y > 446;
/** Moves a body and stops it at walls and floors. */
function move(b, dx, dy, half = HALF, tall = TALL) {
  let wall = false, floor = false;
  if (dx) { b.x += dx; const s = inside(b.x, b.y, half, tall); if (s) { b.x = dx > 0 ? s.x - half : s.x + s.w + half; wall = s; } }
  if (dy) { const y0 = b.y; b.y += dy; const s = inside(b.x, b.y, half, tall); if (s) { if (dy > 0) { b.y = s.y; floor = s; } else { b.y = s.y + s.h + tall; b.vy = 0; } } else if (dy > 0) { const t = solids.find(s => s.thin && b.x + half > s.x && b.x - half < s.x + s.w && y0 <= s.y + .01 && b.y >= s.y); if (t) { b.y = t.y; floor = t; } } }
  return { wall, floor };
}
const set = (b, state, anim = state, k = 0) => { b.state = state; b.anim = anim; b.k = k; b.t = 0; b.st = 0; }, play = (b, anim, k = 0) => { b.anim = anim; b.k = k; b.t = 0; }, frame = b => A[b.anim][b.k];
/** Next drawing when its time is up: 'next', or 'end' after the last one. root: the body moves as far as the drawings say. */
function run(b, loop = true, root = false, speed = 1) {
  b.t += TICK * speed; const f = frame(b); if (b.t < f.ms) return ''; b.t = Math.max(0, b.t - f.ms); const last = b.k === A[b.anim].length - 1; if (last && !loop) { b.t = f.ms; return 'end'; }
  b.k = last ? 0 : b.k + 1; if (root && !last) move(b, (frame(b).dx - f.dx) * b.face, 0, b.half, b.tall); return 'next';
}
const say = word => { words = [{ word, t0: time, ms: 2300 }]; };

// --- start, checkpoints -------------------------------------------------------------------------------------------------
const newHero = c => ({ x: c.x, y: c.y, vx: 0, vy: 0, face: 1, state: 'idle', anim: 'idle', k: 0, t: 0, st: 0, ground: true, coyote: 0, dashed: false, dist: 0, hits: 0, queue: false, struck: new Set(), passed: new Set(), cutting: false, blink: 0, guard: 0, rest: 0, cool: 0, clean: 0, hp: 3, moon: MOON, lit: 0, deny: 0, airhits: 0, safe: { x: c.x, y: c.y }, half: HALF, tall: TALL, ox: c.x, oy: c.y });
const newFoe = ([g, kind, x, y, face]) => ({ g, kind, x, y, vx: 0, vy: 0, face, home: x, state: 'idle', anim: kind === 'thug' ? 'foe_idle' : 'foe_idle_gun', k: Math.floor(x) % 8, t: 0, st: 0, gun: 700, burst: 0, wake: 0, half: 6, tall: 32, ox: x, oy: y, alive: true });
const newDrone = ([g, x, y]) => ({ g, x, y, home: [x, y], gun: 900 + (x % 7) * 120, alive: true, ph: x, ox: x, oy: y, drone: true });
function reset(title = false) {
  p = newHero(LEVEL.checks[0]); foes = LEVEL.foes.map(newFoe); drones = LEVEL.drones.map(newDrone); boss = null; shots = []; lamps = [0, 0, 0, 0]; door = 0; glass = false; sky = 0; rain = 1; wet = 1; check = 0; cleared = 0; timers = []; words = []; FX.clear(); tape.length = 0;
  clock = 0; started = false; done = false; over = 0; stop = 0; scene = null; crash = 0; bolt = 0; struckOnce = false; rate = 1; slowLeft = 0; zoom = null; gain = 1; dim = 0; glare = 0; hurtFlash = 0; white = 0; black = 1; use(...Object.keys(since)); aim(true); if (hooks.reset) hooks.reset();
  if (title) { mode = 'title'; p.x = p.ox = 30; set(p, 'patrol', 'walk'); } else { mode = 'play'; after(500, () => say('quay')); }
}
function begin() { mode = 'play'; if (p.state === 'patrol') set(p, 'idle'); say('quay'); if (hooks.begin) hooks.begin(); }
/** Stand up again at the last checkpoint; the people of that part are back. */
function again() {
  const c = LEVEL.checks[check], kept = p.moon; p = newHero(c); p.moon = Math.max(MOON, kept); shots = []; timers = []; stop = 0; FX.clear(); tape.length = 0; scene = null; mode = 'play'; white = .5; hurtFlash = 0; zoom = null; slowLeft = 0; rate = 1; use(...Object.keys(since));
  foes = LEVEL.foes.map((d, i) => d[0] >= check ? newFoe(d) : foes[i]); drones = LEVEL.drones.map((d, i) => d[0] >= check ? newDrone(d) : drones[i]); if (check <= 2) { lamps = [0, 0, 0, 0]; door = 0; cleared = 0; } if (check < 2) glass = false; if (check >= 3) { p.safe = { x: c.x, y: c.y }; } gain = 1; dim = 0;
  if (check === 4) { boss = newBoss(); boss.x = boss.ox = LEVEL.boss; boss.y = boss.oy = F; set(boss, 'idle', 'diver_idle'); boss.rest = 900; boss.on = true; } else boss = null; aim(true); if (hooks.music) hooks.music(check === 4 ? 'boss' : 'fight');
}
function reachCheck(i) { if (i <= check) return; check = i; const c = LEVEL.checks[i]; if (p.hp < 3) FX.light(500, p.x, p.y - 24, 120, '#ff8a9a', 1.2); p.hp = 3; p.safe = { x: c.x, y: c.y }; tape.length = 0; if (c.word) say(c.word); if (hooks.check) hooks.check(i); }

// --- the last seconds, for running them backwards ---
const tape = [];

// --- what she does --------------------------------------------------------------------------------------------------------
const busy = () => scene || done; const calm = () => !busy();
const dust = (dx = 0, side = -p.face, big = 1) => FX.puff(p.x + dx * p.face, p.y, side, big);
function jump() { use('jump'); p.vy = -JUMP; p.ground = false; p.coyote = 0; set(p, 'air', 'rise'); dust(-3); dust(4, p.face, .7); sound('jump', .6, 1, p.x); }
function dash() {
  use('dash'); const d = dir(); if (d) p.face = d; p.dashed = !p.ground; p.vy = 0; p.passed = new Set(); p.cutting = false; p.from = { x: p.x, y: p.y }; p.cool = 330; p.clean = Math.max(p.clean, 190); set(p, 'dash'); p.vx = p.face * 860; if (p.ground) { dust(-6); dust(-12, -p.face, 1.2); } sound('whoosh', .8, 1.2, p.x);
}
/** The combo: level, upright, level on a full turn, upright from above. Reach behind her, ahead and up (px from her feet), pitch of the sound; the line on whoever is hit: angle (0 upright, 90 level), length, height on a smuggler and on the diver. */
const COMBO = [, { back: 44, front: 86, up: 62, pitch: 1, cut: 90, long: 200, high: 18, chest: 24 }, { back: 24, front: 78, up: 100, pitch: 1.14, cut: 160, long: 260, high: 24, chest: 46 }, { back: 78, front: 90, up: 62, pitch: .94, cut: 90, long: 200, high: 18, chest: 24 }, { back: 24, front: 94, up: 74, pitch: .82, cut: 24, long: 260, high: 24, chest: 46 }], LAST = 4;
function strike(n) { use('hit'); const d = dir(); if (d) p.face = d; p.hits = n; p.queue = false; p.struck = new Set(); p.vx *= n === 1 ? .55 : .3; set(p, 'attack', 'hit' + n); }
function spin() { use('hit'); p.struck = new Set(); p.airhits++; p.vy = Math.min(p.vy * .4, 30); set(p, 'spin', 'airhit'); }
function parry() { use('guard'); const d = dir(); if (d) p.face = d; p.guard = p.rest > 0 ? 90 : WINDOW; p.vx *= .3; set(p, 'guard', 'guard_up'); sound('ready', .25, 1.5, p.x); }
// --- the big moves ---
/** free: from this drawing on she can do something else. cues: drawing, sound, volume, speed. What they hit is in HER.skill. */
const BIG = {
  cross: { free: 17, cues: [[2, 'slash', 1, 1.05], [6, 'slash', 1, .92], [9, 'whoosh', .5, 1.2], [12, 'ting', .8, 1], [13, 'cut', 1.1, .9], [13, 'crash', .55, 1.35], [14, 'whoosh', .7, .8]] },
  veil: { free: 10, cues: [[1, 'whoosh', .8, .9], [2, 'swing', .6, 1.2], [7, 'cut', 1.2, .85], [7, 'crash', .5, 1.4], [11, 'whoosh', .6, 1.1], [14, 'whoosh', .7, 1.3], [15, 'ting', .7, 1.3]] },
  anchor: { free: 13, cues: [[1, 'hook', .8, 1.1], [1, 'jump', .8, .8], [3, 'ting', .6, 1.4], [8, 'ting', .7, 1], [9, 'ting', .9, .8], [10, 'boom', 1.1, .8], [10, 'crash', 1.1, .8], [10, 'thud', 1.2, .7], [11, 'splash', .9, .9], [17, 'clank', .7, 1]] },
};
const FLIGHT = [[0, 44], [30, 58], [76, 64], [106, 66], [124, 66]];       // the X on its way: how far it has come and how far its arms reach, from drawing 13
/** The moon fills; big moves do not pay for themselves. */
function charge(n) { if (p.state === 'skill') return; const full = Math.floor(p.moon / MOON); p.moon = Math.min(MOON * MOONS, p.moon + n); if (Math.floor(p.moon / MOON) > full) { p.lit = 700; sound('ting', .45, 1.6); } }
/** While she guards: behind the cape. While she moves: the X. Standing still: the anchor. */
function skill() {
  use('skill'); if (p.moon < MOON) { p.deny = 260; sound('ready', .5, .7, p.x); return false; }
  const d = dir(), name = held.guard || ['guard', 'guard_down', 'mill', 'mill_out', 'parry', 'riposte'].includes(p.state) ? 'veil' : d ? 'cross' : 'anchor'; if (d) p.face = d;
  else if (name === 'anchor') { const n = w => foes.filter(f => f.alive && near(f.y, p.y, 60) && (f.x - p.x) * w > 0 && (f.x - p.x) * w < 200).length; if (n(-p.face) > n(p.face)) p.face = -p.face; }
  p.moon -= MOON; p.move = name; p.x0 = p.x; p.vx = 0; p.guard = 0; p.spot = null; p.struck = new Set(); stats.big++; set(p, 'skill', name); return true;
}
/** Where the anchor falls: on as many as it can, on a floor she can see. Those who run at her are met where they will be. */
function spot() {
  const w = p.face, floor = (d, side = 24) => { const x = p.x + w * d; return [24, 90].map(up => below(x, p.y - up)).find((y, i) => y !== undefined && near(y, p.y, 90) && clear(p.x, p.y - 44, x, y - 30) && [-side, side].every(q => near(below(x + q, p.y - [24, 90][i]) ?? 1e9, y, 2) && !inside(x + q, y - 4, 1, 20))); }, will = f => f.state === 'chase' ? (near(f.x, p.x, 40) ? f.x : f.x - Math.sign(f.x - p.x) * Math.min(Math.abs(f.x - p.x) - 40, 70)) : f.x; let best;
  for (let d = 64; d <= 190; d += 3) { const y = floor(d), x = p.x + w * d; if (y === undefined) continue; const v = foes.filter(f => f.alive && near(will(f), x, 52) && near(f.y, y, 30)).length + drones.filter(q => q.alive && near(q.x, x, 44) && q.y < y).length + (boss && boss.on && near(boss.x, x, 60) ? 3 : 0) - Math.abs(d - 104) / 1000; if (!best || v > best.v) best = { v, x, y }; }
  for (let d = 60; !best && d >= 0; d -= 6) { const y = floor(d, 0); if (y !== undefined) best = { x: p.x + w * d, y }; } return best || { x: p.x, y: p.y };
}
/** Everything in a box in the stage is hit once by the big move. how: see kill; hard: what the diver loses. */
function crush(x0, x1, y0, y1, how, hard, seen = true) {
  if (x0 > x1) [x0, x1] = [x1, x0]; const mid = (x0 + x1) / 2;
  for (const f of foes) if (f.alive && !p.struck.has(f) && f.x > x0 && f.x < x1 && f.y > y0 && f.y - 30 < y1 && (!seen || f.state === 'held' || clear(p.x, p.y - 20, f.x, f.y - 18))) { p.struck.add(f); kill(f, how === 'up' ? Math.sign(f.x - mid) || p.face : p.face, how); if (how !== 'up') FX.cut(f.x, f.y - 24, 90, 220, 4, 170); }
  for (const d of drones) if (d.alive && d.x > x0 - 8 && d.x < x1 + 8 && d.y > y0 - 6 && d.y < y1 + 6) bang(d);
  for (const s of shots) if (!s.mine && !s.dead && s.x > x0 && s.x < x1 && s.y > y0 && s.y < y1) { s.dead = true; FX.spark(s.x, s.y, 9); sound('ting', .5, 1.2, s.x); }
  if (boss && boss.on && !p.struck.has(boss) && boss.x + 20 > x0 && boss.x - 20 < x1 && boss.y - 70 < y1 && boss.y > y0) { p.struck.add(boss); hitBoss(hard); }
  const D = named('door'); if (door < 2 && !p.struck.has(D) && x1 > D.x && p.x < D.x && y1 > D.y) { p.struck.add(D); knock(); }
}
function act(air = false) {
  if (pressed('jump') && (p.ground || p.coyote > 0)) { jump(); return true; }
  if (pressed('dash') && !p.dashed && p.cool <= 0) { dash(); return true; }
  if (pressed('hook') && throwHook()) return true;
  if (pressed('skill') && p.ground && skill()) return true;
  if (pressed('hit')) { if (p.ground) { strike(1); return true; } if (p.airhits < 1) { spin(); return true; } }
  if (pressed('guard') && p.ground) { parry(); return true; }
  return false;
}
function drive(max, accel, brake) { const d = dir(); p.vx = d ? toward(p.vx, d * max, (Math.sign(p.vx) !== d && p.vx ? brake : Math.abs(p.vx) > max ? 420 : accel) * TICK / 1000) : toward(p.vx, 0, brake * TICK / 1000); return d; }
function gravity(k = 1) { p.vy = Math.min(FALL, p.vy + (p.vy < 0 ? UP : DOWN) * k * TICK / 1000); }
function fly() { const r = move(p, p.vx * TICK / 1000, p.vy * TICK / 1000); if (r.wall) p.vx = 0; if (r.floor && r.floor.name === 'glass') { shatter(); return false; } return r.floor; }
function walkOff() { if (floorAt(p.x, p.y)) { if (floorAt(p.x, p.y).name === 'glass') shatter(); else return false; } p.ground = false; p.coyote = COYOTE; p.vy = 0; set(p, 'air', 'fall'); return true; }
function touch() {
  p.ground = true; p.dashed = false; p.airhits = 0; p.ring = null; const hard = p.vy > 400 && p.big; p.vy = 0; dust(6, p.face, hard ? 1.6 : 1); dust(-6, -p.face, hard ? 1.6 : 1); sound('land', hard ? 1 : .6, 1, p.x);
  if (hard) { p.vx = 0; p.big = false; FX.shake(3, 200); FX.spray(p.x, p.y - 2, 14, 240, ['#b9c8f0', '#ffffff', '#6f86c4'], { aim: -Math.PI / 2, spread: 1.5, life: 600, up: 60 }); set(p, 'land', 'land_big'); } else if (dir()) { set(p, 'ground', 'run', 2); p.dist = 22; } else { p.vx *= .4; set(p, 'land'); }
}
function legs() { const d = dir(); p.dist += Math.abs(p.vx) * TICK / 1000; const k = Math.floor(p.dist / 11) % 8; if (k !== p.k) { p.k = k; if (k % 4 === 1) { sound('step', .55, 1.1 + .1 * (k > 4), p.x); dust(-8, -p.face, .55); } } return d; }

const HER = {
  patrol() { run(p); move(p, 38.6 * TICK / 1000, 0); if (p.k % 6 === 1 && p.t === 0) sound('step', .4, p.k === 1 ? .9 : 1, p.x); if (p.x >= LEVEL.start) { p.x = LEVEL.start; set(p, 'idle'); } },
  watch() { p.vx = 0; run(p); if (!scene) set(p, 'idle'); },
  idle() { if (act()) return; run(p); if (dir()) return set(p, 'ground', 'start'); p.vx = 0; walkOff(); },
  ground() {
    if (act()) return; const d = dir(); if (d && d !== p.face) { if (Math.abs(p.vx) > 120) { set(p, 'turn', 'stop'); dust(8, p.face); sound('skid', .4, 1, p.x); return; } p.face = d; play(p, 'start'); }
    drive(RUN, ACCEL, BRAKE); const r = move(p, p.vx * TICK / 1000, 0); if (r.wall) { p.vx = 0; }
    if (!d) { if (Math.abs(p.vx) < 80) { p.vx = 0; set(p, 'idle'); } else { set(p, 'skid', 'stop'); dust(8, p.face, .7); } return; }
    if (r.wall) { if (p.anim !== 'idle') play(p, 'idle'); run(p); } else if (p.anim === 'start') { if (run(p, false) === 'end') { play(p, 'run', 3); p.dist = 33; } } else { if (p.anim !== 'run') play(p, 'run', 3); legs(); } walkOff();
  },
  turn() { p.vx = toward(p.vx, 0, 3200 * TICK / 1000); move(p, p.vx * TICK / 1000, 0); if (act()) return; if (p.st >= 70) { p.vx = 0; const d = dir(); if (d) { p.face = d; set(p, 'ground', 'start'); } else set(p, 'idle'); } walkOff(); },
  skid() { if (act()) return; p.vx = toward(p.vx, 0, 1300 * TICK / 1000); move(p, p.vx * TICK / 1000, 0); if (dir()) { p.face = dir(); return set(p, 'ground', 'start'); } if (run(p, false) === 'end') set(p, 'idle'); walkOff(); },
  land() { if (p.lock > 0) { p.lock -= TICK; run(p, false); return; } if (p.anim === 'land' || p.k > 0) { if (act()) return; if (dir() && (p.anim === 'land' ? p.st > 40 : p.k > 1)) { p.face = dir(); return set(p, 'ground', 'start'); } } p.vx = toward(p.vx, 0, 1100 * TICK / 1000); move(p, p.vx * TICK / 1000, 0); if (run(p, false) === 'end') set(p, 'idle'); walkOff(); },
  air() {
    if (p.ringing) return; if (p.coyote > 0) p.coyote -= TICK; if (act(true)) return; const d = drive(p.fling > 0 ? 340 : RUN, AIR, 420); if (p.fling > 0) p.fling -= TICK; if (d && p.anim !== 'release') p.face = d; gravity(Math.abs(p.vy) < 45 ? .62 : 1);
    if (!held.jump && p.vy < -130 && p.anim === 'rise' && !p.fling) p.vy += 2100 * TICK / 1000;                               // a short press is a short jump
    if (p.anim === 'release' || p.anim === 'airhit') { if (run(p, false) === 'end') play(p, p.vy < 0 ? 'apex' : 'fall'); } else if (p.vy < -70) { if (p.anim !== 'rise') play(p, 'rise'); p.k = clamp(Math.floor((1 + p.vy / JUMP) * 4), 0, 3); } else if (p.vy < 60) play(p, 'apex'); else if (p.anim !== 'fall') play(p, 'fall'); else if (run(p, false) === 'end') play(p, 'fall', 6);
    if (fly()) touch();
  },
  spin() {
    const f = frame(p); drive(RUN, AIR, 420); gravity(f.on || p.k === 0 ? .25 : .9); if (p.k === 1 && p.t === 0) sound('slash', .9, 1.12, p.x); if (f.on) sweep(66, 66, 62, 78); if (p.k > 3) { if (pressed('dash') && !p.dashed && p.cool <= 0) return dash(); if (pressed('hook') && throwHook()) return; if (pressed('hit') && p.airhits < 1) return spin(); }
    if (run(p, false) === 'end') set(p, 'air', p.vy < 0 ? 'apex' : 'fall'); if (fly()) touch();
  },
  dash() {
    const e = run(p, false), x0 = p.x; p.vx = p.face * (p.st < 130 ? 860 : 520); const r = move(p, p.vx * TICK / 1000, 0); if (pressed('hit')) { use('hit'); if (!p.cutting) { p.cutting = true; sound('cut', .8, 1.1, p.x); p.passed.forEach(slice); } }
    for (const f of [...foes, ...drones]) if (f.alive && f.y > p.y - 50 && f.y - (f.drone ? 0 : 30) < p.y + 6 && (f.x - x0) * p.face > -8 && (f.x - p.x) * p.face < 12 && !p.passed.has(f)) { p.passed.add(f); if (p.cutting) slice(f); }
    if (boss && boss.on && p.cutting && near(p.x, boss.x, 26) && !p.passed.has(boss)) { p.passed.add(boss); hitBoss(1); }
    if (p.ground && !floorAt(p.x, p.y)) { p.ground = false; } if (floorAt(p.x, p.y) && floorAt(p.x, p.y).name === 'glass') shatter();
    if (pressed('jump') && p.st > 60 && p.ground) { trail(); return jump(); }
    if (e === 'end' || r.wall) {
      trail(); p.vx = p.face * (r.wall ? 0 : 190); if (r.wall && r.wall.name === 'door') knock(true); if (!p.ground) { p.vy = 0; return set(p, 'air', 'fall'); }
      if (p.cutting) { set(p, 'sheathe', 'stop'); dust(10, p.face); return; } if (dir() === p.face) { set(p, 'ground', 'run', 3); p.dist = 33; } else { set(p, 'skid', 'stop'); dust(10, p.face); }
    }
  },
  /** After a cut through somebody: she stops, taps the pole on the ground, and they fall. */
  sheathe() { p.vx = toward(p.vx, 0, 1500 * TICK / 1000); move(p, p.vx * TICK / 1000, 0); if (p.anim === 'stop') { if (p.st > 90 && act()) return fallAll(); if (run(p, false) === 'end') play(p, 'tap'); } else { const e = run(p, false); if (e === 'next' && p.k === 1) { sound('post', .9, 1, p.x); FX.shake(1, 80); fallAll(); } if (p.k > 0 && act()) return; if (p.k > 1 && dir()) { p.face = dir(); return set(p, 'ground', 'start'); } if (e === 'end') set(p, 'idle'); } walkOff(); },
  attack() {
    const e = run(p, false, true), f = frame(p), all = A[p.anim], first = all.findIndex(q => q.on); p.vx = toward(p.vx, 0, 900 * TICK / 1000); const r = move(p, p.vx * TICK / 1000, 0); if (p.k >= first && pressed('hit')) { use('hit'); p.queue = true; }
    if (e === 'next' && p.k === first) { const n = p.hits; sound('slash', n === LAST ? 1 : n === 3 ? .95 : .85, COMBO[n].pitch, p.x); dust(-14, -p.face, n > 2 ? 1.4 : .8); if (n > 2) dust(30, p.face, n === LAST ? 1.4 : 1); if (n === LAST) FX.shake(2, 130); }
    if (f.on) { const h = COMBO[p.hits]; sweep(h.back, h.front, h.up, 8); }
    if (p.k > first + 1) { if (pressed('jump')) return jump(); if (pressed('dash') && p.cool <= 0) return dash(); if (pressed('guard')) return parry(); if (pressed('hook') && throwHook()) return; if (pressed('skill') && skill()) return; if (p.queue && p.hits < LAST) return strike(p.hits + 1); }
    if (e === 'end') { if (dir()) { p.face = dir(); set(p, 'ground', 'start'); } else set(p, 'recover', 'back' + p.hits); } if (!floorAt(p.x, p.y)) { p.ground = false; if (p.k > first + 1) set(p, 'air', 'fall'); }
  },
  /** The big moves. Nothing can stop her in them. */
  skill() {
    const m = p.move, e = run(p, false, true), k = p.k, w = p.face; if (!floorAt(p.x, p.y)) p.x = p.ox;
    if (p.anim !== m) { if (act()) return; if (dir()) { p.face = dir(); return set(p, 'ground', 'start'); } if (e === 'end') set(p, 'idle'); walkOff(); return; }
    if (e === 'next') { for (const [n, s, v, r] of BIG[m].cues) if (n === k) sound(s, v, r, n > 5 && p.spot ? p.spot.x : p.x); HER[m](k, w); }
    if (m === 'cross' && k >= 2 && k < 13) { const x = p.x0 + 66 * w; for (const f of foes) if (f.state === 'held') { f.x += (x + f.hang - f.x) * .2; f.y += (p.y - 20 - f.y) * .2; } }
    if (m === 'veil' && k >= 2 && k < 9) for (const s of shots) { const d = (s.x - p.x0 - 22 * w) * w; if (!s.mine && !s.dead && s.vx * w < 0 && d > -12 && d < 14 && s.y > p.y - 56 && s.y < p.y + 2) { s.dead = true; ricochet++; FX.spark(s.x, s.y, 8); FX.spray(s.x, s.y, 6, 200, ['#d3405a', '#f0c465', '#8c2a58'], { aim: w > 0 ? 0 : Math.PI, spread: 1.3, life: 420, up: 60 }); sound('ting', .5, .8 + .3 * Math.random(), s.x); } }
    if (k >= BIG[m].free && act()) { p.clean = Math.max(p.clean, 180); return; } if (e === 'end') { p.clean = 180; play(p, m + '_end'); }
  },
  cross(k, w) {
    const x = p.x0 + 66 * w, y = p.y - 35;
    if (k === 2 || k === 6) {                                   // the two cuts: whoever they catch hangs in the crossing
      dust(-14, -w, 1); FX.shake(k === 2 ? 1 : 2, 130); FX.light(160, x, y, 170, '#ff8a9a', 1.2); const a = Math.min(p.x0 - 8 * w, p.x0 + 108 * w), b = Math.max(p.x0 - 8 * w, p.x0 + 108 * w);
      for (const f of foes) if (f.alive && f.x > a && f.x < b && near(f.y, p.y, 40) && (f.state === 'held' || clear(p.x, p.y - 20, f.x, f.y - 18))) { if (f.state !== 'held') { const n = foes.filter(o => o.state === 'held').length; f.hang = (n % 2 ? -1 : 1) * 9 * Math.ceil(n / 2); f.vx = f.vy = 0; f.face = -w; set(f, 'held', 'foe_hooked'); } else { f.k = 0; f.t = 0; } FX.cut(f.x, f.y - 24, k === 2 ? 148 : 44, 170, 3, 150); FX.spray(f.x, f.y - 26, 7, 220, ['#d3405a', '#ffffff', '#418189'], { aim: w > 0 ? 0 : Math.PI, spread: 1.2, life: 480, up: 120, floor: below(f.x, p.y - 8) }); sound('hit', .7, k === 2 ? 1 : 1.12, f.x); stop = 40; }
      for (const d of drones) if (d.alive && d.x > a && d.x < b && d.y > p.y - 96 && d.y < p.y) bang(d); for (const s of shots) if (!s.mine && s.x > a && s.x < b && s.y > p.y - 90 && s.y < p.y) { s.dead = true; FX.spark(s.x, s.y, 9); sound('ting', .5, 1.2, s.x); }
      if (boss && boss.on && boss.x + 20 > a && boss.x - 20 < b && boss.y > p.y - 40) hitBoss(1);
    }
    if (k === 13) { slow(.3, 230); close(1, 280, x, y); FX.shake(4, 240); FX.light(260, x, y, 230, '#ff8a9a', 1.8); dust(-16, -w, 1.5); glare = 160; }
    if (k >= 13 && k < 18) { const [go, arm] = FLIGHT[k - 13]; crush(x + (go - arm * .7 - (k > 13 ? 26 : 0)) * w, x + (go + arm * .7) * w, y - arm * .8, y + 40, 'far', 2); }
  },
  veil(k, w) {
    if (k === 1) dust(-6, -w, 1);
    if (k === 7) { const y = p.y - 27; slow(.3, 220); close(1, 260, p.x + 60 * w, y); FX.shake(4, 220); FX.light(240, p.x + 90 * w, y, 230, '#ff8a9a', 1.7); dust(-18, -w, 1.5); dust(-24, -w, 1); glare = 160; }
    if (k === 7 || k === 8) crush(p.x0 - 4 * w, p.x0 + (k === 7 ? 150 : 214) * w, p.y - 42, p.y + 4, 'far', 4);
  },
  anchor(k, w) {
    if (k === 1) { dust(-6, -w, 1.2); FX.light(120, p.x, p.y - 60, 110, '#ff8a9a', .8); }
    if (k === 6) { const s = p.spot = spot(); FX.clip('anchor_fx', s.x, s.y, 36, w, .85, 'b'); FX.clip('anchor_fx', s.x, s.y, 62, w, .85); }
    if (k !== 10) return; const { x, y } = p.spot; crush(x - 64, x + 64, y - 176, y + 6, 'up', 5, false); slow(.2, 330); close(2, 360, x, y - 44); FX.shake(9, 560); FX.light(420, x, y - 50, 330, '#ffd0d8', 2.2); glare = 260; dust(-10, -w, 1.2); FX.puff(x + 40, y, 1, 1.8); FX.puff(x - 40, y, -1, 1.8);
    FX.spray(x, y - 4, 28, 420, ['#b98a5c', '#7a4f4a', '#d3405a', '#8fa3e0'], { aim: -Math.PI / 2, spread: 1.2, life: 1300, up: 160, size: [2, 5], floor: y }); if (y === F && x > 2690 && !inRoom(p)) for (const q of [-58, 60]) FX.clip('spout_s', x + q, SEA + 4, 44, 1, .12);
  },
  recover() { if (pressed('hit') && p.hits < LAST && p.st < 160) return strike(p.hits + 1); if (act()) return; if (dir()) { p.face = dir(); return set(p, 'ground', 'start'); } if (run(p, false, true) === 'end') set(p, 'idle'); walkOff(); },
  guard() {
    if (pressed('skill') && skill()) return; p.vx = toward(p.vx, 0, 1300 * TICK / 1000); move(p, p.vx * TICK / 1000, 0); const e = run(p, false); if (p.anim === 'guard_up' && e === 'end') play(p, 'guard'); if (p.st > 120 && !held.guard && p.guard <= 0) { p.rest = 160; return set(p, 'guard_down'); } if (p.guard <= 0 && held.guard) { sound('mill', .7, 1, p.x); return set(p, 'mill', 'mill_in'); } walkOff();
  },
  guard_down() { if (act()) return; if (dir()) { p.face = dir(); return set(p, 'ground', 'start'); } if (run(p, false) === 'end') set(p, 'idle'); walkOff(); },
  mill() {
    const d = dir(); if (d) p.face = d; if (p.anim === 'mill_in') { if (run(p, false) === 'end') play(p, 'mill'); } else { const want = d ? 'mill_go' : 'mill'; if (p.anim !== want) { const k = p.k % 6; play(p, want, k); } run(p); } p.vx = d * 52; const r = move(p, p.vx * TICK / 1000, 0); if (p.st % 90 === 0) sound('mill', .32, 1 + .08 * (p.st % 180 ? 1 : 0), p.x);
    if (pressed('jump') || pressed('dash') || pressed('hit') || pressed('skill')) { if (act()) return; } if (!held.guard) { p.rest = 160; set(p, 'mill_out'); } walkOff();
  },
  mill_out() { if (act()) return; if (dir()) { p.face = dir(); return set(p, 'ground', 'start'); } if (run(p, false) === 'end') set(p, 'idle'); walkOff(); },
  parry() { const e = run(p, false, true); if (p.k > 0 && act()) return; if (e === 'end') { if (held.guard) set(p, 'mill', 'mill_in'); else set(p, 'riposte'); } walkOff(); },
  riposte() { if (act()) return; if (dir()) { p.face = dir(); return set(p, 'ground', 'start'); } if (run(p, false) === 'end') set(p, 'idle'); walkOff(); },

  // --- the hook ---
  cast() {
    p.vx = toward(p.vx, 0, 1500 * TICK / 1000); const homeward = p.anim === 'cast_home', e = run(p, false, true), o = p.rope;
    if (p.anim === 'cast') { if (e === 'next' && p.k === 2) { sound('whoosh', .8, 1.25, p.x); const [tx, ty] = headOf(p); p.rope = { x0: tx, y0: ty, x: tx, y: ty, t: 0, out: true }; } if (e === 'end') play(p, 'cast_hold'); }
    if (o && o.out) { o.t += TICK; [o.x0, o.y0] = headOf(p); const f = o.f = p.aim && p.aim.alive ? p.aim : null, tx = f ? f.x - 6 * p.face : p.x + p.face * 175, ty = f ? f.y - (f.drone ? 0 : 26) : p.y - 27, n = Math.hypot(tx - o.x0, ty - o.y0), d = 1.55 * o.t; const u = Math.min(1, d / n); o.x = o.x0 + (tx - o.x0) * u; o.y = o.y0 + (ty - o.y0) * u;
      const w = !f && inside(o.x, o.y, 1, 1), b = boss && boss.on && near(o.x, boss.x, 22) && boss.y > F - 60; if (b || w) { o.out = false; o.back = true; sound('clank', .7, 1.2, o.x); FX.spark(o.x, o.y, 12); FX.spray(o.x, o.y, 6, 220, ['#ffd48a', '#ffffff'], { kind: 'spark', life: 260 }); play(p, 'cast_home'); }
      else if (u >= 1) { o.out = false; if (f) bite(f); else { o.back = true; play(p, 'cast_home'); } } }
    if (p.anim === 'cast_pull' && e === 'end') { play(p, 'cast_home'); o.back = true; if (o.f && o.f.alive && o.f.state === 'hooked') pull(o.f); }
    if (p.anim === 'cast_home') { if (p.k > 0) { if (p.rope) p.rope = null; if (act()) return; if (p.k > 2 && dir()) { p.face = dir(); return set(p, 'ground', 'start'); } } if (homeward && e === 'end') set(p, 'idle'); }
    if (p.rope && p.rope.back) { const [tx, ty] = headOf(p); p.rope.x0 = tx; p.rope.y0 = ty; p.rope.x += (tx - p.rope.x) * .3; p.rope.y += (ty - p.rope.y) * .3; } if (!floorAt(p.x, p.y)) { p.rope = null; walkOff(); }
  },
  /** The hook flies up to a ring. */
  throwup() {
    const e = run(p, false), fly0 = p.anim === 'cast_air' ? 0 : 2; if (p.anim === 'cast_air') { gravity(.35); if (fly()) { p.y = Math.min(p.y, p.y); } } else p.vx = toward(p.vx, 0, 1800 * TICK / 1000), move(p, p.vx * TICK / 1000, 0);
    if (p.k >= fly0) { if (!p.rope) { const [x, y] = headOf(p); p.rope = { x0: x, y0: y, x, y, t: 0 }; sound('whoosh', .9, 1.1, p.x); } const o = p.rope, r = p.ring; o.t += TICK; [o.x0, o.y0] = headOf(p); const u = Math.min(1, o.t / 90); o.x = o.x0 + (r.x - o.x0) * u; o.y = o.y0 + (r.y - o.y0) * u - 14 * Math.sin(Math.PI * u); if (u >= 1) hang(r); }
  },
  swing() {
    const s = p.sw, r = p.ring; s.t += TICK; const hold = s.first && s.ph > Math.PI * .86 ? .45 : 1; s.ph += Math.PI / s.T * TICK * hold; if (s.ph > Math.PI) s.first = false; if (s.ph >= 2 * Math.PI) s.ph -= 2 * Math.PI; const back = s.ph > Math.PI, u = back ? 2 - s.ph / Math.PI : s.ph / Math.PI; if (s.first) s.r = s.r0 + (s.r1 - s.r0) * Math.min(1, u * 1.05) ** 1.4;
    const a = s.a = s.A * Math.cos(s.ph), clip = back ? 'swing_b' : 'swing_f', list = A[clip]; let k = 0; for (let i = 1; i < list.length; i++) if (Math.abs(list[i].a - a) < Math.abs(list[k].a - a)) k = i; if (p.anim !== clip) sound('whoosh', .5, .6, p.x); p.anim = clip; p.k = k; p.t = 0;
    const q = Math.max(0, 1 - s.t / 110) ** 1.6, [fx, fy] = frame(p).feet, hang = () => { s.X = r.x - p.face * s.r * Math.sin(a * Math.PI / 180) + s.dx * q; s.Y = r.y + s.r * Math.cos(a * Math.PI / 180) + s.dy * q; p.x = s.X + p.face * fx; p.y = s.Y + fy; };
    hang(); if (q === 0) while (s.r > 30 && inside(p.x, p.y + 2)) { s.r -= 2; s.r1 = Math.min(s.r1, s.r); hang(); }          // she climbs the rope rather than swing through a floor
    if (r === LEVEL.rings[0] && s.first && u > .72 && !struckOnce) { struckOnce = true; bolt = 240; sound('thunder', .9); slow(.4, 260); }
    if (s.t > 110 && (pressed('jump') || pressed('hook') || pressed('hit') || pressed('dash'))) {
      const hit = pressed('hit'), dsh = pressed('dash'); use('jump', 'hook', 'hit', 'dash'); const v = Math.sin(s.ph), go = !back, w = Math.min(1, u * 1.25); p.vx = p.face * (go ? 215 + 110 * v : -170); p.vy = go ? -(190 + 185 * w) : -250; p.fling = 420; p.ground = false; p.dashed = false; p.airhits = 0; p.coyote = 0; p.cool = 0; p.rope = null; for (let i = 0; i < 60 && inside(p.x, p.y); i++) p.y -= 2; p.ringRest = 350; p.last = r; set(p, 'air', 'release'); sound('hook', .5, 1.3, p.x); sound('whoosh', .8, .9, p.x); FX.spray(r.x, r.y, 6, 160, ['#ffd48a', '#ffffff'], { kind: 'spark', life: 300 }); if (hit) spin(); else if (dsh) dash();
    }
  },

  hurt() { gravity(); const f = fly(); if (f) { p.ground = true; p.vy = 0; p.vx *= .82; } const e = run(p, false); if (p.k > 2 && p.ground && (dir() || pressed('jump') || pressed('dash') || pressed('hit') || pressed('guard'))) { if (act()) return; set(p, 'idle'); return; } if (e === 'end') set(p, p.ground ? 'idle' : 'air', p.ground ? 'idle' : 'fall'); },
  fallen() { gravity(); if (fly()) { p.ground = true; p.vy = 0; p.vx *= .85; } run(p, false); },
  drown() { p.vx = 0; if (p.st >= 420) { if (p.hp <= 0) return; const s = p.safe; p.x = p.ox = s.x; p.y = p.oy = s.y; p.vy = 0; p.ground = true; p.blink = 1100; p.dashed = false; p.rope = null; p.vx = 0; p.lock = 260; set(p, 'land', 'land_big'); FX.light(260, p.x, p.y - 24, 120, '#c3d0ff', 1); } },
  finale() {
    const e = run(p, false, p.anim !== 'moon' || true); const f = frame(p); if (p.anim === 'moon') { if (e === 'next' && p.k === 1) sound('jump', .8, .9, p.x); if (e === 'next' && p.k === 5) { sound('moon', .9, 1, p.x); slow(.32, 620); } if (e === 'next' && p.k === 8) sound('slash', 1, .8, p.x); if (e === 'next' && f.on) finish(); if (e === 'end') play(p, 'moon_end'); }
    else if (p.anim === 'dash') { p.x += (p.goal - p.x) * .16; if (p.st > 170) { p.x = p.goal; p.vx = 0; play(p, 'moon'); } } else if (p.anim === 'moon_end') { if (e === 'end') play(p, 'idle'); } else if (p.anim === 'idle') { if (done && over > 1900 && !p.saluted) { p.saluted = true; play(p, 'salute'); } } else if (p.anim === 'salute') { if (e === 'next' && p.k === 2) sound('post', .9, 1, p.x); if (e === 'end') play(p, 'idle'); }
  },
};
/** The head of her pole, a place in the stage. */
function headOf(b) { const f = frame(b), n = f.neck || [8, -30], q = f.q || [30, -30], l = Math.hypot(q[0] - n[0], q[1] - n[1]) || 1; return [b.x + b.face * (n[0] + (q[0] - n[0]) / l * 40), b.y + n[1] + (q[1] - n[1]) / l * 40]; }
function trail() {
  if (!p.from) return; const X0 = p.from.x, X1 = p.x, Y = p.y - 24, w = Math.sign(X1 - X0); p.from = null; if (Math.abs(X1 - X0) < 20) return;
  FX.draw(260, (age, cx, cy) => { const u = age / 260, a = X0 + (X1 - X0) * u ** .7; [[0, '#ffffff'], [-5, '#d3405a'], [6, '#d3405a'], [-12, '#8c2a58'], [11, '#8c2a58']].forEach(([h, c], i) => { const s = a + i * 9 * w, e = X1 - i * 7 * w; if (u < 1 - i * .12 && (e - s) * w > 0) PIC.pen.line(s - cx, Y + h - cy, e - cx, Y + h - cy, PIC.col(c), i === 0 && u < .4 ? 2 : 1, .85); }); }, 36);
}
function throwHook() {
  const hx = p.x, hy = p.y - 34, all = boss ? [] : LEVEL.rings.filter(r => !(p.last === r && p.ringRest > 0) && r.y < hy - 24 && Math.hypot(r.x - hx, r.y - hy) < r.reach), r = all.find(r => Math.sign(r.x - hx) === p.face || near(r.x, hx, 60)) || (target() ? undefined : all[0]);
  if (r) { use('hook'); p.ring = r; p.rope = null; if (r.x !== hx) p.face = near(r.x, hx, 14) ? p.face : Math.sign(r.x - hx); set(p, 'throwup', p.ground ? 'cast_up' : 'cast_air'); return true; }
  if (!p.ground) return false; use('hook'); const d = dir(); if (d) p.face = d; p.aim = target(); p.rope = null; p.vx *= .3; set(p, 'cast'); return true;
}
/** The nearest one in front of her with nothing in between. */
function target() { const all = [...foes, ...drones].filter(f => f.alive && f.state !== 'hooked' && (f.x - p.x) * p.face > 26 && (f.x - p.x) * p.face < 225 && f.y > p.y - 120 && f.y < p.y + 24 && clear(p.x, p.y - 27, f.x, f.y - (f.drone ? 0 : 24))); return all.sort((a, b) => Math.abs(a.x - p.x) - Math.abs(b.x - p.x))[0]; }
function clear(x0, y0, x1, y1) { const n = Math.ceil(Math.hypot(x1 - x0, y1 - y0) / 6); for (let i = 1; i < n; i++) if (inside(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, 1, 1)) return false; return true; }
function hang(r) {
  const [x0, y0] = headOf(p); p.rope = { ring: r }; const a0 = Math.atan2((r.x - x0) * p.face, Math.max(6, y0 - r.y)) * 180 / Math.PI, r0 = clamp(Math.hypot(r.x - x0, r.y - y0), 40, 230), AM = clamp(Math.max(Math.abs(a0), 50), 50, 66), s = p.sw = { A: AM, ph: Math.acos(clamp(a0 / AM, -.6, 1)), r0, r1: clamp(r0 * .5, 46, 82), r: r0, t: 0, T: 560 + r0 * .6, first: true, dx: 0, dy: 0 };
  const a = AM * Math.cos(s.ph) * Math.PI / 180, X = r.x - p.face * r0 * Math.sin(a), Y = r.y + r0 * Math.cos(a); set(p, 'swing', 'swing_f'); let k = 0; A.swing_f.forEach((d, i) => { if (Math.abs(d.a - s.A * Math.cos(s.ph)) < Math.abs(A.swing_f[k].a - s.A * Math.cos(s.ph))) k = i; }); p.k = k; const [fx, fy] = frame(p).feet; s.dx = p.x - p.face * fx - X; s.dy = p.y - fy - Y; s.X = X + s.dx; s.Y = Y + s.dy; p.ground = false; p.vx = p.vy = 0; p.dashed = false; p.airhits = 0; r.t = time;
  sound('hook', 1, 1.1, r.x); FX.spray(r.x, r.y, 12, 240, ['#ffd48a', '#ffffff'], { kind: 'spark', life: 400, up: 60 }); FX.light(200, r.x, r.y, 120, '#ffd48a', 1.2);
}
function bite(f) {
  sound('hook', 1, 1, f.x); FX.spark(f.x, f.y - 24, 13); FX.shake(2, 120); stop = 40; if (f.drone) { bang(f); p.rope.back = true; play(p, 'cast_home'); return; } play(p, 'cast_pull'); f.face = Math.sign(p.x - f.x) || -p.face; f.vx = f.vy = 0; set(f, 'hooked', 'foe_hooked'); f.pulled = false;
}
function pull(f) { f.pulled = true; const tx = p.x + p.face * 40, T = .2, dy = p.y - f.y; f.vx = (tx - f.x) / T; f.vy = (dy - 450 * T * T) / T; f.st = 0; f.k = 3; f.t = 0; sound('whoosh', .8, .95, f.x); }

/** Her blade is out: everything in the box is hit once. back, front, up and down are px from her feet. */
function sweep(back, front, up, down) {
  const x0 = p.x - (p.face > 0 ? back : front), x1 = p.x + (p.face > 0 ? front : back), y0 = p.y - up, y1 = p.y + down, air = !p.ground, n = p.hits;
  for (const f of foes) if (f.alive && !p.struck.has(f) && f.x > x0 - 4 && f.x < x1 + 4 && f.y > y0 && f.y - 30 < y1 && clear(p.x, p.y - 20, f.x, f.y - 18)) { p.struck.add(f); const way = Math.sign(f.x - p.x) || p.face; kill(f, way, air ? 'spin' : n === 2 ? 'up' : 'hit'); const h = COMBO[air ? 2 : n]; FX.cut(f.x, f.y - h.high, air ? 135 : h.cut, h.long, 4, 170, below(f.x, f.y)); lift(); }
  for (const d of drones) if (d.alive && d.x > x0 - 8 && d.x < x1 + 8 && d.y > y0 - 6 && d.y < y1 + 6) { FX.cut(d.x, d.y, 128, 260, 4, 200); bang(d); slow(.3, 180); lift(); }
  for (const s of shots) if (!s.mine && !s.dead && s.x > x0 && s.x < x1 && s.y > y0 && s.y < y1) { s.dead = true; FX.spark(s.x, s.y, 9); FX.spray(s.x, s.y, 5, 240, ['#ffd48a', '#ffffff', '#ff6a7c'], { kind: 'spark', life: 260 }); sound('ting', .5, 1.2, s.x); }
  if (boss && boss.on && !p.struck.has(boss) && boss.x + 24 > x0 && boss.x - 24 < x1 && boss.y - 70 < y1 && boss.y > y0) { p.struck.add(boss); hitBoss(air ? 1 : n === LAST ? 2 : 1); lift(); }
  const D = named('door'); if (door < 2 && !p.struck.has(D) && x1 > D.x && p.x < D.x && y1 > D.y) { p.struck.add(D); knock(); }
}
const lift = () => { if (!p.ground) { p.vy = -205; p.airhits = 0; p.dashed = false; } };

// --- what reaches her ------------------------------------------------------------------------------------------------------
const safe = () => p.blink > 0 || p.clean > 0 || busy() || ['fallen', 'drown', 'finale', 'watch', 'swing', 'parry', 'skill'].includes(p.state);
/** Somebody strikes at her from x: 'parry', 'dodge', 'hurt'. */
function meet(x, heavy = false) {
  if (p.state === 'guard' && p.guard > 0) { parried(x, heavy); return 'parry'; } if (p.state === 'skill' && p.anim === 'veil' && p.k < 7 && !heavy && (x - p.x) * p.face > 0) { sound('clank', .5, 1.3, p.x); FX.spark(p.x + 26 * p.face, p.y - 26, 10); return 'block'; } if (safe()) return 'dodge';
  if (p.state === 'mill' && !heavy && (x - p.x) * p.face > 0) { set(p, 'parry', 'parry', 2); p.clean = 250; FX.shake(2, 140); sound('clank', .8, 1.1, p.x); FX.spark(p.x + 26 * p.face, p.y - 26, 14); return 'block'; } hurt(x); return 'hurt';
}
function parried(x, heavy) {
  p.face = Math.sign(x - p.x) || p.face; p.guard = 0; p.rest = 0; p.clean = 260; p.ground = true; set(p, 'parry'); const hx = p.x + 27 * p.face, hy = p.y - 27; slow(heavy ? .10 : .13, heavy ? 300 : 210); close(heavy ? 2 : 1, heavy ? 320 : 230, p.x + 30 * p.face, p.y - 24); sound('parry', 1, heavy ? .85 : 1, p.x); if (heavy) sound('clank', .7, .8, p.x); FX.shake(heavy ? 5 : 3, 220);
  FX.light(220, hx, hy, 230, '#ffb0b8', 1.7); FX.spray(hx, hy, heavy ? 30 : 16, heavy ? 420 : 330, ['#ffd48a', '#ffffff', '#ff6a7c'], { aim: p.face > 0 ? 0 : Math.PI, spread: 1.3, life: 420, up: 60, kind: 'spark' }); glare = 200; stats.parry++; charge(2);
}
function hurt(x) {
  if (safe()) return; const w = Math.sign(p.x - x) || -p.face; p.face = -w; p.hp--; p.rope = null; p.guard = 0; hurtFlash = 1; glare = 160; FX.shake(4, 260); sound('hurt', 1, 1, p.x); FX.spray(p.x, p.y - 24, 12, 260, ['#d3405a', '#ffffff', '#f0c465'], { aim: w > 0 ? 0 : Math.PI, spread: 1.1, up: 120, floor: below(p.x, p.y) });
  if (p.hp <= 0) return die(w); p.vx = w * 190; p.vy = -170; p.ground = false; p.blink = 1200; stop = 70; set(p, 'hurt');
}
function die(w) { p.vx = w * 160; p.vy = -190; p.ground = false; set(p, 'fallen'); slow(.25, 700); close(1, 900, p.x, p.y - 20); stats.falls++; if (hooks.fall) hooks.fall(); over = 0; mode = 'down'; downAt = real; }
let downAt = 0; const stats = { parry: 0, falls: 0, big: 0 };

// --- smugglers ---------------------------------------------------------------------------------------------------------------
const dark = () => lamps.every(v => v) && inRoom(p) && cleared === 0;
const sees = f => { const d = p.x - f.x; if (busy() || ['fallen', 'drown'].includes(p.state) || !near(p.y, f.y, 105)) return false; if (inRoom(f) !== inRoom(p)) return false; if (dark() && Math.abs(d) > 74) return false; return (Math.abs(d) < 110 || (Math.abs(d) < (f.kind === 'thug' ? 250 : 330) && Math.sign(d) === f.face)) && clear(f.x, f.y - 26, p.x, p.y - 24); };
function wake(f) { if (f.state !== 'idle') return; f.face = Math.sign(p.x - f.x) || f.face; set(f, 'startle', f.kind === 'thug' ? 'foe_startle' : 'foe_startle_gun'); const m = A.mark[0].f; FX.draw(520, (age, cx, cy) => PIC.pen.pic(m[0], Math.round(f.x) - 3 - cx, Math.round(f.y) - 60 - (age > 30 && age < 90 ? 3 : 0) - cy, false, 1, .6), 80); sound('alert', .5, 1, f.x); for (const o of foes) if (o !== f && o.alive && o.state === 'idle' && o.g === f.g && near(o.x, f.x, 175) && !o.wake) o.wake = 160 + luck() * 160; if (hooks.alert) hooks.alert(); }
/** way: where the body flies; how: what did it. */
function kill(f, way, how = 'hit') {
  f.alive = false; f.gone = time; f.face = -way; stats.kills = (stats.kills || 0) + 1; const top = f.y - 24; FX.spray(f.x, top, 12, 280, ['#d3405a', '#ffffff', '#418189', '#8c2a58'], { aim: way > 0 ? 0 : Math.PI, spread: 1, life: 620, up: 160, floor: below(f.x, f.y) }); sound('hit', .9, .92 + .16 * Math.random(), f.x); glare = Math.max(glare, 130);
  charge(2); const [vx, vy] = { hit: [250, -190], up: [130, -350], spin: [190, -230], shot: [300, -180], far: [360, -200] }[how]; f.vx = way * vx; f.vy = vy; set(f, 'fly', 'foe_fly'); FX.shake(2, 150); last(f); if (!(slowLeft > 0)) stop = 50;
}
/** The last one of a group falls slowly. */
function last(f) { const g = foes.filter(o => o.g === f.g && o.alive && near(o.x, f.x, 420)); if (!g.length) { slow(.22, 330); close(1, 380, (f.x + p.x) / 2, f.y - 24); } }
function slice(f) {
  if (f.drone) { FX.cut(f.x, f.y, 90, 260, 4, 200); bang(f); return; } if (!f.alive) return; f.alive = false; charge(2); stats.kills = (stats.kills || 0) + 1; FX.cut(f.x, f.y - 25, 84, 330, 5, 230, below(f.x, f.y)); sound('cut', 1, 1 + .06 * p.passed.size, f.x); FX.shake(2, 160); glare = Math.max(glare, 130); f.vx = f.vy = 0; f.sliced = true; set(f, 'cut', f.kind === 'thug' ? 'foe_cut' : 'foe_cut_gun'); slow(.35, 140); after(900, () => fall(f));
}
function fall(f) { if (f.state !== 'cut') return; FX.spray(f.x, f.y - 26, 14, 240, ['#d3405a', '#8c2a58', '#ffffff'], { aim: -.6, spread: .8, life: 600, up: 90, floor: below(f.x, f.y) }); sound('hit', .5, .8, f.x); set(f, 'drop', 'foe_drop'); }
const fallAll = () => foes.filter(f => f.state === 'cut').forEach((f, i) => after(40 + 60 * i, () => fall(f)));
const edge = (f, d) => !floorAt(f.x + d * 14, f.y, 2) || inside(f.x + d * 12, f.y, 2, 30);
const attackers = () => foes.filter(f => f.alive && (f.state === 'wind' || f.state === 'swing')).length;
const FOE = {
  idle(f) { run(f); if (f.wake > 0 && (f.wake -= TICK) <= 0) { f.wake = 0; return wake(f); } if (sees(f)) wake(f); },
  startle(f) { if (run(f, false) === 'end') { if (f.kind === 'thug') set(f, 'chase', 'foe_run'); else { set(f, 'aim', 'foe_aim'); f.gun = 520; } } },
  chase(f) {
    const d = p.x - f.x, w = Math.sign(d) || f.face; f.rest = (f.rest || 0) - TICK; if (['fallen', 'drown'].includes(p.state)) { if (f.anim !== 'foe_ready') play(f, 'foe_ready'); return run(f); } f.face = w;
    if (Math.abs(d) < 40 && near(p.y, f.y, 30)) { if (f.rest <= 0 && attackers() < 2) return set(f, 'wind', 'foe_wind'); if (f.anim !== 'foe_ready') play(f, 'foe_ready'); return run(f); }
    if (edge(f, w) || (near(p.x, f.x, 26) && !near(p.y, f.y, 30))) { if (f.anim !== 'foe_ready') play(f, 'foe_ready'); return run(f); } if (f.anim !== 'foe_run') play(f, 'foe_run'); run(f); f.x += w * 158 * TICK / 1000;
  },
  wind(f) { const e = run(f, false, false, .82); if (f.k === 2 && !f.glint) { f.glint = true; FX.draw(130, (age, cx, cy) => { const x = Math.round(f.x) + 6 * f.face - cx, y = Math.round(f.y) - 27 - cy, r = age < 60 ? 9 : 5; FX.star(x, y, r, PIC.col('#ff8a32'), 3, 4); FX.star(x, y, r * .6, PIC.col('#ffffff'), 3, 4); }, 67); sound('tell', .4, 1, f.x); } if (e === 'end') { f.glint = false; f.face = Math.sign(p.x - f.x) || f.face; f.done = false; set(f, 'swing', 'foe_swing'); sound('whoosh', .55, 1.35, f.x); } },
  swing(f) {
    const q = frame(f); if (q.on && !f.done && (p.x - f.x) * f.face > -12 && (p.x - f.x) * f.face < 52 && near(p.y, f.y, 40)) { f.done = true; const r = meet(f.x); if (r === 'parry') { f.vx = -f.face * 130; set(f, 'stun', 'foe_stun'); return; } if (r === 'block') { f.vx = -f.face * 60; set(f, 'stun', 'foe_stun'); f.st = 500; return; } if (r === 'dodge') f.done = false; }
    if (run(f, false, true) === 'end') { f.rest = 420 + luck() * 380; set(f, 'chase', 'foe_ready'); }
  },
  stun(f) { f.vx = toward(f.vx, 0, 500 * TICK / 1000); move(f, f.vx * TICK / 1000, 0, 6, 32); if (run(f, false) === 'end') play(f, 'foe_stun', 1); if (f.st > 950) { f.rest = 200; set(f, 'chase', 'foe_ready'); } },
  aim(f) {
    run(f); const d = p.x - f.x; f.face = Math.sign(d) || f.face; const ok = Math.abs(d) < 420 && near(p.y, f.y, 100) && !['fallen', 'drown'].includes(p.state) && (!dark() || Math.abs(d) < 90) && inRoom(f) === inRoom(p) && clear(f.x, f.y - 24, p.x, p.y - 24);
    if (!ok && f.gun < 300) f.gun = 300; else f.gun -= TICK; if (f.gun === 260) { sound('tell', .35, 1.2, f.x); f.tell = time; } if (f.gun <= 0) { f.burst = f.kind === 'smg' ? 4 : 0; fire(f); }
  },
  shoot(f) { const e = run(f, false); if (f.burst > 0 && f.st >= 95) { f.burst--; fire(f); } else if (e === 'end') { f.gun = f.kind === 'smg' ? 1500 : 1250 + luck() * 300; set(f, 'aim', 'foe_aim'); } },
  hooked(f) { if (!f.pulled) { if (f.k < 2) run(f, false); f.x += Math.sign(p.x - f.x) * 26 * TICK / 1000; if (f.st > 700) { f.rest = 100; set(f, 'chase', 'foe_ready'); } return; } run(f, false); f.vy += 900 * TICK / 1000; f.x += f.vx * TICK / 1000; f.y += f.vy * TICK / 1000; const fl = below(f.x, f.y - 12); if (f.st >= 200 || (f.vy > 0 && fl !== undefined && f.y >= fl)) { f.y = fl === undefined ? f.y : near(f.y, fl, 30) ? fl : f.y; f.vx = -p.face * -20; set(f, 'stun', 'foe_stun', 1); f.st = 250; f.kind = 'thug'; } },
  /** Hangs in the X until it flies. */
  held(f) { if (f.k < 2) run(f, false); if (p.state !== 'skill' || f.st > 1500) { f.y = below(f.x, f.y - 12) ?? f.y; f.vx = 0; set(f, 'stun', 'foe_stun', 1); } },
  fly(f) {
    run(f, false); f.vy += 900 * TICK / 1000; const r = move(f, f.vx * TICK / 1000, f.vy * TICK / 1000, 6, 12); if (r.wall) { f.vx *= -.3; if (r.wall.name === 'door' && door === 1) knock(true); } for (const o of foes) if (o.alive && near(o.x, f.x, 12) && near(o.y, f.y, 26) && !['stun', 'hooked', 'held'].includes(o.state) && Math.abs(f.vx) > 120) { o.vx = f.vx * .5; set(o, 'stun', 'foe_stun'); sound('hit', .5, 1.2, o.x); }
    if (r.floor) { if (r.floor.name === 'glass') { shatter(); return; } set(f, 'flat', 'foe_flat'); sound('fall', .6, 1, f.x); FX.shake(1, 80); } if (f.y > SEA + 26) sink(f);
  },
  flat(f) { run(f, false); if (f.st < 120) move(f, f.vx * .35 * TICK / 1000, 0, 6, 12); if (!floorAt(f.x, f.y)) { f.vy = 0; set(f, 'fly', 'foe_fly', 6); } },
  cut(f) { run(f, false); }, drop(f) { if (run(f, false) === 'next' && f.k === 3) { sound('fall', .6, 1, f.x); FX.shake(1, 80); } }, sunk() {},
};
function sink(f) { set(f, 'sunk', 'foe_flat'); FX.clip('spout_s', f.x, SEA + 4, 44, 1, .12); sound('splash', .5, 1.2, f.x); }
function fire(f) {
  set(f, 'shoot', 'foe_shoot'); const q = A.foe_aim[0].q, x = f.x + f.face * q[0], y = f.y + q[1], tx = p.x, ty = p.y - 26; let a = Math.atan2(ty - y, tx - x); const v = f.kind === 'smg' ? 560 : 640; if (near(p.y, f.y, 24)) a = f.face > 0 ? 0 : Math.PI; if (f.kind === 'smg') a += (luck() - .5) * .07;
  shots.push({ x, y, ox: x, oy: y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, from: f, t: 0, c: '#ffd48a' }); FX.flash(x, y, f.face, 1, f.burst + 1); sound('shot', f.kind === 'smg' ? .5 : .8, .95 + .12 * Math.random(), f.x); FX.bit(x - f.face * 16, y, -f.face * 60, -170, 700, '#f0c465', 1, below(f.x, f.y), 900, 'dot');
}

// --- flying lamps ----------------------------------------------------------------------------------------------------------------
function bang(d) { if (!d.alive) return; d.alive = false; charge(2); FX.boom(d.x, d.y, below(d.x, d.y) || 9999); sound('boom', .8, 1.1, d.x); }
function flyers() {
  for (const d of drones) {
    if (!d.alive) continue; const dx = p.x - d.x, seen = calm() && Math.abs(dx) < 300 && Math.abs(p.y - d.y) < 190 && !['fallen', 'drown'].includes(p.state); if (seen && !d.on) { d.on = true; sound('drone', .5, 1, d.x); } const T = time / 1000;
    const tx = d.home[0] + 26 * Math.sin(T * 1.1 + d.ph) + (d.on ? clamp(dx, -46, 46) : 0), ty = d.home[1] + 9 * Math.sin(T * 1.7 + d.ph); d.x += (tx - d.x) * .02; d.y += (ty - d.y) * .03; if (!seen) { d.gun = Math.max(d.gun, 700); continue; }
    d.gun -= TICK; if (d.gun === 240) sound('tell', .3, 1.6, d.x); if (d.gun <= 0) { d.gun = 1900; const a = Math.atan2(p.y - 22 - d.y, dx), v = 380; shots.push({ x: d.x, y: d.y + 5, ox: d.x, oy: d.y + 5, vx: Math.cos(a) * v, vy: Math.sin(a) * v, from: d, t: 0, c: '#ff5a6e' }); sound('laser', .5, 1, d.x); FX.light(90, d.x, d.y + 5, 80, '#ff5a6e', 1); }
  }
}
function lampOut(k) { if (lamps[k]) return; lamps[k] = time; const x = [1980, 2170, 2360, 2530][k], y = 490; sound('pop', .8, .9 + .1 * k, x); FX.light(160, x, y, 200, '#fff2c9', 2); FX.spray(x, y, 14, 190, ['#fff2c9', '#ffd48a', '#c3d0f6'], { life: 900, up: 20 }); if (lamps.every(v => v)) sound('dark', .7); }
function bullets() {
  for (const s of shots) {
    s.ox = s.x; s.oy = s.y; s.t += TICK; const dx = s.vx * TICK / 1000, dy = s.vy * TICK / 1000; s.x += dx; s.y += dy; if (s.t > 2600) s.dead = true; if (s.dead) continue;
    if (s.mine) {
      const f = foes.find(f => f.alive && near(f.x, s.x, 10) && s.y > f.y - 40 && s.y < f.y) || drones.find(d => d.alive && near(d.x, s.x, 13) && near(d.y, s.y, 11)); if (f) { s.dead = true; FX.spark(s.x, s.y, 13); if (f.drone) bang(f); else kill(f, Math.sign(s.vx), 'shot'); continue; }
      if (boss && boss.on && near(boss.x, s.x, 20) && s.y > boss.y - 84) { s.dead = true; FX.spark(s.x, s.y, 12); hitBoss(1); continue; }
    } else {
      const d = (s.x - p.x) * -Math.sign(s.vx), hy = s.y > p.y - 44 && s.y < p.y + 2, r = Math.hypot(s.x - p.x - 8 * p.face, s.y - p.y + 26);
      if (p.state === 'guard' && p.guard > 0 && hy && d > -8 && d < 32) { parried(s.x - s.vx, false); const f = s.from, x = p.x + 27 * p.face, y = p.y - 27, a = f.alive ? Math.atan2((f.drone ? f.y : f.y - 24) - y, f.x - x) : Math.atan2(-s.vy, -s.vx); s.mine = true; s.x = s.ox = x; s.y = s.oy = y; s.vx = Math.cos(a) * 1150; s.vy = Math.sin(a) * 1150; s.t = 0; s.c = '#ff6a7c'; if (inRoom(p)) ricochet++; }
      else if (p.state === 'mill' && p.anim !== 'mill_in' && r < 34) { s.dead = true; ricochet++; const k = [0, 1, 2, 3].filter(i => !lamps[i]).sort((a, b) => Math.abs([1980, 2170, 2360, 2530][a] - p.x) - Math.abs([1980, 2170, 2360, 2530][b] - p.x))[0]; FX.spark(s.x, s.y, 10); FX.light(90, s.x, s.y, 110, '#ffb0b8', 1); FX.spray(s.x, s.y, 5, 240, ['#ffd48a', '#ffffff', '#ff6a7c'], { aim: -.6, spread: 1.2, life: 260, up: 60, kind: 'spark' }); sound('ting', .55, .85 + .4 * Math.random(), s.x);
        if (inRoom(p) && k !== undefined && ricochet % 2 === 0) { const x = [1980, 2170, 2360, 2530][k], ms = FX.streak(s.x, s.y, x, 490, 1.7, '#ff6a7c'); after(ms, () => lampOut(k)); } else { const a = -Math.PI * (.2 + .6 * Math.random()); FX.streak(s.x, s.y, s.x + 120 * Math.cos(a), s.y + 120 * Math.sin(a), 1.7, '#ff6a7c', 0, 10); } }
      else if (near(s.x, p.x, 7) && s.y > p.y - 38 && s.y < p.y - 2 && !safe()) { s.dead = true; hurt(s.x - s.vx * .1); }
    }
    const w = !s.dead && inside(s.x, s.y, 1, 1); if (w) { s.dead = true; FX.spray(s.x, s.y, 5, 160, ['#ffd48a', '#ffffff'], { life: 260, kind: 'spark', aim: s.vx > 0 ? Math.PI : 0, spread: 1 }); FX.light(80, s.x, s.y, 60, s.c, .7); }
  }
  shots = shots.filter(s => !s.dead);
}

// --- things that break ---------------------------------------------------------------------------------------------------------------
function shatter() {
  if (glass) return; glass = true; const a = 1796, b = 1880, c = ['#ffffff', '#c3d0f6', '#8fa2dc', '#e4ebff', '#6f80bc']; sound('glass', 1, 1, 1838); FX.shake(3, 200); FX.light(260, 1838, 440, 190, '#c3d0ff', 1.5); slow(.16, 420); close(1, 420, p.x, 440); p.big = true; p.ground = false; p.vy = Math.max(p.vy, 140); p.vx *= .5; if (p.state !== 'air' && p.state !== 'spin') set(p, 'air', 'fall');
  for (let i = 0; i < 90; i++) { const [u, v, w, l, k] = [0, 1, 2, 3, 4].map(() => Math.random()); FX.bit(a + 4 + (b - a - 8) * u, 434 - 8 * k, (v - .42) * 300, -260 * w * w + 60, 1300 + 1500 * l, c[i % 5], 1 + i % 5, F, 820, 'tri', .35, 60 * k * k); }
}
function knock(body = false) {
  const X = 2622; if (door === 0) { sound('clank', .7, .9, X); FX.spark(X - 4, F - 34, 10); FX.shake(1, 90); return; } if (door !== 1) return; door = 2;
  sound('door', 1, 1, X); FX.shake(5, 300); FX.light(500, X, F - 34, 260, '#c3d0ff', 2); FX.spray(X, F - 34, 22, 420, ['#5a4a6e', '#a98ab8', '#f0c465', '#ffffff'], { spread: .9, life: 900, up: 80, size: [2, 5] }); slow(.2, 320); close(1, 330, X - 20, F - 26);
  const R = Math.PI / 180; FX.draw(900, (age, cx, cy) => { const x = X + 4 + .75 * age - cx, y = F - 36 - .1 * age - cy, a = age * .9 * R, P = (u, v) => [x + u * Math.cos(a) - v * Math.sin(a), y + u * Math.sin(a) + v * Math.cos(a)]; PIC.pen.fan([P(-4, -33), P(4, -33), P(4, 33), P(-4, 33)], PIC.col('#5a4a6e')); PIC.pen.fan([P(-5, -33), P(-3, -33), P(-3, 33), P(-5, 33)], PIC.col('#a98ab8')); }, 12);
  after(200, () => { white = 1; sky = 1; }); if (hooks.door) hooks.door();
}

// --- the diver --------------------------------------------------------------------------------------------------------------------------
const newBoss = () => ({ x: 3950, y: 690, ox: 3950, oy: 690, vx: 0, vy: 0, face: -1, state: 'wait', anim: 'diver_idle', k: 0, t: 0, st: 0, hp: 30, max: 30, open: 0, rest: 600, half: 16, tall: 70, on: false, angry: false, flash: 0, pace: 1, same: 0, alive: true });
const arc = (x0, y0, x1, y1, top) => { const a = y0 - top, b = y1 - top, u = Math.sqrt(a) / (Math.sqrt(a) + Math.sqrt(b)), g = a / (u * u); return v => [x0 + (x1 - x0) * v, top + g * (v - u) ** 2]; };
function opening() {                                    // the last one comes out of the water
  scene = { t0: time }; p.vx = 0; p.face = 1; set(p, 'watch', 'idle'); boss = newBoss(); const b = boss; if (hooks.music) hooks.music('quiet'); sound('rumble', .8, 1, 3950); FX.shake(1.5, 800); for (let i = 0; i < 12; i++) after(60 * i, () => FX.spray(3950 + 16 * Math.sin(i * 2.1), 668, 3, 60, ['#a9c0f4', '#ffffff'], { aim: -Math.PI / 2, spread: 1, life: 400, up: 40, floor: 700, kind: 'dot' }));
  after(760, () => { FX.clip('spout', 3950, 668, 44, 1, .12); sound('splash', 1, .8, 3950); FX.shake(3, 260); set(b, 'rise', 'diver_leap'); b.path = arc(3950, 690, LEVEL.boss, F, 440); });
  after(1620, () => { b.x = LEVEL.boss; b.y = F; set(b, 'low', 'diver_low', 1); b.intro = true; sound('thud', 1, 1, b.x); FX.shake(7, 420); FX.clip('ring_cold', b.x, F, 46); FX.spray(b.x, F - 2, 26, 330, ['#8fa3e0', '#c3d0f6', '#4a5a94', '#6a4058'], { aim: -Math.PI / 2, spread: 1.5, life: 900, up: 120, size: [2, 5] }); });
  after(2050, () => { slow(.32, 1500); close(3, 1500, b.x - 78, F - 44); card = { t0: real, ms: 1500 }; }); after(2560, () => { scene = null; b.on = true; b.rest = 260; set(b, 'idle', 'diver_idle'); if (hooks.music) hooks.music('boss'); });
}
let card = null;
function hitBoss(n) {
  const b = boss; if (['fall', 'wait', 'rise'].includes(b.state)) return; if (b.state === 'kneel' || b.state === 'break') return; charge(1); const open = b.open > 0 || b.state === 'stuck'; n *= open ? 2 : 1; b.hp -= n; b.flash = 60; glare = 100; sound('clank', .9, open ? 1 : 1.25, b.x); FX.shake(open ? 4 : 2, 160); stop = open ? 60 : 30; const w = Math.sign(p.x - b.x) || 1;
  FX.spray(b.x + w * 14, F - 44 + (b.y - F), open ? 14 : 7, 320, ['#ffd48a', '#ffffff', '#ff6a7c'], { aim: w > 0 ? 0 : Math.PI, spread: 1.2, life: 420, up: 90, kind: 'spark' }); const c = COMBO[p.ground && p.hits || 1]; FX.cut(b.x, b.y - (p.ground ? c.chest : 46), p.ground ? c.cut : 90, open ? 300 : 170, open ? 5 : 3, 200, F);
  if (b.hp <= 0) { b.hp = 0; b.open = 0; b.y = F; set(b, 'break', 'diver_break'); shots = []; slow(.12, 500); close(2, 520, b.x, F - 44); sound('glass', .9, 1.2, b.x); sound('crash', .7, 1.2, b.x); FX.spray(b.x, b.y - 66, 26, 340, ['#ffd48a', '#ff9238', '#ffffff', '#bd8752'], { aim: -Math.PI / 2, spread: 1.7, life: 1100, up: 140, size: [2, 5] }); if (hooks.music) hooks.music('quiet'); return; }
  if (open && b.state === 'recoil') { b.x += -w * (n > 2 ? 7 : 4); set(b, 'recoil', 'diver_hurt'); }
  if (!b.angry && b.hp <= b.max / 2 && !['blow', 'sweep', 'crash', 'leap'].includes(b.state)) rage(b);
}
function rage(b) { b.angry = true; b.open = 0; b.pace = 1.22; set(b, 'low', 'diver_low'); b.roar = true; sound('steam', .8, 1, b.x); sound('heave', 1, .8, b.x); FX.light(500, b.x, F - 60, 150, '#ffb45e', 1.4); FX.shake(3, 300); for (let i = 0; i < 14; i++) FX.bit(b.x + (i % 7 - 3) * 6, F - 70, (i % 7 - 3) * 26, -70 - 12 * (i % 5), 900, '#b9bfe0', 4 + i % 4, 9999, -60, 'smoke', .3, i * 30); if (near(p.x, b.x, 70) && !safe()) { p.vx = Math.sign(p.x - b.x) * 260; } }
const DIVER = {
  wait() {}, rise(b) { run(b, false); const [x, y] = b.path(Math.min(1, b.st / 860)); b.x = x; b.y = y; },
  idle(b) { run(b); b.face = Math.sign(p.x - b.x) || b.face; if ((b.rest -= TICK) <= 0 && !['fallen', 'drown'].includes(p.state)) choose(b); },
  tread(b) { run(b, true, false, b.pace); const d = p.x - b.x; b.face = Math.sign(d) || b.face; b.x += b.face * 84 * b.pace * TICK / 1000; if (b.k % 2 === 1 && b.t < TICK * b.pace) { sound('tread', .7, 1 + .05 * (b.k % 4), b.x); FX.shake(1.4, 90); FX.puff(b.x + b.face * 18, F, b.face, 1); } if (Math.abs(d) < 84 || b.st > 1100) choose(b); },
  raise(b) { if (b.k < 3) b.face = Math.sign(p.x - b.x) || b.face; tellAt(b, 4); if (run(b, false, false, b.pace) === 'end') { b.hitOnce = false; set(b, 'blow', 'diver_blow'); sound('heave', 1, 1, b.x); const x = b.x + b.face * frame(b).q[0]; after(20, () => { sound('crash', .55, 1.3, x); FX.shake(4, 220); FX.spray(x, F - 3, 12, 300, ['#8fa3e0', '#c3d0f6', '#ffd48a', '#4a5a94'], { aim: -Math.PI / 2, spread: 1.2, life: 700, up: 100 }); FX.puff(x, F, 1, 1.5); FX.puff(x, F, -1, 1.5); }); } },
  blow(b) { blow(b, 100, 'diver_blow_end'); }, side(b) { if (b.k < 3) b.face = Math.sign(p.x - b.x) || b.face; tellAt(b, 4); if (run(b, false, false, b.pace * .95) === 'end') { b.hitOnce = false; set(b, 'sweep', 'diver_sweep'); sound('heave', 1, 1.15, b.x); } }, sweep(b) { blow(b, 36, 'diver_sweep_end'); },
  tail(b) { if (run(b, false, false, b.pace) === 'end') { set(b, 'idle', 'diver_idle'); b.rest = b.angry ? 260 + luck() * 240 : 480 + luck() * 380; } else if (b.angry && b.k === 1 && b.combo > 0 && Math.abs(p.x - b.x) < 130) { b.combo--; b.face = Math.sign(p.x - b.x) || b.face; set(b, b.anim === 'diver_blow_end' ? 'side' : 'raise', b.anim === 'diver_blow_end' ? 'diver_side' : 'diver_raise', 1); } },
  low(b) { const e = run(b, false); if (e === 'end') { if (b.intro) { b.intro = false; set(b, 'tail', 'diver_up'); b.combo = 0; } else if (b.roar) { b.roar = false; set(b, 'tail', 'diver_up'); b.combo = 0; } else { set(b, 'leap', 'diver_leap'); const tip = A.diver_crash[0].q[0]; b.reach = tip; b.sx = b.x; b.T = 880 / b.pace; b.goal = clamp(p.x - b.face * tip * .8, 3480, 3950); b.path = arc(b.x, F, b.goal, F, 296); sound('heave', 1, .8, b.x); FX.shake(3, 200); FX.spray(b.x, F - 2, 16, 240, ['#8fa3e0', '#c3d0f6', '#4a5a94'], { aim: -Math.PI / 2, spread: 1.5, life: 600, up: 60 }); } } },
  leap(b) {
    const u = Math.min(1, b.st / b.T); b.k = u < .5 ? 0 : u < .82 ? 1 : 2; if (u < .55) { const g = clamp(p.x + p.vx * .12 - b.face * b.reach * .8, 3480, 3950); b.goal += (g - b.goal) * .06; } const [, y] = b.path(u); b.x = b.sx + (b.goal - b.sx) * u; b.y = y;
    if (u >= 1) { b.x = b.goal; b.y = F; b.hitOnce = false; set(b, 'crash', 'diver_crash'); const x = b.x + b.face * frame(b).q[0]; b.hitX = x; crash = time; FX.clip('ring', x, F, 46, 1, 1); sound('crash', 1, 1, x); FX.shake(8, 480); FX.light(320, x, F - 10, 280, '#ffb45e', 1.8); FX.clip('spout_s', x - 34, SEA + 4, 44, 1, .12); FX.clip('spout_s', x + 40, SEA + 4, 44, 1, .12); FX.spray(x, F - 4, 34, 460, ['#b98a5c', '#7a4f4a', '#ffd48a', '#8fa3e0'], { aim: -Math.PI / 2, spread: 1.2, life: 1300, up: 160, size: [2, 6] }); slow(.35, 150); }
  },
  crash(b) { if (frame(b).on && !b.hitOnce && p.y > F - 46 && (near(p.x, b.hitX, 58) || near(p.x, b.x, 26))) { b.hitOnce = true; if (!safe()) hurt(b.hitX); else b.hitOnce = false; } if (run(b, false) === 'end') set(b, 'stuck', 'diver_stuck'); },
  stuck(b) { run(b); if (b.st > (b.angry ? 900 : 1250)) { set(b, 'tail', 'diver_free'); b.combo = 0; } },
  recoil(b) { b.open -= TICK; if (run(b, false) === 'end') play(b, 'diver_recoil', 2); if (b.st < 120) b.x -= b.face * 90 * TICK / 1000; if (b.open <= 0) { if (!b.angry && b.hp <= b.max / 2) return rage(b); set(b, 'tail', 'diver_back'); b.combo = 0; } },
  break(b) { if (run(b, false) === 'end') set(b, 'kneel', 'diver_kneel'); }, kneel(b) { run(b); if (b.st % 700 < TICK) { sound('flicker', .4, 1, b.x); } },
  fall(b) { const k = b.k, e = run(b, false); if (b.k !== k && frame(b).thud) { sound('thud', 1, .85, b.x); FX.shake(5, 300); FX.spray(b.x + b.face * 20, F - 2, 18, 200, ['#8fa3e0', '#c3d0f6', '#4a5a94'], { aim: -Math.PI / 2, spread: 1.5, life: 700, up: 60 }); } if (b.k > 10 && b.k < 14) b.x += b.face * 60 * TICK / 1000; },
};
function tellAt(b, k) { if (b.k === k && !b.told) { b.told = true; sound('tell', .7, .8, b.x); FX.draw(170, (age, cx, cy) => { const f = frame(b), q = f.q || [b.state === 'side' ? -46 : -20, b.state === 'side' ? -30 : -96], x = Math.round(b.x + b.face * 2) - cx, y = Math.round(b.y) - 62 - cy, r = age < 90 ? 15 : 8; FX.star(x, y, r, PIC.col('#ff8a32'), 3, 4); FX.star(x, y, r * .6, PIC.col('#ffffff'), 3, 4); }, 67); } }
function blow(b, high, tail) {
  const f = frame(b); if (f.on && !b.hitOnce) { const d = (p.x - b.x) * b.face; if (d > -16 && d < f.q[0] + 14 && p.y > b.y - high) { b.hitOnce = true; const r = meet(b.x, true); if (r === 'parry') { b.told = false; b.open = b.angry ? 1000 : 1250; set(b, 'recoil', 'diver_recoil'); return; } if (r === 'dodge') b.hitOnce = false; } }
  if (run(b, false) === 'end') { b.told = false; set(b, 'tail', tail); }
}
function choose(b) {
  const d = Math.abs(p.x - b.x); b.told = false; b.combo = b.angry ? 1 + (luck() < .35 ? 1 : 0) : 0; let m = d > 210 ? (luck() < .6 || b.state === 'tread' ? 'leap' : 'tread') : d > 96 ? (b.state === 'tread' ? pick(['leap', 'tread', 'raise']) : luck() < .22 ? 'leap' : 'tread') : pick(['raise', 'side', 'raise', 'side', 'leap']);
  if (m === b.lastMove && m !== 'tread') { if (++b.same > 1) { m = m === 'raise' ? 'side' : 'raise'; b.same = 0; } } else b.same = 0; if (m !== 'tread') b.lastMove = m; if (m === 'leap') set(b, 'low', 'diver_low'); else if (m === 'tread') set(b, 'tread', 'diver_tread'); else set(b, m, m === 'raise' ? 'diver_raise' : 'diver_side');
}
/** She steps back, and the moon comes down. */
function ending(b) {
  use('hit'); scene = { t0: time, end: true }; let side = Math.sign(p.x - b.x) || -1; if (b.x + side * 122 < LEVEL.arena[0] + 6 || b.x + side * 122 > LEVEL.arena[1] - 6) side = -side; p.goal = b.x + side * 122; b.face = side; b.x = b.x; p.face = Math.sign(p.goal - p.x) || -side; p.clean = 1e9; p.blink = 0; p.from = { x: p.x, y: p.y }; set(p, 'finale', 'dash'); p.y = F; p.ground = true; sound('whoosh', .8, 1.1, p.x); after(170, () => { p.face = -side; });
}
function finish() {
  const b = boss; if (done) return; done = true; over = 0; slow(.13, 900); close(3, 900, b.x, F - 34); sound('crash', 1, 1.25, b.x); sound('glass', .9, 1.2, b.x); FX.shake(9, 520); FX.light(420, b.x, F - 40, 330, '#ffe0c0', 2.2); FX.cut(b.x, F - 50, 24 * -p.face, 420, 7, 300, F); FX.spray(b.x, F - 66, 30, 380, ['#ffd48a', '#ff9238', '#ffffff', '#bd8752'], { aim: -Math.PI / 2, spread: 1.7, life: 1200, up: 140, size: [2, 5] }); set(b, 'fall', 'diver_fall'); b.on = false; if (hooks.music) hooks.music('end');
  const missed = foes.filter(f => f.alive).length; stats.missed = missed; stats.time = clock; stats.total = clock + missed * PENALTY; if (hooks.finish) hooks.finish(stats.total, stats);
}

// --- one step ------------------------------------------------------------------------------------------------------------------------------
function aim(cut = false) {
  const W = PIC.W || 640, H = PIC.H || 360, home = Math.round(F - H * .735); cam.home = home; let look = 42 * p.face + p.vx * .16, dy = 0, tx, ty = home + (p.y - F) * .9; if (p.state === 'swing' || p.state === 'throwup') { tx = p.ring.x + 60 * p.face - W / 2; ty = home + (p.ring.y + 96 - F) * .9; } else tx = p.x + look - W / 2;
  if (mode === 'title') { tx = 0; } if (scene && !scene.end) { tx = 3700 - W / 2; } else if (boss && (boss.on || done || scene)) { const m = (p.x * 1.2 + boss.x) / 2.2, w = clamp(m, 3400 + W / 2, 4020 - W / 2); tx = (W > 600 ? 3710 : w) - W / 2; } if (glass && p.y < F - 6 && p.x < 1960) ty += 30;
  tx = clamp(tx, 0, DATA.size[0] - W); ty = clamp(ty, 0, DATA.size[1] - H); if (cut) { cam.x = cam.X = cam.ox = tx; cam.y = cam.Y = cam.oy = ty; return; } const k = 1 - Math.exp(-TICK / (scene ? 420 : 190)), j = 1 - Math.exp(-TICK / 150); cam.X += (tx - cam.X) * k; cam.Y += (ty - cam.Y) * j; cam.x += (cam.X - cam.x) * k * 2; cam.y += (cam.Y - cam.y) * j * 2;
}
function tick() {
  for (const k in since) if (since[k] !== undefined) since[k] += TICK; if (pressed('again') && mode !== 'title') { use('again'); return reset(); } if (stop > 0) { stop -= TICK; return; }
  time += TICK; FX.now = time; cam.ox = cam.x; cam.oy = cam.y; for (const b of [p, ...foes, ...drones, ...(boss ? [boss] : [])]) { b.ox = b.x; b.oy = b.y; b.st += TICK; }
  if (timers.length) { const due = timers.filter(t => t.at <= time); if (due.length) { timers = timers.filter(t => t.at > time); due.forEach(t => t.f()); } }
  if (mode === 'play' && p.x > LEVEL.start + .01) started = true; if (started && !done && !scene) clock += TICK; if (done) over += TICK;
  for (const k of ['blink', 'guard', 'rest', 'cool', 'clean', 'ringRest', 'lit', 'deny']) if (p[k] > 0) p[k] -= TICK; if (glare > 0) glare -= TICK; if (bolt > 0) bolt -= TICK;
  if (boss && boss.state === 'kneel' && boss.st > 200 && !scene && pressed('hit') && p.ground && !['fallen', 'hurt', 'drown'].includes(p.state)) ending(boss);
  HER[p.state](); if (p.rope && !['cast', 'throwup', 'swing'].includes(p.state)) p.rope = null; for (const f of foes) FOE[f.state](f); flyers(); bullets(); if (boss) { DIVER[boss.state](boss); if (boss.flash > 0) boss.flash -= TICK; if (boss.on) boss.x = clamp(boss.x, 3460, 3966); }
  p.x = clamp(p.x, boss && boss.on ? LEVEL.arena[0] : 14, LEVEL.end); if (p.state !== 'drown' && p.y > SEA + 22) { FX.clip('spout_s', p.x, SEA + 4, 44, 1, .12); sound('splash', .9, 1, p.x); p.hp--; p.rope = null; hurtFlash = 1; p.vx = p.vy = 0; if (p.hp <= 0) { set(p, 'drown', 'fall'); stats.falls++; mode = 'down'; downAt = real; if (hooks.fall) hooks.fall(); } else set(p, 'drown', 'fall'); }
  if (p.ground && mode === 'play' && !['hurt', 'dash'].includes(p.state)) { const s = floorAt(p.x, p.y); if (s && s.name !== 'glass' && p.x > s.x + 14 && p.x < s.x + s.w - 40 && !roomAt(p.x)) p.safe = { x: p.x, y: p.y }; }
  if (mode === 'play' && p.ground) for (let i = LEVEL.checks.length - 1; i > check; i--) { const c = LEVEL.checks[i]; if (p.x >= c.from && (i === 1 || p.y > F - 2) && (!c.inside || inRoom(p)) && (i < 3 || door === 2)) { reachCheck(i); if (i === 4) opening(); break; } }
  if (cleared === 0 && glass && !foes.some(f => f.g === 2 && f.alive) && inRoom(p)) { cleared = time; const was = lamps.every(v => v); after(was ? 520 : 200, () => { if (was) { flick = time; sound('lamp', .7, 1, 2360); } door = 1; sound('lock', .7, 1, 2600); }); if (was) after(760, () => { lamps = [0, 0, 0, 0]; }); }
  if (sky && rain > 0) rain = Math.max(0, rain - TICK / 700); FX.tidy(); aim(); if (words.length) words = words.filter(w => time < w.t0 + w.ms + 200);
  const isDark = lamps.every(v => v) && inRoom(p) && !(flick && time - flick < 1e4), f = flick ? time - flick : 1e9, on = f < 230 ? [.9, .3, 1.1, .5][Math.floor(f / 58)] : 1; const g = isDark ? .24 : on, m = isDark ? .74 : f < 230 ? .7 * (1 - on) : 0; gain = f < 230 ? g : toward(gain, g, TICK / 260); dim = f < 230 ? m : toward(dim, m, TICK / 260);
}
let flick = 0;
/** ms of real time go by; slow motion makes fewer steps of them. */
function advance(ms) {
  real += ms; if (slowLeft > 0) { slowLeft -= ms; rate += (slowRate - rate) * (1 - Math.exp(-ms / 22)); } else rate += (1 - rate) * (1 - Math.exp(-ms / 70)); if (zoom && (zoom.left -= ms) <= 0) zoom = null; if (card && real > card.t0 + card.ms) card = null; hurtFlash = Math.max(0, hurtFlash - ms / 420); white = Math.max(0, white - ms / 420); black = Math.max(0, black - ms / 700);
  if (mode === 'back') return; left += ms * rate; let n = 0; while (left >= TICK && n++ < 20) { tick(); left -= TICK; } if (left > TICK) left = 0;
  if (mode === 'down' && real - downAt > (p.state === 'drown' ? 700 : 1250)) { mode = 'back'; downAt = real; if (hooks.back) hooks.back(); }
}
return { TICK, F, SEA, A, MOON, MOONS, clamp, near, held, since, press, release, pressed, use, hooks, sound, tick, advance, reset, begin, again, tape, cam, stats, solids, frame, dir, below, inside, floorAt, inRoom, headOf, LEVEL,
  get p() { return p; }, get foes() { return foes; }, get drones() { return drones; }, get shots() { return shots; }, get boss() { return boss; }, get lamps() { return lamps; }, get door() { return door; }, get glass() { return glass; }, get sky() { return sky; }, get rain() { return rain; }, get time() { return time; }, get clock() { return clock; }, get done() { return done; }, get over() { return over; }, get mode() { return mode; }, set mode(v) { mode = v; }, get check() { return check; }, set check(v) { check = v; },
  get rate() { return rate; }, get zoom() { return zoom; }, get real() { return real; }, get left() { return left; }, get gain() { return gain; }, get dim() { return dim; }, get glare() { return glare; }, get hurtFlash() { return hurtFlash; }, get white() { return white; }, get black() { return black; }, get words() { return words; }, get card() { return card; }, get bolt() { return bolt; }, get cleared() { return cleared; }, get scene() { return scene; }, get stop() { return stop; }, get luck() { return luck; }, set luck(f) { luck = f; }, get downAt() { return downAt; }, get slowLeft() { return slowLeft; } };
})();
