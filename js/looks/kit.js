// The tools the looks of the powers are made with (js/looks/<hero>.js). Each of them is a fixed number of things that are ready before the match begins: nothing is compiled in a fight, and when there are too many at once the oldest makes room.
// Places are in paces on the board: x across, y up, z down the map. Times are in seconds on the board's clock, `now`. Colours may go beyond 1: that is how bright light is.
import { THREE, G, SOFT } from '../gfx.js';
import { U, W } from '../world.js';
import { TICK } from '../data.js';
import { SEG, line } from '../bolts.js';
import { HEAD } from '../spells.js';
import { STAND } from '../grove.js';
import { HEARTS } from '../land.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), rnd = (a, b) => a + Math.random() * (b - a), clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, sm = (v, a = 0, b = 1) => { v = clamp((v - a) / (b - a)); return v * v * (3 - 2 * v); }, PI2 = 6.28318, GONE = 'gl_Position = vec4(2., 2., 2., 1.); return;';
const v1 = V(), v2 = V(), C = [0, 0, 0, 0], SKIN = new Float32Array(SEG * 3 + 3), LIMB = [1, 2, 3, 3, 7, 8, 11, 12, 14, 15, 18, 19];

/** n things whose numbers are written once, when they begin. From then on the graphics card moves them by the clock */
export class Crowd {
  constructor(board, n, geo, slots, name, [vs, fs], order, own = {}, solid = false) { /* vs, fs: with HEAD in front of them. own: more uniforms */
    const g = new THREE.InstancedBufferGeometry(); g.index = geo.index; for (const k in geo.attributes) g.setAttribute(k, geo.attributes[k]); const w = this.w = slots * 4, b = this.b = new THREE.InstancedInterleavedBuffer(new Float32Array(n * w).fill(-99), w).setUsage(THREE.DynamicDrawUsage);
    for (let i = 0; i < slots; i++) g.setAttribute('i' + 'ABCDE'[i], new THREE.InterleavedBufferAttribute(b, 4, i * 4)); g.instanceCount = n; const s = board.spells; this.now = { value: 0 };
    this.m = new THREE.Mesh(g, new THREE.ShaderMaterial({ name, uniforms: { clip: G.clip, time: G.time, now: this.now, near: s.near, map: s.map, hMap: G.hMap, worldR: G.worldR, lightMap: W.lightMap, ...own }, vertexShader: HEAD + 'uniform float now;\n' + vs, fragmentShader: HEAD + fs, side: THREE.DoubleSide, ...(solid ? {} : { transparent: true, depthWrite: false, ...SOFT }) }));
    this.m.frustumCulled = false; this.m.matrixAutoUpdate = false; this.m.renderOrder = order; board.add(this.m); this.n = n; this.k = 0; this.until = 0;
  }
  /** end: when it is over */
  add(end, ...v) { const o = this.k * this.w; this.b.array.set(v, o); this.b.addUpdateRange(o, this.w); this.b.needsUpdate = true; this.k = (this.k + 1) % this.n; if (end > this.until) this.until = end; }
  clear(now) { this.b.array.fill(-99); this.b.clearUpdateRanges(); this.b.addUpdateRange(0, this.b.array.length); this.b.needsUpdate = true; this.k = 0; this.until = now + .5; }          // drawn, empty, for a moment: so its shader is ready when it is wanted
  frame(now) { this.now.value = now; this.m.visible = now < this.until; }
}
// ---------------------------------------------------------------- rings of air. A bright edge in front and a dark one behind it: that is what a bent view looks like, without bending anything
const AIR = [/* glsl */`attribute vec4 iA, iB, iC, iD; varying vec3 vW; varying vec2 vQ; flat varying vec4 vC; flat varying float vS;
void main(){ // position: how far round, and across the band, -1 its rear edge, 1 its front edge. iA: where it leaves, and when. iB: which way, and how long it lasts. iC: how wide it is at first and at last, how far it travels, how strong (below 0: it turns its flat side to whoever stands behind it). iD: its colour, and a number of its own
  float k = (now - iA.w) / iB.w; if (k <= 0. || k >= 1.) { ${GONE} } float e = 1. - (1. - k) * (1. - k), q = position.x * 6.28318, r = mix(iC.x, iC.y, e), w = r * .16 + .05, up = max(step(.9, abs(iB.y)), step(iC.w, 0.));
  r *= 1. + .035 * sin(q * 5. + iD.w * 40.) + .02 * sin(q * 11. - iD.w * 23.); vec3 d = iB.xyz, s = normalize(abs(d.y) > .9 ? vec3(d.y, -d.x, 0.) : vec3(d.z, 0., -d.x)), u = cross(d, s), o = s * cos(q) + u * sin(q);
  vec4 m = modelMatrix * vec4(iA.xyz + d * (iC.z * e + position.y * w * mix(1.1, .25, up)) + o * (r + position.y * w * mix(.35, 1., up)), 1.); vW = m.xyz; vQ = vec2(position.x, position.y); vS = iD.w; vC = vec4(iD.rgb, abs(iC.w) * smoothstep(0., .10, k) * pow(1. - k, .75) * mix(.30, 1., max(up, smoothstep(.15, .75, abs(dot(d, normalize(cameraPosition - m.xyz))))))); gl_Position = projectionMatrix * viewMatrix * m; }`, /* glsl */`varying vec3 vW; varying vec2 vQ; flat varying vec4 vC; flat varying float vS;
void main(){
  float x = abs(vQ.x - .5), n = texture2D(map, vec2(x * 1.3 + vS, vQ.y * .07 + time * .13)).r, ray = texture2D(map, vec2(x * 4.7 + vS * 3., vS + vQ.y * .03)).r, y = vQ.y + (n - .5) * 1.1 + (ray - .5) * .9, hi = smoothstep(-.25, .50, y) * smoothstep(1., .20, vQ.y), lo = smoothstep(-1., -.25, vQ.y) * smoothstep(.45, -.35, y), a = vC.w * fair(vW, .7, 2.2) * mix(.08, 1., smoothstep(.34, .68, ray * .6 + n * .4));
  gl_FragColor = vec4(pow(vC.rgb * hi * a * .8, vec3(2.2)), clamp(lo * a * .62 + hi * a * .26, 0., .75));
#include <colorspace_fragment>
}`];
// ---------------------------------------------------------------- what breaks loose: chips of stone, clods, splinters of wood or ice, embers. Solid, so they cost next to nothing. They fly, fall, bounce once and lie there
const CHIP = [/* glsl */`attribute vec4 iA, iB, iC, iD; attribute vec3 nrm; varying vec3 vN; varying vec3 vW; flat varying vec4 vC;
void main(){ // iA: where it breaks loose, and when. iB: how fast it goes, and how long it lasts. iC: its colour, and how big it is. iD: how high the ground is where it comes down, a number of its own, how long and thin it is, how hot
  float t = now - iA.w; if (t < 0. || t > iB.w) { ${GONE} } const float g = 14.; float T = (iB.y + sqrt(iB.y * iB.y + 2. * g * max(iA.y - iD.x, 0.))) / g, v = (g * T - iB.y) * .32, T2 = 2. * v / g, a = min(t, T), b = clamp(t - T, 0., T2), s = iD.y;
  if (iB.y < 0.) { // one that stays in the ground: it bursts out, stands there and sinks again. iB: which way it leans
    float h = smoothstep(0., .09, t) * (1. + .12 * exp(-t * 9.) * sin(t * 40.)) * smoothstep(iB.w, iB.w * .6, t), w = s * 6.283; vec3 q = (position - vec3(0., .05, 0.)) * vec3(iC.w * 1.5, iC.w * iD.z * h, iC.w * 1.5), n = normalize(nrm * vec3(iD.z, 1.5, iD.z)); q.xz = mat2(cos(w), -sin(w), sin(w), cos(w)) * q.xz; n.xz = mat2(cos(w), -sin(w), sin(w), cos(w)) * n.xz; q.xz += iB.xz * max(q.y, 0.);
    vec4 m = modelMatrix * vec4(iA.xyz + q, 1.); vN = n; vW = m.xyz; vC = vec4(iC.rgb, iD.w * exp(-2.2 * t)); gl_Position = projectionMatrix * viewMatrix * m; return; }
  vec3 p = iA.xyz + iB.xyz * a; p.y -= .5 * g * a * a; if (t > T) { p.y = iD.x + v * b - .5 * g * b * b; p.xz += iB.xz * .42 * b; } float w = s * 6.283 + (a + b * .5) * (6. + 9. * fract(s * 7.7)), z = iC.w * smoothstep(0., .03, t) * smoothstep(iB.w, iB.w - .35, t);
  vec3 x = normalize(vec3(sin(s * 40.), .4 * cos(s * 23.), cos(s * 40.))), F = vec3(1. + .5 * fract(s * 13.), iD.z, .45 + .8 * fract(s * 29.)), q = position * F * z, n = normalize(nrm / F); float c = cos(w), d = sin(w); q = q * c + cross(x, q) * d + x * dot(x, q) * (1. - c); n = n * c + cross(x, n) * d + x * dot(x, n) * (1. - c);
  vec4 m = modelMatrix * vec4(p + q, 1.); vN = n; vW = m.xyz; vC = vec4(iC.rgb, iD.w * exp(-2.2 * t)); gl_Position = projectionMatrix * viewMatrix * m; }`, STAND + /* glsl */`varying vec3 vN; varying vec3 vW; flat varying vec4 vC;
void main(){ if (clip.w > 0. && distance(vW.xz, clip.xz) > clip.w) discard; vec3 N = normalize(vN); if (!gl_FrontFacing) N = -N; gl_FragColor = stand(vC.rgb, N, vW, vC.w);
#include <colorspace_fragment>
}`];
// ---------------------------------------------------------------- dust, smoke, spray: soft clouds that roll away and thin out. Where they meet the ground they fade, so no straight edge shows
const DUST = [/* glsl */`attribute vec4 iA, iB, iC, iD; varying vec2 vT; varying vec3 vW; varying vec3 vP; flat varying vec4 vC; flat varying float vS;
void main(){ // iA: where, and when. iB: how fast it rolls and rises, and how long it lasts. iC: its colour, and how wide it gets. iD: a number of its own, how dense it is, how wide it begins, how much of that is height
  float t = now - iA.w, k = t / iB.w; if (k <= 0. || k >= 1.) { ${GONE} } float e = (1. - exp(-3.2 * k)) / .959, r = mix(iD.z, iC.w, e); vec3 p = iA.xyz + vec3(iB.x * iB.w * .30 * e, iB.y * t, iB.z * iB.w * .30 * e); p.y += r * iD.w * .55;
  float s = length(modelMatrix[0].xyz); vec3 o = (modelMatrix * vec4(p, 1.)).xyz, f = normalize(cameraPosition - o), x = normalize(cross(vec3(0., 1., 0.), f)), y = cross(f, x); vT = uv * 2. - 1.; vec3 q = x * vT.x * r + y * vT.y * r * mix(iD.w, 1., smoothstep(.2, .85, abs(f.y)));
  vP = iA.xyz + q * .6; vW = o + q * s; vS = iD.x; vC = vec4(iC.rgb, iD.y * smoothstep(0., .08, k) * pow(1. - k, 1.4)); gl_Position = projectionMatrix * viewMatrix * vec4(vW, 1.); }`, /* glsl */`uniform highp sampler2D hMap; uniform float worldR; varying vec2 vT; varying vec3 vW; varying vec3 vP; flat varying vec4 vC; flat varying float vS;
void main(){
  float d = length(vT), y = near > .5 ? (vW.y - max(texture2D(hMap, (vW.xz / .7 + worldR + .5) / (2. * worldR + 1.)).r, -.55)) / .7 : 1., n = texture2D(map, vP.xz * .17 + vP.y * vec2(.11, -.15) + vS + vec2(time * .02, 0.)).r;
  float a = smoothstep(1., .2, d) * smoothstep(.24, .66, n + .28 * (1. - d)) * smoothstep(-.02, .28, y) * vC.a * fair(vW, .7, 1.9); if (a < .004) discard; gl_FragColor = lit(vC.rgb * (.62 + .5 * n + .22 * vT.y), a, .92);
#include <colorspace_fragment>
}`];

