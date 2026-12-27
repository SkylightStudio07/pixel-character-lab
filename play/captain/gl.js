// The picture. Everything is drawn on a small screen of whole pixels (about 640 x 360) and then enlarged: far layers, stage x light, people, water, rain, glow.
'use strict';
const PIC = (() => {
const canvas = document.getElementById('screen'), gl = canvas.getContext('webgl2', { alpha: false, antialias: false, depth: false, stencil: false, powerPreference: 'high-performance' });
if (!gl) return { ok: false };
const HEAD = `#version 300 es
precision highp float; precision highp int;
`, FULL = HEAD + `void main(){ vec2 p = vec2(gl_VertexID == 1 ? 3. : -1., gl_VertexID == 2 ? 3. : -1.); gl_Position = vec4(p, 0., 1.); }`;
const TOOLS = `
ivec2 fold(ivec2 p){ return p.x >= ${DATA.fold} ? ivec2(p.x - ${DATA.fold}, p.y + ${DATA.size[1]}) : p; }
bool out_(ivec2 p){ return p.x < 0 || p.y < 0 || p.x >= ${DATA.size[0]} || p.y >= ${DATA.size[1]}; }
float bayer(ivec2 p){ int x = p.x & 3, y = p.y & 3; int v = int[16](0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5)[y * 4 + x]; return (float(v) + .5) / 16.; }
vec3 tinted(vec3 c, vec4 t){ float g = (c.r + c.g + c.b) / 3.; return (c * (1. - t.a) + g * t.rgb * 1.5 * t.a) * (1. - .45 * t.a); }`;
function program(vs, fs) {
  const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o) + '\n' + s); gl.attachShader(p, o); }
  gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p)); const u = {}, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); for (let i = 0; i < n; i++) { const a = gl.getActiveUniform(p, i); u[a.name] = gl.getUniformLocation(p, a.name); } return { p, u };
}
// light: the baked lamps, times the gain; alpha carries the haze under the lamps
const pBase = program(FULL, HEAD + TOOLS + `uniform sampler2D light, haze; uniform ivec2 cam; uniform float gain, bolt, wet; out vec4 o;
void main(){ ivec2 p = ivec2(gl_FragCoord.xy) + cam; if (out_(p)) { o = vec4(.15, .17, .24, 0.) * gain; return; } ivec2 q = fold(p); vec3 l = texelFetch(light, q, 0).rgb * 255. / 96. * gain; float h = texelFetch(haze, q, 0).r * 255. / 112. * wet;
 bool room = p.y >= 446 && p.y < 600 && p.x >= 1708 && p.x < 2620; if (!room) l += bolt * .55 * vec3(.765, .816, 1.); o = vec4(l, h) / 2.5; }`);
