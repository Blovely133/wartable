// The war table shows the very place you fight in, in miniature: the ground, the woods and the buildings of the field in their own paint. Nothing of it has to be loaded a second time.
// Lengths are paces, as everywhere on the board. Only what stands on the visible round of the table is drawn.
import { THREE, G, tableMat, PALETTE, FINISH } from './gfx.js';
import { HOME, SPRING } from './sim.js';
import { K, BUILD } from './data.js';
import { Pool, shape } from './field.js';
import SIZES from './sizes.js';
/** how many paces a metre of the field becomes, from sizes.js. Trees are made smaller than houses and heroes, or they would hide everybody who walks behind them */
const { tree: TREE, low: LOW, rock: ROCK, house: HOUSE, heart: HEART, lamp: LAMP } = SIZES.table;
/** nearer than this (metres per pace) every bunch of leaves is drawn, further out only the closed inside of the crowns */
const LEAVES = .022;
/** how high the river stands, how deep the floor of both fountains lies and how high the water stands in them */
/** the water of the table's river, in paces */
export const LEVEL = -.46;
const FLOOR = 1.60, POOL = 1.78, smooth = (v, a, b) => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
/** The heights of the table, 121 by 121: gentler than those of the field, with the same two basins (Field.dig) */
export function relief(map) { const H = Float32Array.from(map.height); for (const h of HOME) for (let z = -10; z <= 10; z++) for (let x = -10; x <= 10; x++) { const X = x + h.x + 60, Z = z + h.y + 60; if (X < 0 || Z < 0 || X > 120 || Z > 120) continue; const i = Z * 121 + X, r = Math.hypot(x, z), k = Math.max((1 - smooth(r, SPRING + .2, SPRING + 1.5)) * (1 - smooth(H[i], POOL + .35, POOL + .8)), 1 - smooth(r, 3.4, 4.6)); H[i] += (FLOOR - H[i]) * k; } return H; }
const TURN = `vec3 turnY(vec3 p, float a){ float s = sin(a), c = cos(a); return vec3(c * p.x + s * p.z, p.y, -s * p.x + c * p.z); }\n`;
const FOGGY = `mix(DIM, vec3(1.), smoothstep(.3, .8, texture2D(fogMap, (o.xz + 60.) / 120.).r))`;
const MODEL = TURN + `attribute vec4 aX, iA, iB; attribute vec3 nrm; uniform float uS, uT; uniform vec3 uC;\n`;