const band = (n => { const P = [], I = []; for (let i = 0; i <= n; i++) for (const y of [-1, 0, 1]) { P.push(i / n, y, 0); const a = i * 3 + y + 1; if (i < n && y < 1) I.push(a, a + 1, a + 3, a + 1, a + 4, a + 3); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); return g; });
// ---------------------------------------------------------------- a band of light behind a hand or a blade that swings: it makes a motion readable from far away
const SWEEP = [/* glsl */`attribute vec4 iA, iB, iC, iD, iE; varying vec2 vQ; varying vec3 vW; varying float vG; flat varying vec4 vC;
void main(){ // position: along (0 where it was a picture ago, 1 where it is) and across (0 the tip, 1 towards the grip). iA, iB: the two places and their times. iC, iD: from tip to grip at both, how long it lasts, how bright. iE: its colour, and from how near it may be seen
  float u = position.x, k = (now - mix(iA.w, iB.w, u)) / iC.w; if (k >= 1. || now - iB.w >= iC.w) { ${GONE} } vec4 m = modelMatrix * vec4(mix(iA.xyz, iB.xyz, u) + mix(iC.xyz, iD.xyz, u) * position.y * (1. - .6 * k), 1.);
  vW = m.xyz; vQ = vec2(k, position.y); vG = iD.w * (1. - k) * (1. - k); vC = iE; gl_Position = projectionMatrix * viewMatrix * m; }`, /* glsl */`varying vec2 vQ; varying vec3 vW; varying float vG; flat varying vec4 vC;
void main(){ float n = texture2D(map, vec2(vQ.y * .5, vQ.x * .25 + time * .1)).r, a = vG * fair(vW, vC.w, vC.w * 2.2) * pow(1. - vQ.y, 1.3) * smoothstep(.15, .6, n + .3 * (1. - vQ.y)); gl_FragColor = vec4(pow(mix(vC.rgb, vec3(1.), .55 * smoothstep(.75, 1., 1. - vQ.y) * vG) * a, vec3(2.2)), a * .25);
#include <colorspace_fragment>
}`];
// ---------------------------------------------------------------- a bubble of which one sees nothing but the rim: it hides nobody, and from inside there is nothing of it
const SHELL = [/* glsl */`attribute vec4 iA, iB, iC, iD; varying vec3 vW; varying vec2 vQ; flat varying vec4 vC; flat varying float vS;
void main(){ // position: how far round, and across the band, -1 its inner edge, 1 its outer one. iA: its middle, and when. iB: how wide it is at first and at last, how long it grows, how long it lasts in all. iC: its colour, and how strong. iD: how long it fades, a number of its own, how high for its width
  float t = now - iA.w; if (t < 0. || t > iB.w) { ${GONE} } float e = 1. - clamp(t / iB.z, 0., 1.), R = mix(iB.y, iB.x, e * e * e) * length(modelMatrix[0].xyz); vec3 o = (modelMatrix * vec4(iA.xyz, 1.)).xyz, tall = vec3(1., iD.z, 1.), f = (cameraPosition - o) / tall; float d = length(f), k = R / d, q = position.x * 6.28318; if (k > .97) { ${GONE} } f /= d;
  vec3 x = normalize(cross(vec3(0., 1., 0.), f)), y = cross(f, x), p = f * R * k + (x * cos(q) + y * sin(q)) * (R * sqrt(1. - k * k) + position.y * (position.y < 0. ? .30 : .04) * R); vW = o + p * tall; vQ = position.xy; vS = iD.y;
  vC = vec4(iC.rgb, iC.w * smoothstep(0., .08, t) * smoothstep(iB.w, iB.w - iD.x, t) * smoothstep(.97, .65, k)); gl_Position = projectionMatrix * viewMatrix * vec4(vW, 1.); }`, /* glsl */`varying vec3 vW; varying vec2 vQ; flat varying vec4 vC; flat varying float vS;
void main(){
  float x = abs(vQ.x - .5), n = texture2D(map, vec2(x * 2.3 + vS, vQ.y * .10 + time * .11)).r, m = texture2D(map, vec2(x * 6.1 - vS, vQ.y * .22 - time * .17)).r, e = smoothstep(1., .45, vQ.y) * pow(smoothstep(-1., .62, vQ.y), 2.2), a = vC.w * e * (.30 + 1.1 * n * (.5 + m)) * fair(vW, .8, 2.6);
  if (a < .003) discard; gl_FragColor = vec4(pow(vC.rgb * min(a, 1.2), vec3(2.2)), clamp(a * .30, 0., .5));
#include <colorspace_fragment>
}`];
// ---------------------------------------------------------------- tongues of fire that stand on the ground or on somebody's body, and turn to whoever looks at them
const FIRE = [/* glsl */`attribute vec4 iA, iB, iC, iD; varying vec2 vT; varying vec3 vW; flat varying vec4 vC; flat varying vec2 vS;
void main(){ // iA: where, and when. iB: how it drifts, and how long it lasts. iC: its colour (below 0: as fire is), and how strong. iD: a number of its own, how wide, how high, how long it takes to catch
  float t = now - iA.w; if (t < 0. || t > iB.w) { ${GONE} } float k = t / iB.w, h = iD.z * mix(.30, 1., smoothstep(0., iD.w, t)) * (1. - .45 * smoothstep(.55, 1., k)); vec3 o = (modelMatrix * vec4(iA.xyz + iB.xyz * t, 1.)).xyz, f = cameraPosition - o;
  vT = vec2(uv.x * 2. - 1., uv.y); vW = o + (normalize(vec3(f.z, 0., -f.x)) * vT.x * iD.y + vec3(0., vT.y * h, 0.)) * length(modelMatrix[0].xyz); vC = iC; vS = vec2(iD.x, smoothstep(0., min(.08, iD.w), t) * smoothstep(1., .5, k)); gl_Position = projectionMatrix * viewMatrix * vec4(vW, 1.); }`, /* glsl */`varying vec2 vT; varying vec3 vW; flat varying vec4 vC; flat varying vec2 vS;
void main(){
  // a drop with its point up, which licks to and fro and is torn into strands the higher it gets
  float v = vT.y, s = vS.x * 6.283, u = vT.x + v * (.30 * sin(v * 3.6 - time * 8.3 + s) + .16 * sin(v * 7.1 - time * 13.1 + s * 2.3)), n = texture2D(map, vec2(u * .15 + vS.x * 3.7, v * .26 - time * .60 + vS.x)).r, m = texture2D(map, vec2(u * .40 - vS.x * 2.3, v * .50 - time * 1.05)).r, w = smoothstep(-.08, .20, v) * pow(1. - v, .8) * .80, f = 1. - abs(u) / max(w, .03) + (n - .5) * (.4 + 2.2 * v) + (m - .5) * (.4 + 1.6 * v);
  float a = smoothstep(.02, .30, f) * smoothstep(1., .8, abs(vT.x)) * smoothstep(0., .10, v) * smoothstep(1., .86, v) * smoothstep(.12, .50, m + .45 * (1. - v)) * vS.y * vC.w * fair(vW, .5, 1.6); if (a < .004) discard; f = .14 + f * .60 + (n - .5) * .5 - v * .36 - (1. - vS.y) * .35; gl_FragColor = lit(vC.r < 0. ? ember(f) : mix(vC.rgb * .30, vC.rgb + .35, smoothstep(.12, 1., f)), a, .75);
#include <colorspace_fragment>
}`];
/** a chip: two uneven points over a crooked triangle, six flat sides */
const shard = () => { const A = [0, .56, .04], B = [.05, -.44, 0], R = [[.30, .02, .02], [-.13, -.06, .26], [-.17, .05, -.24]], P = [], N = []; for (let i = 0; i < 3; i++) for (const [a, b, c] of [[A, R[(i + 1) % 3], R[i]], [B, R[i], R[(i + 1) % 3]]]) { const u = b.map((v, k) => v - a[k]), w = c.map((v, k) => v - a[k]), n = [u[2] * w[1] - u[1] * w[2], u[0] * w[2] - u[2] * w[0], u[1] * w[0] - u[0] * w[1]], l = Math.hypot(...n); for (const v of [a, b, c]) { P.push(...v); N.push(...n.map(q => q / l)); } } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('nrm', new THREE.Float32BufferAttribute(N, 3)); return g; };