const pLamp = program(FULL, HEAD + `uniform sampler2D lampl, lamph; uniform ivec2 at, cam; uniform float k, gain; out vec4 o;
void main(){ ivec2 p = ivec2(gl_FragCoord.xy) - at, w = ivec2(gl_FragCoord.xy) + cam; if (p.x < 0 || p.y < 0 || p.x >= 384 || p.y >= 159 || w.x < 1708 || w.x >= 2640) discard; o = vec4(texelFetch(lampl, p, 0).rgb * 255. / 96. * gain, w.y < 600 ? texelFetch(lamph, p, 0).r * 255. / 112. * .8 : 0.) * k / 2.5; }`);
const pGlow = program(HEAD + `uniform vec4 at; uniform vec2 size; void main(){ vec2 c = vec2((gl_VertexID & 1) * 2 - 1, (gl_VertexID >> 1) * 2 - 1); gl_Position = vec4((at.xy + c * at.z) / size * 2. - 1., 0., 1.); }`, HEAD + `uniform vec4 at; uniform vec3 col; out vec4 o;
void main(){ float d = distance(gl_FragCoord.xy, at.xy) / at.z; o = vec4(pow(max(0., 1. - d), 1.3) * at.w * col / 2.5, 0.); }`);
const pStage = program(FULL, HEAD + TOOLS + `uniform sampler2D back, solid, glow, lit; uniform ivec2 cam; uniform float gain; uniform vec4 tint; layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1;
void main(){ ivec2 s = ivec2(gl_FragCoord.xy), p = s + cam; vec4 LH = texelFetch(lit, s, 0) * 2.5; float b = bayer(p); vec3 L = min(floor(LH.rgb * 9. + b) / 9., 2.2); vec4 B = vec4(0.), G = B, S = B;
 if (!out_(p)) { ivec2 q = fold(p); B = texelFetch(back, q, 0); G = texelFetch(glow, q, 0); S = texelFetch(solid, q, 0); }
 vec3 c = B.rgb * L * B.a; float a = B.a; c = c * (1. - G.a) + G.rgb * G.a; a = a * (1. - G.a) + G.a; vec3 e = G.rgb * G.a * .8 * (1. - S.a); c = c * (1. - S.a) + S.rgb * L * S.a; a = a * (1. - S.a) + S.a;
 float h = floor(LH.a * 7. + b) / 7.; vec3 am = vec3(1., .745, .471); c += h * am * .15 * gain; e += h * am * .10 * gain; o0 = vec4(tinted(c, tint), a); o1 = vec4(e, a); }`);
// pictures and flat shapes; the colour is straight, the output is multiplied by alpha
const pDraw = program(HEAD + `layout(location = 0) in vec2 at; layout(location = 1) in vec2 uv; layout(location = 2) in vec4 col; layout(location = 3) in vec4 how; uniform vec2 size; uniform float flip; out vec2 t; out vec4 c; flat out vec4 h;
void main(){ vec2 p = at / size * 2. - 1.; gl_Position = vec4(p.x, p.y * flip, 0., 1.); t = uv; c = col; h = how; }`, HEAD + TOOLS + `uniform sampler2D tex; uniform vec4 tint; uniform float bright; in vec2 t; in vec4 c; flat in vec4 h; layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1;
void main(){ vec4 q = h.y > .5 ? vec4(1.) : texelFetch(tex, ivec2(floor(t)), 0); vec3 r = (h.z > .996 ? vec3(.95, .957, 1.) : mix(q.rgb * c.rgb, vec3(.043, .063, .188), h.z)) * bright; float a = q.a * c.a; r = tinted(r * a, tint); o0 = vec4(r, a * (1. - h.w)); o1 = vec4(r * h.x, a * (1. - h.w)); }`);
const pWater = program(FULL, HEAD + TOOLS + `uniform sampler2D scene, solid; uniform ivec2 cam, size; uniform float t, sea; out vec4 o;
void main(){ ivec2 s = ivec2(gl_FragCoord.xy), p = s + cam; o = vec4(texelFetch(scene, s, 0).rgb, 1.); if (float(p.y) < sea) return; if (!out_(p) && texelFetch(solid, fold(p), 0).a > .5) return;
 int top = int(sea) - cam.y; float ys = float(p.y); int d = max(s.y - top, 0); int src = clamp(top - 1 - int(float(d) * 1.6), 0, size.y - 1), jit = int(round(2.6 * sin(ys * .9 + t / 210.) + 1.8 * sin(ys * .37 - t / 330.))), x = ((s.x + jit) % size.x + size.x) % size.x;
 vec3 r = texelFetch(scene, ivec2(x, src), 0).rgb * .62 + vec3(.063, .102, .282) * .42; if ((p.y + int(t / 180.)) % 7 == 0) r *= .72; o = vec4(s.y == top ? vec3(.353, .424, .69) : r, 1.); }`);
