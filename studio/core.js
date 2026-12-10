// Compositing rule shared by the studio page and the node check. Mirrors dot.Sprite.part():
// each layer drops a 1px ring outside its own pixels (ink, or a softer colour chosen by what lies underneath), then its pixels.
function composite(doc, only) {
  const N = doc.size, out = new Map();
  for (const L of doc.layers) {
    if (L.hidden || (only && !only(L))) continue;
    const own = new Map();
    for (const k in L.px) { const [x, y] = k.split(',').map(Number); const X = x + (L.dx || 0), Y = y + (L.dy || 0); if (X >= 0 && Y >= 0 && X < N && Y < N) own.set(Y * N + X, L.px[k]); }
    if (L.ink) {
      const ring = new Set();                       // each ring pixel is decided once, from what was underneath before this layer
      for (const p of own.keys()) {
        const x = p % N, y = (p - x) / N;
        for (const [ax, ay] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
          const X = x + ax, Y = y + ay; if (X < 0 || Y < 0 || X >= N || Y >= N) continue;
          const q = Y * N + X; if (!own.has(q)) ring.add(q);
        }
      }
      for (const q of ring) { const under = out.get(q); out.set(q, (L.soft && under && L.soft[under]) || L.ink); }
    }
    for (const [p, c] of own) out.set(p, c);
  }
  return out;
}
if (typeof module !== 'undefined') module.exports = { composite };