export class Kit {
  constructor(board) {
    this.board = board; this.airs = new Crowd(board, 24, band(40), 4, 'air', AIR, 6); this.chip = new Crowd(board, 192, shard(), 4, 'chip', CHIP, 0, {}, true); const q = new THREE.PlaneGeometry(1, 1); q.deleteAttribute('normal'); this.puff = new Crowd(board, 64, q, 4, 'dust', DUST, 6);
    const flap = new THREE.PlaneGeometry(1, 1); flap.translate(.5, .5, 0); flap.deleteAttribute('normal'); flap.deleteAttribute('uv'); this.flaps = new Crowd(board, 128, flap, 5, 'sweep', SWEEP, 7);
    this.shells = new Crowd(board, 12, band(40), 4, 'shell', SHELL, 6); this.shells.count = 0; this.fires = new Crowd(board, 96, q, 4, 'fire', FIRE, 6); this.crowds = [this.airs, this.chip, this.puff, this.flaps, this.shells, this.fires]; this.ways = Array.from({ length: 32 }, () => ({ P: new Float32Array(SEG * 3 + 3), n: SEG })); this.nw = 0; this.glows = new Map(); this.lights = []; this.on = []; this.inside = false; this.want = 0;
  }
  get now() { return this.board.t; }
  get me() { return this.S.sim.player; }
  clear() { for (const c of this.crowds) c.clear(this.now); for (const g of this.glows.values()) g.a && (g.a.charge = 0); this.glows.clear(); this.lights.length = this.on.length = 0; W.spCol.value.set(0, 0, 0); }
  // ---------------------------------------------------------------- places
  /** yours, and you look out of your own eyes: keep light out of the middle of your view */
  own(u) { return !!u && u === this.me && this.inside; }
  /** where a hand is ('L' or 'R', the palm), the 'tip' of the weapon, or the 'mouth'. In first person it is the drawn body, so in the headset it is where your real hand is. On the war table a place above the piece */
  hand(u, what = 'tip', out = V()) {
    const b = this.board, a = b.fp && b.live.get(u.id); if (a && a.ch.human) { const J = a.ch.J, i = what === 'L' ? 9 : what === 'R' ? 13 : what === 'mouth' ? 5 : 0; if (!i) a.tip(out); else a.point(i, i === 5 ? [0, (a.ch.meta.eye || 1.6) - .07, J[17] + .12] : [0, 1, 2].map(k => J[i * 3 + k] + (J[i * 3 + k] - J[i * 3 - 3 + k]) * .32), out); return out.multiplyScalar(1 / U); }
    const p = b.pos.get(u.id) || u, x = p.x, z = p.z ?? u.y, s = what === 'L' ? .45 : what === 'R' ? -.45 : 0, f = what === 'mouth' ? .35 : .6; return out.set(x + Math.sin(u.face) * f + Math.cos(u.face) * s, b.hAt(x, z) + (what === 'mouth' ? 2.3 : 1.7), z + Math.cos(u.face) * f - Math.sin(u.face) * s);
  }
  /** the middle of somebody's body `sec` from now, if they go on as they do. up: as a share of their height */
  body(u, sec = 0, up = .55, out = V()) { const b = this.board, p = b.pos.get(u.id), x = (p ? p.x : u.x) + (u.x - u.px) / TICK * sec, z = (p ? p.z : u.y) + (u.y - u.py) / TICK * sec; return out.set(x, b.hAt(x, z) + (b.fp ? b.tall(u) * up : 1.4), z); }
  /** some place on somebody's body, as it stands, runs or leaps in this picture: for whatever burns, drips or sticks there */
  skin(u, out = V()) {
    const b = this.board, a = b.fp && b.live.get(u.id); if (a && a.ch.human) { const J = a.ch.J, i = LIMB[Math.random() * LIMB.length | 0], k = Math.random(), o = i * 3; return a.point(i, [0, 1, 2].map(n => J[o + n] + (J[o + 3 + n] - J[o + n]) * k + rnd(-.08, .08)), out).multiplyScalar(1 / U); }
    const H = b.fp ? b.tall(u) : 2.4, q = rnd(0, PI2), r = H * rnd(.02, .09); this.body(u, 0, 0, out); return out.set(out.x + Math.cos(q) * r, out.y + H * rnd(.12, .8), out.z + Math.sin(q) * r);
  }
  /** the ground there, or the river's water: where something begins that bursts, burns or rolls away there */
  ground(x, z, out = V()) { return out.set(x, this.board.top(x, z), z); }
  /** the colour of what breaks off the ground there: spray in the river, pale stone in the two bases, earth elsewhere */
  soil(x, z) { return this.board.hAt(x, z) < -.7 ? [.72, .88, .95] : Math.min(Math.hypot(x - HEARTS[0].x, z - HEARTS[0].y), Math.hypot(x - HEARTS[1].x, z - HEARTS[1].y)) < 36.5 ? [.78, .73, .66] : x - z < 0 ? [.74, .56, .36] : [.52, .42, .48]; }
  /** how much of a thing is worth drawing at (x, z): all of it near you, less the further off, two thirds on the war table. chips, dust and forks count with it by themselves, so ten heroes may cast at once */
  much(x, z) { const m = this.me; return !this.board.fp ? .65 : m ? 1 - .65 * sm(Math.hypot(m.x - x, m.y - z), 14, 40) : 1; }
  // ---------------------------------------------------------------- time
  /** does f once, in `sec` seconds. later(0, f) is still the same picture, but after the bodies have moved: for whatever begins at a hand */
  later(sec, f) { this.board.bolts.at(this.now + sec, f); }
  /** does f(age, k, dt) every frame for `sec` seconds, k from 0 to 1. It ends early when f returns false */
  during(sec, f) { this.on.push({ t: this.now, sec, f }); }
  // ---------------------------------------------------------------- light in hands and weapon
  /** Light gathers in somebody's fingers and weapon: it grows for `sec`, then goes within `down`. part: how much into the left hand, the right hand and the weapon. Solid light on the body itself: it costs nothing, and you see it on your own hands too */
  charge(u, { sec = .2, down = .35, most = 1, c = [.5, .8, 1.6], part = [1, 1, 1] } = {}) { const a = this.board.live.get(u.id); this.glows.set(u.id, { t: this.now, sec, down, most, a, from: a ? a.charge : 0 }); if (a) { a.ch.lit.chC.value.set(...c); a.ch.lit.chK.value.set(...part); } }
  /** Your own hand already glows a little while you aim, and in the moment before the rules have heard you: an answer in the same picture. Said anew every frame (index.js) */
  ready(u, k, c, part) { const a = this.board.live.get(u.id); if (!a || this.glows.has(u.id)) return; this.want = k; a.ch.lit.chC.value.set(...c); a.ch.lit.chK.value.set(...part); }
  /** thin streaks of light drawn from all sides into a hand or the tip of the weapon, for `sec`. They come in on bends, as into a whirl, and go out before they meet: straight ones would be a star */
  gather(u, { sec = .2, n = 9, r = .8, c = [.5, .8, 1.6], at = 'tip', size = .05 } = {}) {
    const own = this.own(u), R = own ? r * .4 : r, z = own ? size * .5 : size, turn = Math.random() < .5 ? 2.4 : -2.4, S = Array.from({ length: n }, () => { const y = rnd(-.6, .8), a = rnd(0, PI2), q = Math.sqrt(1 - y * y); return [q, y, a, rnd(0, .45), turn * rnd(.7, 1.2)]; });
    this.during(sec, (t, k) => { const p = this.hand(u, at, v1); for (const s of S) { const j = clamp((k - s[3]) / (1 - s[3])), i = 1 - j, e = i - .08; if (j <= 0 || j >= .9) continue; const d = R * i ** 1.5, D = R * e ** 1.5, a = s[2] + s[4] * i, b = s[2] + s[4] * e, X = Math.cos(a) * s[0] * d, Y = s[1] * d, Z = Math.sin(a) * s[0] * d, x = Math.cos(b) * s[0] * D - X, y = s[1] * D - Y, q = Math.sin(b) * s[0] * D - Z, l = Math.hypot(x, y, q) || 1; C[0] = c[0]; C[1] = c[1]; C[2] = c[2]; C[3] = Math.min(1, j * 4) * (1 - sm(j, .5, .9)) * .9; this.board.glow(p.x + X, p.y + Y, p.z + Z, z, C, 2, x / l, y / l, q / l, 2.2 + 3.5 * i); } });
  }
  /** A band of light behind the weapon (or a hand: 'L', 'R'), from now on for `sec`: for the swing in a motion. w: how much of the way from the tip to the grip it covers, life: how long it hangs in the air. Not on the war table: there nobody would see it */
  sweep(u, { sec = .3, life = .16, w = .6, g = .8, c = [.5, .8, 1.6], at = 'tip' } = {}) {
    if (!this.board.fp) return; const own = this.own(u), P = V(), A = V(), p = V(), a = V(), far = own ? .28 : .7; let was = 0;
    this.during(sec, () => { this.hand(u, at, p); this.hand(u, at === 'L' ? 'L' : 'R', a); if (at !== 'tip') { const q = this.board.live.get(u.id); if (!q) return false; q.point(at === 'L' ? 8 : 12, [0, 1, 2].map(k => q.ch.J[(at === 'L' ? 24 : 36) + k]), a).multiplyScalar(1 / U); } a.sub(p).multiplyScalar(own ? w * .5 : w); const t = this.now; if (was && t > was && t - was < .1) this.flaps.add(t + life, P.x, P.y, P.z, was, p.x, p.y, p.z, t, A.x, A.y, A.z, life, a.x, a.y, a.z, own ? g * .7 : g, c[0], c[1], c[2], far); P.copy(p); A.copy(a); was = t; });
  }
  /** One light that falls on every body near it, r paces wide. It grows and fades by itself. The brightest one counts */
  light(x, y, z, { r = 5, c = [.5, .8, 1.6], g = 1, t = this.now, hold = 0, life = .45 } = {}) { this.lights.push({ x, y, z, r, c, g, t, hold, life }); if (this.lights.length > 8) this.lights.shift(); }
  // ---------------------------------------------------------------- light that runs along a way
  way() { return this.ways[this.nw++ % this.ways.length]; }
  /** where the light is that runs along w, k from 0 to 1 */
  along(w, k, out = V()) { const f = clamp(k) * w.n, i = Math.min(w.n - 1, f | 0), q = f - i, o = i * 3, P = w.P; return out.set(P[o] + (P[o + 3] - P[o]) * q, P[o + 1] + (P[o + 4] - P[o + 1]) * q, P[o + 2] + (P[o + 5] - P[o + 2]) * q); }
  /** Crooked light that runs from a to b in `sec`, with a bright head that lights up the ground under it. All of it stays lit for `hold` after it has arrived, then fades together within `life`, so it is one brightening however long the way. In a chain a short hold lets one see it walk from one to the next. w: half its width, wild: how crooked, bow: how far it bends upwards, forks: side arms, dark: with a dark core, own: out of your own hand */
  run(a, b, { t = this.now, sec = .25, hold = .1, life = .35, w = .075, g = 1, c = [.24, .50, 1.10], wide = .75, wild = .11, bow = .07, forks = 2, twin = true, dark = false, own = false, head = 1 } = {}) {
    forks = Math.round(forks * this.much(b.x, b.z)); const L = this.board.bolts, y = this.way(), P = y.P, l = line(P, a.x, a.y, a.z, b.x, b.y, b.z, SEG, own ? wild * .5 : wild), h = l * (own ? Math.max(.10, bow) : bow); for (let j = 1; j < SEG; j++) P[j * 3 + 1] += h * Math.sin(j / SEG * 3.1416);
    L.strip(P, 0, 1, t, sec, life, w, w, g, g, 0, .1, c, hold, dark, true); if (wide) L.strip(P, 0, 1, t, sec, life, wide, wide, g * .36, g * .36, 1, .05, c, hold); if (twin) { const q = this.way(); line(q.P, a.x, a.y, a.z, b.x, b.y, b.z, SEG, wild * (own ? .6 : .95)); for (let j = 1; j < SEG; j++) q.P[j * 3 + 1] += h * Math.sin(j / SEG * 3.1416); L.strip(q.P, 0, 1, t, sec, life * .8, w * .36, w * .36, g * .6, g * .6, 0, .1, c, hold, false, true); }
    for (let i = 0; i < forks; i++) { const j = 2 + (Math.random() * 8 | 0), q = rnd(0, PI2); L.fork(P, j, Math.cos(q), rnd(-.8, .8), Math.sin(q), l * rnd(.12, .26), t + sec * j / SEG, life * .7, w * .5, g * .6, c, hold * .5, true); }
    if (head) this.during(t - this.now + sec + .03, () => { const k = (this.now - t - .03) / sec; if (k < 0) return true; const p = this.along(y, k, v1), o = this.board, n = o.hAt(p.x, p.z), q = own ? sm(k, .15, .5) : 1; C[0] = c[0] * .8 + .3; C[1] = c[1] * .8 + .3; C[2] = c[2] * .8 + .3; C[3] = .9 * head * q; o.glow(p.x, p.y, p.z, .30, C); C[0] = c[0] * 1.6; C[1] = c[1] * 1.6; C[2] = c[2] * 1.6; C[3] = .34 * head * q * clamp(1.4 - (p.y - n) * .22); o.decal(p.x, n, p.z, 1.7, C, 0, 0, .05); }); return y;
  }
  /** small branches of light that creep over somebody for `sec`: what a stroke leaves on whoever it hit, so one sees who is in the chain. They keep close to the body and go with it. When it is you, your own hands glow instead */
  crawl(u, { sec = .4, n = 2, every = .08, w = .024, g = .8, c = [.35, .62, 1.25] } = {}) {
    if (this.own(u)) return this.charge(u, { sec: .06, down: sec, most: .8, c, part: [1, 1, .3] }); let next = 0; const b = this.board, H = b.fp ? b.tall(u) : 2.4;
    this.during(sec, a => { if (a < next) return; next = a + every; const p = this.body(u, .06, 0, v2); for (let i = 0; i < n; i++) { const q = rnd(0, PI2), h = rnd(.25, .85) * H, dq = rnd(-2.6, 2.6), dh = rnd(-.35, .35) * H; for (let j = 0; j <= SEG; j++) { const k = j / SEG, r = H * rnd(.13, .20), A = q + dq * k; SKIN[j * 3] = p.x + Math.cos(A) * r; SKIN[j * 3 + 1] = p.y + clamp(h + dh * k + rnd(-.03, .03) * H, .08, H); SKIN[j * 3 + 2] = p.z + Math.sin(A) * r; } b.bolts.strip(SKIN, 0, 1, this.now, .05, .24, w, w, g, g * .6, 0, .03, c, 0, false, true); } });
  }
  /** A thread feels its way down from the sky onto (x, y, z) in `sec`: a warning, thin (w) and forked, with a bright tip one can follow. Gives back { hit(x, y, z, o) }, the stroke itself, which runs up the same way, so it always comes down where the thread pointed, or where its mark has gone meanwhile */
  leader(x, y, z, { sec = .3, h = 34, w = .04, c = [.24, .50, 1.10], g = 1, lean = .13, forks = 5 } = {}) {
    forks = Math.round(forks * this.much(x, z)); const L = this.board.bolts, W_ = { P: new Float32Array(SEG * 6 + 3), n: 0 }, P = W_.P, t = this.now, N = SEG * 2, tx = x + rnd(-lean, lean) * h, tz = z + rnd(-lean, lean) * h, b = .22, mx = x + (tx - x) * b + rnd(-.1, .1) * b * h, mz = z + (tz - z) * b + rnd(-.1, .1) * b * h; W_.n = N; line(P, tx, y + h, tz, mx, y + b * h, mz, SEG, .07); line(P, mx, y + b * h, mz, x, y, z, SEG, .15, SEG);
    if (g > 0) { L.strip(P, 0, 1, t, sec * .5, .14, w * .85, w, .50 * g, .80 * g, 0, .05, c, sec * .5, false, true); L.strip(P, SEG, 1, t + sec * .5, sec * .5, .14, w, w * 1.25, .80 * g, 1.0 * g, 0, .05, c, .01, false, true); L.strip(P, 0, 2, t, sec, .16, w * 15, w * 12, .12 * g, .34 * g, 1, .05, c, .01);
      this.during(sec + .02, () => { const p = this.along(W_, (this.now - t - .02) / sec, v1), o = this.board, n = o.hAt(p.x, p.z), k = clamp((this.now - t) / sec); C[0] = c[0] * .8 + .35; C[1] = c[1] * .8 + .35; C[2] = c[2] * .8 + .35; C[3] = .95 * g; o.glow(p.x, p.y, p.z, .34, C); C[0] = c[0] * 1.5; C[1] = c[1] * 1.5; C[2] = c[2] * 1.5; C[3] = .40 * g * k * k; o.decal(x, n, z, 1.1 + 1.1 * k, C, 0, 0, .05); }); } for (let i = 0; i < (g > 0 ? forks : 0); i++) { const j = 6 + (Math.random() * 14 | 0), a = rnd(0, PI2); L.fork(P, j, Math.cos(a), rnd(-1.6, -.8), Math.sin(a), h * rnd(.08, .16) * (1 - j / 40), t + sec * j / N, .14, w * .65, .70 * g, c, sec * (1 - j / N) * .6, true); }
    return { hit: (X = x, Y = y, Z = z, { w = .095, g = 1, hold = .08, life = .42, wide = .9, forks = 4, t = this.now } = {}) => {
      for (let j = 0; j <= N; j++) { const u = (j / N) ** 3, o = j * 3; P[o] += (X - x) * u; P[o + 1] += (Y - y) * u; P[o + 2] += (Z - z) * u; } L.strip(P, SEG, 1, t, -.03, life, w, w, g, g, 0, .08, c, hold); L.strip(P, 0, 1, t + .03, -.03, life, w * .8, w, .2 * g, g, 0, .08, c, hold); L.strip(P, 0, 2, t, -.06, life, wide * 1.3, wide, .06 * g, .5 * g, 1, .08, c, hold);
      const Q = this.way(), o = SEG * 3; line(Q.P, P[o], P[o + 1], P[o + 2], X, Y, Z, SEG, .20); L.strip(Q.P, 0, 1, t, -.03, life * .8, w * .30, w * .30, .4 * g, .5 * g, 0, .1, c, hold); for (let i = 0; i < forks; i++) { const j = 7 + (Math.random() * 13 | 0), a = rnd(0, PI2); L.fork(P, j, Math.cos(a), rnd(-1.4, -.6), Math.sin(a), h * rnd(.10, .22) * (1 - j / 40), t, life * .75, w * .5, g * .7, c, hold * .5); } } };
  }
  // ---------------------------------------------------------------- air, chips, dust
  /** Rings of air that leave (x, y, z) along (dx, dy, dz), n of them `gap` seconds apart. r0, r1: how wide at first and at last, far: how far they go, sec: how long each takes, g: how strong, flat: they turn their flat side to you, for those that leave your own mouth (and then r0 and r1 about alike: a ring that grows as fast as it flies away stands still in your view). Straight up (0, 1, 0) they lie flat and run outwards over the ground */
  air(x, y, z, dx, dy, dz, { n = 3, gap = .09, r0 = .15, r1 = 2, far = 5, sec = .6, g = .8, c = [.75, .85, 1], flat = false, t = this.now } = {}) { const l = Math.hypot(dx, dy, dz) || 1, s = flat ? -1 : 1; for (let i = 0; i < n; i++) { const T = t + i * gap; this.airs.add(T + sec, x, y, z, T, dx / l, dy / l, dz / l, sec, r0, r1 * (1 - i * .10), far * (1 - i * .08), s * g * (1 - i * .14), c[0], c[1], c[2], Math.random()); } }
  /** n solid pieces that jump off (x, y, z), or off a ring r wide round it: out paces a second sideways, up upwards. size in paces, thin: how long and thin (1 a crumb, 4 a splinter), hot: glowing at first, dir: only towards (dx, dz), as wide as `fan` */
  chips(x, y, z, { n = 14, r = .3, out = 3, up = 5, size = .16, c = null, thin = 1.2, hot = 0, life = 1.6, dir = null, fan = 1, t = this.now } = {}) {
    const b = this.board; c ||= this.soil(x, z); n = Math.ceil(n * this.much(x, z)); for (let i = 0; i < n; i++) { const a = dir ? Math.atan2(dir[1], dir[0]) + rnd(-fan, fan) : rnd(0, PI2), s = Math.cos(a), q = Math.sin(a), R = r * Math.sqrt(Math.random()), X = x + s * R, Z = z + q * R, o = out * rnd(.35, 1.15), v = up * rnd(.45, 1.1), T = 2 * v / 14, k = rnd(.72, 1.2); this.chip.add(t + life + .05, X, y + .05, Z, t + rnd(0, .05), s * o, v, q * o, life * rnd(.7, 1), c[0] * k, c[1] * k, c[2] * k, size * rnd(.45, 1.2), b.hAt(X + s * o * T, Z + q * o * T) + size * .12, Math.random(), thin * rnd(.7, 1.3), hot); }
  }
  /** n stones, thorns or spears of ice that burst upright out of the ground within r of (x, z), or along a line [dx, dz, long] from there, stand and sink again. size: how wide, thin: how much taller than wide, lean: how crooked they stand. They share the pool of the chips */
  spikes(x, z, { n = 9, r = 1.2, line = null, size = .5, thin = 1.8, lean = .35, c = null, hot = 0, life = 1.4, t = this.now, sec = 0 } = {}) {
    const b = this.board; c ||= this.soil(x, z).map(v => v * 1.08); for (let i = 0; i < n; i++) { const k = (i + Math.random()) / n, a = rnd(0, PI2), R = r * Math.sqrt(Math.random()), X = x + Math.cos(a) * R + (line ? line[0] * line[2] * k : 0), Z = z + Math.sin(a) * R + (line ? line[1] * line[2] * k : 0), v = rnd(.75, 1.2), s = size * rnd(.6, 1.15), T = t + (line ? sec * k : rnd(0, .06)); this.chip.add(T + life, X, b.top(X, Z), Z, T, rnd(-lean, lean), -1, rnd(-lean, lean), life * rnd(.85, 1), c[0] * v, c[1] * v, c[2] * v, s, 0, Math.random(), thin * rnd(.7, 1.25), hot); }
  }
  /** n soft clouds round (x, y, z) that roll outwards. r: the ring they start on, wide: how wide each one gets, out and up: how fast, thick: how dense (under .6: it must not hide anybody), tall: how high for their width */
  dust(x, y, z, { n = 8, r = .4, wide = 1.1, out = 2.4, up = .25, life = 1.1, c = null, thick = .62, tall = .55, from = .35, t = this.now } = {}) { c ||= this.soil(x, z).map(v => v * .92); n = Math.ceil(n * this.much(x, z)); for (let i = 0; i < n; i++) { const a = (i + rnd(-.3, .3)) / n * PI2, s = Math.cos(a), q = Math.sin(a), k = rnd(.8, 1.15), L = life * rnd(.75, 1.1); this.puff.add(t + L, x + s * r, y, z + q * r, t + rnd(0, .04), s * out * k, up * k, q * out * k, L, c[0] * k, c[1] * k, c[2] * k, wide * k, Math.random(), thick, wide * from, tall); } }
  /** A bubble that grows from r0 to r1 in `sec`, and has faded within `life`. One sees only its rim, so it hides nobody, and whoever stands inside sees nothing of it: draw a ring on the ground for them (board.mark). tall: how high for its width. on: it goes with somebody, as long as it lasts */
  shell(x, y, z, { r0 = .4, r1 = 3, sec = .4, life = 1, down = .5, c = [.3, .75, 1.05], g = .9, tall = 1, on = null, t = this.now } = {}) {
    const S = this.shells, i = S.k, n = ++S.count; S.add(t + life, x, y, z, t, r0, r1, sec, life, c[0], c[1], c[2], g, Math.min(down, life), Math.random(), tall, 0); if (on) this.during(t - this.now + life, () => { if (!on.alive || S.count - n >= S.n) return false; const p = this.body(on, 0, 0, v2), o = i * S.w; S.b.array[o] = p.x; S.b.array[o + 1] = p.y + (y - this.board.hAt(x, z)); S.b.array[o + 2] = p.z; S.b.addUpdateRange(o, 3); S.b.needsUpdate = true; });
  }
  /** n tongues of fire within r of (x, y, z), each w wide and h high, for `life` seconds. c: another colour than fire has. drift: they move, paces a second */
  flames(x, y, z, { n = 6, r = .4, w = .42, h = 1.1, life = .8, c = null, g = .95, rise = .14, drift = null, t = this.now } = {}) { n = Math.ceil(n * this.much(x, z)); const d = drift || [0, 0, 0]; for (let i = 0; i < n; i++) { const a = rnd(0, PI2), R = r * Math.sqrt(Math.random()), X = x + Math.cos(a) * R, Z = z + Math.sin(a) * R, L = life * rnd(.75, 1.1), T = t + (i ? rnd(0, .08) : 0), k = rnd(.7, 1.2); this.fires.add(T + L, X, r > .6 ? y + this.board.top(X, Z) - this.board.top(x, z) : y, Z, T, d[0], d[1], d[2], L, c ? c[0] : -1, c ? c[1] : 0, c ? c[2] : 0, g, Math.random(), w * rnd(.75, 1.2), h * k, rise); } }
  /** Somebody burns for `sec`: small tongues all over the body, left behind as they run. When it is you, your own hands glow instead */
  burn(u, { sec = 1.5, every = .08, w = .26, h = .62, c = null, g = .9 } = {}) {
    if (this.own(u)) return this.charge(u, { sec: .1, down: sec, most: .9, c: c || [1.5, .50, .12], part: [1, 1, .4] }); let next = 0;
    this.during(sec, (a, k) => { if (!u.alive) return false; for (let i = 0; a >= next && i < 4; i++) { next += every; const p = this.skin(u, v2), s = .6 / TICK; this.flames(p.x, p.y - .12, p.z, { n: 1, r: 0, w, h: h * (1 - .5 * k), life: .45, c, g, rise: .1, drift: [(u.x - u.px) * s, .5, (u.y - u.py) * s] }); } });
  }
  /** Something falls off somebody for `sec`: drops of water, crumbs of ice, soil, sparks (hot). When it is you, off your own hands */
  drip(u, { sec = 1.5, every = .05, size = .10, c = [.62, .82, .95], thin = 1.7, hot = 0, out = .5, up = .5 } = {}) { let next = 0; this.during(sec, a => { if (!u.alive) return false; for (let i = 0; a >= next && i < 4; i++) { next += every; const own = this.own(u), p = own ? this.hand(u, Math.random() < .5 ? 'L' : 'R', v2) : this.skin(u, v2); this.chips(p.x, p.y - .1, p.z, { n: 1, r: 0, out, up, size: own ? size * .4 : size, c, thin, hot, life: 1 }); } }); }
  // ---------------------------------------------------------------- once a frame, before the strips, the glows and the decals are handed over
  frame(dt, sim, fp, inside) {
    const now = this.now; this.inside = fp && inside; for (const c of this.crowds) c.frame(now); if (this.on.length) { const on = this.on; this.on = []; const go = on.filter(e => { const a = now - e.t; return a < e.sec && e.f(a, clamp(a / e.sec), dt) !== false; }); this.on = go.concat(this.on); }
    for (const [id, g] of this.glows) { const a = now - g.t, o = this.board.live.get(id); if (o) o.charge = a < g.sec ? g.from + (g.most - g.from) * sm(a / g.sec) : g.most * (1 - sm((a - g.sec) / g.down)); if (a >= g.sec + g.down) { if (o) o.charge = 0; this.glows.delete(id); } }
    const mine = sim.player && this.board.live.get(sim.player.id); if (mine && !this.glows.has(sim.player.id) && (this.want || mine.charge)) { const d = this.want - mine.charge; mine.charge = Math.abs(d) < .01 ? this.want : mine.charge + d * (1 - Math.exp(-dt * 22)); } this.want = 0;
    let top = 0, L = null; this.lights = this.lights.filter(l => { const a = now - l.t; if (a > .08 + l.hold + l.life) return false; const k = a < 0 ? 0 : sm(a / .08) * (1 - clamp((a - .08 - l.hold) / l.life)) ** 1.5 * l.g; if (k > top) { top = k; L = l; } return true; }); if (L) { W.spAt.value.set(L.x * U, L.y * U, L.z * U, 1 / (L.r * L.r * U * U)); W.spCol.value.set(L.c[0] * top, L.c[1] * top, L.c[2] * top); } else W.spCol.value.set(0, 0, 0);
  }
}