/** the same four kinds of ground as under your feet (TERRAIN in field.js), lit for the table. shade: its blue is the light between the small trees of the table */
const GROUND = [`attribute vec3 nrm; varying vec3 vW; varying vec3 vN; varying vec2 vB; void main(){ vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; vB = position.xz; vN = nrm; gl_Position = projectionMatrix * viewMatrix * w; }`, FINISH + `
uniform sampler2DArray tiles; uniform sampler2D macro, splat, shade; varying vec3 vW; varying vec3 vN; varying vec2 vB; vec2 gx, gy, q; float lum(vec3 c){ return dot(c, vec3(.2126,.7152,.0722)); }
/* every tile has light and dark patches. Under your feet they are lively, from above you would see them again and again, so here they are evened out */
vec4 T(float l, float k){ vec4 t = textureGrad(tiles, vec3(q * k, l), gx * k, gy * k); t.rgb *= mix(1., clamp(.236 / max(lum(textureLod(tiles, vec3(q * k, l), 5.).rgb), .02), .4, 2.5), .85); return t; }
void main(){
  float rim = clip.w > 0. ? distance(vW.xz, clip.xz) - clip.w : -1.; if (rim > 0.) discard;
  vec2 m = vB / 150. + .5; vec4 w = texture2D(splat, m); vec3 mc = texture2D(macro, m).rgb; bool dusk = vB.x > vB.y; q = vB * .7; gx = dFdx(q); gy = dFdy(q);
  vec4 a = vec4(.2,.2,.2,.3), b = a, c = a, d = a; if (w.r > .03) a = T(dusk ? 5. : 0., .44); if (w.g > .03) b = T(1., .36); if (w.b > .03) c = T(dusk ? 3. : 2., .40); if (w.a > .03) d = T(4., .42);
  vec4 h = vec4(a.a, b.a, c.a, d.a), k = w * (h * .85 + .12); float mx = max(max(k.x, k.y), max(k.z, k.w)); k = max(k - mx * .55, 0.); k /= dot(k, vec4(1.)) + 1e-4; vec3 tl = a.rgb * k.x + b.rgb * k.y + c.rgb * k.z + d.rgb * k.w; float ht = dot(h, k);
  vec3 N = normalize(vN), col = (dusk ? mc : mix(vec3(lum(mc)), mc, .9) * 1.05) * mix(vec3(1.), tl * 4.67, .64); float up = normalize(vec3(N.x, N.y * .62, N.z)).y, cl = smoothstep(.84, .66, up); if (cl > .01) { q = (abs(N.x) > abs(N.z) ? vB.yx : vB) * .7; gx = dFdx(q); gy = dFdy(q); col = mix(col, (dusk ? vec3(.106,.1,.122) : vec3(.178,.16,.124)) * T(6., .30).rgb * 4.6, cl); }
  float li = texture2D(shade, m).b; vec3 o = vec3(vB.x, 0., vB.y); col *= litBy(N) * (.28 + .86 * li) * (.80 + .45 * ht) * (dusk ? 1.12 : 1.12 - .20 * w.b) * ${FOGGY};
  gl_FragColor = vec4(mix(finish(col), vec3(.30,.78,.74), smoothstep(-.022, 0., rim) * .75), 1.);
}`];

/** leaves are painted in brightness only, PALETTE has the colours of either side (see NATURE in field.js) */
const WOOD = [MODEL + PALETTE + `uniform float tall; varying vec3 vT; varying vec3 vP; varying vec2 vU; flat varying float vL; varying float vM; flat varying float vD;
void main(){
  vec3 o = iA.xyz, p = position * uS + uC; float open = aX.y / 255.; if (iB.w > .5 && aX.x > 8.5) { p.xz *= 2.1; open = .45 + .5 * open; } p = turnY(p, iA.w) * iB.x; float mk = aX.w / 255.; bool wood = aX.x < 2.5 || abs(aX.x - 7.) < .5; if (!wood && mk > .4 && (mk < .75) == (iB.z > .5)) p = vec3(0.);
  float h = max(0., p.y - .5) * tall; p.xz += vec2(sin(time * 1.3 + o.x * .35 + o.z * .2), cos(time * 1.1 + o.z * .4)) * h * h * .012;
  if (heroSpot.w > 0. && tall > .5) p *= smoothstep(1.2, 4.6, distance(o.xz, heroSpot.xz)) * .55 + .45;          /* nothing stands in front of your own hero */
  p *= tableFade((modelMatrix * vec4(o, 1.)).xyz, .07); vec3 n = normalize(mat3(modelMatrix) * turnY(nrm, iA.w));
  vT = litBy(n) * (.26 + .86 * open) * (.92 + .16 * fract(o.x * 3.7 + o.z * 1.9)) * ${FOGGY}; vU = uv * uT; vL = aX.x; vD = iB.z; vM = wood ? mk : mk > .2 && mk < .3 ? -1. : 0.;
  /* seen from far away a fir has no boughs, so its dark inside becomes a cone */ vP = aX.x < 2.5 ? (aX.x > 1.5 && iB.z > .5 ? vec3(.62,.68,.8) : iB.z > .5 ? vec3(.96,.97,.84) : vec3(1.,1.,1.)) : wood ? (iB.z < .5 ? vec3(.95,.92,.85) : iB.z > 1.5 ? vec3(.66,.7,.66) : vec3(.66,.64,.74)) : mk > .2 && mk < .3 ? (iB.z < .5 ? vec3(.215,.285,.135) : vec3(.18,.21,.21)) : pal(aX.x, iB.z, iB.y); gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(o + p, 1.);
}`, PALETTE + FINISH + `
uniform sampler2DArray nature; varying vec3 vT; varying vec3 vP; varying vec2 vU; flat varying float vL; varying float vM; flat varying float vD;
void main(){
  vec4 t = texture(nature, vec3(vU, vL)); float al = 1., v = sqrt(t.r); bool wood = vL < 2.5 || abs(vL - 7.) < .5;
#ifdef CUT
  al = clamp((t.a - .5) / max(fwidth(t.a), .001) + .5, 0., 1.); if (al < .3) discard;
#endif
  vec3 c, glow = vec3(0.); if (wood) c = mix(t.rgb * vP, moss(vD, v), smoothstep(.35, .75, vM + (t.a - .5) * .55) * .9);
  else if (abs(vL - 6.) < .5) { c = t.rgb; if (vD > .5) { if (vU.x > .5 && vU.y > .5) c = c.g * vec3(.30,.20,.62); else if (c.g > c.r * 1.5) glow = c * .8; } }
  else c = vP * (vec3(.06,.10,.17) * .75 * (1. - smoothstep(.08, .58, v)) + .62 * smoothstep(.08, .58, v) + .36 * smoothstep(.50, .95, v)) + vec3(.055,.045,0.) * .5 * smoothstep(.55, .95, v);
  gl_FragColor = vec4(finish(c * vT + glow), al);
}`];