const pBlur = program(FULL, HEAD + `uniform sampler2D tex; uniform vec2 step_; uniform float down; out vec4 o;
void main(){ if (down > 0.) { vec2 c = gl_FragCoord.xy * 4.; vec4 s = vec4(0.); for (int i = 0; i < 4; i++) s += texture(tex, (c + vec2(i & 1, i >> 1) * 2. - 1.) * step_); o = s / 4.; return; }
 float w[4] = float[4](3., 3., 2., 1.); vec4 s = texelFetch(tex, ivec2(gl_FragCoord.xy), 0) * 3.; ivec2 n = textureSize(tex, 0) - 1, d = ivec2(step_); for (int i = 1; i < 4; i++) s += w[i] * (texelFetch(tex, clamp(ivec2(gl_FragCoord.xy) + d * i, ivec2(0), n), 0) + texelFetch(tex, clamp(ivec2(gl_FragCoord.xy) - d * i, ivec2(0), n), 0)); o = s / 15.; }`);
const pLast = program(FULL, HEAD + `uniform sampler2D scene, bloom; uniform vec2 size, from, full; uniform float z, black, back, hurt, t, white; out vec4 o;
float rnd(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void main(){ vec2 s = vec2(gl_FragCoord.x, full.y - gl_FragCoord.y), p = floor(from + s / z); if (back > 0.) { float r = rnd(vec2(floor(p.y / 5.), floor(t / 50.))); p.x += floor((r - .5) * 26. * back * step(.55, r)); }
 vec2 q = clamp(p, vec2(0.), size - 1.); vec3 c = texelFetch(scene, ivec2(q), 0).rgb + texture(bloom, (q + .5) / size).rgb * .85; vec2 v = (p + .5 - size / 2.) / (size / 2.); float e = length(v); c *= 1. - .34 * pow(clamp(e - .55, 0., 1.), 1.5);
 if (hurt > 0.) c = mix(c, vec3(.55, .07, .16), hurt * clamp(e - .45, 0., 1.)); if (back > 0.) { float g = dot(c, vec3(.35, .5, .15)); c = mix(c, vec3(.75, .85, 1.25) * g, .75 * back); c *= 1. - .22 * back * step(.5, fract(p.y / 2.)); c += .10 * back * step(.985, rnd(vec2(p.y, floor(t / 30.)))); }
 o = vec4(mix(c, vec3(.875, .902, 1.), white) * (1. - black), 1.); }`);

// --- textures and targets -------------------------------------------------------------------------------------------
const tex = {}, F = {}; let W = 0, H = 0, Z = 1;
function filter(f) { gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, f); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, f); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); }
async function load() {
  gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
  await Promise.all(Object.entries(ART).map(async ([k, src]) => { const i = new Image(); i.src = src; await i.decode(); const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, i); filter(gl.NEAREST); tex[k] = { t, w: i.naturalWidth, h: i.naturalHeight }; }));
}
function target(name, w, h, n = 1, f = gl.NEAREST) {
  const o = F[name] || (F[name] = { f: gl.createFramebuffer(), t: Array.from({ length: n }, () => gl.createTexture()) }); o.w = w; o.h = h; gl.bindFramebuffer(gl.FRAMEBUFFER, o.f);
  o.t.forEach((t, i) => { gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null); filter(i === 1 ? gl.LINEAR : f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0 + i, gl.TEXTURE_2D, t, 0); }); gl.drawBuffers(o.t.map((_, i) => gl.COLOR_ATTACHMENT0 + i));
}
/** w x h pixels on the small screen, z dots of the real screen for each of them. */
function size(w, h, z) { if (w === W && h === H && z === Z) return; W = w; H = h; Z = z; canvas.width = w * z; canvas.height = h * z; target('light', w, h); target('scene', w, h, 2); target('wet', w, h); const a = Math.ceil(w / 4), b = Math.ceil(h / 4); target('b1', a, b, 1, gl.LINEAR); target('b2', a, b, 1, gl.LINEAR); }
const into = name => { const o = F[name]; gl.bindFramebuffer(gl.FRAMEBUFFER, o ? o.f : null); gl.viewport(0, 0, o ? o.w : canvas.width, o ? o.h : canvas.height); };
function use(p, t = {}, u = {}) {
  gl.useProgram(p.p); let i = 0; for (const [k, v] of Object.entries(t)) { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, v.t || v); gl.uniform1i(p.u[k], i++); }
  for (const [k, v] of Object.entries(u)) { const l = p.u[k]; if (l === undefined || l === null) continue; if (typeof v === 'number') gl.uniform1f(l, v); else if (v.int) gl.uniform2i(l, v.int[0], v.int[1]); else gl['uniform' + v.length + 'f'](l, ...v); }
}
const full = () => { gl.bindVertexArray(none); gl.drawArrays(gl.TRIANGLES, 0, 3); }, none = gl.createVertexArray();

