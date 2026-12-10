// @ts-check
// Knife girl: a 3/4-view, low-ready combat stance, 84 px tall on a 128x128 frame, built on createBiped + extra parts.
import { createApp, setFrame, withUrlEnv, bakeScene, Z, rampFrom, buildPalette, registerPalette,
  createBiped, VIEWS, sheetEnv, actorBoxes, loopSway, loopBump, loopBlink } from './engine/pixelcore.js';

const FRAME = { width: 128, height: 128 };                   // px:size  (new-project --size rewrites this line)
const S = setFrame(FRAME.width, FRAME.height), W = FRAME.width, H = FRAME.height;
const T = 1.6;                                               // idle loop seconds
const KEY = /** @type {[number, number]} */ ([-0.55, -0.83]);
const FIG_H = 84, FLOOR = 120, CX = 56;

const R_ = (a) => rampFrom(a, a.length);
const SKIN = R_([0xc4a69e, 0xe2cfc6, 0xf6ece6, 0xfffaf6]);
const HAIR = R_([0x6f6458, 0x9c8f80, 0xcbbfae, 0xe8ddcf, 0xf4eee6]);
const VEST = R_([0x14161a, 0x1d1f24, 0x2a2d33, 0x3c4048]);
const TROU = R_([0x1a1c20, 0x2c3037, 0x3c4048, 0x4c515a]);
const BOOT = R_([0x0a0b0d, 0x121316, 0x24272c]);
const STEEL = R_([0x6e7885, 0xa9b4c0, 0xe6edf3]);
const GREEN = R_([0x2a5c3a, 0x3f8a52, 0x8fd3a0]);
const HALO = R_([0x9d9588, 0xcfc6b8, 0xe2dbd0]);
const PAPER = rampFrom([0x7f8a99, 0x9aa5b3, 0xb7c1cc], 10);
registerPalette('knife', buildPalette({ ramps: [SKIN, HAIR, VEST, TROU, BOOT, STEEL, GREEN, HALO, PAPER] }));
const ENV = withUrlEnv({ palette: 'knife', ...sheetEnv({ key: KEY }) });
const BGC = PAPER[5];

const sc = (n) => n * FIG_H / 84;
const parts = {
  // behind everything
  halo: { ramp: HALO, layer: 'back', flat: true, seam: false },
  hairBack: { ramp: HAIR, layer: 'back', base: 2 },
  hairBack2: { ramp: HAIR, layer: 'back', base: 2, dim: 1 },
  // over the torso
  hips: { ramp: TROU, layer: 'body' },
  vest: { ramp: VEST, layer: 'body' },
  pocket: { ramp: VEST, layer: 'body', base: 2 },
  dark1: { ramp: BOOT, layer: 'body', base: 1 },
  // head layer, in order
  hairCap: { ramp: HAIR, layer: 'head', base: 2 },
  eyeW: { ramp: SKIN, layer: 'head', flat: true, base: 3, seam: false },
  eyeG: { ramp: GREEN, layer: 'head', flat: true, seam: false },
  eyeP: { ramp: GREEN, layer: 'head', flat: true, base: 0, seam: false },
  patch: { ramp: BOOT, layer: 'head', base: 1 },
  bangs: { ramp: HAIR, layer: 'head', base: 2 },
  bangs2: { ramp: HAIR, layer: 'head', base: 3 },
  lockSide: { ramp: HAIR, layer: 'head', base: 2 },
  lockSide2: { ramp: HAIR, layer: 'head', base: 2, dim: 1 },
  // in front
  pocketLeg: { ramp: TROU, layer: 'front', base: 2 },
  glove: { ramp: VEST, layer: 'front', base: 1 },
  blade: { ramp: STEEL, layer: 'front', base: 1 },
};
const K = { tie: 'dark1', belt: 'dark1', sheath: 'dark1', hilt: 'dark1', buckle: 'dark1', strap: 'patch', band: 'glove', gloveCuff: 'glove', grip: 'glove', guard: 'blade', haloIn: 'halo' };
const ANIM = { t: 0, T };
const P = (fig, k) => fig.part[K[k] || k];

