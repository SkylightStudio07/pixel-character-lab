// Leaderboard: the time from the first step to the last strike, with a nickname. The game calls hooks.finish(ms, stats) and hooks.reset().
'use strict';
(() => {
// Address of a Firebase Realtime Database with the rules in ../board.rules.json, without a slash at the end, like 'https://name-default-rtdb.firebaseio.com'.
// Empty: the board keeps the times of this browser only.
const ONLINE = 'https://dotumbrella-default-rtdb.asia-southeast1.firebasedatabase.app';
const STAGE = 'pier4';                                 // change this when the stage changes: old times cannot be compared then
const LONGEST = 12, SHOWN = 10, ASKED = 200;
const KO = document.documentElement.lang === 'ko';
const T = KO ? {
  open: '랭킹', title: '클리어 기록', all: '전체 기록', here: '내 기록', wait: '기록을 불러오는 중…', off: '지금은 연결할 수 없어 이 기기의 기록만 표시됩니다. 새 기록은 연결 후 등록됩니다.',
  none: '아직 기록이 없습니다. 첫 기록을 남겨 보세요.', best: '새 최고 기록입니다!', first: '첫 기록입니다!', slower: ms => `최고 기록은 ${ms}입니다.`, ask: '닉네임', save: '등록', as: n => `닉네임: ${n}`, change: '변경', keep: '저장', again: '다시 하기 (R)', close: '닫기', seen: '닉네임과 기록은 누구나 볼 수 있습니다.',
  did: s => [`패링 ${s.parry}회`, `사망 ${s.falls}회`, s.missed ? `놓친 밀수꾼 ${s.missed}명 (+${s.missed * 3}초)` : '밀수꾼 전원 처치'].join(' · '),
} : {
  open: 'Leaderboard', title: 'Clear times', all: 'Everyone', here: 'This device', wait: 'Loading…', off: 'You\'re offline, so only times from this device are shown. New times will be uploaded once you\'re connected.',
  none: 'No times yet. Set the first record.', best: 'New personal best!', first: 'First record set!', slower: ms => `Your best is ${ms}.`, ask: 'Nickname', save: 'Submit', as: n => `Nickname: ${n}`, change: 'Change', keep: 'Save', again: 'Play again (R)', close: 'Close', seen: 'Everyone can see your nickname and time.',
  did: s => [`Parries: ${s.parry}`, `Deaths: ${s.falls}`, s.missed ? `Smugglers missed: ${s.missed} (+${s.missed * 3} s)` : 'All smugglers defeated'].join(' · '),
};

// --- what is kept in this browser ---------------------------------------------------------------------------------
const memory = {};                                     // used when the browser allows no storage
const load = (k, or) => { try { const v = localStorage.getItem('courier-' + k); return v === null ? memory[k] ?? or : JSON.parse(v); } catch (e) { return memory[k] ?? or; } };
const store = (k, v) => { memory[k] = v; try { localStorage.setItem('courier-' + k, JSON.stringify(v)); } catch (e) { /* only until the page closes */ } };
const TIMES = 'times-' + STAGE;                        // [{ name, ms, at, sent }], the best time of every nickname
let who = load('who', ''); if (!who) { who = Array.from(crypto.getRandomValues(new Uint8Array(8)), b => b.toString(16).padStart(2, '0')).join(''); store('who', who); }
const tidy = s => [...String(s).normalize('NFC').replace(/[\p{C}\p{Z}\s]+/gu, ' ').trim()].slice(0, LONGEST).join('').trim();
const clock = ms => { const s = Math.floor(ms / 1000), c = String(Math.floor(ms % 1000 / 10)).padStart(2, '0'); return s < 60 ? `${s}.${c}` : `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}.${c}`; };

/** Keep a time. Returns the best time this nickname had before, or undefined. */
function record(name, ms) {
  const all = load(TIMES, []), old = all.find(r => r.name === name), before = old && old.ms;
  if (!old) all.push({ name, ms, at: Date.now(), sent: false }); else if (ms < old.ms) Object.assign(old, { ms, at: Date.now(), sent: false });
  store(TIMES, all); return before;
}

// --- the shared board ---------------------------------------------------------------------------------------------
const place = `${ONLINE}/scores/${STAGE}.json`;
async function ask(url, options = {}) { const stop = new AbortController(), t = setTimeout(() => stop.abort(), 7000); try { const r = await fetch(url, { ...options, signal: stop.signal }); if (!r.ok) throw new Error('board ' + r.status); return await r.json(); } finally { clearTimeout(t); } }
let sending = Promise.resolve();
function send() {                                      // one after another, so that no time is sent twice
  return sending = sending.catch(() => {}).then(async () => {
    for (const r of load(TIMES, []).filter(r => !r.sent)) {
      try { await ask(place, { method: 'POST', body: JSON.stringify({ name: r.name, ms: r.ms, who, at: { '.sv': 'timestamp' } }) }); }
      catch (e) { if (/^board 4/.test(e.message)) { console.warn(e.message, r.name, r.ms); continue; } throw e; }              // refused: the others can still go
      const all = load(TIMES, []), same = all.find(q => q.name === r.name && q.ms === r.ms); if (same) { same.sent = true; store(TIMES, all); }
    }
  });
}
/** The best time of every player and nickname, fastest first. */
function best(list) {
  const seen = new Map(); for (const r of list) { if (!r || typeof r.name !== 'string' || !(r.ms > 0) || !tidy(r.name)) continue; const q = { name: tidy(r.name), ms: r.ms, at: r.at || 0, mine: r.who === who }, k = JSON.stringify([r.who, q.name]), o = seen.get(k); if (!o || q.ms < o.ms) seen.set(k, q); }
  return [...seen.values()].sort((a, b) => a.ms - b.ms || a.at - b.at);
}
const local = () => load(TIMES, []).map(r => ({ ...r, who }));
async function shared() { await send(); const got = await ask(`${place}?orderBy="ms"&limitToFirst=${ASKED}`); return { rows: best([...Object.values(got || {}), ...local()]), full: Object.keys(got || {}).length >= ASKED }; }

// --- the panel ----------------------------------------------------------------------------------------------------
const make = (tag, props = {}, ...inside) => { const e = Object.assign(document.createElement(tag), props); e.append(...inside); return e; };
const line = make('p', { className: 'say' }), more = make('p', { className: 'more' }), scope = make('span', { className: 'scope' }), list = make('ol'), form = make('form'), foot = make('div', { className: 'foot' }), hint = make('p', { className: 'hint' });
const input = make('input', { type: 'text', id: 'nick', autocomplete: 'nickname', spellcheck: false, required: true, enterKeyHint: 'done' }), submit = make('button', { type: 'submit', className: 'main' });
form.append(make('label', { htmlFor: 'nick', textContent: T.ask }), input, submit);
const again = make('button', { type: 'button', className: 'main', textContent: matchMedia('(pointer: coarse)').matches ? T.again.replace(' (R)', '') : T.again }), shut = make('button', { type: 'button', textContent: T.close });
const title = make('h2', { id: 'board-title', textContent: T.title });
const card = make('div', { className: 'card' }, make('header', {}, title, scope), line, more, form, list, hint, foot, make('div', { className: 'row' }, again, shut));
const panel = make('div', { id: 'board', hidden: true }, card); card.setAttribute('role', 'dialog'); card.setAttribute('aria-labelledby', 'board-title'); line.setAttribute('role', 'status'); document.body.append(panel);
const cup = make('button', { id: 'times', type: 'button' }); cup.setAttribute('aria-label', T.open);
cup.innerHTML = '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2"><path d="M5.5 2.5h9V8a4.5 4.5 0 0 1-9 0z" fill="currentColor"/><path d="M5.5 4H2.5v1.5a3 3 0 0 0 3 3M14.5 4h3v1.5a3 3 0 0 1-3 3M10 12v4M6 17.5h8"/></svg>'; document.getElementById('tools').prepend(cup);

let run = null, turn = 0;                    // run: { ms, name, did } just finished; name is empty until there is a nickname
function rows(all, full) {
  list.replaceChildren(); const now = r => run && r.mine && r.name === run.name, at = all.findIndex(now);
  const row = (r, n) => { const e = make('li', {}, make('b', { textContent: n }), make('span', { className: 'who', textContent: r.name }), make('span', { className: 'ms', textContent: clock(r.ms) })); if (r.mine) e.classList.add('mine'); if (now(r)) e.setAttribute('aria-current', 'true'); return e; };
  all.slice(0, SHOWN).forEach((r, i) => list.append(row(r, i + 1)));
  if (at >= SHOWN) { const e = row(all[at], full && at >= all.filter(r => !r.mine).length ? `${ASKED}+` : at + 1); e.classList.add('far'); list.append(e); }
  if (!all.length && !run) list.append(make('li', { className: 'none', textContent: T.none }));
}
async function fill() {
  const mine = ++turn; scope.textContent = ONLINE ? T.all : T.here; hint.textContent = ''; const kept = best(local());
  if (!ONLINE) return rows(kept, false);
  list.replaceChildren(make('li', { className: 'none', textContent: T.wait }));
  try { const s = await shared(); if (mine === turn) rows(s.rows, s.full); } catch (e) { if (mine === turn) { scope.textContent = T.here; hint.textContent = T.off; rows(kept, false); } }
}
function naming(on, text) { form.hidden = !on; again.className = on ? '' : 'main'; submit.textContent = text || T.save; if (on) { input.value = load('nick', ''); if (!matchMedia('(pointer: coarse)').matches) { input.focus(); input.select(); } } }
function footer() { const n = load('nick', ''); foot.replaceChildren(); if (!n || !form.hidden) { if (ONLINE && !form.hidden) foot.append(T.seen); return; } const b = make('button', { type: 'button', className: 'link', textContent: T.change }); b.addEventListener('click', () => { naming(true, T.keep); footer(); }); foot.append(T.as(n) + ' ', b); }
function result() {                                    // the finished run goes in under the nickname
  const before = record(run.name, run.ms); line.textContent = `${clock(run.ms)}${KO ? '초' : ' s'} · ` + (before === undefined ? T.first : run.ms < before ? T.best : T.slower(clock(before)));
}
function show() {
  Object.keys(GAME.held).forEach(GAME.release); panel.hidden = false; GAME.hooks.paused = !GAME.done; line.textContent = ''; more.textContent = run ? T.did(run.did) : ''; again.hidden = !GAME.done;
  if (run && !run.name) { const n = load('nick', ''); if (n) { run.name = n; result(); } else line.textContent = clock(run.ms) + (KO ? '초' : ' s'); }
  const ask = !!run && !run.name; naming(ask); footer(); if (!ask) (GAME.done ? again : shut).focus(); fill();
}
function hide() { if (panel.hidden) return; panel.hidden = true; turn++; GAME.hooks.paused = false; if (document.activeElement) document.activeElement.blur(); }

form.addEventListener('submit', e => {
  e.preventDefault(); const n = tidy(input.value); if (!n) { input.value = ''; input.focus(); return; }
  store('nick', n); if (run && !run.name) { run.name = n; result(); } naming(false); footer(); (GAME.done ? again : shut).focus(); fill();
});
input.addEventListener('input', e => { if (!e.isComposing && [...input.value].length > LONGEST) input.value = [...input.value].slice(0, LONGEST).join(''); });
again.addEventListener('click', () => { hide(); GAME.press('again'); GAME.release('again'); });
shut.addEventListener('click', hide); cup.addEventListener('click', () => { cup.blur(); panel.hidden ? show() : hide(); });
panel.addEventListener('pointerdown', e => { if (e.target === panel) hide(); });
document.getElementById('again').addEventListener('click', hide);
// While the board is open, keys belong to it: a nickname may contain R, M and the letters she runs with.
addEventListener('keydown', e => {
  if (panel.hidden || e.isComposing) { if (!panel.hidden) e.stopPropagation(); return; }
  if (e.code === 'Escape') { e.preventDefault(); e.stopPropagation(); return hide(); }
  if (e.target !== input && !e.ctrlKey && !e.metaKey && !e.altKey) { if (e.code === 'KeyR') return hide(); if (e.code === 'KeyM') return; }
  if (e.code === 'Tab') { const all = [...card.querySelectorAll('button, input')].filter(b => b.offsetParent), i = all.indexOf(document.activeElement), j = i + (e.shiftKey ? -1 : 1); e.preventDefault(); all[(j + all.length) % all.length].focus(); }
  e.stopPropagation();
}, true);

// She salutes first; a key opens the board earlier.
let waiting = 0; const look = () => { if (!run) { clearInterval(waiting); waiting = 0; return; } if (GAME.over > 3300) { clearInterval(waiting); waiting = 0; show(); } };
GAME.hooks.finish = (ms, did) => { run = { ms, name: '', did: { parry: did.parry, falls: did.falls, missed: did.missed } }; clearInterval(waiting); waiting = setInterval(look, 80); };
const before = GAME.hooks.reset; GAME.hooks.reset = () => { if (before) before(); run = null; clearInterval(waiting); waiting = 0; hide(); };
addEventListener('keydown', e => { if (waiting && run && panel.hidden && GAME.over > 1500 && ['KeyZ', 'KeyX', 'Space', 'Enter', 'Escape'].includes(e.code)) { clearInterval(waiting); waiting = 0; e.preventDefault(); show(); } });
GAME.board = { show, hide, tidy, clock, best, get open() { return !panel.hidden; } };
if (ONLINE) send().catch(() => {});                    // times from a visit without a connection
})();
