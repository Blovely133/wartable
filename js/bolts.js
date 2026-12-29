// Lightning. The crooked shape of a stroke is written once, as a few strips of light; from then on the graphics card alone brightens it, lets it drift and fades it out.
// Built to be easy on the eyes: a stroke brightens once and softly, and strokes that come close together share one brightening, so that a crowd of them pulses twice a second at most.
import { THREE, G, SOFT, CALM } from './gfx.js';
export const SEG = 12; const STRIPS = 224, F = 16, SKY = [.24, .50, 1.10], SEA = [.10, .92, .62], rnd = (a, b) => a + Math.random() * (b - a), clamp = v => v < 0 ? 0 : v > 1 ? 1 : v;
/** seconds: how long a stroke takes to brighten, how long after it the next may begin, and how long any two of them must last. While one brightens others may join it: later than that the eye would see two */
const RISE = .08, GAP = .35, PAIR = 1.05;
/** how bright a stroke is, a seconds after it began. The strips do the same sum for themselves */
const ease = v => { v = clamp(v); return v * v * (3 - 2 * v); }, glare = (a, life) => ease(a / RISE) * (1 - clamp((a - RISE) / life)) ** 1.5;
// room to work out a shape in, so that nothing is allocated for a stroke: a stem, a fork, and the two directions across them
const M = new Float32Array(SEG * 6 + 3), B = new Float32Array(SEG * 6 + 3), X = new Float32Array(3), Y = new Float32Array(3), C = [0, 0, 0, 0];
/** bends the stretch between joints i and j, then both halves of it, down to single steps */
function bend(P, i, j, s) { if (j - i < 2) return; const m = i + j + (Math.random() < .5) >> 1, k = (m - i) / (j - i), p = rnd(-s, s), q = rnd(-s, s); for (let c = 0; c < 3; c++) P[m * 3 + c] = P[i * 3 + c] * (1 - k) + P[j * 3 + c] * k + X[c] * p + Y[c] * q; bend(P, i, m, s * .55); bend(P, m, j, s * .55); }
/** a crooked line of n steps from a to b, put into P from joint o on. s: how far it strays, as a share of its length */
export function line(P, ax, ay, az, bx, by, bz, n, s, o = 0) {
  const dx = bx - ax, dy = by - ay, dz = bz - az, L = Math.hypot(dx, dy, dz) || 1, h = Math.hypot(dx, dz); if (h > L * .02) { X[0] = dz / h; X[2] = -dx / h; } else { X[0] = 1; X[2] = 0; } X[1] = 0; Y[0] = dy * X[2] / L; Y[1] = (dz * X[0] - dx * X[2]) / L; Y[2] = -dy * X[0] / L;
  const i = o * 3, j = i + n * 3; P[i] = ax; P[i + 1] = ay; P[i + 2] = az; P[j] = bx; P[j + 1] = by; P[j + 2] = bz; bend(P, o, o + n, s * L); return L;
}
const VS = /* glsl */`
attribute vec4 aP, aD, aK, aC; uniform vec4 clip; uniform float now, near, pale; varying vec2 vS; varying float vG; varying vec4 vC; varying vec3 vW;
void main(){ // aP: where, and when it lights up. aD: which way it runs, as long as it may drift, and half its width. aK: how long it fades, how bright, which side and how soft, and when the whole strip is over. aC: its colour, and how long it stays before it fades (-1 less: with a dark core). A fading time below 0: it lights up quickly
  if (now > aK.w) { gl_Position = vec4(2., 2., 2., 1.); return; } float a = now - aP.w, rise = aK.x < 0. ? .025 : ${RISE.toFixed(3)}, soft = abs(aK.z) - 1., dark = step(aC.w, -.5), hold = mix(aC.w, -1. - aC.w, dark), head = exp(-pow((a - .045) / .035, 2.)) * (1. - soft * .6); vC = vec4(aC.rgb, dark); vec3 p = aP.xyz; p += length(aD.xyz) * (.3 + 2. * clamp(a, 0., .7)) * sin(p.yzx * 1.9 + now * vec3(2.3, 1.7, 2.9));
  vec4 w = modelMatrix * vec4(p, 1.); vec3 f = cameraPosition - w.xyz, r; float d = length(f), s = length(modelMatrix[0].xyz), want = min(aD.w * (1. + .9 * head) * s * (near > .5 ? 1. : 1.7), d * mix(.02, .4, soft)), wide = max(want, d * .0012); r = cross(normalize(mat3(modelMatrix) * aD.xyz), f / d); float side = length(r); r /= max(side, .25); // a line thinner than a pixel would shimmer: draw it wider and dimmer. And none is a pillar before your eyes
  vG = aK.y * mix(.45, 1., pale) * smoothstep(0., rise, a) * pow(1. - clamp((a - rise - hold) / abs(aK.x), 0., 1.), 1.5) * (1. + .5 * head) * want / wide * mix(1., smoothstep(.12, .62, side), soft); if (near > .5) vG *= mix(smoothstep(.2, .9, d), smoothstep(.9, 2.8, d), soft) * exp(-d * .010); if (clip.w > 0.) vG *= 1. - smoothstep(clip.w, clip.w + .1, distance(w.xz, clip.xz));
  float fit = mix(1., .8, soft); /* further out the soft light is black */ vS = vec2(sign(aK.z) * fit, soft); vW = w.xyz + r * sign(aK.z) * wide * fit; gl_Position = projectionMatrix * viewMatrix * vec4(vW, 1.); gl_Position.z -= .0012 * gl_Position.w;
}`, FS = CALM + /* glsl */`
varying vec2 vS; varying float vG; varying vec4 vC; varying vec3 vW; void main(){ float q = max(0., 1. - abs(vS.x)), core = smoothstep(.40, .95, q); vec3 hot = mix(vC.rgb, vec3(.96,1.,1.04) * max(max(vC.r, vC.g), max(vC.b, 1.)), .88), c = mix(mix(vC.rgb, hot, core * (1. - vC.w)) * smoothstep(0., .75, q) * (1. - vC.w * core), vC.rgb * pow(q, 2.2), vS.y); gl_FragColor = vec4(pow(max(c * vG, 0.), vec3(2.2)), min(1., vG) * vC.w * (1. - vS.y) * smoothstep(.30, .75, q) * .9);
#include <colorspace_fragment>
}`;
/** how long the light takes from one to the next in a chain */
export const HOP_T = .03;
export class Bolts {
  constructor(board) {
    this.board = board; const n = STRIPS * (SEG + 1) * 2, b = this.buf = new THREE.InterleavedBuffer(new Float32Array(n * F).fill(-9), F).setUsage(THREE.DynamicDrawUsage), g = new THREE.BufferGeometry(), I = new Uint16Array(STRIPS * SEG * 6); for (let i = 0; i < STRIPS * SEG; i++) { const v = (i + (i / SEG | 0)) * 2; I.set([v, v + 1, v + 2, v + 2, v + 1, v + 3], i * 6); }
    ['aP', 'aD', 'aK', 'aC'].forEach((k, i) => g.setAttribute(k, new THREE.InterleavedBufferAttribute(b, 4, i * 4))); g.setIndex(new THREE.BufferAttribute(I, 1)); this.m = new THREE.Mesh(g, new THREE.ShaderMaterial({ name: 'bolts', uniforms: { clip: G.clip, now: { value: 0 }, near: { value: 0 }, pale: { value: 1 } }, vertexShader: VS, fragmentShader: FS, transparent: true, depthWrite: false, ...SOFT, side: THREE.DoubleSide })); this.m.frustumCulled = false; this.m.visible = false; this.m.renderOrder = 7; board.add(this.m);
    this.next = this.hue = 0; this.todo = []; this.skies = []; this.pools = Array.from({ length: 16 }, () => ({ x: 0, y: 0, z: 0, t: -9, life: 1, r: 1, s: 1, g: 0 })); this.np = 0; this.now = 0; this.clear();
  }
  /** forgets everything. It is still drawn for a second, empty, so that the first stroke of a match finds its shader ready and does not halt the picture */
  clear() { this.until = this.now + 1; this.beat = this.last = -9; this.crowd = 0; this.todo.length = this.skies.length = 0; for (const p of this.pools) p.t = -9; const A = this.buf.array; for (let i = 11; i < A.length; i += F) A[i] = -9; this.buf.addUpdateRange(0, A.length); this.buf.needsUpdate = true; }
  /** When a stroke that is asked for now may light up: together with the last ones, each a little (step) after the other, or a beat later. More of them at once make each one's glow a little weaker: see dim */
  when(step = 0) { const n = this.now; if (n > this.beat + RISE) { const t = Math.max(n, this.beat + GAP, this.last + PAIR); this.last = this.beat; this.beat = t; this.crowd = 0; } else this.crowd++; return Math.max(n, this.beat + Math.min(RISE, step * this.crowd)); }
  get dim() { return 1 / Math.sqrt(1 + this.crowd * .6); }
  /** does f when the clock gets to t */
  at(t, f) { this.todo.push({ t, f }); }
  /** Hands twelve steps of P to the graphics card, taking every by-th joint from joint o on. It lights up from its first joint to its last in run seconds. Width w and brightness g go from their first value to their second. run below 0: from the last joint to the first. c: colour, hold: how long all of it stays lit after the light has reached its end (0: every place fades by itself), dark: light with a dark core, quick: every place lights up at once instead of softly, only for thin threads */
  strip(P, o, by, t, run, life, w0, w1, g0, g1, soft, drift, c = this.hue ? SEA : SKY, hold = 0, dark = false, quick = false) {
    const A = this.buf.array, long = Math.abs(run), end = t + long + RISE + hold + life; let k = this.next++ % STRIPS * (SEG + 1) * 2 * F; this.buf.addUpdateRange(k, (SEG + 1) * 2 * F); this.buf.needsUpdate = true; if (end > this.until) this.until = end;
    for (let i = 0; i <= SEG; i++) {
      const n = (o + i * by) * 3, p = i ? n - by * 3 : n, q = i < SEG ? n + by * 3 : n, u = i / SEG, on = long * (run < 0 ? 1 - u : u), stay = hold ? hold + long - on : 0, dx = P[q] - P[p], dy = P[q + 1] - P[p + 1], dz = P[q + 2] - P[p + 2], l = drift / (Math.hypot(dx, dy, dz) || 1);
      for (let m = -1; m < 2; m += 2) { A[k++] = P[n]; A[k++] = P[n + 1]; A[k++] = P[n + 2]; A[k++] = t + on; A[k++] = dx * l; A[k++] = dy * l; A[k++] = dz * l; A[k++] = w0 + (w1 - w0) * u; A[k++] = quick ? -life : life; A[k++] = g0 + (g1 - g0) * u; A[k++] = m * (1 + soft); A[k++] = end; A[k++] = c[0]; A[k++] = c[1]; A[k++] = c[2]; A[k++] = dark ? -1 - stay : stay; }
    }
  }
  /** a side arm that leaves P at joint j, l long, leaning along (dx, dy, dz) */
  fork(P, j, dx, dy, dz, l, t, life, w, g, c, hold, quick) { const s = l / (Math.hypot(dx, dy, dz) || 1); j *= 3; line(B, P[j], P[j + 1], P[j + 2], P[j] + dx * s, P[j + 1] + dy * s, P[j + 2] + dz * s, SEG, .13); this.strip(B, 0, 1, t, .03, life, w, w * .2, g, g * .15, 0, .07, c, hold, false, quick); }
  /** out of the sky onto (x, y, z), h high: a stem with a thinner strand beside it, a few forks, and a soft glow round it. b: the lowest part of it, as a share of h, that gets half of all the bends */
  sky(x, y, z, t, h, b = .34, g = 1, life = .42) {
    const tx = x + rnd(-.13, .13) * h, tz = z + rnd(-.13, .13) * h, run = .03; for (const P of [B, M]) { const mx = x + (tx - x) * b + rnd(-.1, .1) * b * h, mz = z + (tz - z) * b + rnd(-.1, .1) * b * h; line(P, tx, y + h, tz, mx, y + b * h, mz, SEG, .07); line(P, mx, y + b * h, mz, x, y, z, SEG, .10, SEG); if (P === M) break; this.strip(B, 0, 1, t, run, life * .8, .03, .03, 0, g * .6, 0, .1); this.strip(B, SEG, 1, t + run, run, life * .8, .03, .03, g * .6, g * .6, 0, .1); }
    this.strip(M, 0, 1, t, run, life, .085, .085, .1 * g, g, 0, .1); this.strip(M, SEG, 1, t + run, run, life, .085, .085, g, g, 0, .1); this.strip(M, 0, 2, t, run * 2, life, 1.1, .8, .05 * g, .5 * g, 1, .1);
    for (let i = 0; i < 4; i++) { const j = 5 + i * 4 + (Math.random() * 3 | 0), a = rnd(0, 6.283); this.fork(M, j, Math.cos(a), rnd(-1.5, -.7), Math.sin(a), h * rnd(.12, .26) * (1 - j / 40), t + run * j / SEG, life * .75, .045, g * .7); }
  }
  /** through n points (x, y, z, x, ...), b bright: the light runs along them, and each arc is a little weaker than the one before. hue: 0 blue, 1 green. own: it leaves your own hand, where a wide bend would be a bar across your view */
  chain(P, n, t, b = 1, own = false, life = .38, hue = 0) {
    this.hue = hue; for (let i = 0; i < n - 1; i++) {
      const o = i * 3, g = b * (1 - i * .06), run = HOP_T, T = t + run * i, L = line(M, P[o], P[o + 1], P[o + 2], P[o + 3], P[o + 4], P[o + 5], SEG, own && !i ? .035 : .11), bow = L * (own && !i ? .02 : rnd(.03, .09)); for (let j = 1; j < SEG; j++) M[j * 3 + 1] += bow * Math.sin(j / SEG * 3.1416);
      this.strip(M, 0, 1, T, run, life, .072, .072, g, g, 0, .1); for (let k = 0; k < 2; k++) { const j = 2 + (Math.random() * 8 | 0), a = rnd(0, 6.283); this.fork(M, j, Math.cos(a), rnd(-.8, .8), Math.sin(a), L * rnd(.14, .30), T + run * j / SEG, life * .7, .035, g * .6); }
      line(B, P[o], P[o + 1], P[o + 2], P[o + 3], P[o + 4], P[o + 5], SEG, own && !i ? .04 : .10); this.strip(B, 0, 1, T, run, life * .8, .026, .026, g * .6, g * .6, 0, .1); line(B, P[o], P[o + 1], P[o + 2], P[o + 3], P[o + 4], P[o + 5], SEG, .02); for (let j = 1; j < SEG; j++) B[j * 3 + 1] += bow * Math.sin(j / SEG * 3.1416); this.strip(B, 0, 1, T, run, life, .75, .75, g * .4, g * .4, 1, .06);
    } this.hue = 0;
  }
  /** n cracks of light that run outwards over the ground */
  web(x, z, r, n, t, run, life, w, g, c = 0) { if (!c.length) { this.hue = c; c = undefined; } const a0 = rnd(0, 6.283); for (let i = 0; i < n; i++) { const a = a0 + (i + rnd(-.3, .3)) * 6.283 / n, l = r * rnd(.7, 1.05); line(B, x, 0, z, x + Math.cos(a) * l, 0, z + Math.sin(a) * l, SEG, .16); for (let j = 0; j <= SEG; j++) B[j * 3 + 1] = this.board.top(B[j * 3], B[j * 3 + 2]) + .09; this.strip(B, 0, 1, t, run, life, w, w * .3, g, g * .1, 0, .015, c); } this.hue = 0; }
  /** the crackle a thrown bolt leaves between where it was and where it is */
  trail(ax, ay, az, bx, by, bz) { line(B, ax, ay, az, bx, by, bz, SEG, .10); this.strip(B, 0, 1, this.now, 0, .22, .022, .022, .55, .55, 0, .08); }
  /** the way of somebody who leaps, h high: it lights up as he passes */
  arc(ax, ay, az, bx, by, bz, h, t, run) { for (let i = 0; i <= SEG; i++) { const u = i / SEG; B[i * 3] = ax + (bx - ax) * u; B[i * 3 + 1] = ay + (by - ay) * u + h * 4 * u * (1 - u); B[i * 3 + 2] = az + (bz - az) * u; } this.strip(B, 0, 1, t, run, .40, .05, .05, .5, .5, 0, .07); this.strip(B, 0, 1, t, run, .45, .55, .55, .22, .22, 1, .05); }
  /** a thread that climbs from his hand into the sky, h high, and dies away up there */
  call(x, y, z, h, run) { const t = this.now; line(M, x, y, z, x + rnd(-.06, .06) * h, y + h, z + rnd(-.06, .06) * h, SEG * 2, .05); for (const s of [0, SEG]) this.strip(M, s, 1, t + (s ? run / 2 : 0), run / 2, .30, .035, .035, s ? .3 : .6, s ? 0 : .3, 0, .12); this.strip(M, 0, 2, t, run, .35, .5, .7, .3, 0, 1, .12); }
  /** a storm gathers round (x, y, z): the ground darkens, a dark ring rolls outwards with a low glow on it, and h up the clouds begin to shine. It lifts far slower than it falls, long after the bolts, or it would be one more flash. Two storms in one place share it */
  gather(x, y, z, life, h) {
    if (this.skies.some(s => this.now - s.t < 1 && Math.hypot(s.x - x, s.z - z) < 16)) return; const b = this.board, dark = [];
    if (!b.fp) for (let i = 0; i < 19; i++) { const d = i > 6 ? 8.6 : i ? 4.6 : 0, a = i > 6 ? i * .5236 + .26 : i * 1.0472, r = 5.2 - d * .09, X = x + Math.cos(a) * d, Z = z + Math.sin(a) * d; dark.push([X, Math.max(b.hAt(X, Z), ...[-1, 1].flatMap(k => [b.hAt(X + k * r * .6, Z), b.hAt(X, Z + k * r * .6)])), Z, r, d]); }          // on the table a mark is a flat plate: small ones, each as high as its own ground, or every bank would cut it off
    this.skies.push({ x, y, z, t: this.now, life, h, dark });
  }
  /** what a stroke does to its surroundings: a pool of light on the ground, r wide, and a soft ball of it, s wide, just above */
  pool(x, y, z, t, life, r, s, g, hue = 0) { const p = this.pools[this.np++ % this.pools.length]; p.x = x; p.y = y; p.z = z; p.t = t; p.life = life; p.r = r; p.s = s; p.g = g; p.hue = hue; }
  /** once a frame, before the board hands over its decals and glows */
  frame(now, fp) {
    const q = fp ? 1 : .45; this.now = now; for (let i = this.todo.length; i--;) if (now >= this.todo[i].t) this.todo.splice(i, 1)[0].f(); const u = this.m.material.uniforms; u.now.value = now; u.near.value = +fp; u.pale.value = this.board.looks?.kit?.pale.value ?? 1; /* many powers at once: see ease in looks/strike.js */ this.m.visible = now < this.until;
    for (const p of this.pools) { const e = glare(now - p.t, p.life) * p.g; if (e < .004) continue; C[0] = p.hue ? .20 : .42; C[1] = p.hue ? 1.02 : .66; C[2] = p.hue ? .72 : 1.15; C[3] = e * .7; this.board.decal(p.x, p.y, p.z, p.r, C, 0, 0, fp ? .1 : .15); C[0] = p.hue ? .18 : .35; C[1] = p.hue ? 1 : .62; C[2] = p.hue ? .70 : 1.2; C[3] = e * q; this.board.glow(p.x, p.y + (fp ? .7 : p.s * .6), p.z, p.s, C); }
    for (let j = this.skies.length; j--;) {
      const s = this.skies[j], k = clamp((now - s.t) / s.life), e = ease(k / .22) * (1 - ease((k - .45) / .55)), w = 1 - (1 - k) ** 2, b = this.board; C[0] = .004; C[1] = .006; C[2] = .03; C[3] = Math.min(1, e * 1.7); if (!fp) { const all = C[3] * (1.5 - .7 * w); for (const [x, y, z, r, d] of s.dark) { C[3] = all * ease(clamp((w * 22 - d) / 5)); b.decal(x, y, z, r, C, 0, 0, .12); } } C[0] = .2; C[1] = .38; C[2] = 1;
      for (let i = 0; i < 14; i++) { const a = i * .4488 + k * (i & 1 ? 1.1 : -.7), r = 12 * (.15 + .8 * w); const X = s.x + Math.cos(a) * r, Z = s.z + Math.sin(a) * r, S = 1.9 + .4 * (i % 3); C[3] = e * (.26 + .1 * (i % 3)); if (fp) b.glow(X, s.y + .6 + .4 * (i % 3), Z, S, C); else b.decal(X, b.hAt(X, Z), Z, S, C, 0, 0, .16); } C[3] = e * .5; if (fp) for (let i = 0; i < 5; i++) { const a = i * 1.2566 + k * 1.3; b.glow(s.x + Math.cos(a) * s.h * .2, s.y + s.h + (i & 1) * 2, s.z + Math.sin(a) * s.h * .2, s.h * .27, C); } if (k === 1) this.skies.splice(j, 1);
    }
  }
}
