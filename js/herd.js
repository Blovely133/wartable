// Many kinds of things in one draw call. All their models lie in one shape, and one call draws many stretches of it (WEBGL_multi_draw), each as often as copies of that thing stand before you. So the woods near by are two calls instead of fifty (Herd), and stones, towers, barracks and rubble one instead of eight (js/places.js).
// The numbers of a copy cannot come as attributes: no call can say at which copy a stretch begins (WebGL 2 knows no base instance). They lie in a small picture, and every point knows which list is its own.
// Before each picture the lists are cut down to what the eyes really see. Whoever fills them (static() in js/field.js) looks far round, so that nothing is missing when the head turns; here the very eyes of this picture are asked, so nothing can come too late.
import { THREE } from './gfx.js';
import { W, mat } from './world.js';
/** The picture of the lists is WIDE points wide. In the first row of its own (ROW in the shader) a set of lists has HEAD points that say where each list begins: r for the first eye, g for the second; the rest of them is free for whoever needs it. SWAY: how far wind and cloth may reach beyond a model, in metres */
const WIDE = 2048, HEAD = 128, SWAY = .3;
/** ?single in the address: one call after the other as on a card without WEBGL_multi_draw. If the woods ever look wrong on some device, try that first */
const SINGLE = typeof location === 'object' && new URLSearchParams(location.search).has('single');
/** Goes into a shader: mine(q) reads the numbers of this copy out of list q, into vectors of these names. lot: which level is drawn, and for which eye */
export const reads = (...names) => /* glsl */`
#ifndef ROW
#define ROW 0
#endif
uniform highp sampler2D herd; uniform vec2 lot; vec4 ${names.join(', ')};
void mine(int q){ vec4 h = texelFetch(herd, ivec2(q, ROW), 0); int i = int(lot.y < .5 ? h.x : h.y) + ${names.length} * gl_InstanceID; ivec2 p = ivec2(i & ${WIDE - 1}, i / ${WIDE}); ${names.map((n, k) => `${n} = texelFetch(herd, p + ivec2(${k}, 0), 0);`).join(' ')} }`;
const view = new THREE.Frustum(), both = new THREE.Matrix4(), one = [null];
/** The picture itself. All sets of lists on the field lie in one, below each other, so that it is bound once and sent once */
export class Page {
  constructor(rows) { this.lists = []; this.rows = 0; this.frame = -1; this.r = null; this.data = new THREE.DataTexture(new Float32Array(WIDE * rows * 4), WIDE, rows, THREE.RGBAFormat, THREE.FloatType); this.data.needsUpdate = true; }
  /** Puts something into root that draws nothing. three.js asks it (as one of those things that have levels, LOD) when the eyes of this picture are known and nothing is drawn yet: that is the time to make the lists and to send them. In the middle of a picture the headset's card might have to begin its work anew for it */
  watch(root) { const o = new THREE.Object3D(); o.isLOD = o.autoUpdate = true; o.matrixAutoUpdate = false; o.update = cam => { const r = this.r; if (!r) return; this.frame = r.info.render.frame + 1; one[0] = cam; if (this.turn(cam.isArrayCamera ? cam.cameras : one)) r.initTexture(this.data); }; root.add(o); }
  /** once for every picture: who stands before which eye. Says whether the picture of the lists has changed */
  turn(cams) { const t = this.data, whole = !!this.r && this.r.properties.get(t).__webglTexture === undefined /* not on the card yet, or no longer: then all of it has to go there, not only what is new */; let news = false; for (const l of this.lists) { const end = l.choose(cams); if (!end) continue; if (!news) { news = true; t.clearUpdateRanges(); } for (let y = l.row * WIDE; y < end; y += WIDE) t.addUpdateRange(y * 4, Math.min(WIDE, end - y) * 4); } if (whole) t.clearUpdateRanges(); if (news || whole) t.needsUpdate = true; return news || whole; }
}
/** Stands where a Pool stood (js/field.js): whoever fills the lists calls add and flush. The numbers begin with x y z, a turn and a size */
class Flock {
  constructor(lists, cap) { const w = this.w = lists.deep * 4; this.lists = lists; this.cap = cap; this.n = this.count = 0; this.b = { array: new Float32Array(cap * w) }; /** the copies in the order they are drawn, and who sees each: 1 the first eye, 2 the second, 3 both */ this.key = new Float64Array(cap); this.eyes = new Uint8Array(cap); /** a ball round the model: how high its middle lies and how far it reaches */ this.mid = this.far = 0; /** its lists in the picture */ this.at = []; this.many = [0, 0]; this.near = 1e9; this.parts = []; }
  add(x, y, z, r, s, a, b, c, d, e, f, g) { if (this.n >= this.cap) return; const o = this.n++ * this.w, A = this.b.array; A[o] = x; A[o + 1] = y; A[o + 2] = z; A[o + 3] = r; A[o + 4] = s; A[o + 5] = a; A[o + 6] = b; A[o + 7] = c; if (this.w > 8) { A[o + 8] = d; A[o + 9] = e; A[o + 10] = f; A[o + 11] = g; } }
  flush() {
    const n = this.n, A = this.b.array, K = this.key, w = this.w; for (const p of this.parts) p.of.stand += n - this.count; this.count = n; this.n = 0; this.lists.fresh = true; if (!this.lists.sorted) { for (let i = 0; i < n; i++) K[i] = i; return n; }
    // the nearest first, because what is hidden need not be painted
    this.near = 1e9; if (!n) return 0; const e = W.eye.value; for (let i = 0; i < n; i++) { const x = A[i * w] - e.x, z = A[i * w + 2] - e.z; K[i] = Math.round((x * x + z * z) * 64) * 4096 + i; } if (n > 48) K.subarray(0, n).sort(); else for (let i = 1; i < n; i++) { const v = K[i]; let j = i; while (j && K[j - 1] > v) { K[j] = K[j - 1]; j--; } K[j] = v; }
    this.near = K[0]; for (let i = 0; i < n; i++) K[i] %= 4096; return n;
  }
  /** for tests/places.mjs, which asks a list how many copies it draws */
  get o() { return { geometry: { instanceCount: this.count } }; }
}
export class Lists {
  /** page: the picture they lie in; deep: how many vectors belong to a copy; rows: how many rows of the picture they get; all: do not ask who is before the eyes (the war table); sorted: the nearest first */
  constructor(page, deep, rows, { all = false, sorted = false } = {}) { this.page = page; this.deep = deep; this.row = page.rows; page.rows += rows; this.end = WIDE * page.rows; page.lists.push(this); this.all = all; this.sorted = sorted; this.flocks = []; this.meshes = []; this.fresh = true; this.L = new Float64Array(48); }
  /** for whoever keeps numbers of a list in the first row: writes them at point x */
  note(x, ...v) { this.page.data.image.data.set(v, (this.row * WIDE + x) * 4); }
  flock(cap) { const f = new Flock(this, cap); this.flocks.push(f); return f; }
  /** One thing that is drawn. sorts: [level, stretches] in their order, a stretch: { flock, first, count }, where in the shape's index it lies */
  mesh(root, g, m, sorts, order) {
    const o = new THREE.Mesh(g, m), w = g.index.array.BYTES_PER_ELEMENT, type = w === 4 ? 5125 : 5123; let stand = 0; g.instanceCount = 0; /* three.js makes everything ready and draws nothing, we do */ g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e4); o.frustumCulled = o.matrixAutoUpdate = o.visible = false; o.renderOrder = order; Object.defineProperty(o, 'stand', { get: () => stand, set: v => { stand = v; o.visible = v > 0; } });
    o.sorts = sorts.filter(s => s[1].length).map(([lev, parts]) => { const row = () => new Int32Array(parts.length); for (const p of parts) { p.of = o; p.start = p.first * w; p.flock.parts.push(p); } return { lev, parts, n: [0, 0], sum: [0, 0], count: [row(), row()], start: [row(), row()], many: [row(), row()] }; });
    let eye = 0, at = null, of = null; o.onBeforeRender = (r, scene, cam, _, now) => { if (now === m) eye = this.look(r, cam); };
    o.onAfterRender = (r, scene, cam, _, now) => { if (now !== m) return; const gl = r.getContext(), p = r.properties.get(m).currentProgram.program, x = SINGLE ? null : r.extensions.get('WEBGL_multi_draw'); if (of !== p) { of = p; at = gl.getUniformLocation(p, 'lot'); }
      for (const s of o.sorts) { const n = s.n[eye]; if (!n) continue; gl.uniform2f(at, s.lev, eye); if (x) x.multiDrawElementsInstancedWEBGL(4, s.count[eye], 0, type, s.start[eye], 0, s.many[eye], 0, n); else for (let i = 0; i < n; i++) gl.drawElementsInstanced(4, s.count[eye][i], type, s.start[eye][i], s.many[eye][i]); r.info.update(s.sum[eye], 4, 1); } };
    this.meshes.push(o); root.add(o); return o;
  }
  /** which eye is asking? If nobody watched (see Page), the first who asks in a picture has all lists made */
  look(r, cam) { const all = r.xr.isPresenting ? r.xr.getCamera().cameras : null, e = all ? all.indexOf(cam) : -1, f = r.info.render.frame, p = this.page; p.r = r; if (f !== p.frame) { p.frame = f; one[0] = cam; p.turn(e < 0 ? one : all); } return e > 0 ? 1 : 0; }
  /** gives back how far the picture has changed, or 0 */
  choose(cams) {
    const every = this.all || cams.length > 2, two = every ? 0 : cams.length, L = this.L, w = this.deep * 4, D = this.page.data.image.data, top = this.row * WIDE; let k = 0, at = top + HEAD, news = false; for (let e = 0; e < two; e++) { const c = cams[e]; view.setFromProjectionMatrix(both.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse), c.coordinateSystem, c.reversedDepth); for (const p of view.planes) { L[k++] = p.normal.x; L[k++] = p.normal.y; L[k++] = p.normal.z; L[k++] = p.constant; } }
    for (const f of this.flocks) {
      const n = f.count, A = f.b.array, K = f.key, E = f.eyes; let l = 0, b = 0, r = 0; for (let i = 0; i < n; i++) { let v = every ? 3 : 0; if (two) { const o = K[i] * w, s = A[o + 4], x = A[o], y = A[o + 1] + f.mid * s, z = A[o + 2], far = -f.far * s - SWAY; for (let e = 0; e < two; e++) { let q = e * 24; const end = q + 24; while (q < end && L[q] * x + L[q + 1] * y + L[q + 2] * z + L[q + 3] > far) q += 4; if (q === end) v |= 1 << e; } } E[i] = v; if (v === 1) l++; else if (v === 3) b++; else if (v) r++; }
      // first what only the first eye sees, then what both see, then what only the second one sees: so each has one run of them
      if (at + this.deep * (l + b + r) > this.end) l = b = r = 0; f.many[0] = l + b; f.many[1] = b + r; if (!(l + b + r)) continue; const first = at, second = at + this.deep * l; for (const h of f.at) { const o = (top + h) * 4; if (D[o] !== first || D[o + 1] !== second) { D[o] = first; D[o + 1] = second; news = true; } }
      let pl = at * 4, pb = pl + w * l, pr = pb + w * b; at += this.deep * (l + b + r); for (let i = 0; i < n; i++) { const v = E[i]; if (!v) continue; let to; if (v === 1) { to = pl; pl += w; } else if (v === 3) { to = pb; pb += w; } else { to = pr; pr += w; } const o = K[i] * w; for (let j = 0; j < w; j++) if (D[to + j] !== A[o + j]) { D[to + j] = A[o + j]; news = true; } }
    }
    for (const o of this.meshes) for (const s of o.sorts) { if (this.fresh && this.sorted) s.parts.sort((a, b) => a.flock.near - b.flock.near); for (let e = 0; e < 2; e++) { let n = 0, sum = 0; for (const p of s.parts) { const m = p.flock.many[e]; if (!m) continue; s.count[e][n] = p.count; s.start[e][n] = p.start; s.many[e][n++] = m; sum += p.count * m; } s.n[e] = n; s.sum[e] = sum; } } this.fresh = false; return news ? at : 0;
  }
}
/** Goes before the shaders of the woods. aN: which way the point faces, and its list; the one after it is for level 3, the same model while it goes (see NATURE in js/field.js) */
export const HERD = /* glsl */`
#ifdef HERD
attribute vec4 aX, aN; uniform float uT; const float uS = 1.; const vec3 uC = vec3(0.); ${reads('iA', 'iB')}
#define nrm aN.xyz
#define lev lot.x
#define MINE mine(int(aN.w * 127. + .5) + (lev > 2.5 ? 1 : 0));
#else
attribute vec4 aX, iA, iB; attribute vec3 nrm; uniform float uS, uT, lev; uniform vec3 uC;
#define MINE
#endif
`;
/** The woods near by: every kind of tree, bush, rock and mark. What is solid is one call, what is cut out of pictures of leaves another */
export class Herd extends Lists {
  /** shaders: NATURE of js/field.js, paint: its sheets and what all kinds share. page, rows: see Lists */
  constructor(page, root, shaders, paint, rows = 4) {
    super(page, 2, rows, { sorted: true }); const herd = this; this.root = root; this.shaders = shaders; this.paint = paint; this.parts = []; this.kinds = new Map(); this.used = 0;
    /** called like the Pool of js/field.js */ this.Pool = function (g, m, cap) { return herd.flock(cap); };
    /** level l of the model d for the copies in a flock. cut: its leaves are cut out of a picture. 0: what is solid, 1: the leaves, 2: the simpler model, 3: 0 and 1 at once, 4: a list of triangles somebody made himself (d.simple). lev: what the shader takes it for */
    this.part = (d, flock, l, cut, lev = l) => { if (!(l === 4 ? d.simple.length : d.lod[l][1])) return; let k = this.kinds.get(d); if (!k) this.kinds.set(d, k = {}); const own = l === 2 || l === 4 ? l : 0; if (k[own] === undefined) { k[own] = this.used; this.used += own ? 1 : 2; } const at = k[own] + +(l === 3); if (!flock.at.includes(at)) flock.at.push(at); this.parts.push({ d, flock, l, lev, cut: !!cut, first: 0, count: 0 }); };
  }
  /** everybody has come: one shape out of all their models, and what is drawn of it: [name, are its leaves cut out, how it is painted, its place in the order of painting] */
  seal(bin, looks = [['plant', false, {}, -1], ['leaves', true, { side: THREE.DoubleSide, alphaToCoverage: true }, .5]]) {
    if (this.used > HEAD) throw new Error(`js/herd.js: ${this.used} lists, but there is room for ${HEAD}: let some kinds share one, or give HEAD and the last number of aN more room`);
    const ds = [...this.kinds.keys()], all = ds.reduce((s, d) => s + d.n * 2, 0) /* at most, what is too much is cut off below */, T = Math.max(...ds.map(d => d.us)), P = new Float32Array(all * 3), N = new Int8Array(all * 4), V = new Int16Array(all * 2), X = new Uint8Array(all * 4), I = []; let v = 0;
    for (const [d, lists] of this.kinds) {
      const b = d.bin || bin, p = new Int16Array(b, d.p, d.n * 4), nm = new Int8Array(b, d.nm, d.n * 4), uv = new Int16Array(b, d.uv, d.n * 2), x = new Uint8Array(b, d.x, d.n * 4), laid = {}, of = {}, mine = this.parts.filter(q => q.d === d); let lo = 1e9, hi = -1e9;
      const lay = l => { if (laid[l]) return laid[l]; const own = l === 2 || l === 4 ? l : 0, at = I.length, slot = of[own] ||= new Int32Array(d.n).fill(-1), T3 = l === 4 ? d.simple : new Uint16Array(b, d.lod[l][0], d.lod[l][1]); for (const i of T3) { let k = slot[i]; if (k < 0) { k = slot[i] = v++; for (let a = 0; a < 3; a++) { P[k * 3 + a] = Math.max(p[i * 4 + a] / 32767, -1) * d.s + d.c[a]; N[k * 4 + a] = nm[i * 4 + a]; } N[k * 4 + 3] = lists[own]; V[k * 2] = uv[i * 2] * d.us / T; V[k * 2 + 1] = uv[i * 2 + 1] * d.us / T; for (let a = 0; a < 4; a++) X[k * 4 + a] = x[i * 4 + a]; lo = Math.min(lo, P[k * 3 + 1]); hi = Math.max(hi, P[k * 3 + 1]); } I.push(k); } return laid[l] = [at, T3.length]; };
      // level 3 is 0 and 1 one after the other, so those need no list of their own
      const from = v; if (mine.some(q => q.l === 3)) { const [at] = lay(3); laid[0] = [at, d.lod[0][1]]; if (d.lod[1][0] === d.lod[0][0] + 2 * d.lod[0][1]) laid[1] = [at + d.lod[0][1], d.lod[1][1]]; } for (const q of mine) [q.first, q.count] = lay(q.l);
      const mid = (lo + hi) / 2; let far = 0; for (let k = from; k < v; k++) far = Math.max(far, Math.hypot(P[k * 3], P[k * 3 + 1] - mid, P[k * 3 + 2])); for (const q of mine) { q.flock.mid = mid; q.flock.far = far; }
    }
    const g = new THREE.InstancedBufferGeometry(), at = (A, s, n) => new THREE.BufferAttribute(A.slice(0, v * s), s, n); g.setAttribute('position', at(P, 3, false)); g.setAttribute('aN', at(N, 4, true)); g.setAttribute('uv', at(V, 2, true)); g.setAttribute('aX', at(X, 4, false)); g.setIndex(new THREE.BufferAttribute(v > 65535 ? new Uint32Array(I) : new Uint16Array(I), 1));
    // the simpler models first, then the leaves of the near ones, then the near ones while they go: that was always their order
    const own = { ...this.paint, uT: { value: T }, herd: { value: this.page.data } }; for (const [name, cut, params, order] of looks) this.mesh(this.root, g, mat(name, ...this.shaders, own, { ...params, defines: { HERD: 1, ROW: this.row, ...(cut ? { CUT: 1 } : {}) } }), [0, 2, 1, 3].map(l => [l, this.parts.filter(p => p.cut === cut && p.lev === l)]), order);
  }
}