// --- the list of shapes -----------------------------------------------------------------------------------------------
const MOST = 90000, buf = new ArrayBuffer(MOST * 24), f32 = new Float32Array(buf), u32 = new Uint32Array(buf), vao = gl.createVertexArray(), vbo = gl.createBuffer(); let n = 0;
gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, vbo); gl.bufferData(gl.ARRAY_BUFFER, MOST * 24, gl.DYNAMIC_DRAW); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 24, 0); gl.vertexAttribPointer(1, 2, gl.FLOAT, false, 24, 8); gl.vertexAttribPointer(2, 4, gl.UNSIGNED_BYTE, true, 24, 16); gl.vertexAttribPointer(3, 4, gl.UNSIGNED_BYTE, true, 24, 20); for (let i = 0; i < 4; i++) gl.enableVertexAttribArray(i);
const cols = new Map(); /** '#rrggbb', alpha 0..1 -> one number */
function col(c, a = 1) { let v = cols.get(c); if (v === undefined) { const q = parseInt(c.slice(1), 16); v = (q >> 16 & 255) | (q & 0xff00) | (q & 255) << 16; cols.set(c, v); } return (v | Math.round(255 * Math.max(0, Math.min(1, a))) << 24) >>> 0; }
const how = (shine = 0, flat = 0, dim = 0, add = 0) => (Math.round(shine * 255) | flat * 255 << 8 | Math.round(dim * 255) << 16 | add * 255 << 24) >>> 0;
function v(x, y, s, t, c, h) { if (n >= MOST) return; const i = n++ * 6; f32[i] = x; f32[i + 1] = y; f32[i + 2] = s; f32[i + 3] = t; u32[i + 4] = c; u32[i + 5] = h; }
const WHITE = 0xffffffff;
const pen = {
  /** A picture of the sheet with its left top corner at x, y. */
  pic(i, x, y, mirror, a = 1, shine = 0, dim = 0, c) {
    const [u, w0, w, h] = DATA.sprites[i], k = c === undefined ? (a === 1 ? WHITE : (0xffffff | Math.round(a * 255) << 24) >>> 0) : c, o = how(shine, 0, dim), u0 = mirror ? u + w : u, u1 = mirror ? u : u + w; if (x > W + 200 || y > H + 200 || x + w < -200 || y + h < -200) return;
    v(x, y, u0, w0, k, o); v(x + w, y, u1, w0, k, o); v(x, y + h, u0, w0 + h, k, o); v(x + w, y, u1, w0, k, o); v(x + w, y + h, u1, w0 + h, k, o); v(x, y + h, u0, w0 + h, k, o);
  },
  /** Only the first w columns of a picture. */
  some(i, x, y, w, a = 1) { const [u, t, w0, h] = DATA.sprites[i], c = (0xffffff | Math.round(a * 255) << 24) >>> 0; w = Math.min(w, w0); v(x, y, u, t, c, 0); v(x + w, y, u + w, t, c, 0); v(x, y + h, u, t + h, c, 0); v(x + w, y, u + w, t, c, 0); v(x + w, y + h, u + w, t + h, c, 0); v(x, y + h, u, t + h, c, 0); },
  part(x, y, w, h, u, t, o = 0) { v(x, y, u, t, WHITE, o); v(x + w, y, u + w, t, WHITE, o); v(x, y + h, u, t + h, WHITE, o); v(x + w, y, u + w, t, WHITE, o); v(x + w, y + h, u + w, t + h, WHITE, o); v(x, y + h, u, t + h, WHITE, o); },
  rect(x, y, w, h, c, shine = 0, add = 0) { const o = how(shine, 1, 0, add); v(x, y, 0, 0, c, o); v(x + w, y, 0, 0, c, o); v(x, y + h, 0, 0, c, o); v(x + w, y, 0, 0, c, o); v(x + w, y + h, 0, 0, c, o); v(x, y + h, 0, 0, c, o); },
  /** A flat shape seen from its first point (a fan). */
  fan(p, c, shine = 0, add = 0) { const o = how(shine, 1, 0, add); for (let i = 2; i < p.length; i++) { v(p[0][0] + .5, p[0][1] + .5, 0, 0, c, o); v(p[i - 1][0] + .5, p[i - 1][1] + .5, 0, 0, c, o); v(p[i][0] + .5, p[i][1] + .5, 0, 0, c, o); } },
  /** The band between two lines of points. */
  band(a, b, c, shine = 0) { const o = how(shine, 1); for (let i = 1; i < a.length; i++) { for (const q of [a[i - 1], a[i], b[i - 1], a[i], b[i], b[i - 1]]) v(q[0] + .5, q[1] + .5, 0, 0, c, o); } },
  /** A line without holes: one dot in every column or row. */
  line(x0, y0, x1, y1, c, w = 1, shine = 0) {
    x0 = Math.round(x0); y0 = Math.round(y0); x1 = Math.round(x1); y1 = Math.round(y1); const o = how(shine, 1), h = Math.floor(w / 2); let p;
    if (Math.abs(x1 - x0) >= Math.abs(y1 - y0)) { if (x1 < x0) [x0, y0, x1, y1] = [x1, y1, x0, y0]; p = [x0, y0 - h, x1 + 1, y1 - h, x0, y0 - h + w, x1 + 1, y1 - h + w]; } else { if (y1 < y0) [x0, y0, x1, y1] = [x1, y1, x0, y0]; p = [x0 - h, y0, x0 - h + w, y0, x1 - h, y1 + 1, x1 - h + w, y1 + 1]; }
    v(p[0], p[1], 0, 0, c, o); v(p[2], p[3], 0, 0, c, o); v(p[4], p[5], 0, 0, c, o); v(p[2], p[3], 0, 0, c, o); v(p[6], p[7], 0, 0, c, o); v(p[4], p[5], 0, 0, c, o);
  },
  disc(x, y, r, c, shine = 0, ry = r) { const m = r < 4 ? 8 : r < 12 ? 14 : 24, p = [[x, y]]; for (let i = 0; i <= m; i++) p.push([x + r * Math.cos(2 * Math.PI * i / m), y + ry * Math.sin(2 * Math.PI * i / m)]); pen.fan(p, c, shine); },
};
function flush(t, tint = [0, 0, 0, 0], bright = 1, screen = false) {
  if (!n) return; use(pDraw, { tex: t }, { size: [W, H], flip: screen ? -1 : 1, tint, bright }); gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, vbo); gl.bufferSubData(gl.ARRAY_BUFFER, 0, f32, 0, n * 6); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.drawArrays(gl.TRIANGLES, 0, n); gl.disable(gl.BLEND); PIC.count += n / 3; n = 0;
}

