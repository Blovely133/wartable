// The big things one steers by: one on every hill, one at each end of the river, and a mark of its own along each lane. tools/art/marks.py makes them, says where they stand and packs them into assets/fp/marks.bin.gz.
// Everybody is drawn with the paint and the shader of the woods (NATURE in js/field.js, WOOD in js/diorama.js). Near by each is a model of its own; the simpler ones for far away lie in one mesh and are one draw call. Only the great oak is always drawn by itself, for the leaves of its crown are cut out.
import { THREE } from './gfx.js';
import { U, mat } from './world.js';
/** For the shaders: what cloth and old bone look like. Both wear the long fibres of the grey bark (layer 1 of the woods' paint) and are layers 10 and 11 in the models. Layer 7 is stone */
const v = a => `vec3(${a.map(n => n.toFixed(3))})`; export const DYED = `vec3 dyed(float l, float s){ return l > 10.5 ? ${v([3.0, 2.75, 1.75])} : s > .5 && s < 1.5 ? ${v([.74, .60, 1.34])} : ${v([.46, 1.80, 1.62])}; }\n`;
/** metres that a whole number in the merged mesh stands for, see `whole` */
const WIDE = 20;
export async function loadMarks(get) {
  const b = await get('fp/marks.bin'), n = new DataView(b).getUint32(0, true), J = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))), o = 4 + n;
  for (const k of J.kinds) { for (const a of ['p', 'nm', 'uv', 'x']) k[a] += o; for (const l of k.lod) l[0] += o; k.bin = b; } J.list = J.at.map(([k, x, z, r, side, y]) => ({ k, d: J.kinds[k], x, z, r, side, y, alone: J.kinds[k].name === 'oak' })); return J;
}
/** where trees and bushes make room for a mark: a function that says of a place in paces whether a mark stands there. rules: a tree the rules know gives way only to the marks of the hills */
export function room(J) { const L = J.list.flatMap(t => { const c = Math.cos(t.r), s = Math.sin(t.r); return (t.d.feet || [[0, 0]]).map(([a, b]) => [t.x + (c * a + s * b) / U, t.z + (c * b - s * a) / U, t.d.clear / U, t.d.hill]); }); return (x, z, rules) => L.some(q => (q[3] || !rules) && Math.hypot(q[0] - x, q[1] - z) < q[2]); }
/** The simple models of all marks but the oak in one mesh. Every point knows its mark's place and size as a copy in a Pool does, so the same shaders draw it: spot(mark) gives the eight numbers. What such a shader needs besides is in `whole.sizes` */
const bare = d => { const x = new Uint8Array(d.bin, d.x, d.n * 4), I = new Uint16Array(d.bin, ...d.lod[2]); return I.filter((_, i) => { const l = x[I[i - i % 3] * 4]; return l < 3 || l > 6; }); };
export function whole(J, spot) {
  const f = J.flat ||= (() => { const o = { p: [], nm: [], uv: [], x: [], of: [], I: [] }; J.list.forEach((t, m) => { if (t.alone) return; const d = t.d, p = new Int16Array(d.bin, d.p, d.n * 4), nm = new Int8Array(d.bin, d.nm, d.n * 4), uv = new Int16Array(d.bin, d.uv, d.n * 2), x = new Uint8Array(d.bin, d.x, d.n * 4), I = new Uint16Array(d.bin, ...d.lod[2]), slot = new Map(); for (let i = 0; i < I.length; i += 3) { const l = x[I[i] * 4]; if (l > 2 && l < 7) continue; for (let j = 0; j < 3; j++) { const v = I[i + j]; let q = slot.get(v); if (q === undefined) { slot.set(v, q = o.of.length); o.of.push(m); for (let a = 0; a < 3; a++) o.p.push((p[v * 4 + a] * d.s + d.c[a] * 32767) / WIDE); o.p.push(0); o.nm.push(nm[v * 4], nm[v * 4 + 1], nm[v * 4 + 2], 0); o.uv.push(uv[v * 2], uv[v * 2 + 1]); o.x.push(x[v * 4], x[v * 4 + 1], x[v * 4 + 2], x[v * 4 + 3]); } o.I.push(q); } } });
    const at = (A, s, n) => new THREE.BufferAttribute(A, s, n); return { of: o.of, index: at(new Uint16Array(o.I), 1), position: at(new Int16Array(o.p), 4, true), nrm: at(new Int8Array(o.nm), 4, true), uv: at(new Int16Array(o.uv), 2, true), aX: at(new Uint8Array(o.x), 4, false) }; })();
  const g = new THREE.BufferGeometry(), S = J.list.map(spot), A = new Float32Array(f.of.length * 8); f.of.forEach((m, i) => A.set(S[m], i * 8)); const b = new THREE.InterleavedBuffer(A, 8); for (const k of ['position', 'nrm', 'uv', 'aX']) g.setAttribute(k, f[k]); g.setAttribute('iA', new THREE.InterleavedBufferAttribute(b, 4, 0)); g.setAttribute('iB', new THREE.InterleavedBufferAttribute(b, 4, 4)); g.setIndex(f.index); return g;
}
whole.sizes = () => ({ uS: { value: WIDE }, uC: { value: new THREE.Vector3() }, uT: { value: 8 } });
/** The water that falls out of the broken bridge: a tube that is clearest where one looks through its middle, with long pale streaks that sink slowly. Wide and thin as spray at the bottom */
const FALL = [`attribute vec2 aF; varying vec3 vW; varying vec3 vN; varying vec2 vF; void main(){ vW = position; vN = normal; vF = aF; gl_Position = projectionMatrix * viewMatrix * vec4(position, 1.); }`, `
uniform sampler2D detail; varying vec3 vW; varying vec3 vN; varying vec2 vF; void main(){
  float h = vF.y, a = texture2D(detail, vec2(vF.x * .55, h * .045 + time * .16)).r, b = texture2D(detail, vec2(vF.x * 1.3 + .3, h * .11 + time * .27)).r, m = a * .62 + b * .38, spray = smoothstep(3.6, 0., h), edge = abs(dot(normalize(vN), normalize(eye - vW)));
  float al = smoothstep(.02, .62, edge) * mix(.58 + .62 * smoothstep(.40, .62, m), .30, spray) * smoothstep(18.9, 18.3, h) * smoothstep(-.1, .9, h); vec3 c = mix(vec3(.17,.30,.30), vec3(.62,.74,.73), smoothstep(.36, .66, m) * .8 + spray * .3) * (skyCol * 1.05 + keyCol * .42);
  gl_FragColor = vec4(finish(air(c, vW)), clamp(al, 0., .92)); }`];
