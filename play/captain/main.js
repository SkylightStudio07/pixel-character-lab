// Keys, touch, gamepad, and the clock of the page.
'use strict';
(() => {
const KO = document.documentElement.lang === 'ko', $ = id => document.getElementById(id), wrap = $('wrap'), cover = $('cover');
const T = KO ? { sub: '제4부두 새벽 순찰', go: '아무 키나 누르면 시작', tap: '화면을 누르면 시작', pause: '일시정지', cont: '계속하기 (P)', restart: '다시 시작 (R)', load: '불러오는 중…', none: '이 브라우저에서는 WebGL2를 지원하지 않아 게임을 실행할 수 없습니다.', turn: '화면을 가로로 돌리면 더 넓게 보입니다.', again: '다시 시작', home: '게임 선택', snd: '소리', keys: [['← →', '이동'], ['Z', '점프'], ['X', '베기'], ['C', '패링 · 길게 눌러 방어'], ['Shift', '대시 · 이어서 X를 누르면 돌진 베기'], ['V', '갈고리'], ['B', '닻 내리기 · 달 게이지 사용'], ['← → B', '이동 중 교차베기'], ['C B', '방어 중 망토 뒤에서'], ['R', '다시 시작'], ['P', '일시정지']], pad: { jump: '점프', hit: '베기', guard: '패링', dash: '대시', hook: '갈고리', skill: '큰 기술' } }
  : { sub: 'Night patrol at Pier No.4', go: 'Press any key', tap: 'Tap to start', pause: 'Paused', cont: 'Continue (P)', restart: 'Restart (R)', load: 'Loading…', none: 'This browser doesn\'t support WebGL2, so the game can\'t run.', turn: 'Rotate your device for a wider view.', again: 'Restart', home: 'Select game', snd: 'Sound', keys: [['← →', 'Move'], ['Z', 'Jump'], ['X', 'Strike'], ['C', 'Parry · hold to block'], ['Shift', 'Dash · press X mid-dash to slash through'], ['V', 'Hook'], ['B', 'Anchor drop · uses the moon gauge'], ['← → B', 'Cross slash while moving'], ['C B', 'Behind the cape while blocking'], ['R', 'Restart'], ['P', 'Pause']], pad: { jump: 'Jump', hit: 'Strike', guard: 'Parry', dash: 'Dash', hook: 'Hook', skill: 'Big' } };
const COARSE = matchMedia('(pointer: coarse)').matches, home = $('home'); if (home) { home.setAttribute('aria-label', T.home); home.title = T.home; if (/[?&]lang=/.test(location.search)) home.href += location.search; } $('again').setAttribute('aria-label', T.again); $('sound').setAttribute('aria-label', T.snd); $('sub').textContent = T.sub; $('go').textContent = T.load; $('resume').textContent = COARSE ? T.cont.replace(' (P)', '') : T.cont; $('restart').textContent = COARSE ? T.restart.replace(' (R)', '') : T.restart; $('paused').textContent = T.pause; $('turn').textContent = T.turn;
$('keys').replaceChildren(...T.keys.map(([k, s]) => { const li = document.createElement('li'), b = document.createElement('kbd'); b.textContent = k; li.append(b, s); return li; }));
if (!PIC.ok) { $('go').textContent = T.none; return; }

const CODES = { ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right', KeyD: 'right', ArrowUp: 'jump', KeyW: 'jump', Space: 'jump', KeyZ: 'jump', KeyX: 'hit', KeyJ: 'hit', KeyC: 'guard', KeyK: 'guard', ArrowDown: 'guard', KeyS: 'guard', ShiftLeft: 'dash', ShiftRight: 'dash', KeyL: 'dash', KeyV: 'hook', KeyU: 'hook', KeyI: 'hook', KeyB: 'skill', KeyO: 'skill', KeyR: 'again' };
let ready = false, paused = false; const down = {};
function begin() { if (!ready || G.mode !== 'title') return; cover.classList.add('gone'); document.body.classList.add('on'); G.begin(); }
function pause(on) { if (G.mode === 'title' || G.done || paused === on) return; paused = on; Object.keys(G.held).forEach(G.release); $('menu').hidden = !on; if (on) $('resume').focus(); else if (document.activeElement) document.activeElement.blur(); if (G.hooks.pause) G.hooks.pause(on); }
addEventListener('keydown', e => {
  if (e.ctrlKey || e.metaKey || e.altKey) return; const k = CODES[e.code]; if (k || e.code === 'Tab') { if (!paused || k !== undefined && e.code !== 'Space') if (e.code !== 'Tab') e.preventDefault(); }
  if (e.repeat) return; if (G.mode === 'title') { if (e.code !== 'KeyM' && e.code !== 'Tab' && !(e.target instanceof Element && e.target.closest('button, a'))) { e.preventDefault(); begin(); } return; }
  if (e.code === 'KeyP' || e.code === 'Escape') { e.preventDefault(); return pause(!paused); } if (paused) { if (k === 'again') { pause(false); G.press('again'); G.release('again'); } return; } if (k) { down[e.code] = k; G.press(k); }
});
addEventListener('keyup', e => { const k = down[e.code]; if (!k) return; delete down[e.code]; if (!Object.values(down).includes(k)) G.release(k); });
addEventListener('blur', () => { for (const k in down) delete down[k]; Object.keys(G.held).forEach(G.release); });
document.addEventListener('visibilitychange', () => { if (document.hidden && G.mode === 'play' && G.clock) pause(true); });
wrap.addEventListener('pointerup', () => begin()); $('resume').addEventListener('click', () => pause(false)); $('restart').addEventListener('click', () => { pause(false); G.press('again'); G.release('again'); }); $('again').addEventListener('click', () => { pause(false); G.press('again'); G.release('again'); $('again').blur(); });

// --- touch: a slider for running on the left, buttons on the right ---
const pad = $('pad'), run = document.createElement('div'), knob = document.createElement('i'), side = document.createElement('div'); run.className = 'run'; run.append(knob); side.className = 'acts'; pad.append(run, side);
const walk = e => { const r = run.getBoundingClientRect(), u = (e.clientX - r.left) / r.width * 2 - 1; knob.style.transform = `translateX(${Math.max(-1, Math.min(1, u)) * r.width * .32}px)`; const k = u < -.12 ? 'left' : u > .12 ? 'right' : ''; for (const s of ['left', 'right']) if (s === k) G.press(s); else G.release(s); }, rest = () => { knob.style.transform = ''; G.release('left'); G.release('right'); };
run.addEventListener('pointerdown', e => { e.preventDefault(); run.setPointerCapture(e.pointerId); walk(e); }); run.addEventListener('pointermove', e => { if (run.hasPointerCapture(e.pointerId)) walk(e); }); for (const n of ['pointerup', 'pointercancel']) run.addEventListener(n, rest);
for (const k of ['skill', 'hook', 'dash', 'guard', 'hit', 'jump']) { const b = document.createElement('button'); b.type = 'button'; b.className = k; b.textContent = T.pad[k]; const up = () => { b.classList.remove('on'); G.release(k); }; b.addEventListener('pointerdown', e => { e.preventDefault(); b.setPointerCapture(e.pointerId); b.classList.add('on'); G.press(k); }); for (const n of ['pointerup', 'pointercancel']) b.addEventListener(n, up); side.append(b); }
addEventListener('contextmenu', e => { if (COARSE) e.preventDefault(); });

// --- gamepad ---
const PAD = { 0: 'jump', 1: 'dash', 2: 'hit', 3: 'hook', 4: 'skill', 5: 'guard', 6: 'guard', 7: 'dash', 14: 'left', 15: 'right' }, was = {};
function gamepad() { const g = [...(navigator.getGamepads ? navigator.getGamepads() : [])].find(Boolean); if (!g) return; const now = {}; g.buttons.forEach((b, i) => { if (b.pressed && PAD[i]) now[PAD[i]] = true; }); if (g.axes[0] < -.4) now.left = true; if (g.axes[0] > .4) now.right = true; if (g.buttons[9] && g.buttons[9].pressed) now.pause = true; for (const k in { ...was, ...now }) { if (now[k] && !was[k]) { if (G.mode === 'title') begin(); else if (k === 'pause') pause(!paused); else if (!paused && !G.hooks.paused) G.press(k); } if (!now[k] && was[k] && k !== 'pause') G.release(k); was[k] = now[k]; } }

PIC.gl.canvas.addEventListener('webglcontextlost', e => e.preventDefault()); PIC.gl.canvas.addEventListener('webglcontextrestored', () => location.reload());
let last = 0; const page = { manual: false, step(ms) { G.advance(ms); VIEW.frame(ms); }, get paused() { return paused; }, begin, pause };
function loop(now) { requestAnimationFrame(loop); if (page.manual) return; const dt = Math.min(50, now - last); last = now; gamepad(); VIEW.fit(); if (paused || G.hooks.paused) { VIEW.frame(0); return; } page.step(dt); }
window.GAME = Object.assign(G, { page });
PIC.load().then(() => { VIEW.fit(); G.reset(true); ready = true; $('go').textContent = COARSE ? T.tap : T.go; cover.classList.add('ready'); document.documentElement.dataset.ready = '1'; requestAnimationFrame(t => { last = t; loop(t); }); addEventListener('resize', VIEW.fit); }).catch(e => { console.error(e); $('go').textContent = T.none; });
})();
