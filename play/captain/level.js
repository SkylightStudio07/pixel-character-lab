// The stage from left to right, in pixels. The floor lies at y = 600, the water at 668. Everything else is in game.js.
'use strict';
const LEVEL = (() => {
const F = DATA.floor, [g0, g1] = DATA.gap, [s0, s1] = DATA.shed;
return {
  start: 150, end: 3996,
  solids: [
    { x: -80, y: F, w: 1504, h: 200 }, { x: 1688, y: F, w: 976, h: 200 }, { x: 2664, y: F, w: g0 - 2664, h: 14 }, { x: g1, y: F, w: 4010 - g1, h: 14 },
    { x: 1016, y: 558, w: 134, h: 42 }, { x: 1150, y: 516, w: 134, h: 84 }, { x: 1284, y: 474, w: 134, h: 126 },            // containers
    { x: 1680, y: 430, w: 116, h: 16 }, { x: 1796, y: 430, w: 84, h: 6, name: 'glass' }, { x: 1880, y: 430, w: 780, h: 16 }, { x: s0, y: -900, w: s1 - s0, h: 1330 },      // roof, skylight, shed
    { x: 1688, y: 446, w: 20, h: 154 }, { x: 2620, y: 446, w: 24, h: 88 }, { x: 2620, y: 534, w: 10, h: 66, name: 'door' },     // walls and the door
    { x: 2230, y: 512, w: 330, h: 5, thin: true }, { x: 2470, y: 572, w: 34, h: 5, thin: true }, { x: 1912, y: 574, w: 32, h: 5, thin: true },    // she can jump up through these
  ],
  rings: [{ x: 1562, y: 322, reach: 282 }, { x: DATA.boom[0], y: DATA.boom[1], reach: 175 }],
  foes: [ // g: part of the stage (comes back with it), what, x, y, looks to
    [0, 'thug', 440, F, 1], [0, 'gun', 650, F, -1], [0, 'thug', 800, F, -1], [0, 'gun', 932, F, -1],
    [1, 'gun', 1388, 474, -1],
    [2, 'thug', 2032, F, 1], [2, 'thug', 2120, F, -1], [2, 'gun', 2206, F, -1], [2, 'smg', 2300, 512, -1], [2, 'thug', 2480, F, -1],
    [3, 'thug', 2790, F, 1], [3, 'gun', 2905, F, -1], [3, 'thug', 3010, F, -1], [3, 'smg', 3150, F, -1],
  ],
  drones: [[1, 1240, 432], [1, 1352, 392], [3, 3262, 512], [3, 3356, 486]],
  checks: [ // where she stands up again, and from where on that counts
    { x: 150, y: F, from: 0, word: 'quay' }, { x: 962, y: F, from: 968, word: 'yard' }, { x: 1838, y: F, from: 1740, inside: true, word: 'store' }, { x: 2690, y: F, from: 2672, word: 'pier' }, { x: 3444, y: F, from: 3424 },
  ],
  signs: [
    { x: 150, y: F - 74, keys: ['left', 'right'], text: 'run' }, { x: 350, y: F - 84, keys: ['X'], text: 'hit' }, { x: 545, y: F - 84, keys: ['C'], text: 'parry' }, { x: 730, y: F - 84, keys: ['shift', 'X'], text: 'dash' }, { x: 845, y: F - 108, keys: ['V'], text: 'hook' },
    { x: 975, y: F - 84, keys: ['Z'], text: 'jump' }, { x: 1378, y: 474 - 84, keys: ['V'], text: 'ring' },
    { x: 1860, y: F - 146, inside: true, text: 'big', keys: [], rows: [[['B'], 'anchor'], [['left', 'right', 'B'], 'cross'], [['C', 'B'], 'veil']] }, { x: g0 - 46, y: F - 84, keys: ['V'], text: 'ring' },
  ],
  arena: [3436, 3990], boss: 3790,
};
})();