/** iB: size, how far it leans while it falls (or, below zero, how brightly it flashes because it was hit), how whole it is, how brightly it shines */
const HOUSES = [MODEL + `varying vec3 vT; varying vec2 vU; flat varying float vL; flat varying vec4 vI;
void main(){
  vec3 o = iA.xyz, p = position * uS + uC, n = nrm; if (aX.w > 127.) { float a = time * .55 + o.x; vec2 q = p.xz; p = turnY(p, a); n = turnY(n, a); p.y += sin(time * 1.2 + o.z) * .09; } float wv = aX.z / 255., tl = max(iB.y, 0.); p.z += sin(time * 1.9 + p.x * 3. - p.y * 2.6 + o.x) * .11 * wv; p.x += sin(time * 1.3 - p.y * 2. + o.z) * .05 * wv;
  p = turnY(p, iA.w); n = turnY(n, iA.w); p.xz += vec2(.93,.37) * p.y * tl; p.y -= p.y * tl * tl * .4; p *= iB.x * tableFade((modelMatrix * vec4(o, 1.)).xyz, .05); n = normalize(mat3(modelMatrix) * n);
  vT = litBy(n) * (.34 + .74 * aX.y / 255.) * 1.05 * ${FOGGY}; vU = uv * uT; vL = aX.x; vI = iB; gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(o + p, 1.);
}`, FINISH + `
uniform sampler2DArray builds; varying vec3 vT; varying vec2 vU; flat varying float vL; flat varying vec4 vI; void main(){
  vec4 t = texture(builds, vec3(vU, vL)); vec3 c = t.rgb, o = mix(c * vT, (c * 1.2 - dot(c, vec3(.3,.59,.11)) * .2) * 2.4 * vI.w, max(0., t.a * 2. - 1.)); o = mix(o, o * vec3(.5,.45,.45), (1. - vI.z) * .55); gl_FragColor = vec4(finish(mix(o, vec3(1.5,1.35,1.2), smoothstep(.35, 1., -vI.y) * .22)), 1.);
}`];

