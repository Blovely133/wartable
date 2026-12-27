// The light in the woods. Where the sun comes past the rim of a crown down to a place everybody knows (a camp, a coin, a path on the map; never a hidden way), it stands in the air as a shaft, and small things float about near you.
// Each of the four woods has its own: honey-coloured pollen left of the sunny home, sea green below it, cold blue in the upper dusky wood, ash that sinks in the right one. All of it stands still or drifts slowly, nothing blinks, nothing lies before your eyes, and it is the first thing to go when the picture has to be drawn faster.
import { THREE } from './gfx.js';
import { U, W, mat } from './world.js';
import { OPEN } from './land.js';
/** out of four, by place, the way `haze` in js/world.js does it */
const FOUR = `vec3 four(vec3 w, vec3 a, vec3 b, vec3 c, vec3 d){ float s = smoothstep(-32., 32., (w.x + w.z) * .7071); return mix(mix(a, b, s), mix(c, d, s), sideOf(w)); }\n`;
/** iP: where it stands on the ground, half its width. iC: chance, length, strength */
const SHAFT = [`attribute vec4 iP; attribute vec3 iC; varying vec2 vQ; varying vec3 vC; flat varying float vS;` + FOUR + `void main(){
  vec3 o = iP.xyz, r = cross(keyDir, normalize(eye - o - keyDir * iC.y * .5)); float l = length(r), d = distance(eye, o), k = iC.z * smoothstep(.20, .62, textureLod(lightMap, mapUv(o), 1.).r) * smoothstep(75., 50., d) * smoothstep(.15, .55, l) * smoothstep(.9, 6., length(cross(eye - o, keyDir))); if (k < .02) { gl_Position = vec4(2., 2., 2., 1.); return; }
  vec3 w = o + keyDir * (position.y + .5) * iC.y + r / l * position.x * 2. * iP.w; vQ = vec2(position.x * 2., position.y + .5); vS = iC.x; vC = four(o, vec3(1.,.80,.47), vec3(.86,.92,.62), vec3(.42,.52,.74), vec3(.64,.56,.58)) * k * (1. - .85 * hazed(w)); gl_Position = projectionMatrix * viewMatrix * vec4(w, 1.); }`, `
uniform sampler2D detail; varying vec2 vQ; varying vec3 vC; flat varying float vS; void main(){
  float x = 1. - vQ.x * vQ.x, n = texture2D(detail, vec2(vQ.x * .16 + vS * 7., vQ.y * .07 + time * .004)).r, m = texture2D(detail, vec2(vQ.x * .42 - vS * 5., vQ.y * .03 - time * .005)).r;
  vec3 c = vC * x * x * smoothstep(0., .20, vQ.y) * pow(1. - vQ.y, .7) * smoothstep(.28, .72, n * .55 + m * .45); gl_FragColor = vec4(pow(c, vec3(2.2)), 0.); }`];
/** iR: four chances. The first half rises and is only seen in the sunny woods, the second sinks, in the dusky ones */
const SPECK = [`attribute vec4 iR; uniform sampler2D heights; varying vec2 vQ; varying vec4 vC;` + FOUR + `void main(){
  const float L = 13.; bool up = iR.w < .5; vec2 q = iR.xy * L + vec2(sin(time * .13 + iR.z * 40.), cos(time * .11 + iR.x * 40.)) * .6 + wind.xz * time * .05; q += floor((eye.xz - q) / L + .5) * L; float h = fract(iR.z + time * (up ? .010 : -.020)) * 3.2, r0 = mix(.007, .016, fract(iR.x * 53.)); vec3 w = vec3(q.x, textureLod(heights, highUv(q), 0.).r + h, q.y); vec2 li = textureLod(lightMap, mapUv(w), 2.).rg; float d = distance(w, eye), r = max(r0, d * .0021), s = sideOf(w);
  vC = vec4(four(w, vec3(.95,.76,.40), vec3(.78,.92,.60), vec3(.60,.72,.95), vec3(.80,.74,.72)) * (skyCol * .9 + keyCol * .45 * li.r), .62 * r0 / r * (up ? 1. - s : s) * smoothstep(L * .5, L * .32, distance(q, eye.xz)) * smoothstep(.5, 1.4, d) * smoothstep(1., .86, li.g) * smoothstep(0., .35, h) * smoothstep(3.2, 2.6, h)); if (vC.a < .02) { gl_Position = vec4(2., 2., 2., 1.); return; }
  vQ = position.xy * 2.; vec4 v = viewMatrix * vec4(w, 1.); v.xy += vQ * r * 1.6; gl_Position = projectionMatrix * v; }`, `varying vec2 vQ; varying vec4 vC; void main(){ float a = 1. - dot(vQ, vQ); if (a < 0.) discard; gl_FragColor = vec4(finish(vC.rgb), vC.a * a * a); }`];
export class WoodLight {
  constructor(field, detail) {
    let s = 11; const r = () => (s = s * 16807 % 2147483647) / 2147483647, q = new THREE.PlaneGeometry(1, 1), copies = (n, at) => { const g = new THREE.InstancedBufferGeometry(); g.index = q.index; g.setAttribute('position', q.attributes.position); for (const [k, a, i] of at) g.setAttribute(k, new THREE.InstancedBufferAttribute(new Float32Array(a), i)); g.instanceCount = n; return g; }, put = (g, m) => { const o = new THREE.Mesh(g, m); o.frustumCulled = o.matrixAutoUpdate = false; o.renderOrder = 2; field.root.add(o); return o; };
    /* a shaft hangs from the rim of a real crown: the line from its foot to the sun goes by all crowns, and close by one of them */
    const P = [], C = [], J = field.D.json.kinds, crowns = field.trees.filter(t => t.tree && t.k < 10).map(t => { const d = J[t.k], R = d.s * t.s; return [t.x, t.y + (d.c[1] + .3 * d.s) * t.s, t.z, R * .55]; }), D = W.keyDir.value;
    for (const [x, z, k] of OPEN) { const near = crowns.filter(c => Math.abs(c[0] - x * U) < 10 && Math.abs(c[2] - z * U) < 10), wide = k === 1 ? 4.2 : 2.4; let best = null;
      for (let i = 0; i < 14; i++) { const X = x * U + (r() - .5) * wide, Z = z * U + (r() - .5) * wide, Y = field.hAt(X / U, Z / U) * U; let m = 9, L = 0; for (const [a, b, c, R] of near) { const l = (a - X) * D.x + (b - Y) * D.y + (c - Z) * D.z, off = Math.hypot(a - X - D.x * l, b - Y - D.y * l, c - Z - D.z * l) / R; if (l > 1.5 && off < m) { m = off; L = l + R * .4; } } if (m > .8 && m < 1.35 && L > 3 && (!best || Math.abs(m - .98) < best[4])) best = [X, Y, Z, L, Math.abs(m - .98)]; }
      if (best) { P.push(best[0], best[1], best[2], .2 + .42 * r() ** 2); C.push(r(), best[3], k * (.32 + .24 * r())); } }
    const N = C.length / 3;
    const add = { transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor }, R = Array.from({ length: 150 * 4 }, r);
    this.all = [put(copies(N, [['iP', P, 4], ['iC', C, 3]]), mat('shaft', ...SHAFT, { detail: { value: detail } }, add)), put(copies(150, [['iR', R, 4]]), mat('speck', ...SPECK, { heights: { value: field.heights } }, { transparent: true, depthWrite: false }))];
  }
  /** q: how good the picture is */
  frame(q) { for (const o of this.all) o.visible = q > .7; }
}
