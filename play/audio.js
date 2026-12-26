// Sound for the stage: the game calls hooks.sound(name, volume); this file picks the recording, pitch and loudness.
'use strict';
(() => {
// what happens: [recording, volume, speed]; a lower speed is also deeper and longer. Several lines are played together.
const MIX = {
  step: [['step', .3, 1]], cane: [['step', .3, 1.7]], land: [['step', .75, .7]], skid: [['slash', .2, .8], ['step', .3, .8]], jump: [['slash', .22, 1.6], ['step', .25, 1.2]], dash: [['slash', .55, .75]],
  open: [['open', .55, 1]], close: [['open', .3, 1.4]], hook: [['hook', .5, 1]], sway: [['slash', .3, .5]], release: [['slash', .4, .9], ['hook', .15, 1.3]],
  slash1: [['slash', .55, 1.15]], slash2: [['slash', .55, 1]], slash3: [['slash', .8, .8]], break: [['break', .6, 1]], pogo: [['block', .7, 1.35]],
  shot: [['shot', .45, 1]], block: [['block', .9, 1], ['hook', .15, 1.6]], throw: [['slash', .45, .9], ['shot', .3, 1.3]], hurt: [['block', .8, .8], ['open', .3, .8]], splash: [['splash', .7, 1]], post: [['post', .65, 1]],
};
const NIGHT = .5;                                      // the harbour, under everything
let ctx, out, night, off = false; const ready = {}, recent = {}, log = [];
try { off = localStorage.getItem('courier-sound') === 'off'; } catch (e) { /* no storage: sound starts on */ }

/** Browsers allow sound only after a key or a touch, so everything starts here. */
function start() {
  if (ctx) { if (ctx.state === 'suspended' && !document.hidden) ctx.resume(); return; }
  const Context = window.AudioContext || window.webkitAudioContext; if (!Context) return;
  ctx = new Context(); const limit = ctx.createDynamicsCompressor(); limit.threshold.value = -10; limit.ratio.value = 6; limit.release.value = .12; out = ctx.createGain(); out.gain.value = off ? 0 : 1; out.connect(limit).connect(ctx.destination);
  for (const [name, text] of Object.entries(SOUND.files)) ctx.decodeAudioData(Uint8Array.from(atob(text), c => c.charCodeAt(0)).buffer).then(b => {
    const d = b.getChannelData(0); let i = 0; while (i < d.length && Math.abs(d[i]) < .01) i++; ready[name] = { b, from: Math.max(0, i / b.sampleRate - .002) };        // skip the silence that mp3 puts in front
    if (SOUND.loops[name]) { const [a, z] = SOUND.loops[name]; night = ctx.createBufferSource(); night.buffer = b; night.loop = true; night.loopStart = a; night.loopEnd = z; const g = ctx.createGain(); g.gain.setValueAtTime(0, ctx.currentTime); g.gain.linearRampToValueAtTime(NIGHT, ctx.currentTime + 2); night.connect(g).connect(out); night.start(0, a); }
  }).catch(e => console.warn('sound', name, e));
}
function sound(name, volume = 1) {
  const lines = MIX[name]; if (!lines) { console.warn('no sound for', name); return; }
  if (!ctx || off || ctx.state !== 'running' || ctx.currentTime - (recent[name] ?? -1) < .04) return; recent[name] = ctx.currentTime;
  for (const [file, v, speed] of lines) { const r = ready[file]; if (!r) continue; const s = ctx.createBufferSource(), g = ctx.createGain(); s.buffer = r.b; s.playbackRate.value = speed * (.95 + .1 * Math.random()); g.gain.value = v * volume * (.9 + .2 * Math.random()); s.connect(g).connect(out); s.start(0, r.from); }
  log.push(name); if (log.length > 200) log.shift();
}
const button = document.getElementById('sound');
function show() { button.setAttribute('aria-pressed', String(!off)); button.classList.toggle('off', off); }
function toggle() { off = !off; start(); if (out) out.gain.setTargetAtTime(off ? 0 : 1, ctx.currentTime, .02); try { localStorage.setItem('courier-sound', off ? 'off' : 'on'); } catch (e) { /* not kept */ } show(); }
button.addEventListener('click', () => { toggle(); button.blur(); }); show();
addEventListener('keydown', e => { if (e.ctrlKey || e.metaKey || e.altKey) return; if (e.code === 'KeyM' && !e.repeat) toggle(); else start(); });
addEventListener('pointerup', start);
document.addEventListener('visibilitychange', () => { if (ctx) document.hidden ? ctx.suspend() : ctx.resume(); });
GAME.hooks.sound = sound; GAME.audio = { MIX, log, ready, get off() { return off; }, get state() { return ctx ? ctx.state : 'none'; }, get out() { return out; }, get ctx() { return ctx; } };
})();
