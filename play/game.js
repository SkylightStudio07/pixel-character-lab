// Umbrella Courier, a small night stage. All drawings come from data.js (made by export.py); this file moves them.
'use strict';
(() => {
const W = 320, H = 180, TICK = 10;                     // one step of the game is 10 ms, like one step of the hair in the tools
const RUN = 122, WALK = 30, ACCEL = 1100, BRAKE = 1300, AIR = 700;
const JUMP = 264, UP = 640, DOWN = 820, FALL = 330;    // jump speed, gravity going up, gravity going down, fastest fall
const COYOTE = 90, BUFFER = 130;                       // ms a jump still counts after an edge, and before landing
const A = DATA.anim, clamp = (v, a, b) => Math.max(a, Math.min(b, v)), near = (a, b, d) => Math.abs(a - b) <= d;
const toward = (v, to, by) => v < to ? Math.min(to, v + by) : Math.max(to, v - by);

// --- text -------------------------------------------------------------------------------------------------------
const KO = (new URLSearchParams(location.search).get('lang') || navigator.language || 'en').startsWith('ko');
const TEXT = KO ? {
  title: '우산 배달부', keys: [['← →', '이동'], ['V', '길게 눌러 걷기'], ['Z', '점프 · 공중에서 길게 눌러 우산 펴기'], ['X', '공격 · 공중에서 드론 밟기'], ['C', '우산으로 막기'], ['Shift', '대시'], ['↓', '앉기 · 편지 넣기'], ['M', '소리'], ['R', '다시 시작']],
  hello: '부두 끝 우체통에 편지를 배달하세요', done: s => `편지 배달 완료!\n${s}초`, pad: { left: '←', right: '→', down: '↓', guard: '막기', dash: '대시', hit: '공격', jump: '점프' },
} : {
  title: 'Umbrella Courier', keys: [['← →', 'Move'], ['V', 'Hold to walk'], ['Z', 'Jump · hold in midair to open the umbrella'], ['X', 'Attack · bounce off drones in midair'], ['C', 'Block'], ['Shift', 'Dash'], ['↓', 'Sit · deliver the letter'], ['M', 'Sound'], ['R', 'Restart']],
  hello: 'Deliver the letter to the mailbox at the end of the pier', done: s => `Letter delivered!\n${s} s`, pad: { left: '←', right: '→', down: '↓', guard: 'Block', dash: 'Dash', hit: 'Attack', jump: 'Jump' },
};

// --- input ------------------------------------------------------------------------------------------------------
const CODES = { ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right', KeyD: 'right', ArrowDown: 'down', KeyS: 'down', KeyZ: 'jump', Space: 'jump', ArrowUp: 'jump', KeyW: 'jump', KeyX: 'hit', KeyJ: 'hit', KeyC: 'guard', KeyK: 'guard', ShiftLeft: 'dash', ShiftRight: 'dash', KeyL: 'dash', KeyV: 'walk', KeyR: 'again' };
const held = {}, since = {};                           // held[action], and ms since it was pressed
const press = k => { if (!held[k]) { held[k] = true; since[k] = 0; } }, release = k => { held[k] = false; };
const pressed = (k, within = BUFFER) => since[k] !== undefined && since[k] <= within, use = k => { since[k] = undefined; };

// --- world ------------------------------------------------------------------------------------------------------
const crates = LEVEL.crates.map(([x, n, w, tone]) => ({ x, y: FLOOR - 24 * (n + 1), w, h: 24, tone }));
const solids = [...LEVEL.ground.map(([a, b]) => ({ x: a, y: FLOOR, w: b - a, h: 80 })), ...crates];
const HALF = 5, TALL = 30;                             // her body for collisions
const inside = (x, y) => solids.find(s => x + HALF > s.x && x - HALF < s.x + s.w && y > s.y && y - TALL < s.y + s.h);
const floorAt = (x, y, half = HALF) => solids.find(s => x + half > s.x && x - half < s.x + s.w && Math.abs(y - s.y) < 1);

let p, drones, shots, bits, cam, time, clock, shake, stop, done, safe, note;

function reset() {
  p = { x: LEVEL.start, y: FLOOR, vx: 0, vy: 0, face: 1, state: 'idle', anim: 'idle', k: 0, t: 0, ground: true, off: 0, coyote: 0, dashed: false, hits: 0, queue: false, struck: null, ring: null, wait: 0, blink: 0, cool: 0, first: true };
  drones = LEVEL.drones.map((d, i) => ({ ...d, home: d.y, ph: i, st: 'fly', t: 0, gun: 900 })); shots = []; bits = [];
  cam = { x: 0, y: 0, ahead: 30 }; time = 0; clock = 0; shake = 0; stop = 0; done = false; safe = LEVEL.start; tell(TEXT.hello, 3200); if (hooks.reset) hooks.reset();
}
function tell(s, ms) { const e = document.getElementById('note'); e.textContent = s; e.classList.add('on'); note = ms; }
const bit = (name, x, y, more = {}) => bits.push({ name, x, y, k: 0, t: 0, face: 1, ...more });
const dust = (x, face, big = true) => bit(big ? 'puff' : 'puff_s', x, p.y, { face });
const hooks = {};                                      // hooks.sound(name) is called for everything that can be heard; board.js uses finish, reset and paused
const sound = (n, v) => hooks.sound && hooks.sound(n, v);

// --- drawings ---------------------------------------------------------------------------------------------------
const play = (anim, k = 0) => { p.anim = anim; p.k = k; p.t = 0; };
const frame = () => A[p.anim][p.k];
/** Next drawing when its time is up. Returns 'end' after the last one; root: she moves as far as the drawing says. */
function run(loop = true, root = false) {
  p.t += TICK; const f = frame(); if (p.t < f.ms) return '';
  p.t = 0; const last = p.k === A[p.anim].length - 1; if (last && !loop) { p.t = f.ms; return 'end'; }
  p.k = last ? 0 : p.k + 1; if (root && !last) step((frame().dx - f.dx) * p.face, 0); return 'next';
}
const set = (state, anim = state, k = 0) => { p.state = state; play(anim, k); };

/** Move and stop at walls, floors and ceilings. */
function step(dx, dy) {
  let wall = false, floor = false;
  if (dx) { const s = (p.x += dx, inside(p.x, p.y)); if (s) { p.x = dx > 0 ? s.x - HALF : s.x + s.w + HALF; wall = true; } p.x = clamp(p.x, 8, LEVEL.width - 8); }
  if (dy) { const s = (p.y += dy, inside(p.x, p.y)); if (s) { if (dy > 0) { p.y = s.y; floor = true; } else { p.y = s.y + s.h + TALL; p.vy = 0; } } }
  return { wall, floor };
}

// --- what she does ----------------------------------------------------------------------------------------------
const dir = () => (held.right ? 1 : 0) - (held.left ? 1 : 0);
const hand = () => ({ x: p.x + p.face * 9, y: p.y - 38 });
const rings = LEVEL.lamps.map(x => ({ x, y: FLOOR + 1 - 80 }));
const reach = d => rings.find(r => (r !== p.ring || p.cool <= 0) && Math.hypot(r.x - hand().x, r.y - hand().y) < d);

function jump() { use('jump'); p.vy = -JUMP; p.ground = false; p.coyote = 0; set('air', 'rise'); dust(p.x - 3 * p.face, p.face); sound('jump'); }
function hook(r) {
  use('jump'); p.ring = r; p.first = true; const behind = clamp(p.face * (r.x - p.x) * 1.3, -44, 47); p.phase = Math.acos(behind / 47); p.from = { x: p.x, y: p.y, t: 0 };
  p.dashed = false; set('swing', 'swing_f'); bit('glint', r.x, r.y - 1); sound('hook');
}
function dash() { use('dash'); p.dashed = !p.ground; const d = dir(); if (d) p.face = d; p.vy = 0; p.vx = p.face * 400; set('dash'); if (p.ground) dust(p.x - 6 * p.face, p.face); sound('dash'); }
function strike(n) { use('hit'); const d = dir(); if (d && n === 1) p.face = d; p.hits = n; p.queue = false; p.struck = new Set(); p.vx = 0; set('attack', 'attack' + n); }
function hurt(from) {
  if (p.blink > 0 || p.state === 'gone') return;
  p.face = Math.sign(from - p.x) || p.face; p.vx = -p.face * 120; p.vy = -110; p.ground = false; p.blink = 1100; set('hurt'); shake = 200; sound('hurt');
}
function fallIn() { bit('splash', p.x, FLOOR + 10); sound('splash'); set('gone', 'fall'); p.wait = 650; p.vx = p.vy = 0; }

/** Things every calm state allows. Returns true if something started. */
function act() {
  if (pressed('jump') && p.ground) { jump(); return true; }
  if (pressed('dash') && !p.dashed && p.cool <= 0) { dash(); p.cool = 260; return true; }
  if (p.ground && pressed('hit')) { strike(1); return true; }
  if (p.ground && held.guard) { p.vx = 0; const d = dir(); if (d) p.face = d; set('guard_up'); sound('open'); return true; }
  if (p.ground && pressed('down')) {
    use('down'); p.vx = 0;
    if (!done && near(p.x, LEVEL.mailbox - 14, 18)) { p.x = LEVEL.mailbox - 17; p.face = 1; set('deliver'); return true; }
    if (near(p.x, LEVEL.bench, 18)) { p.x = LEVEL.bench + 6; p.face = 1; set('bench_sit'); sound('open'); return true; }
    set('sit'); return true;
  }
  return false;
}
function drive(max, accel, brake) { const d = dir(); p.vx = d ? toward(p.vx, d * max, (Math.sign(p.vx) !== d && p.vx ? brake : Math.abs(p.vx) > max ? 260 : accel) * TICK / 1000) : toward(p.vx, 0, brake * TICK / 1000); return d; }
function gravity(up = UP, down = DOWN, most = FALL) { p.vy = Math.min(most, p.vy + (p.vy < 0 ? up : down) * TICK / 1000); }
function fly() { const r = step(p.vx * TICK / 1000, p.vy * TICK / 1000); if (r.wall) p.vx = 0; return r.floor; }
function walkOff() { if (floorAt(p.x, p.y)) return false; p.ground = false; p.coyote = COYOTE; p.vy = 0; set('air', 'fall'); return true; }
function touch(soft) { p.ground = true; p.vy = 0; p.dashed = false; p.ring = null; if (dir() && !soft) { set('ground', 'run', 2); } else { p.vx *= .4; set('land', soft ? 'touch' : 'land'); } dust(p.x + 6, -1, !soft); dust(p.x - 6, 1, !soft); sound(soft ? 'step' : 'land'); }

const STATES = {
  idle() { if (act()) return; run(); if (dir()) return set('ground', 'start'); p.vx = 0; walkOff(); },
  ground() {
    if (act()) return; const slow = held.walk, d = dir();
    if (d && d !== p.face) { if (Math.abs(p.vx) > 70) { set('turn', 'stop'); dust(p.x + 8 * p.face, -p.face); sound('skid'); return; } p.face = d; play('start'); }
    drive(slow ? WALK : RUN, ACCEL, BRAKE); const r = step(p.vx * TICK / 1000, 0); if (r.wall) p.vx = 0;
    if (!d) { if (p.anim === 'walk' || Math.abs(p.vx) < 60) { p.vx = 0; set('idle'); } else { set('skid', 'stop'); dust(p.x + 8 * p.face, -p.face, false); } return; }
    if (slow && p.anim !== 'walk') play('walk'); if (!slow && p.anim === 'walk') play('start');
    const e = run(p.anim !== 'start'); if (e === 'end') play('run', 3);
    if (e === 'next' && p.anim === 'run' && p.k % 4 === 0) { dust(p.x - 8 * p.face, p.face, false); sound('step', .7); } if (e === 'next' && p.anim === 'walk' && p.k % 4 === 0) sound(p.k ? 'step' : 'cane', .5);
    walkOff();
  },
  turn() { p.vx = toward(p.vx, 0, 2200 * TICK / 1000); step(p.vx * TICK / 1000, 0); if (pressed('jump') || pressed('dash')) { p.face = dir() || p.face; if (act()) return; } if ((p.wait += TICK) >= 70) { p.wait = 0; p.face = dir() || p.face; p.vx = 0; set(dir() ? 'ground' : 'idle', dir() ? 'start' : 'idle'); } walkOff(); },
  skid() { if (act()) return; p.vx = toward(p.vx, 0, 900 * TICK / 1000); step(p.vx * TICK / 1000, 0); if (dir()) { if (dir() !== p.face) p.face = dir(); return set('ground', 'start'); } if (run(false) === 'end') set('idle'); walkOff(); },
  land() { if (act()) return; if (dir() && (p.k || p.t > 30)) { p.face = dir(); return set('ground', 'start'); } p.vx = toward(p.vx, 0, 700 * TICK / 1000); step(p.vx * TICK / 1000, 0); if (run(false) === 'end') set('idle'); walkOff(); },

  air() {
    const d = drive(RUN, AIR, d0() ? AIR : 420); if (d && p.anim !== 'bounce' && p.anim !== 'release') p.face = d; gravity();
    if (!held.jump && p.vy < -110 && p.anim === 'rise') p.vy += 1500 * TICK / 1000;                               // a short press is a short jump
    if (p.coyote > 0) { p.coyote -= TICK; if (pressed('jump')) return jump(); }
    if (held.jump && reach(24)) return hook(reach(24));                                                              // holding the key is enough close to a ring
    if (pressed('jump')) { const r = reach(36); if (r) return hook(r); if (since.jump <= 20) { use('jump'); set('open'); sound('open'); return; } }
    if (pressed('dash') && !p.dashed && p.cool <= 0) { dash(); p.cool = 260; return; }
    if (pressed('hit')) { use('hit'); set('drop'); p.vy = -40; return; }
    if (p.anim === 'bounce' || p.anim === 'release') { if (run(false) === 'end') play(p.vy < 0 ? 'apex' : 'fall'); }
    else if (p.vy < -60) { p.anim = 'rise'; p.k = clamp(Math.floor((1 + p.vy / JUMP) * 4), 0, 3); }
    else if (p.vy < 50) play('apex');
    else if (p.anim !== 'fall') play('fall'); else if (run(false) === 'end') play('fall', 6);
    if (fly()) touch();
  },
  open() { STATES.glide(); },
  glide() {
    drive(104, 420, 160); const d = dir(); if (d) p.face = d; if (p.vy < 0) gravity(1500); else p.vy = toward(p.vy, 38, 2600 * TICK / 1000);
    const r = reach(30); if (r && held.jump) return hook(r);
    if (pressed('hit')) { use('hit'); set('drop'); p.vy = -40; return; }
    if (pressed('dash') && !p.dashed && p.cool <= 0) { dash(); p.cool = 260; return; }
    if (!held.jump && p.state === 'glide') { set('close'); sound('close'); return; }
    if (p.state === 'open') { if (run(false) === 'end') set('glide'); } else run();
    if (fly()) touch(true);
  },
  close() { drive(RUN, AIR, 420); gravity(); if (pressed('jump')) { const r = reach(36); if (r) return hook(r); } if (run(false) === 'end') { set('air', 'fall'); } if (fly()) touch(); },
  drop() {
    drive(RUN, AIR, 300); if (p.k > 0) p.vy = 340; else gravity(300, 300); if (run(false) === 'end') play('drop', 3);
    if (pressed('jump') && p.k > 0) { const r = reach(36); if (r) return hook(r); use('jump'); set('open'); sound('open'); return; }
    const tip = p.y + 13, d = drones.find(o => o.st === 'fly' && o.x > p.x - 14 - (p.face < 0 ? 12 : 0) && o.x < p.x + 14 + (p.face > 0 ? 12 : 0) && o.y > p.y - 12 && o.y < tip + 9);
    if (d) { kill(d, true); p.y = Math.min(p.y, d.y - 19); set('bounce'); p.power = 272; stop = 40; shake = 120; bit('knock_flat', d.x, d.y - 6); sound('pogo'); return; }
    const r = step(p.vx * TICK / 1000, p.vy * TICK / 1000); if (r.wall) p.vx = 0;
    const s = solids.find(s => p.x + HALF + 6 > s.x && p.x - HALF - 6 < s.x + s.w && tip >= s.y && p.y <= s.y + 1);
    if (s) { p.y = s.y - 13; if (held.hit) { set('bounce'); p.power = 215; bit('knock_flat', p.x + 13 * p.face, s.y - 1); sound('pogo', .6); } else { p.vy = 60; set('air', 'fall'); } }
  },
  bounce() { const e = run(false); if (p.k >= 2 || e === 'end') { p.vy = -p.power; p.dashed = false; p.state = 'air'; } },
  dash() {
    const e = run(false); p.vx = p.face * (p.k < 3 ? 400 : p.k < 4 ? 300 : 170); p.vy = 0; const r = step(p.vx * TICK / 1000, 0);
    if (p.ground && !floorAt(p.x, p.y)) p.ground = false;
    if (pressed('jump') && p.k > 1 && (p.ground || floorAt(p.x, p.y))) return jump();
    if (pressed('jump')) { const q = reach(36); if (q) return hook(q); }
    if (pressed('hit') && p.k > 1) { if (p.ground) return strike(1); use('hit'); set('drop'); p.vy = 0; return; }
    if (e === 'end' || r.wall) { p.vx = p.face * (r.wall ? 0 : RUN); if (p.ground) { if (dir() === p.face) set('ground', 'run'); else { set('skid', 'stop'); dust(p.x + 8 * p.face, -p.face); } } else set('air', 'fall'); }
  },
  swing() {
    const T = 520; p.from.t += TICK; const hold = p.first && p.phase < .5 ? .6 : 1; p.phase += Math.PI / T * TICK * hold; if (p.phase >= 2 * Math.PI) { p.phase -= 2 * Math.PI; } if (p.phase > Math.PI) p.first = false;
    const back = p.phase >= Math.PI, u = (back ? p.phase - Math.PI : p.phase) / Math.PI; const old = p.anim; p.anim = back ? 'swing_b' : 'swing_f'; p.k = clamp(Math.round(u * 16), 0, 16); if (old !== p.anim) sound('sway', .5);
    const [fx, fy] = frame().feet, r = p.ring, e = Math.min(1, p.from.t / 60); p.x = p.from.x + (r.x + p.face * fx - p.from.x) * e; p.y = p.from.y + (r.y - 1 - fy - p.from.y) * e; p.off = 1 - e;
    if (p.from.t > 90 && (pressed('jump') || pressed('down') || pressed('hit') || pressed('dash'))) {
      ['jump', 'down', 'hit', 'dash'].forEach(use); const a = 47 * Math.cos(p.phase) * Math.PI / 180, v = 45 * 47 * Math.PI / 180 * (Math.PI / T * 1000) * Math.sin(p.phase), go = v > 60;     // forward along the arc
      p.vx = p.face * (v * Math.cos(a) + (go ? 50 : 0)); p.vy = go ? Math.min(-120, -v * Math.sin(-a) - 150) : -90; p.cool = 420; p.ground = false; p.coyote = 0; set('air', 'release'); bit('glint', r.x, r.y - 1); sound('release');
    }
  },

  guard_up() { if (run(false) === 'end') set('guard'); STATES.shield(); },
  guard() { run(); if (dir()) p.face = dir(); if (!held.guard) { set('guard_down'); sound('close'); } else if (pressed('jump')) jump(); STATES.shield(); },
  shield() { p.vx = 0; walkOff(); },
  parry() { const e = run(false, true); if (e === 'next' && p.k === 4) { shots.push({ x: p.x + p.face * 34, y: p.y - 20, v: p.face * 330, mine: true }); shake = 90; sound('throw'); } if (e === 'end') set(held.guard ? 'guard' : 'guard_down'); },
  guard_down() { if (!held.guard && act()) return; if (dir()) return set('ground', 'start'); if (run(false) === 'end') set('idle'); },

  attack() {
    const e = run(false, true), f = frame(), all = A[p.anim], first = all.findIndex(q => q.on); if (p.k > first && pressed('hit')) { use('hit'); p.queue = true; }
    if (e === 'next' && p.k === first) { sound('slash' + p.hits); if (p.hits === 3) { dust(p.x + 20 * p.face, -p.face); dust(p.x - 16 * p.face, p.face); } }
    if (f.on) for (const o of drones) if (o.st === 'fly' && !p.struck.has(o) && Math.hypot(o.x - p.x - 6 * p.face, o.y - p.y + 18) < [0, 52, 54, 62][p.hits]) { p.struck.add(o); kill(o); stop = p.hits === 3 ? 90 : 60; shake = p.hits === 3 ? 220 : 130; bit('knock', o.x, o.y); }
    if (p.k > first + 1) { if (pressed('jump')) return jump(); if (pressed('dash')) return dash(); }
    if (p.queue && p.hits < 3 && p.k > first + 2) return strike(p.hits + 1);
    if (e === 'end') set('recover', 'recover' + p.hits); if (!floorAt(p.x, p.y)) { p.ground = false; if (p.k > first + 2) set('air', 'fall'); }
  },
  recover() { if (pressed('hit') && p.hits < 3) return strike(p.hits + 1); if (act()) return; if (dir()) { p.face = dir(); return set('ground', 'start'); } if (run(false, true) === 'end') set('idle'); walkOff(); },
  hurt() { gravity(); const f = fly(); if (f) { p.ground = true; p.vx *= .8; } const e = run(false); if (p.k > 2 && p.ground && (dir() || pressed('jump'))) return set('idle'); if (e === 'end') set(p.ground ? 'idle' : 'air', p.ground ? 'idle' : 'fall'); },
  gone() { if ((p.wait -= TICK) <= 0) { p.x = safe; p.y = FLOOR - 118; p.vx = 0; p.vy = 38; p.ground = false; p.dashed = false; p.blink = 0; p.face = 1; set('back', 'glide'); sound('open'); } },
  back() { run(); p.vy = 60; p.blink = 0; if (fly()) return touch(true); if (dir() || pressed('hit') || pressed('dash')) { p.blink = 700; set('air', 'fall'); } },      // she comes back under the umbrella

  sit() { if (p.t === 0 && p.k === 4) sound('open'); if (run(false) === 'end') set('rest'); STATES.leave('rise_up'); },
  rest() { run(); STATES.leave('rise_up'); },
  bench_sit() { if (run(false) === 'end') set('bench'); STATES.leave('rise_up'); },
  bench() { run(); STATES.leave('rise_up'); },
  leave() { if ((dir() || pressed('jump') || pressed('hit') || pressed('dash') || (pressed('down') && p.state !== 'sit' && p.state !== 'bench_sit'))) { use('down'); set('rise_up'); sound('close'); } },
  rise_up() { if (pressed('jump') && p.k > 0) return jump(); if (dir() && p.k > 2) { p.face = dir(); return set('ground', 'start'); } if (run(false) === 'end') set('idle'); },
  deliver() {
    const e = run(false); if (e === 'next' && p.k === 3) { done = true; bit('knock', LEVEL.mailbox, FLOOR - 13); bit('glint', LEVEL.mailbox, FLOOR - 13); sound('post'); tell(TEXT.done((clock / 1000).toFixed(2)), 6000); if (hooks.finish) hooks.finish(clock); } if (e === 'end') set('idle');
  },
};
const d0 = () => dir() && Math.sign(p.vx) !== dir();

// --- drones and shots -------------------------------------------------------------------------------------------
function kill(o) { o.st = 'hit'; o.t = 0; sound('break'); }
function machines() {
  for (const o of drones) {
    o.t += TICK;
    if (o.st === 'fly') {
      o.y = o.home + 2.5 * Math.sin(time / 260 + o.ph * 2);
      if (p.state !== 'gone' && p.state !== 'swing' && near(o.x, p.x, 11) && o.y > p.y - 36 && o.y < p.y + 6 && !['attack', 'dash', 'drop', 'bounce', 'parry', 'back'].includes(p.state)) hurt(o.x);
      if (o.shoots) { const d = p.x - o.x, sees = Math.abs(d) < 190 && Math.abs(d) > 24 && near(p.y, FLOOR, 40) && p.state !== 'gone'; if (sees || o.gun < 380) o.gun -= TICK; if (o.gun <= 0) { o.gun = 1900; shots.push({ x: o.x + 14 * Math.sign(d), y: o.y + 1, v: 135 * Math.sign(d), from: o }); sound('shot'); } }
    } else if (o.st === 'hit') { if (o.t >= 70) { o.st = 'cut'; o.t = 0; } } else if (o.t > 2600 && !near(o.x, p.x, 40)) { o.st = 'fly'; o.t = 0; o.gun = 1400; o.age = 0; }
  }
  for (const s of shots) {
    s.x += s.v * TICK / 1000; s.t = (s.t || 0) + TICK; if (s.t > 2600) s.dead = true;
    if (s.mine) { for (const o of drones) if (o.st === 'fly' && near(o.x, s.x, 12) && near(o.y, s.y, 14)) { kill(o); bit('knock', o.x, o.y); s.dead = true; stop = 50; shake = 130; } }
    else if (p.state !== 'gone') {
      const front = (s.x - p.x) * p.face; const up = p.y - s.y;
      if ((p.state === 'guard' || p.state === 'guard_up') && front > 0 && front < 34 && up > 0 && up < 34) { s.dead = true; set('parry'); stop = 60; shake = 120; sound('block'); }
      else if (near(s.x, p.x, 7) && up > 2 && up < 32 && p.state !== 'dash' && p.state !== 'parry') { if (p.state === 'attack') { s.dead = true; bit('knock', s.x, s.y); sound('block'); } else if (p.blink <= 0) { s.dead = true; hurt(s.x); } }
    }
    const w = crates.find(c => s.x > c.x && s.x < c.x + c.w && s.y > c.y && s.y < c.y + c.h); if (w) { s.dead = true; bit('glint', s.x, s.y); }
  }
  shots = shots.filter(s => !s.dead);
}

// --- one step ---------------------------------------------------------------------------------------------------
function tick() {
  for (const k in since) if (since[k] !== undefined) since[k] += TICK;
  if (pressed('again')) { use('again'); return reset(); }
  if (note > 0 && (note -= TICK) <= 0) document.getElementById('note').classList.remove('on');
  if (shake > 0) shake -= TICK;
  if (stop > 0) { stop -= TICK; return; }                  // a hit freezes everything for a moment, only the screen shakes
  time += TICK; if (!done && (p.x !== LEVEL.start || clock)) clock += TICK; if (p.cool > 0) p.cool -= TICK; if (p.blink > 0) p.blink -= TICK;
  STATES[p.state](); machines();
  if (p.state !== 'gone' && p.y > FLOOR + 24) fallIn();
  if (p.ground && p.y === FLOOR && solids.some(s => s.y === FLOOR && p.x > s.x + 18 && p.x < s.x + s.w - 18)) safe = p.x;
  for (const b of bits) { b.t += TICK; if (b.t >= A[b.name][b.k].ms) { b.t = 0; b.k++; if (b.k >= A[b.name].length) b.dead = true; } } bits = bits.filter(b => !b.dead);
  cam.ahead += (p.face * 34 - cam.ahead) * .018; cam.x += (clamp(p.x - W / 2 + cam.ahead, 0, LEVEL.width - W) - cam.x) * (p.state === 'gone' ? .02 : .09); cam.y += (clamp(p.y - 92, -74, 0) - cam.y) * .05;
}

// --- picture ----------------------------------------------------------------------------------------------------
const pic = src => { const i = new Image(); i.src = src; return i; }, atlas = pic('atlas.png'), world = pic('world.png');
const canvas = document.getElementById('screen'), g = canvas.getContext('2d'), sheet = () => { const c = document.createElement('canvas'); c.width = W; c.height = H; return c.getContext('2d'); }, stage = sheet(), wet = sheet();
function sprite(c, s, x, y, mirror) {                       // s: [number, left, top] measured from the character's feet
  const [u, v, w, h] = DATA.sprites[s[0]]; if (!mirror) return c.drawImage(atlas, u, v, w, h, x + s[1], y + s[2], w, h);
  c.save(); c.translate(x - s[1] + 1, y + s[2]); c.scale(-1, 1); c.drawImage(atlas, u, v, w, h, 0, 0, w, h); c.restore();
}
function tile(c, name, x, y) { const [i, ox, oy] = DATA.world[name], [u, v, w, h] = DATA.tiles[i]; c.drawImage(world, u, v, w, h, x + ox, y + oy, w, h); }

function draw() {
  const k = DATA.colours, sx = shake > 0 ? (Math.floor(shake / 30) % 2 ? 1 : -1) * (shake > 120 ? 2 : 1) : 0, cx = Math.round(cam.x) + sx, cy = Math.round(cam.y), far = f => [-Math.round(cam.x * f) - sx, -Math.round(cam.y * f)], Y = y => Math.round(y) - cy;
  g.fillStyle = k.sky0; g.fillRect(0, 0, W, H); tile(g, 'sky', 0, -Math.round(cam.y * .08)); { const y = H - Math.round(cam.y * .08); if (y < H) { g.fillStyle = k.sea; g.fillRect(0, y, W, H - y); } }
  tile(g, 'cranes', ...far(.15)); tile(g, 'boxes', ...far(.45)); { const y = FLOOR + far(.45)[1]; g.fillStyle = '#182045'; g.fillRect(0, y, W, H); g.fillStyle = '#2b3868'; g.fillRect(0, y, W, 1); }
  tile(g, 'posts', ...far(.8));
  g.fillStyle = '#141b40'; g.fillRect(0, Y(FLOOR + 9), W, H); // water between the piers, with bits of moonlight
  for (let i = 0; i < 46; i++) { const x = ((i * 61 + Math.floor(time / 900 + i * .37) * 23) % 380) - 30, y = FLOOR + 11 + (i * 7) % 20; const s = Math.sin(time / 420 + i * 1.7); if (s > .1) { g.fillStyle = s > .75 ? '#5f78b8' : '#33467c'; g.fillRect(x, Y(y), 3 + i % 6, 1); } }
  for (const [a, b] of LEVEL.ground) { if (b < cx || a > cx + W) continue; g.save(); g.beginPath(); g.rect(a - cx, Y(FLOOR), b - a, H); g.clip(); for (let x = Math.floor(cx / 272) * 272; x < cx + W; x += 272) tile(g, 'dock', x - cx, Y(FLOOR)); g.restore(); g.fillStyle = '#141b40'; g.fillRect(a - cx, Y(FLOOR + 2), 2, H); g.fillRect(b - cx - 2, Y(FLOOR + 2), 2, H); }

  const c = stage; c.clearRect(0, 0, W, H);
  for (const o of crates) if (o.x < cx + W && o.x + o.w > cx) { const n = o.w > 58 ? 72 : 58, [i] = DATA.world[`crate${n}_${o.tone}`], [u, v] = DATA.tiles[i]; c.drawImage(world, u, v, o.w - 2, 24, o.x - cx, Y(o.y), o.w - 2, 24); c.drawImage(world, u + n - 2, v, 2, 24, o.x + o.w - 2 - cx, Y(o.y), 2, 24); }
  for (const r of rings) { c.fillStyle = '#2a3768'; c.fillRect(r.x - 17 - cx, Y(FLOOR + 1), 7, 40); c.fillStyle = '#3a4e8f'; c.fillRect(r.x - 11 - cx, Y(FLOOR + 1), 1, 40); tile(c, 'lamp', r.x - cx, Y(FLOOR + 1)); }
  tile(c, 'bench', LEVEL.bench - 17 - cx, Y(FLOOR - 15)); tile(c, 'mailbox', LEVEL.mailbox - 6 - cx, Y(FLOOR - 19));
  for (const o of drones) {
    if (o.x < cx - 60 || o.x > cx + W + 60) continue; const X = Math.round(o.x) - cx, y = Y(o.y);
    if (o.st === 'fly') { const back = o.age === undefined ? 0 : Math.max(0, 1 - o.t / 500) ** 2; sprite(c, A[o.shoots && o.gun < 380 && Math.floor(o.gun / 60) % 2 ? 'drone_hot' : 'drone'][0].f, X + Math.round(80 * back), y - Math.round(90 * back)); }
    else if (o.st === 'hit') sprite(c, A.drone_hit[0].f, X + 2, y);
    else { const t = o.t / 100, fall = 2.6 * t * t; for (const [n, vx, vy] of [['drone_a', 2.2, -5], ['drone_b', 6.4, -3]]) { const yy = o.y + vy * t + fall; if (yy < FLOOR + 6 && (t < 5 || Math.floor(t * 4) % 2)) sprite(c, A[n][0].f, Math.round(o.x + vx * t + 3) - cx, Y(yy)); } }
  }
  for (const s of shots) sprite(c, A[s.mine ? 'shot_back' : 'shot'][0].f, Math.round(s.x) - cx, Y(s.y), s.v < 0);
  if (p.state !== 'gone' && !(p.blink > 0 && p.state !== 'hurt' && Math.floor(p.blink / 70) % 2)) {
    const f = frame(), swing = p.state === 'swing' && !(p.off > 0); let X, y;
    if (p.state === 'swing') { const [fx, fy] = f.feet; X = Math.round(p.x - p.face * fx) - cx; y = Y(p.y + fy) + 1; } else { X = Math.round(p.x) - cx; y = Y(p.y + f.dy) + 1; }
    if (f.b) sprite(c, f.b, X, y, p.face < 0); sprite(c, p.face < 0 ? f.l : f.r, X, y); if (f.f) sprite(c, f.f, X, y, p.face < 0);
    if (p.state === 'rest' || p.state === 'bench') for (const [dx, h, s, i] of [[36, 20, .55, 0], [-32, 30, .4, 1], [47, 38, .7, 2]]) { const t = time / 100, u = (t * s / 14 + i * .37) % 1; if (u > .12 && u < .9) { c.fillStyle = u > .3 && u < .7 ? k.accent : k.deep; c.fillRect(Math.round(p.x + dx + 3 * Math.sin(t * .3 + i * 2)) - cx, Y(p.y - h - 18 * u), 1, 1); } }
  }
  for (const b of bits) { const f = A[b.name][b.k]; if (f && f.f) sprite(c, f.f, Math.round(b.x) - cx, Y(b.y) + 1, b.face < 0); }

  const F = Y(FLOOR), top = F - 57; wet.clearRect(0, 0, W, H); wet.save(); wet.translate(0, 19); wet.scale(1, -1); wet.imageSmoothingEnabled = false; wet.drawImage(stage.canvas, 0, top, W, 58, 0, 0, W, 19); wet.restore(); for (let y = 3; y < 19; y += 4) wet.clearRect(0, y, W, 1);      // the wet floor
  g.save(); g.beginPath(); for (const [a, b] of LEVEL.ground) g.rect(a - cx, F + 2, b - a, 19); g.clip(); g.globalAlpha = .3; g.drawImage(wet.canvas, 0, 0, W, 19, 0, F + 2, W, 19); g.restore();
  g.drawImage(stage.canvas, 0, 0);

  const cap = (x, y, names) => names.forEach((n, i) => tile(g, 'key_' + n, Math.round(x + (i - (names.length - 1) / 2) * 15 - 6) - cx, Y(y + 1.5 * Math.sin(time / 300))));
  for (const s of LEVEL.signs) if (near(s.x, p.x, 62)) cap(s.x, s.y, s.keys);
  for (const r of rings) if (p.state !== 'swing' && !p.ground && near(r.x, p.x, 70)) cap(r.x, r.y - 26, ['Z']); if (p.state === 'swing' && !p.first) cap(p.ring.x, p.ring.y - 26, ['Z']);
  if (p.ground && !done && near(p.x, LEVEL.mailbox - 14, 18)) cap(LEVEL.mailbox, FLOOR - 42, ['down']); if (['idle', 'ground', 'skid'].includes(p.state) && near(p.x, LEVEL.bench, 18)) cap(LEVEL.bench, FLOOR - 58, ['down']);
}

// --- page -------------------------------------------------------------------------------------------------------
function size() { const r = window.devicePixelRatio || 1, touch = matchMedia('(pointer: coarse)').matches, z = Math.max(1, Math.floor(Math.min(innerWidth * r / W, (innerHeight - (touch ? 0 : 70)) * r / H))); canvas.style.width = W * z / r + 'px'; canvas.style.height = H * z / r + 'px'; }
addEventListener('resize', size); size();
document.title = TEXT.title; document.documentElement.lang = KO ? 'ko' : 'en';
document.getElementById('keys').innerHTML = TEXT.keys.map(([k, t]) => `<li>${k.split(' ').map(q => `<kbd>${q}</kbd>`).join(' ')} ${t}</li>`).join('');
addEventListener('keydown', e => { const k = CODES[e.code]; if (!k || e.ctrlKey || e.metaKey || e.altKey) return; e.preventDefault(); if (!e.repeat) press(k); });
addEventListener('keyup', e => { const k = CODES[e.code]; if (k) release(k); });
addEventListener('blur', () => Object.keys(held).forEach(release));
const pad = document.getElementById('pad'); for (const group of [['left', 'right', 'down'], ['guard', 'dash', 'hit', 'jump']]) { const d = document.createElement('div'); for (const k of group) { const b = document.createElement('button'); b.textContent = TEXT.pad[k]; const letter = { guard: 'C', dash: 'Shift', hit: 'X', jump: 'Z' }[k]; if (letter) { const s = document.createElement('small'); s.textContent = letter; b.append(s); } const off = () => { release(k); b.classList.remove('on'); }; b.addEventListener('pointerdown', e => { e.preventDefault(); b.setPointerCapture(e.pointerId); press(k); b.classList.add('on'); }); b.addEventListener('pointerup', off); b.addEventListener('pointercancel', off); d.append(b); } pad.append(d); }
const home = document.getElementById('home'); if (home) { home.setAttribute('aria-label', KO ? '게임 선택' : 'Select game'); home.title = home.getAttribute('aria-label'); if (/[?&]lang=/.test(location.search)) home.href += location.search; }
const again = document.getElementById('again'); again.setAttribute('aria-label', KO ? '다시 시작' : 'Restart'); document.getElementById('sound').setAttribute('aria-label', KO ? '소리' : 'Sound'); again.addEventListener('click', () => { since.again = 0; again.blur(); });
const was = {}; function gamepad() {
  const q = [...(navigator.getGamepads ? navigator.getGamepads() : [])].find(Boolean); if (!q) return; const b = i => q.buttons[i] && q.buttons[i].pressed, x = q.axes[0] || 0;
  const now = { left: x < -.3 || b(14), right: x > .3 || b(15), down: (q.axes[1] || 0) > .6 || b(13), walk: Math.abs(x) > .3 && Math.abs(x) < .7, jump: b(0), hit: b(2), guard: b(1) || b(4), dash: b(5) || b(7), again: b(9) };
  for (const k in now) if (!!now[k] !== !!was[k]) { (now[k] ? press : release)(k); was[k] = now[k]; }
}
let last = 0, left = 0; const game = window.GAME = { manual: false, press, release, held, hooks, get p() { return p; }, get drones() { return drones; }, get done() { return done; }, get clock() { return clock; }, ticks(n) { for (let i = 0; i < n; i++) tick(); }, draw };
function loop(now) { if (!game.manual && !hooks.paused) { gamepad(); left += Math.min(100, now - last); while (left >= TICK) { tick(); left -= TICK; } draw(); } last = now; requestAnimationFrame(loop); }
reset(); Promise.all([atlas.decode(), world.decode()]).then(() => { game.ready = true; requestAnimationFrame(t => { last = t; loop(t); }); });
})();