// --- one picture --------------------------------------------------------------------------------------------------------
/** o: cx cy t sky lamps lights gain bolt dusk rain tint | actors() weather() over() draw shapes | zoom {z, x, y}, black, back, hurt, white */
function shot(o) {
  PIC.count = 0; const cam = { int: [o.cx, o.cy] }, tint = o.tint || [0, 0, 0, 0], a = tex.atlas; gl.disable(gl.BLEND);
  into('light'); use(pBase, { light: tex.light, haze: tex.haze }, { cam, gain: o.gain, bolt: o.bolt, wet: .8 + .2 * o.rain }); full(); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE);
  if (o.cx < 2640 && o.cx + W > 1700) o.lamps.forEach((k, i) => { if (!k) return; use(pLamp, { lampl: tex.lampl, lamph: tex.lamph }, { at: { int: [[1980, 2170, 2360, 2530][i] - 192 - o.cx, 446 - o.cy] }, cam, k, gain: o.gain }); full(); });
  gl.bindVertexArray(none); for (const [x, y, r, c, k] of o.lights) { if (x + r < o.cx || x - r > o.cx + W || k <= 0) continue; const q = parseInt(c.slice(1), 16); use(pGlow, {}, { at: [x - o.cx, y - o.cy, r, k], size: [W, H], col: [(q >> 16 & 255) / 255, (q >> 8 & 255) / 255, (q & 255) / 255] }); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); }
  gl.disable(gl.BLEND);

  into('scene'); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); const day = (1 + .9 * o.bolt) * (1 - o.dusk), base = Math.round(DATA.floor - o.home - 265), dy = o.cy - o.home; n = 0;
  const layer = (name, x, y, glow = 0) => { const t = tex[name]; pen.part(0, y, W, t.h, x, 0, how(glow)); flush(t, tint, day); };
  layer(o.sky ? 'sky1' : 'sky0', 0, Math.min(0, base + Math.round(-dy * .03)));
  for (const k of o.sky ? ['sea', 'city'] : ['sea', 'city', 'cranes', 'stacks']) { const f = DATA.far[k], x = Math.max(0, Math.round(o.cx * f)), y = base + Math.round(-dy * f); layer(k, x, y); if (tex[k + '_g'] && !(k === 'city' && o.sky)) layer(k + '_g', x, y, .5 * (1 - o.dusk)); }
  o.air(base + Math.round(-dy * .12)); flush(a, tint, day); if (o.bolt) { pen.rect(0, 0, W, H, col('#aebcff', .55 * o.bolt), 0, 1); flush(a); }
  gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); use(pStage, { back: tex.back, solid: tex.solid, glow: tex.glow, lit: F.light.t[0] }, { cam, gain: o.gain, tint }); full(); gl.disable(gl.BLEND);
  o.actors(); flush(a);
  into('wet'); use(pWater, { scene: F.scene.t[0], solid: tex.solid }, { cam, size: { int: [W, H] }, t: o.t % 1e6, sea: DATA.sea }); full(); o.weather(); flush(a);
  into('b1'); use(pBlur, { tex: F.scene.t[1] }, { step_: [1 / W, 1 / H], down: 1 }); full(); into('b2'); use(pBlur, { tex: F.b1.t[0] }, { step_: [1, 0], down: 0 }); full(); into('b1'); use(pBlur, { tex: F.b2.t[0] }, { step_: [0, 1], down: 0 }); full();
  into(''); const q = o.zoom, z = q ? q.z : Z, w = W * Z / z, h = H * Z / z, from = q ? [Math.max(0, Math.min(W - w, Math.round(q.x - o.cx - w / 2))), Math.max(0, Math.min(H - h, Math.round(q.y - o.cy - h * .6)))] : [0, 0];
  use(pLast, { scene: F.wet.t[0], bloom: F.b1.t[0] }, { size: [W, H], from, full: [canvas.width, canvas.height], z, black: o.black, back: o.back, hurt: o.hurt, t: o.t % 1e5, white: o.white }); full(); o.over(); flush(a, undefined, 1, true);
}
return { ok: true, count: 0, load, size, shot, pen, col, get W() { return W; }, get H() { return H; }, get Z() { return Z; }, gl };
})();
