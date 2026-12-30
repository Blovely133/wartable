// How bright the world is round your eyes, in every direction, as one small picture: from left to right once round, from bottom to top straight down to straight up. Nobody ever sees it.
// While many powers crowd round you, each of them comes closer to the brightness of what lies behind it (CALM in js/gfx.js), and this is where it looks up how bright that is. So it is painted only then, for every third picture, before everything else.
// First sky, ground and river, made of the same pictures as the world itself. Then all that is tall and stands before the sky, as plain dark shapes: a crown for every tree, and little boxes for rocks, landmarks, towers and hearts.
import { THREE, G } from './gfx.js';
import { W, U, mat } from './world.js';
/** the picture: so many points from left to right and from bottom to top. It has smaller copies of itself (mipmaps), one of which a giant looks at (HUSH in js/actors.js). The edge of a box, metres, and how dark a thing before the sky is, in linear light */
const WIDE = 128, HIGH = 64, BOX = 1.1, CROWN = .22, STONE = .28;
const OPEN = [`varying vec2 vU; void main(){ vU = position.xy * 2.; gl_Position = vec4(vU, 0., 1.); }`, `
varying vec2 vU; uniform sampler2D map, tone, macro, heights; uniform mat4 boardInv; uniform vec4 clip; uniform vec3 at; uniform float calm, foot, top; float lum(vec3 c){ return dot(c, vec3(.2126, .7152, .0722)); }
/** the battlefield. v: the way this point of the picture looks */
float field(vec3 v){
  float h = v.y; vec3 c;
  if (h > -.02) { // the sky, as in SKY in js/field.js
    vec2 p = v.xz / (1. + max(h, -.9)); p = .5 + .4717 * p / max(1., length(p) / 1.03); float k = textureLod(map, p, 3.).r * 2. + .15; c = textureLod(tone, p, 0.).rgb * k * k; c = mix(c, finish(haze(eye + v * 60.) + vec3(.47,.37,.25) * pow(max(dot(v, keyDir), 0.), 6.) * .42), .85 * (1. - smoothstep(-.03, .09, h)));
  } else { // the ground lies flat at the height of your feet, in its own colour and the light that falls on it; or the river, as in WATERS there, with the waves counted as a mean
    vec3 g = eye + v * min(40., (eye.y - foot) / -h), q = eye + v * min(60., max(eye.y + .56, .05) / -h); vec2 m = edgeUv(g); vec3 li = textureLod(lightMap, m, 1.).rgb; c = textureLod(macro, m, 3.).rgb * (skyCol * 1.24 * li.g + keyCol * .62 * li.r); float dep = -.56 - textureLod(heights, highUv(q.xz), 0.).r;
    if (dep > 0.) { float sh = textureLod(lightMap, mapUv(q), 1.).r, side = sideOf(q), up = smoothstep(0., .5, -h), fr = .04 + .96 * pow(1. + h, 5.); vec3 H = normalize(keyDir - v), sk = mix(mix(vec3(.66,.44,.28), vec3(.20,.34,.46), up), mix(vec3(.24,.17,.235), vec3(.07,.08,.14), up), sideOf(q + v * 14.)), bt = mix(vec3(.094,.185,.158), vec3(.022,.063,.068), smoothstep(.02, .55, dep)) * mix(vec3(1.), vec3(.8,.78,1.05), side) * (.55 + .75 * sh);
      c = mix(c, mix(bt, sk, fr) + keyCol * sh * mix(exp(-dot(H.xz, H.xz) / (H.y * H.y * .017)), pow(max(H.y, 0.), 90.) * .5, calm), smoothstep(-.03, .14, dep) * (.62 + .3 * smoothstep(0., .5, dep)) + fr * .4); }
    c = finish(air(c, g)); }
  return sqrt(lum(c));
}
/** the war table: its ground, as in GROUND in js/diorama.js, where you look at it, and the dark room beside it. at: your eyes, top: how high the table lies there, metres */
float table(vec3 v){
  vec3 p = at + v * (at.y - top) / max(.02, -v.y); float on = v.y < 0. ? smoothstep(clip.w, clip.w * .97, distance(p.xz, clip.xz)) : 0.; if (on <= 0.) return .2;
  p = (boardInv * vec4(p, 1.)).xyz; vec2 m = mapUv(p * .7); vec3 c = textureLod(macro, m, 2.).rgb * vec3(1.42, 1.4, 1.35) * (.28 + .86 * textureLod(lightMap, m, 1.).b);
  c = mix(finish(c * (p.x > p.z ? 1.12 : 1.05)), finish(vec3(.066,.16,.165)), smoothstep(-.8, -1.1, textureLod(heights, highUv(p.xz * .7), 0.).r / .7)); return mix(.2, sqrt(lum(c)), on);
}
void main(){ float h = vU.y, r = sqrt(max(1. - h * h, 1e-4)), a = vU.x * 3.14159265; vec3 v = vec3(sin(a) * r, h, cos(a) * r); gl_FragColor = vec4(vec3(top > -900. ? table(v) : field(v)), 1.); }`];
/** iA: where it stands (metres) and half its width. iB: how far up it goes, 1 for a crown and 0 for a box, how dark. position.z: the same once more on the other side, for whatever lies across the seam */
const TALL = [`attribute vec4 iA; attribute vec3 iB; varying vec3 vU; varying float vK; void main(){
  vec2 q = iA.xz - eye.xz; float d = max(length(q), .3), a = atan(q.x, q.y) / 3.14159265, w = atan(iA.w / d) / 3.14159265, h = mix(iA.y, iB.x, position.y) - eye.y; vU = vec3(position.xy, iB.y); vK = iB.z;
  gl_Position = d > 75. || d < iA.w * 1.05 ? vec4(2., 2., 2., 1.) : vec4(a + w * position.x + position.z * (a > 0. ? -2. : 2.), h / sqrt(h * h + d * d), 0., 1.);
}`, `varying vec3 vU; varying float vK; void main(){ if (vU.z > .5) { float y = max(0., vU.y - .5) * 2.; if (vU.x * vU.x + y * y > 1.) discard; } gl_FragColor = vec4(vec3(vK), 1.); }`];
export class Around {
  /** field: js/field.js, whose pictures, heights, trees and landmarks it uses */
  constructor(field, renderer) {
    this.field = field; const D = field.D, S = this.scene = new THREE.Scene(), T = this.rt = new THREE.WebGLRenderTarget(WIDE, HIGH, { depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, wrapS: THREE.RepeatWrapping }), opt = { depthTest: false, depthWrite: false, side: THREE.DoubleSide }; S.matrixWorldAutoUpdate = false; this.cam = new THREE.Camera();
    const add = (g, m, n) => { const o = new THREE.Mesh(g, m); o.frustumCulled = o.matrixAutoUpdate = false; o.renderOrder = n; S.add(o); return o; }, all = new THREE.PlaneGeometry(1, 1), its = { map: { value: D.sky }, tone: { value: D.tone }, macro: { value: D.macro }, heights: { value: field.heights } }; this.foot = { value: 0 }; this.at = { value: new THREE.Vector3() }; this.top = { value: -999 };
    add(all, mat('around', ...OPEN, { ...its, foot: this.foot, boardInv: G.boardInv, clip: G.clip, at: this.at, top: this.top }, opt), 0);
    /** seven numbers for each shape, as in TALL */ const L = [], put = (...v) => L.push(...v);
    for (const t of field.trees) { const d = D.json.kinds[t.k], top = t.y + (d.c[1] + d.s * .97) * t.s, c = Math.cos(t.r), s = Math.sin(t.r); if (!t.tree && top - t.y < 1.5 || d.name.startsWith('dead')) continue; /* bare branches hide nothing */ put(t.x + (c * d.c[0] + s * d.c[2]) * t.s, t.y, t.z + (c * d.c[2] - s * d.c[0]) * t.s, (t.tree ? Math.sqrt(Math.max(.2, d.s * d.s - d.c[1] * d.c[1])) : d.s * .6) * t.s, top, +(t.tree || t.rock), t.tree ? CROWN : STONE); }
    /** a model as boxes: one for each cell of a grid in which it has points, as large as they lie apart. Where it stands, how it is turned and how large it is */
    const known = new Map(), boxes = (P, n, S, C, x, y, z, r, k) => {
      let Q = known.get(P); if (!Q) { const M = new Map(), by = Math.max(1, n / 6000 | 0); for (let i = 0; i < n; i += by) { const a = P[i * 4] / 32767 * S + (C[0] ?? C.x), b = P[i * 4 + 1] / 32767 * S + (C[1] ?? C.y), c = P[i * 4 + 2] / 32767 * S + (C[2] ?? C.z), q = (Math.round(a / BOX) + 99) * 4e4 + (Math.round(b / BOX) + 99) * 200 + Math.round(c / BOX) + 99, m = M.get(q); if (!m) M.set(q, [a, a, b, b, c, c]); else { m[0] = Math.min(m[0], a); m[1] = Math.max(m[1], a); m[2] = Math.min(m[2], b); m[3] = Math.max(m[3], b); m[4] = Math.min(m[4], c); m[5] = Math.max(m[5], c); } } known.set(P, Q = [...M.values()]); }
      const c = Math.cos(r) * k, s = Math.sin(r) * k; for (const [a, b, e, f, g, h] of Q) { const X = (a + b) / 2, Z = (g + h) / 2; put(x + c * X + s * Z, y + (e - .1) * k, z + c * Z - s * X, (Math.max(b - a, h - g) / 2 + .1) * k, y + (f + .1) * k, 0, STONE); } };
    for (const { d, x, y, z, r } of field.marks.list) boxes(d.solid ||= new Int16Array(d.bin, d.p, d.n * 4), d.n, d.s, d.c, x, y, z, r, 1);
    const V = field.places, model = (n, x, y, z, r, k = 1) => { const o = D.places.shapes[n]; if (o) boxes(o.a.position.data.array, o.a.position.count, o.d.s, o.d.c, x, y, z, r, k); }; for (const [n, x, z, r] of D.json.at) model(n, x * U, field.hAt(x, z) * U, z * U, r); V.hearts.forEach((o, i) => model(i ? 'heart_moon' : 'heart_sun', o.x, o.y, o.z, o.r)); V.pools.forEach((o, i) => model(i ? 'pool_moon' : 'pool_sun', o.x, o.y, o.z, o.r)); for (const o of V.caves) model('cave', o.x, o.y, o.z, o.r);
    this.all = new Float32Array(L); const n = L.length / 7, g = this.g = new THREE.InstancedBufferGeometry(), q = [], I = [0, 1, 2, 2, 1, 3, 4, 5, 6, 6, 5, 7]; for (const z of [0, 1]) for (const y of [0, 1]) for (const x of [-1, 1]) q.push(x, y, z); g.setAttribute('position', new THREE.Float32BufferAttribute(q, 3)); g.setIndex(I); for (const [k, s] of [['iA', 4], ['iB', 3]]) g.setAttribute(k, new THREE.InstancedBufferAttribute(new Float32Array(n * s), s).setUsage(THREE.DynamicDrawUsage)); g.instanceCount = 0; this.tall = add(g, mat('around tall', ...TALL, {}, opt), 1); this.last = { x: 1e9, z: 0 };
    this.render(renderer); W.around.value = T.texture;
  }
  /** Which of the shapes count where you stand: those that look more than a degree wide from there. Chosen anew whenever you have gone two metres */
  pick(e) {
    if (Math.hypot(e.x - this.last.x, e.z - this.last.z) < 2) return; this.last.x = e.x; this.last.z = e.z; const L = this.all, { iA, iB } = this.g.attributes, a = iA.array, b = iB.array; let n = 0;
    for (let i = 0; i < L.length; i += 7) { const X = L[i] - e.x, Z = L[i + 2] - e.z, d = X * X + Z * Z; if (d > 5600 || L[i + 3] * L[i + 3] * 2500 < d) continue; for (let j = 0; j < 4; j++) a[n * 4 + j] = L[i + j]; for (let j = 0; j < 3; j++) b[n * 3 + j] = L[i + 4 + j]; n++; }
    this.g.instanceCount = n; for (const q of [iA, iB]) { q.clearUpdateRanges(); q.addUpdateRange(0, n * q.itemSize); q.needsUpdate = true; }
  }
  /** Once in three pictures while a crowd fights, at once when it begins, and else not at all. board: you stand at the war table */
  turn(R, board) { if (!W.around.now) { this.n = 0; return; } W.around.now = false; if (this.n++ % 3 === 0) board ? this.over(R, board) : this.render(R); }
  /** on the field, for W.eye */
  render(R) { const e = W.eye.value, f = this.field; this.pick(e); this.foot.value = Math.min(e.y - .3, f.hAt(e.x / U, e.z / U) * U); this.top.value = -999; this.paint(R); }
  /** over the war table. board.eye: your eyes in its own measure */
  over(R, board) { const f = board.focus, m = board.matrixWorld; this.top.value = this.at.value.set(f.x, board.hAt(f.x, f.y), f.y).applyMatrix4(m).y; this.at.value.copy(board.eye).applyMatrix4(m); this.paint(R); }
  paint(R) {
    this.tall.visible = this.top.value < -900; const to = R.getRenderTarget(), xr = R.xr.enabled, clear = R.autoClear; R.xr.enabled = false; R.autoClear = false; R.setRenderTarget(this.rt); R.render(this.scene, this.cam); R.xr.enabled = xr; R.autoClear = clear; R.setRenderTarget(to);
  }
}