export class Marks {
  /** field: on whose ground they stand; Pool: what js/field.js keeps its copies in; part(d, pool, l, cut): puts level l of the model d into a pool; shaders: NATURE; paint: its sheets; near: a uniform for how good the picture is, see `frame` */
  constructor(J, field, Pool, part, shaders, paint, near) {
    const root = field.root, many = J.kinds.map((_, k) => J.list.filter(t => t.k === k).length); this.near = near;
    this.list = J.list.map(t => { const d = t.d, q = d.feet ? 12 : d.clear * .6, low = Math.min(...[0, 1, 2, 3, 4, 5, 6, 7].map(i => field.hAt(t.x + Math.cos(i * .7854) * q / U * .6, t.z + Math.sin(i * .7854) * q / U * .6))) * U; return { ...t, x: t.x * U, z: t.z * U, y: t.y ?? Math.min(field.hAt(t.x, t.z) * U, low + .25) - .05, t: d.leaf || 0, wide: Math.hypot(d.c[0], d.c[2]) + d.s }; });
    this.pools = J.kinds.map((d, k) => { const a = new Pool(null, null, many[k], root), b = new Pool(null, null, many[k], root); part(d, a, 0, 0); part(d, a, 1, 1); if (d.name === 'oak') part(d, b, 2, d.thin); return [a, b]; });
    /** the simple model of each kind, without its leaves as in `whole`. The oak has one of its own above */ this.simple = J.kinds.map((d, k) => { if (d.name === 'oak') return null; const p = new Pool(null, null, many[k], root); d.simple = bare(d); part(d, p, 4, 0, 0); return p; });
    const b = this.list.find(t => t.d.name === 'bridge'); if (b) this.fall(b, root, field.detail);
  }
  /** called when the lists of the plants are made anew. seen: field.js knows what stands before you; q: how good the picture is */
  frame(e, seen, q) {
    const near = this.near.value = .4 + .6 * q; for (const t of this.list) { const dx = t.x - e.x, dz = t.z - e.z, d = Math.hypot(dx, dz), far = d > t.d.sight * near + .3; if ((t.alone || !far) && seen(dx, dz, d, t.wide + 2)) this.pools[t.k][+far].add(t.x, t.y, t.z, t.r, 1, t.t, t.side, -1); /* it shows as soon as the eye is `sight` away, the shader sees to that */ if (!t.alone && d > t.d.sight * near - .3) this.simple[t.k].add(t.x, t.y, t.z, t.r, 1, 0, t.side, -1 - t.d.sight); }
    for (const p of this.pools) for (const o of p) o.flush(); for (const p of this.simple) if (p) p.flush();
  }
  fall(t, root, detail) {
    const turned = (x, z) => { const c = Math.cos(t.r), s = Math.sin(t.r); return [c * x + s * z, c * z - s * x]; }, n = 8, m = 12, P = [], N = [], F = [], I = [], top = 15.0, deep = top + t.y + .56; for (let j = 0; j <= m; j++) { const v = (j / m) ** 1.15, h = v * deep, x = -1.15 + 1.5 * Math.sqrt(v), r = (.80 + .35 * v) * (1 + 1.1 * Math.max(0, (v - .82) / .18) ** 2); for (let i = 0; i <= n; i++) { const a = i / n * 6.28319, w = 1 + .12 * Math.sin(a * 3 + j * .9), [X, Z] = turned(x + Math.cos(a) * r * w * .95, Math.sin(a) * r * w * .8), [q, s] = turned(Math.cos(a), Math.sin(a)); P.push(t.x + X, t.y + top - h, t.z + Z); N.push(q, 0, s); F.push(i / n, deep - h); if (j < m && i < n) { const k = j * (n + 1) + i; I.push(k, k + 1, k + n + 1, k + n + 1, k + 1, k + n + 2); } } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('aF', new THREE.Float32BufferAttribute(F, 2)); g.setIndex(I); g.computeBoundingSphere(); const o = new THREE.Mesh(g, mat('fall', ...FALL, { detail: { value: detail } }, { transparent: true, depthWrite: false, side: THREE.DoubleSide })); o.matrixAutoUpdate = false; o.renderOrder = 1; root.add(o); this.water = o;
  }
}
