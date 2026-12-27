// Sound: the recordings in sound.js, placed left and right of the lens. Rain, harbour and music follow what happens.
'use strict';
(() => {
const more = { // sounds put together from others: [name, volume, speed]
  mill: [['jump', 1.5, 1.25]], ready: [['jump', 1.2, 1.3]], skid: [['whoosh', .35, .8], ['step', .6, .8]], lock: [['clank', .8, 1.5], ['lamp', .8, 1]], hurt: [['hit', 1, .8], ['clank', .6, .7]],
};
const MASTER = 1.05; let ctx, fx, master, off = false, rainIn, rainOut, rainLow, sea, tune, tuneLow, duck, source; const ready = {}, recent = {}, log = [];
let mood = 'calm', since = 0; // calm: dull, before anybody has seen her; fight, boss: open; quiet: nearly gone; end: silence, then dull
try { off = localStorage.getItem('courier-sound') === 'off'; } catch (e) { /* no storage: sound starts on */ }
const gain = (to, v = 1) => { const g = ctx.createGain(); g.gain.value = v; g.connect(to); return g; }, low = (to, hz) => { const f = ctx.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = hz; f.Q.value = .5; f.connect(to); return f; };

/** Browsers allow sound only after a key or a touch, so everything starts here. */
function start() {
  if (ctx) { if (ctx.state === 'suspended' && !document.hidden) ctx.resume(); return; }
  const Context = window.AudioContext || window.webkitAudioContext; if (!Context) return; ctx = new Context(); master = gain(ctx.destination, off ? 0 : 1);
  const soft = ctx.createWaveShaper(), n = 2049, curve = new Float32Array(n); for (let i = 0; i < n; i++) curve[i] = Math.tanh((i / (n - 1) * 2 - 1) * 4 * MASTER) * .93; soft.curve = curve; soft.connect(master); const sum = gain(soft, .25);              // loud moments are rounded off, not cut
  fx = gain(sum, .9); const amb = gain(sum, .55); rainOut = gain(amb, 0); rainIn = gain(amb, 0); rainLow = low(rainIn, 700); sea = gain(amb, 0); duck = gain(sum, 1); tune = gain(duck, 0); tuneLow = low(tune, 280);
  for (const [name, text] of Object.entries(SOUND.files)) ctx.decodeAudioData(Uint8Array.from(atob(text), c => c.charCodeAt(0)).buffer).then(b => {
    if (SOUND.loops[name]) { ready[name] = { b }; if (name === 'music') music(); else { const s = ctx.createBufferSource(), [a, z] = SOUND.loops[name]; s.buffer = b; s.loop = true; s.loopStart = a; s.loopEnd = z; if (name === 'rain') { s.connect(rainOut); s.connect(rainLow); } else s.connect(sea); s.start(0, a); } return; }
    const d = b.getChannelData(0); let i = 0; while (i < d.length && Math.abs(d[i]) < .004) i++; ready[name] = { b, from: Math.min(.05, Math.max(0, i / b.sampleRate - .002)) };                     // the silence that mp3 puts in front
  }).catch(e => console.warn('sound', name, e));
}
function music() { if (!ctx || !ready.music) return; if (source) try { source.stop(); } catch (e) { /* had stopped */ } const [a, z] = SOUND.loops.music; source = ctx.createBufferSource(); source.buffer = ready.music.b; source.loop = true; source.loopStart = a; source.loopEnd = z; source.connect(tuneLow); source.start(0, a + .026); }
function sound(name, volume = 1, rate = 1, x) {
  log.push(name); if (log.length > 300) log.shift(); if (more[name]) { if (volume <= 0) return; for (const [n, v, r] of more[name]) one(n, v * volume, r * rate, x, name + n); return; } one(name, volume, rate, x, name);
}
function one(name, volume, rate, x, key) {
  const e = SOUND.table[name]; if (!e) { console.warn('no sound for', name); return; } if (!ctx || off || ctx.state !== 'running' || ctx.currentTime - (recent[key] ?? -1) < .035) return; const [file, g, r, from, long] = e, f = ready[file]; if (!f) return; recent[key] = ctx.currentTime;
  const s = ctx.createBufferSource(), v = ctx.createGain(), k = r * rate, d = long / k, t = ctx.currentTime; s.buffer = f.b; s.playbackRate.value = k; let dist = 1; if (x !== undefined && GAME.p) { const p = (x - VIEW.cx - PIC.W / 2) / 400; dist = Math.abs(p) > 1 ? 1 / (1 + 2 * (Math.abs(p) - 1)) : 1; if (ctx.createStereoPanner) { const q = ctx.createStereoPanner(); q.pan.value = Math.max(-1, Math.min(1, p)) * .5; v.connect(q).connect(fx); } else v.connect(fx); } else v.connect(fx);
  v.gain.setValueAtTime(g * volume * dist, t); v.gain.setValueAtTime(g * volume * dist, t + Math.max(0, d - .08)); v.gain.linearRampToValueAtTime(0, t + d); s.connect(v); s.start(t, f.from + from, long + .02);
  if (g * volume > .6) { duck.gain.cancelScheduledValues(t); duck.gain.setTargetAtTime(.62, t, .01); duck.gain.setTargetAtTime(1, t + .12, .16); }
}
/** Ten times a second: how loud and how dull everything is. */
function follow() {
  if (!ctx || ctx.state !== 'running' || !GAME.p) return; const t = ctx.currentTime, set = (p, v, tau = .08) => p.setTargetAtTime(v, t, tau), inside = GAME.inRoom(GAME.p), G = SOUND.gain, title = GAME.mode === 'title', dark = inside && GAME.dim > .3, held = GAME.page.paused || GAME.hooks.paused, slow = Math.max(0, Math.min(1, (.75 - GAME.rate) / .4)), age = performance.now() - since;
  set(rainOut.gain, G.rain * GAME.rain * (inside ? 0 : 1) * (dark ? 0 : 1)); set(rainIn.gain, G.rain * 1.3 * GAME.rain * (inside ? 1 : 0) * (dark ? .25 : 1)); set(sea.gain, G.harbour * (inside ? .1 : GAME.sky ? 1.3 : .5)); fx.gain.value = .9;
  let v = { calm: .8, fight: 1, boss: 1, quiet: .35, end: age < 2300 ? 0 : .6 }[mood], hz = { calm: 260, fight: 20000, boss: 20000, quiet: 260, end: 420 }[mood]; if (dark) v = 0; if (GAME.mode === 'down' || GAME.mode === 'back') { hz = 200; v *= .7; } if (held) { hz = Math.min(hz, 320); v *= .6; } if (slow > .05) hz = Math.min(hz, 20000 * Math.pow(.013, slow)); if (title) { v = .7; hz = 240; }
  set(tune.gain, G.music * .40 * v, dark || mood === 'end' ? .02 : .12); set(tuneLow.frequency, hz, slow > .05 ? .02 : .06);
}
setInterval(follow, 60);
const button = document.getElementById('sound');
function show() { button.setAttribute('aria-pressed', String(!off)); button.classList.toggle('off', off); }
function toggle() { off = !off; start(); if (master) master.gain.setTargetAtTime(off ? 0 : 1, ctx.currentTime, .02); try { localStorage.setItem('courier-sound', off ? 'off' : 'on'); } catch (e) { /* not kept */ } show(); }
button.addEventListener('click', () => { toggle(); button.blur(); }); show();
addEventListener('keydown', e => { if (e.ctrlKey || e.metaKey || e.altKey) return; if (e.code === 'KeyM' && !e.repeat) toggle(); else start(); }); addEventListener('pointerup', start);
document.addEventListener('visibilitychange', () => { if (ctx) document.hidden ? ctx.suspend() : ctx.resume(); });
const to = m => { if (m === mood) return; const was = mood; mood = m; since = performance.now(); if (m === 'boss' || (m === 'fight' && was === 'calm')) music(); };
Object.assign(GAME.hooks, { sound, music: to, alert() { if (mood === 'calm') to('fight'); }, door() { to('fight'); music(); }, begin() { mood = 'calm'; }, reset() { mood = 'calm'; } });
GAME.audio = { log, ready, to, get mood() { return mood; }, get off() { return off; }, get state() { return ctx ? ctx.state : 'none'; }, get ctx() { return ctx; }, get master() { return master; }, get nodes() { return { rainOut, rainIn, sea, tune, tuneLow }; } };
})();