/** extra parts, by layer */
function add(fig, J, layer) {
  const hU = J.headU, hV = J.headV, hr = J.headR;
  const t = ANIM.t, Tt = ANIM.T;
  const sway = loopSway(t, Tt, 1), sway2 = loopSway(t, Tt, 2, 0.3);
  const lean = sway * 1.2;
  if (layer === 'back') {
    // halo: a tilted ring behind and above the head, 1 px lines with a darker inner line
    const cu = hU - hr * 0.1, cv = hV + hr * 1.18, a = hr * 1.25, b = hr * 0.42, tilt = 0.18;
    fig.solid(0.2);
    const N = 22;
    let pu = 0, pv = 0;
    for (let i = 0; i <= N; i++) {
      const th = (i / N) * Math.PI * 2;
      const x = Math.cos(th) * a, y = Math.sin(th) * b;
      const u = cu + x * Math.cos(tilt) - y * Math.sin(tilt), v = cv + x * Math.sin(tilt) + y * Math.cos(tilt);
      if (i) { fig.capsule(pu, pv, u, v, 0.7, 0.7, P(fig, 'halo')); }
      pu = u; pv = v;
    }
    fig.solid(0);
    // long hair behind the shoulders: a big tapered mass + two shorter layers with swinging ends
    fig.solid(1);
    const bu = hU - hr * 0.55, bv = hV + hr * 0.05;
    fig.capsule(bu, bv, bu - sc(7) - lean * 0.3, J.hipV + sc(10), hr * 0.95, sc(5.2), P(fig, 'hairBack'));
    fig.capsule(bu + sc(3), bv - hr * 0.7, bu - sc(2) - lean * 0.6, J.hipV + sc(2) + sway2, sc(5.4), sc(3.6), P(fig, 'hairBack2'));
    fig.capsule(bu - sc(2), bv - hr * 0.5, bu - sc(12) - lean, J.hipV + sc(12) + sway2, sc(4.6), sc(2.6), P(fig, 'hairBack'));
    fig.solid(0);
  }
  if (layer === 'body') {
    const NV = J.shV[0] + sc(4.6), NU = sc(0.8);
    const wv = J.hipV + sc(8), sv = J.shV[0] + sc(0.2);
    fig.solid(0.94);
    // trouser hips under the belt
    fig.poly([-sc(10), sc(9.6), sc(9.6), -sc(10)], [wv, wv, J.hipV - sc(3), J.hipV - sc(3)], 4, P(fig, 'hips'));
    // vest: high-neck sleeveless, straps over bare shoulders, down to the belt
    const sv2 = NV - sc(2);
    fig.poly([-sc(10), sc(9.6), sc(9.6), -sc(10)], [wv + sc(10), wv + sc(10), wv, wv], 4, P(fig, 'vest'));
    fig.ellipse(-sc(0.5), (sv2 + wv) / 2 - sc(3), sc(9.2), (sv2 - wv) / 2 - sc(1), P(fig, 'vest'));
    fig.solid(0);
    // high collar
    fig.capsule(NU - sc(0.5), NV - sc(4), NU + sc(0.2), NV + sc(2.2), sc(3.4), sc(3.1), P(fig, 'vest'));
    // chest pockets (3/4: near one wide, far one narrow)
    const pv = J.chestV - sc(7);
    fig.solid(0.5);
    fig.poly([sc(0.5), sc(7.6), sc(7.6), sc(0.5)], [pv + sc(4), pv + sc(4), pv - sc(4), pv - sc(4)], 4, P(fig, 'pocket'));
    fig.poly([-sc(9), -sc(3.5), -sc(3.5), -sc(9)], [pv + sc(4), pv + sc(4), pv - sc(4), pv - sc(4)], 4, P(fig, 'pocket'));
    fig.solid(0);
    // tie from the collar down the chest
    fig.capsule(NU + sc(0.8), NV - sc(3.6), NU + sc(2.2), wv + sc(3), sc(1.6), sc(2.0), P(fig, 'tie'));
    // belt
    fig.solid(0.94);
    fig.poly([-sc(10), sc(9.7), sc(9.7), -sc(10)], [wv + sc(1.6), wv + sc(1.6), wv - sc(1.8), wv - sc(1.8)], 4, P(fig, 'belt'));
    fig.solid(0);
    // knife sheath at the back hip, hilt up
    fig.capsule(-sc(7), wv - sc(0.5), -sc(11.5), wv - sc(9), sc(1.9), sc(1.5), P(fig, 'sheath'));
    fig.capsule(-sc(6.6), wv + sc(1), -sc(5.9), wv + sc(5.4), sc(1.3), sc(1.2), P(fig, 'hilt'));
  }
  if (layer === 'head') {
    const front = fig.front;
    const ez = hr * 0.45;
    // hair: a cap over the top and the back of the head, leaving the face
    fig.solid(0.98);
    fig.ellipse(hU - hr * 0.2, hV + hr * 0.46, hr * 1.02, hr * 0.62, P(fig, 'hairCap'), -0.1);
    fig.ellipse(hU - hr * 0.62, hV - hr * 0.1, hr * 0.52, hr * 0.85, P(fig, 'hairCap'), 0);
    fig.solid(0);
    if (front > -0.2) {
      // visible green eye (near eye): white, iris, pupil
      fig.z(ez);
      fig.solid(0.4);
      const eu = hU + hr * 0.16, ev = hV - hr * 0.1;
      fig.ellipse(eu, ev, hr * 0.27, hr * 0.28, P(fig, 'eyeW'));
      fig.ellipse(eu + hr * 0.04, ev - hr * 0.02, hr * 0.2, hr * 0.26, P(fig, 'eyeG'));
      fig.capsule(eu + hr * 0.06, ev - hr * 0.12, eu + hr * 0.06, ev + hr * 0.04, 0.3, 0.3, P(fig, 'eyeP'));
      fig.solid(0);
      fig.z(0);
      // eyepatch over the far eye, strap running back under the hair
      fig.z(-ez * 0.5);
      fig.solid(0.4);
      fig.ellipse(hU + hr * 0.68, hV - hr * 0.1, hr * 0.2, hr * 0.23, P(fig, 'patch'), -0.2);
      fig.solid(0);
      fig.z(0);
      fig.capsule(hU + hr * 0.58, hV + hr * 0.1, hU - hr * 0.6, hV + hr * 0.3, 0.5, 0.5, P(fig, 'strap'));
    }
    // side-swept bangs: a sweep from the part across the forehead toward the patch side
    fig.solid(0.98);
    fig.capsule(hU - hr * 0.2, hV + hr * 0.85, hU + hr * 0.7, hV + hr * 0.12, hr * 0.34, hr * 0.17, P(fig, 'bangs'));
    fig.capsule(hU + hr * 0.15, hV + hr * 0.62, hU + hr * 0.42 + sway2 * 0.4, hV - hr * 0.3, hr * 0.16, hr * 0.09, P(fig, 'bangs2'));
    fig.solid(0);
    // long side lock falling in front of the near shoulder
    fig.z(sc(8));
    fig.solid(0.8);
    fig.capsule(hU - hr * 0.3, hV + hr * 0.1, hU - hr * 0.55 - lean * 0.2, J.chestV + sc(5), hr * 0.34, sc(2.0), P(fig, 'lockSide'));
    fig.capsule(hU - hr * 0.5, hV - hr * 0.2, hU - hr * 1.0 - lean * 0.4, J.chestV - sc(2) + sway2, sc(2.4), sc(1.6), P(fig, 'lockSide2'));
    fig.solid(0);
    fig.z(0);
  }
  if (layer === 'front') {
    // vest strap over the near shoulder
    fig.z(J.sz * 0.6); fig.solid(1);
    fig.capsule(sc(0.5), J.shV[0] + sc(3.2), J.shU[0] - sc(0.5), J.shV[0] + sc(0.6), sc(2.6), sc(2.9), P(fig, 'glove'));
    fig.solid(0);
    // armband on the near upper arm
    const sU = J.shU[0], sV = J.shV[0], eU = J.elU[0], eV = J.elV[0];
    fig.z(J.sz);
    fig.solid(1);
    fig.capsule(sU + (eU - sU) * 0.42, sV + (eV - sV) * 0.42, sU + (eU - sU) * 0.58, sV + (eV - sV) * 0.58, sc(3.1), sc(3.0), P(fig, 'band'));
    // near glove at the hand, with a cuff
    const hu0 = J.handU[0], hv0 = J.handV[0];
    fig.ellipse(hu0 + sc(0.4), hv0 - sc(0.2), sc(3.4), sc(3.2), P(fig, 'glove'));
    fig.capsule(hu0 - sc(3), hv0 - sc(1.6), hu0 - sc(1.4), hv0 - sc(0.8), sc(2.5), sc(2.5), P(fig, 'gloveCuff'));
    // combat knife: dark grip behind the fist, small guard, short steel blade up and forward
    const ang = 0.5 + loopSway(ANIM.t, ANIM.T, 1) * 0.04, ca = Math.cos(ang), sa = Math.sin(ang);
    const gu = hu0 - sc(2.4) * ca, gv = hv0 - sc(2.4) * sa;
    fig.capsule(gu, gv, hu0 + sc(1.6) * ca, hv0 + sc(1.6) * sa, sc(1.5), sc(1.5), P(fig, 'grip'));
    const bu = hu0 + sc(2.2) * ca, bv = hv0 + sc(2.2) * sa;
    fig.capsule(bu - sc(1.6) * -sa, bv - sc(1.6) * ca, bu + sc(1.6) * -sa, bv + sc(1.6) * ca, sc(0.9), sc(0.9), P(fig, 'guard'));
    const L = sc(11.5);
    fig.capsule(bu + sc(0.8) * ca, bv + sc(0.8) * sa, bu + L * ca, bv + L * sa, sc(1.8), sc(0.6), P(fig, 'blade'));
    fig.solid(0);
    // far glove (behind the near arm): drawn over the far hand
    fig.z(-J.sz);
    fig.solid(1);
    fig.ellipse(J.handU[1] + sc(0.3), J.handV[1] - sc(0.2), sc(3.2), sc(3.0), P(fig, 'glove'));
    fig.solid(0);
    fig.z(0);
  }
}