/** The river. dep: how far below the water the ground lies, on the very same triangles, and how far it is from the middle of the river to its shore. First you see the pebbles, then the deep */
const RIVER = [`attribute vec2 dep; varying vec3 vW; varying vec2 vB; varying vec2 vD; void main(){ vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; vB = position.xz; vD = dep; gl_Position = projectionMatrix * viewMatrix * w; }`, FINISH + `
uniform sampler2D detail; varying vec3 vW; varying vec2 vB; varying vec2 vD; void main(){
  if (vD.x < 0. || clip.w > 0. && distance(vW.xz, clip.xz) > clip.w) discard; vec3 o = vec3(vB.x, 0., vB.y); float t = (vB.x + vB.y) * .7071, s = (vB.x - vB.y) * .7071; s -= 1.3 * sin(t * .13) + .7 * sin(t * .31); vec2 q = vec2(t, s); float a = texture2D(detail, q * vec2(.045,.11) + vec2(-time * .022, 0.)).r, b = texture2D(detail, q * vec2(.08,.16) + vec2(-time * .035, time * .006)).r, c = texture2D(detail, q * vec2(.21,.32) + vec2(-time * .05, time * .01)).r, n = a + b - 1.;
  float foam = smoothstep(.10, .015, vD.x + n * .10) * smoothstep(.36, .62, c) + smoothstep(.17, .24, n) * .8, deep = smoothstep(.04, .42, vD.x); vec3 k = mix(mix(vec3(.11,.23,.21), vec3(.034,.1,.114), deep), vec3(.095,.24,.235), clamp(n * 2. + .3, 0., 1.) * .5) * mix(vec3(1.), vec3(.92,.89,1.), smoothstep(-5., 5., s));
  gl_FragColor = vec4(finish(mix(k, vec3(.72,.94,.90), clamp(foam, 0., 1.) * .6) * 1.12 * ${FOGGY}), smoothstep(0., .6, vD.y - abs(s)) * clamp(mix(.34, .84, deep) + foam * .3, 0., .92));
}`];
/** the water that heals, lit from within, with rings running out from the middle */
const SPRINGS = [`varying vec2 vQ; varying vec3 vW; void main(){ vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; vQ = position.xz; gl_Position = projectionMatrix * viewMatrix * w; }`, FINISH + `
uniform sampler2D detail; varying vec2 vQ; varying vec3 vW; void main(){
  if (clip.w > 0. && distance(vW.xz, clip.xz) > clip.w) discard; float du = step(0., vQ.x); vec2 q = vQ - vec2(-1., 1.) * (1. - 2. * du) * ${Math.abs(HOME[0].x).toFixed(1)}; float r = length(q), a = texture2D(detail, q * .12 + time * vec2(.017, -.013)).r, b = texture2D(detail, q * .15 - time * vec2(.015, .019)).r, vein = pow(clamp(1. - abs(a - b) * 4.5, 0., 1.), 4.), ring = .5 + .5 * sin(r * 5. - time * 1.5);
  vec3 lit = mix(vec3(.16,.95,.80), vec3(.66,.24,1.05), du), o = mix(vec3(.05,.33,.34), vec3(.12,.05,.24), du) + lit * (.10 + .30 * vein + .34 * exp(-r * .5) + .08 * ring * exp(-r * .4)) + .5 * smoothstep(${(SPRING - .35).toFixed(2)}, ${SPRING.toFixed(2)}, r) * lit; gl_FragColor = vec4(finish(o), .50 + .35 * vein + .3 * exp(-r * .5));
}`];
const KERB = [`varying vec3 vC; varying vec3 vW; void main(){ vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; vec3 o = position; float du = step(0., position.x); vC = mix(vec3(.5,.46,.37), vec3(.188,.174,.215), du) * litBy(normalize(mat3(modelMatrix) * normal)) * ${FOGGY}; gl_Position = projectionMatrix * viewMatrix * w; }`,
  FINISH + `varying vec3 vC; varying vec3 vW; void main(){ if (clip.w > 0. && distance(vW.xz, clip.xz) > clip.w) discard; gl_FragColor = vec4(finish(vC), 1.); }`];

