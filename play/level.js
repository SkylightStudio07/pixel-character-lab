// The pier, from left to right. x in px; the floor is at y = 148. Everything else is in game.js.
const FLOOR = 148;
const LEVEL = {
  width: 2440,
  start: 60,
  ground: [[-60, 520], [580, 900], [1080, 1300], [1560, 1800], [2070, 2500]],
  crates: [ // x, how many containers below it, width, colour
    [300, 0, 58, 'blue'], [358, 0, 72, 'teal'], [366, 1, 58, 'plum'],
    [1610, 0, 72, 'blue'], [1682, 0, 72, 'plum'], [1690, 1, 58, 'teal'], [1754, 0, 46, 'blue'], [1748, 1, 52, 'blue'], [1748, 2, 52, 'plum'],
  ],
  lamps: [1375, 1490], // x of the ring she can hook, 80 px above the floor
  drones: [
    { x: 690, y: 122 }, { x: 790, y: 104 },
    { x: 948, y: 120 }, { x: 1002, y: 116 }, { x: 1054, y: 122 },
    { x: 1262, y: 127, shoots: true },
  ],
  signs: [ // key caps that appear when she comes near
    { x: 110, y: 96, keys: ['left', 'right'] }, { x: 285, y: 84, keys: ['Z'] }, { x: 655, y: 84, keys: ['X'] }, { x: 895, y: 74, keys: ['Z', 'X'] },
    { x: 1130, y: 90, keys: ['C'] }, { x: 1775, y: 24, keys: ['Z', 'Z'] }, { x: 2130, y: 96, keys: ['shift'] },
  ],
  bench: 2230,
  mailbox: 2330,
};