const makeRig = () => createBiped({
  H: FIG_H, head: 0.235, build: 0.82, hem: 0.34, sleeve: 'long',
  skin: SKIN, top: SKIN, legs: TROU, shoes: BOOT, hair: undefined, outline: 0x0b0a0e,
  eyes: false, light: KEY, z: Z.ACTOR, shadow: false, parts, add,
});
const RIG = makeRig();

/** @param {any} app */
const scene = (app) => ({
  camera: { x: 0, y: 0 },
  enter() {
    const baked = bakeScene({ seed: 1, view: [W, H], size: [W, H], layers: [{ name: 'surface', z: Z.SURFACE, parallax: 1 }],
      stages: [{ name: 'paper', paint(ctx) {
        const P = ctx.layers.surface;
        P.brush({ z: Z.WALL, occ: 0 }); P.rect(0, 0, W, H, BGC);
      } }] });
    app.renderer.setEnvironment(ENV);
    app.renderer.preloadPalette('knife');
    app.setLayers(baked);
  },
  /** @param {any} r */
  render(r) {
    ANIM.t = r.time;
    const p = RIG.pose, t = r.time;
    p.yaw = VIEWS.threeQuarter;
    p.legs = 'free';
    p.bow = 0.1;
    p.crouch = sc(3);
    p.feet[0] = sc(11); p.feet[1] = 0;         // near foot forward
    p.feet[2] = -sc(10); p.feet[3] = 0;        // far foot back
    p.breath = loopSway(t, T, 1);
    p.look = 0;
    p.hands[0] = sc(27); p.hands[1] = sc(41) + (loopSway(t, T, 1) > 0.4 ? 1 : 0);
    p.hands[2] = sc(12); p.hands[3] = sc(46);
    RIG.build();
    RIG.draw(r, CX, FLOOR, undefined, 'knifegirl');
  },
  drawUi() {},
  time() {},
  inspect: () => ({ warnings: [], figure: FIG_H, loop: T }),
  boxes: () => actorBoxes(),
});

const app = await createApp({ canvas: /** @type {HTMLCanvasElement} */ (document.getElementById('view')), ...FRAME, seed: 1,
  scenes: { main: scene }, initial: 'main' });
app.start();