export class Diorama {
  /** board: where it hangs. X: what loadField has fetched. h: the heights of the table, 121 by 121 */
  constructor(board, X, h, detail) {
    this.board = board; this.X = X; this.detail = detail; const at = (x, z) => board.hAt(x, z); this.ground(h); this.springs(detail); const J = X.json, P = new Float32Array(X.bin, J.place[0], J.place[1] * 6), cap = J.kinds.map(() => 0); this.stand = [];
    for (let i = 0; i < J.place[1]; i++) { const [x, z, r, s, k, t] = P.subarray(i * 6, i * 6 + 6), n = J.kinds[k].name, rock = n.startsWith('rock'); if (Math.max(Math.abs(x), Math.abs(z)) > 59) continue; const past = k < 12 && i >= J.outside && SIZES.trees.outside[J.kinds[k].name] || 1, size = s * (k < 12 ? TREE / past : rock ? ROCK : LOW);          /* trees beyond the walls are larger in the field, here they stand as high as the others */  cap[k]++; this.stand.push({ x, z, y: at(x, z) - (k < 12 ? .05 : rock ? .10 * size : 0), r, s: size, t: rock ? 0 : t, side: rock ? t : +(x > z), k }); }
    const V = c => ({ value: new THREE.Vector3(...c) }), un = d => ({ uS: { value: d.s }, uC: V(d.c), uT: { value: d.us } }); this.woods = J.kinds.map((d, k) => {
      const l = d.lod[2], I = new Uint16Array(X.bin, l[0], l[1]), L = new Uint8Array(X.bin, d.x, d.n * 4); let cut = 0; while (cut < I.length && !(L[I[cut] * 4] > 2 && L[I[cut] * 4] < 7)) cut += 3; const p = new Pool(null, null, cap[k], board), u = { ...un(d), nature: { value: X.nature }, tall: { value: +(k < 12) } };          // the solid parts come first in every model
      if (cut) p.also(shape(X.bin, d, I.subarray(0, cut)), tableMat('table wood', ...WOOD, u, { piece: false }), -1); if (cut < I.length) { p.also(shape(X.bin, d, I.subarray(cut)), tableMat('table leaves', ...WOOD, u, { piece: false, params: { side: THREE.DoubleSide, alphaToCoverage: true, defines: { CUT: 1 } } }), -.5); p.leaves = p.all.at(-1); } p.core = cut > 0; return p;
    });
    this.houses = {}; for (const n in J.builds) { const d = J.builds[n], m = tableMat('table house', ...HOUSES, { ...un(d), builds: { value: X.builds } }, { piece: false, params: { side: THREE.DoubleSide } }); this.houses[n] = [1, 2].map(i => { const l = d.lod[Math.min(i, d.lod.length - 1)]; return new Pool(shape(X.bin, d, new Uint16Array(X.bin, l[0], l[1])), m, n.startsWith('lamp') ? 30 : 12, board, -2); }); }
    this.lamps = J.lamps.map(([x, z, r, side]) => ({ n: side ? 'lamp_dusk' : 'lamp_sun', x, z, y: at(x, z), r })); this.turn = {}; for (const [n, x, z, r] of J.at) this.turn[n + '_' + x + '_' + z] = r;
  }
  ground(h) {
    /* every square is cut along the river, not across it, or its banks would be stairs */
    const X = this.X, n = 121, cell = a => [a, a + n, a + n + 1, a, a + n + 1, a + 1], P = new Float32Array(n * n * 3), N = new Float32Array(n * n * 3), at = (x, z) => h[Math.min(120, Math.max(0, z)) * n + Math.min(120, Math.max(0, x))], v = new THREE.Vector3(); for (let z = 0; z < n; z++) for (let x = 0; x < n; x++) { const i = (z * n + x) * 3; P[i] = x - 60; P[i + 1] = at(x, z); P[i + 2] = z - 60; v.set(at(x - 1, z) - at(x + 1, z), 2, at(x, z - 1) - at(x, z + 1)).normalize(); N[i] = v.x; N[i + 1] = v.y; N[i + 2] = v.z; }
    const pa = new THREE.BufferAttribute(P, 3), na = new THREE.BufferAttribute(N, 3), m = tableMat('table ground', ...GROUND, { tiles: { value: X.tiles }, macro: { value: X.macro }, splat: { value: X.splat }, shade: { value: X.light } }, { piece: false }), C = 30; this.land = [];
    for (let cz = 0; cz < 120; cz += C) for (let cx = 0; cx < 120; cx += C) { const I = []; for (let z = cz; z < cz + C; z++) for (let x = cx; x < cx + C; x++) { const a = z * n + x; I.push(...cell(a)); } const g = new THREE.BufferGeometry(); g.setAttribute('position', pa); g.setAttribute('nrm', na); g.setIndex(I); const t = new THREE.Mesh(g, m); t.frustumCulled = false; t.matrixAutoUpdate = false; t.userData = { x: cx + C / 2 - 60, z: cz + C / 2 - 60, r: C / 2 }; this.board.add(t); this.land.push(t); }
    const I = [], dep = new Float32Array(n * n * 2); for (let z = 0; z < n; z++) for (let x = 0; x < n; x++) { const i = z * n + x; dep[i * 2] = LEVEL - P[i * 3 + 1]; if (Math.abs(x - z) > 14) continue; const t = (x + z - 120) * .7071, m = 1.3 * Math.sin(t * .13) + .7 * Math.sin(t * .31), o = Math.sign((x - z) * .7071 - m) || 1; let r = 0; while (r < 8 && this.board.hAt((t + m + o * r) * .7071, (t - m - o * r) * .7071) < LEVEL) r += .1; dep[i * 2 + 1] = r; } for (let z = 0; z < 120; z++) for (let x = 0; x < 120; x++) { const a = z * n + x; if (Math.abs(x - z) < 14) for (const t of [cell(a).slice(0, 3), cell(a).slice(3)]) if (t.some(i => dep[i * 2] > 0)) I.push(...t); }
    const W = Float32Array.from(P); for (let i = 1; i < W.length; i += 3) W[i] = LEVEL; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(W, 3)); g.setAttribute('dep', new THREE.BufferAttribute(dep, 2)); g.setIndex(I); const w = new THREE.Mesh(g, tableMat('table river', ...RIVER, { detail: { value: this.detail } }, { piece: false, params: { transparent: true, depthWrite: false } })); w.frustumCulled = false; w.matrixAutoUpdate = false; w.renderOrder = 1; this.board.add(this.river = w);
  }
  /** both pools and the stones round them */
  springs(detail) {
    const wet = tableMat('table spring', ...SPRINGS, { detail: { value: detail } }, { piece: false, params: { transparent: true, depthWrite: false } }), dry = tableMat('table kerb', ...KERB, {}, { piece: false }); for (const h of HOME) {
      // the water ends where the rock rises out of it, and there it needs no stones either
      const n = 56, R = Array.from({ length: n }, (_, i) => { const c = Math.cos(i / n * 6.28319), s = Math.sin(i / n * 6.28319); for (let r = 1; r < SPRING; r += .15) if (this.board.hAt(h.x + c * r, h.y + s * r) > POOL || Math.max(Math.abs(h.x + c * r), Math.abs(h.y + s * r)) > 59.8) return r; return SPRING; }), w = new THREE.BufferGeometry(), k = new THREE.BufferGeometry(), W = [h.x, POOL, h.y], K = [], on = (i, r, y) => [h.x + Math.cos(i / n * 6.28319) * r, y, h.y + Math.sin(i / n * 6.28319) * r], I = [], cut = [[-.02, -.4], [-.02, .06], [.05, .13], [.33, .13], [.40, .06], [.40, -.5]];
      for (let i = 0; i < n; i++) { W.push(...on(i, R[i], POOL)); I.push(0, 1 + (i + 1) % n, 1 + i); if (R[i] === SPRING && R[(i + 1) % n] === SPRING) for (let j = 1; j < cut.length; j++) { const [p, q] = [cut[j - 1], cut[j]], [a, b, c, d] = [on(i, SPRING + p[0], POOL + p[1]), on(i + 1, SPRING + p[0], POOL + p[1]), on(i, SPRING + q[0], POOL + q[1]), on(i + 1, SPRING + q[0], POOL + q[1])]; K.push(...a, ...c, ...b, ...b, ...c, ...d); } }
      w.setAttribute('position', new THREE.Float32BufferAttribute(W, 3)); w.setIndex(I); k.setAttribute('position', new THREE.Float32BufferAttribute(K, 3)); k.computeVertexNormals();
      for (const [g, m, o] of [[k, dry, 0], [w, wet, 1]]) { const q = new THREE.Mesh(g, m); q.matrixAutoUpdate = false; q.renderOrder = o; q.frustumCulled = false; q.userData = { x: h.x, z: h.y, r: SPRING + .5 }; this.board.add(q); this.land.push(q); }
    }
  }
  /** a building where it stands, or what is left of it. flash: how hard it was just hit */
  house(u, dt) {
    const n = BUILD[u.model], big = u.kind === K.CORE ? HEART : HOUSE, w = this.turn[n + '_' + u.x + '_' + u.y] ?? 0, y = this.board.hAt(u.x, u.y); if (u.alive) { u.fellT = 0; this.put(n, u.x, y, u.y, w, big, -Math.max(0, u.flash), Math.min(1, u.hpf * 1.6), u.kind === K.FOUNTAIN ? 1 : .45 + .55 * Math.min(1, u.hpf * 3)); return; }
    const t = u.fellT = (u.fellT || 0) + dt; if (t < 1.5) this.put(n, u.x, y - t * t * 2.6 * big, u.y, w, big, Math.min(.42, t * t * .28), 0, 0); if (t > .35) this.put(u.team ? 'rubble_dusk' : 'rubble_sun', u.x, y - Math.max(0, .9 - t) * .8, u.y, w, big * (u.kind === K.CORE ? 2.1 : u.kind === K.RAX ? 1.5 : 1), 0, .5, .3);
  }
  put(n, x, y, z, ...a) { const f = this.board.focus; if (Math.hypot(x - f.x, z - f.y) < this.board.lim + 3) this.houses[n][+!this.near].add(x, y, z, ...a); }
  frame(sim, dt) {
    const b = this.board, f = b.focus, lim = b.lim, w = this.at ||= { x: 1e9, z: 0, l: 0 }; this.near = b.zoom > LEAVES; for (const u of sim.builds) this.house(u, dt); if (this.near) for (const l of this.lamps) this.put(l.n, l.x, l.y, l.z, l.r, LAMP, 0, 1, 1); for (const n in this.houses) for (const p of this.houses[n]) p.flush();
    // what stands still is only counted anew when you have moved on or come closer
    if (Math.hypot(f.x - w.x, f.y - w.z) < .5 && Math.abs(lim - w.l) < .5 && this.near === w.near) return; Object.assign(w, { x: f.x, z: f.y, l: lim, near: this.near }); for (const t of this.land) { const q = t.userData; t.visible = Math.hypot(Math.max(0, Math.abs(q.x - f.x) - q.r), Math.max(0, Math.abs(q.z - f.y) - q.r)) < lim; }
    for (const t of this.stand) if ((this.near || this.woods[t.k].core) && Math.hypot(t.x - f.x, t.z - f.y) < lim + 1) this.woods[t.k].add(t.x, t.y, t.z, t.r, t.s, t.t, t.side, +!this.near); for (const p of this.woods) { p.flush(); if (p.leaves && !this.near) p.leaves.visible = false; }
  }
  /** the table is looked at again after a while */
  reset() { this.at = null; }
}
