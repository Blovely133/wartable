// The ground of the battlefield in pieces: every hand of it near the eye, larger and larger triangles far away, nothing that stands behind you. Metres, but for the pieces, which are counted in paces.
// How it is cut: right-angled triangles, halved again and again along their longest side until they lie on the true ground closely enough (LEVELS). Two pieces of the same level fit together exactly.
// Nothing jumps where the levels change: every point knows how high the next coarser ground lies at its place and how that is shaded, and it walks over to it before the change comes (MELT). So the edges of two levels meet exactly, too.
import { THREE } from './gfx.js';
import { U } from './data.js';
/** e: how far a triangle may lie from the true ground at its middle, d: from how far away on a piece is drawn so, both in metres. From one d to the next lies at least the diagonal of a piece (of a tile for the last), or an edge would meet one two levels coarser. n: over how many paces its shading is evened out */
export const LEVELS = [{ e: .012, d: 0, n: 1 }, { e: .06, d: 18, n: 1 }, { e: .14, d: 51, n: 2 }, { e: .3, d: 116, n: 3 }];
/** for the shader: where the ground lies and how it is shaded, position and vN come out of it. Between 9 and 1.5 metres before its piece changes, a point walks over to the next level */
export const MELT = `attribute vec4 nrm, nrm2; vec3 ground(out vec3 n){ float k = smoothstep(nrm2.w * 200. - 9., nrm2.w * 200. - 1.5, distance(eye.xz, position.xz)); n = mix(nrm.xyz, nrm2.xyz, k); return position + vec3(0., nrm.w * k, 0.); }`;
/** the whole square, a piece and a tile of four pieces, in paces. The square is larger than the painted world: beyond the rim lies its last row over and over */
const S = 256, PIECE = 32, TILE = 64, n = S + 1;
const view = new THREE.Frustum(), both = new THREE.Matrix4();
/** Many stretches of one list of triangles in one draw call: whichever of them `on` names, in its order, as long as they lie before the eye, and each eye looks for itself. from: where every stretch begins, and at last where the list ends; balls: how far each reaches.
 *  three.js takes it for one of its BatchedMeshes and asks for no more than the fields below. Where the graphics card does not know such calls (WEBGL_multi_draw), one stretch is drawn after the other */
export class Stretches extends THREE.Mesh {
  constructor(geometry, material, from, balls, renderer) {
    super(geometry, material); geometry.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e3); material.allowOverride = false; this.frustumCulled = this.matrixAutoUpdate = this.visible = false; this.from = from; this.balls = balls; this.on = [];
    if (renderer?.extensions.get('WEBGL_multi_draw')?.multiDrawElementsWEBGL) this.isBatchedMesh = true; this._matricesTexture = this._indirectTexture = this._colorsTexture = this.colorTexture = null /* or three.js would look for another shader in every picture */; this._multiDrawStarts = new Int32Array(balls.length); this._multiDrawCounts = new Int32Array(balls.length); this._multiDrawCount = 0;
  }
  show(on) { this.on = on; this.visible = on.length > 0; }
  onBeforeRender(renderer, scene, cam, g) {
    view.setFromProjectionMatrix(both.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse), cam.coordinateSystem, cam.reversedDepth); const F = this.from, A = this._multiDrawStarts, C = this._multiDrawCounts, w = g.index.array.BYTES_PER_ELEMENT; let k = 0;
    for (const i of this.on) if (F[i + 1] > F[i] && view.intersectsSphere(this.balls[i])) { A[k] = F[i] * w; C[k++] = F[i + 1] - F[i]; } this._multiDrawCount = k; if (!this.isBatchedMesh) g.setDrawRange(k ? A[0] / w : 0, k ? C[0] : 0);
  }
  onAfterRender(renderer, scene, cam, g, m) { if (this.isBatchedMesh || !this._multiDrawCount) return; const w = g.index.array.BYTES_PER_ELEMENT; g.setDrawRange(0, Infinity); for (let i = 1; i < this._multiDrawCount; i++) renderer.renderBufferDirect(cam, scene, g, m, this, { start: this._multiDrawStarts[i] / w, count: this._multiDrawCounts[i] }); }
}
export class Ground {
  /** hAt: height in paces at a place in paces; rim: how far the painted world reaches */
  constructor(hAt, rim, material, root, renderer) {
    const H = this.H = new Float32Array(n * n), c = v => Math.max(-rim, Math.min(rim, v)); for (let z = 0; z < n; z++) for (let x = 0; x < n; x++) H[z * n + x] = hAt(c(x - S / 2), c(z - S / 2)) * U;
    this.pieces = []; this.tiles = []; this.levels = []; /** Stretches of others that go along: `fine` one for every piece, drawn while its tile is near; `wide` one for every tile, drawn while it is far away */ this.fine = []; this.wide = []; this.last = { x: 1e9, z: 0 }; /** a tile whose nearest place is farther away than this is drawn as a whole, in metres */ this.far = LEVELS[2].d; const E = this.errors(), P = S / PIECE, T = S / TILE;
    const box = (x, z, w) => { let lo = 1e9, hi = -1e9; for (let j = z; j <= z + w; j++) for (let i = x; i <= x + w; i++) { const h = H[j * n + i]; if (h < lo) lo = h; if (h > hi) hi = h; } return { x0: (x - S / 2) * U, z0: (z - S / 2) * U, x1: (x + w - S / 2) * U, z1: (z + w - S / 2) * U, ball: new THREE.Sphere(new THREE.Vector3((x + w / 2 - S / 2) * U, (lo + hi) / 2, (z + w / 2 - S / 2) * U), Math.hypot(w * U * .7072, (hi - lo) / 2 + .1)), l: 0, d: 0 }; };
    // tiles in rows, and the four pieces of a tile one after the other. i: which stretch it is
    for (let tz = 0; tz < T; tz++) for (let tx = 0; tx < T; tx++) { const t = box(tx * TILE, tz * TILE, TILE); t.pieces = []; t.far = false; t.i = this.tiles.push(t) - 1; for (let k = 0; k < 4; k++) { const p = box(tx * TILE + (k & 1) * PIECE, tz * TILE + (k >> 1) * PIECE, PIECE); p.tile = t; p.plants = []; t.pieces.push(p); p.i = this.pieces.push(p) - 1; } }
    LEVELS.forEach((L, l) => { const c = this.cut(E, l), g = new THREE.BufferGeometry(); g.setAttribute('position', c.pos); g.setAttribute('nrm', c.nrm); g.setAttribute('nrm2', c.nrm2); g.setIndex(c.index); const o = new Stretches(g, material, c.from, (l < 3 ? this.pieces : this.tiles).map(b => b.ball), renderer); o.renderOrder = .7 + l * .001; root.add(o); this.levels.push(o); });
    this.H = this.shades = null;
  }
  /** how far the ground lies from each triangle's longest side at its middle, and the worst of everything below it */
  errors() {
    const H = this.H, E = new Float32Array(n * n), all = S * S * 2 - 2, par = all - S * S, C = new Uint16Array(all * 4);
    for (let i = 0; i < all; i++) { let id = i + 2, ax = 0, ay = 0, bx = 0, by = 0, cx = 0, cy = 0; if (id & 1) bx = by = cx = S; else ax = ay = cy = S; while ((id >>= 1) > 1) { const mx = (ax + bx) >> 1, my = (ay + by) >> 1; if (id & 1) { bx = ax; by = ay; ax = cx; ay = cy; } else { ax = bx; ay = by; bx = cx; by = cy; } cx = mx; cy = my; } const k = i * 4; C[k] = ax; C[k + 1] = ay; C[k + 2] = bx; C[k + 3] = by; }
    for (let i = all - 1; i >= 0; i--) { const k = i * 4, ax = C[k], ay = C[k + 1], bx = C[k + 2], by = C[k + 3], mx = (ax + bx) >> 1, my = (ay + by) >> 1, cx = mx + my - ay, cy = my + ax - mx, m = my * n + mx; let e = Math.abs((H[ay * n + ax] + H[by * n + bx]) / 2 - H[m]); if (i < par) e = Math.max(e, E[((ay + cy) >> 1) * n + ((ax + cx) >> 1)], E[((by + cy) >> 1) * n + ((bx + cx) >> 1)]); if (e > E[m]) E[m] = e; }
    return E;
  }
  /** which way the ground faces, evened out over s paces to each side: three numbers a point */
  shade(s) { const H = this.H, N = new Float32Array(n * n * 3), c = v => v < 0 ? 0 : v > S ? S : v, y = 2 * s * U; for (let z = 0, k = 0; z < n; z++) for (let x = 0; x < n; x++, k += 3) { const a = H[z * n + c(x - s)] - H[z * n + c(x + s)], b = H[c(z - s) * n + x] - H[c(z + s) * n + x], d = 32767 / Math.sqrt(a * a + b * b + y * y); N[k] = a * d; N[k + 1] = y * d; N[k + 2] = b * d; } return N; }
  /** the whole ground at level l, piece after piece, the last level tile after tile */
  cut(E, l) {
    const H = this.H, up = Math.min(l + 1, 3), w = l < 3 ? PIECE : TILE, W2 = up < 3 ? PIECE : TILE, e1 = LEVELS[l].e, e2 = LEVELS[up].e, side = S / w, shades = this.shades ||= {}, A1 = shades[LEVELS[l].n] ||= this.shade(LEVELS[l].n), A2 = shades[LEVELS[up].n] ||= this.shade(LEVELS[up].n), end = l < 3 ? LEVELS[up].d / 200 * 32767 : 32767;
    const lists = Array.from({ length: side * side }, () => []), order = (x, z) => { const a = x / w | 0, b = z / w | 0; return w === TILE ? b * side + a : ((b >> 1) * (side >> 1) + (a >> 1)) * 4 + (b & 1) * 2 + (a & 1); }, over = [];
    // t: which triangle of the next level this one lies in, as soon as it is small enough for that level
    const cut = (ax, ay, bx, by, cx, cy, t) => {
      const mx = (ax + bx) >> 1, my = (ay + by) >> 1, e = E[my * n + mx], wide = Math.max(Math.max(ax, bx, cx) - Math.min(ax, bx, cx), Math.max(ay, by, cy) - Math.min(ay, by, cy)), one = Math.abs(ax - cx) + Math.abs(ay - cy) < 2 && Math.abs(bx - cx) + Math.abs(by - cy) < 2;
      if (t < 0 && (one || e <= e2 && wide <= W2)) { t = over.length; over.push(ay * n + ax, by * n + bx, cy * n + cx); }
      if (!one && (e > e1 || wide > w)) { cut(cx, cy, ax, ay, mx, my, t); cut(bx, by, cx, cy, mx, my, t); return; }
      const L = lists[order((ax + bx + cx) / 3, (ay + by + cy) / 3)], q = (by - ay) * (cx - ax) - (bx - ax) * (cy - ay) < 0; L.push(ay * n + ax, q ? cy * n + cx : by * n + bx, q ? by * n + bx : cy * n + cx, t); };
    cut(0, 0, S, S, S, 0, -1); cut(S, S, 0, 0, 0, S, -1);
    let many = 0, size = 0; for (const L of lists) size += L.length / 4 * 3; const slot = new Int32Array(n * n).fill(-1), P = new Float32Array(n * n * 3), N = new Int16Array(n * n * 4), M = new Int16Array(n * n * 4), I = new Uint32Array(size), from = [0]; let k = 0;
    /** the point q, and where it comes to lie on the triangle of the next level that holds it */
    const vertex = (q, t) => { if (slot[q] >= 0) return slot[q]; const x = q % n, z = (q - x) / n, a = over[t], b = over[t + 1], c = over[t + 2], X = a % n, Z = (a - X) / n, bx = b % n - X, bz = (b - b % n) / n - Z, cx = c % n - X, cz = (c - c % n) / n - Z, D = bx * cz - cx * bz, g = ((x - X) * cz - cx * (z - Z)) / D, f = (bx * (z - Z) - (x - X) * bz) / D, e = 1 - f - g, i = many * 3, j = many * 4, r = q * 3; P[i] = (x - S / 2) * U; P[i + 1] = H[q]; P[i + 2] = (z - S / 2) * U; for (let o = 0; o < 3; o++) { N[j + o] = A1[r + o]; M[j + o] = A2[a * 3 + o] * e + A2[b * 3 + o] * g + A2[c * 3 + o] * f; } N[j + 3] = Math.round((H[a] * e + H[b] * g + H[c] * f - H[q]) * 32767); M[j + 3] = end; return slot[q] = many++; };
    for (const T of lists) { for (let i = 0; i < T.length; i += 4) { const t = T[i + 3]; I[k++] = vertex(T[i], t); I[k++] = vertex(T[i + 1], t); I[k++] = vertex(T[i + 2], t); } from.push(k); }
    return { pos: new THREE.BufferAttribute(P.slice(0, many * 3), 3), nrm: new THREE.BufferAttribute(N.slice(0, many * 4), 4, true), nrm2: new THREE.BufferAttribute(M.slice(0, many * 4), 4, true), index: new THREE.BufferAttribute(many < 65536 ? new Uint16Array(I) : I, 1), from };
  }
  /** the piece in which this place lies, in metres. Its `plants` are filled by whoever puts something there */
  at(x, z) { const c = v => Math.max(0, Math.min(S - 1, v / U + S / 2 | 0)), a = c(x) / PIECE | 0, b = c(z) / PIECE | 0; return this.pieces[((b >> 1) * (S / TILE) + (a >> 1)) * 4 + (b & 1) * 2 + (a & 1)]; }
  /** Every picture. A tile that lies far enough away has one level as a whole, the others piece by piece, and the nearest are drawn first, because they hide what lies behind them. t.far says which it is, t.d and p.d how far away the nearest place of it is */
  frame(eye) {
    const w = this.last; if (Math.abs(eye.x - w.x) + Math.abs(eye.z - w.z) < .2) return; w.x = eye.x; w.z = eye.z; const on = LEVELS.map(() => []), near = (a, b) => a.d - b.d, ids = L => L.sort(near).map(b => b.i);
    const away = b => Math.hypot(Math.max(b.x0 - eye.x, 0, eye.x - b.x1), Math.max(b.z0 - eye.z, 0, eye.z - b.z1)), level = (b, most) => { let l = 0; b.d = away(b); while (l < most && b.d > LEVELS[l + 1].d - (b.l > l ? .5 : 0)) l++; return b.l = l; };
    for (const t of this.tiles) { t.far = level(t, 3) > 1; for (const p of t.pieces) { level(p, 2); if (t.far) p.l = 2; if (t.l < 3) on[p.l].push(p); } if (t.l > 2) on[3].push(t); }
    on.forEach((L, l) => this.levels[l].show(ids(L))); if (this.fine.length) { const L = ids(this.pieces.filter(p => !p.tile.far)); for (const o of this.fine) o.show(L); } if (this.wide.length) { const L = ids(this.tiles.filter(t => t.far)); for (const o of this.wide) o.show(L); }
  }
}
