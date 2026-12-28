// What your next blow or throw would do: a circle on the ground as far as you reach, and a mark at the end of your hand's line.
import { THREE, LAID } from './gfx.js';
import { mat } from './world.js';
import { K, U } from './data.js';
import { edge, dist } from './sim.js';
const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), over = { transparent: true, depthTest: false, depthWrite: false }, clamp = (v, a, b) => v < a ? a : v > b ? b : v, to = (v, w, s) => v + clamp(w - v, -s, s);
/** drawn once while the page loads, before anybody sees it, so that nothing stutters when it first comes up */
const rehearse = m => { m.frustumCulled = false; m.visible = true; m.onAfterRender = () => { m.onAfterRender = () => { }; m.visible = false; }; };
export const LOOK = { foe: [.88, .065, .035], ally: [.20, .74, .26], open: [.80, .62, .36], far: [.74, .66, .57], wall: [.45, .46, .55], cast: [.30, .92, .85] };

/** Each answer has a shape of its own, so nobody needs to see its colour. It would land: a dot with four wedges closing in on it. Nobody there: a dot in a thin ring. Too far: an open ring with nothing in it, which closes as you come nearer. Protected: a ring struck through */
export class Reticle {
  constructor(scene) {
    // It always looks the same size and is drawn over everything. The ring fills up as the next throw gets ready
    this.ring = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), mat('ring', 'varying vec2 vU; void main(){ vU = uv * 2. - 1.; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', `uniform vec3 tint; uniform vec4 k; uniform vec2 g; varying vec2 vU; void main(){
      float r = length(vU), w = max(fwidth(r), .004) * 1.2, an = atan(vU.x, vU.y) / 6.28318, open = smoothstep(-w, w, abs(an) * 2. * 1.5 - g.x * 1.5); an = an < 0. ? an + 1. : an; vec2 q = vec2(abs(vU.x) + abs(vU.y), abs(abs(vU.x) - abs(vU.y))) * .7071; q.x -= .22 * (1. - k.z);
      float ring = abs(r - .44) - .038 - .010 * g.y, spot = r - .095, bar = max(abs(vU.x + vU.y) * .7071 - .045, r - .44), wedge = max(max(q.x - .97, .50 - q.x), (q.y - .24 * (q.x - .48) / .49) * .9);
      float on = max(max(smoothstep(w, -w, ring) * mix(k.y >= 1. ? 1. : mix(.30, 1., step(an, k.y)), open, g.y), smoothstep(w, -w, spot) * (1. - g.y) * (1. - k.w)), max(smoothstep(w, -w, wedge) * k.z, smoothstep(w, -w, bar) * k.w));
      float ink = max(max(smoothstep(w * 2., -w, ring - .045 - .035 * g.y) * mix(1., open, g.y), smoothstep(w * 2., -w, spot - .05) * (1. - g.y)), max(smoothstep(w * 2., -w, wedge - .05) * k.z, smoothstep(w * 2., -w, bar - .04) * k.w));
      gl_FragColor = vec4(mix(vec3(.012, .010, .018), tint * 1.12, clamp(on * 1.15, 0., 1.)), max(on, ink * mix(.5, .86, g.y)) * k.x); }`, { tint: { value: V3(1, .7, .3) }, k: { value: new THREE.Vector4(0, 1, 0, 0) }, g: { value: new THREE.Vector2() } }, over));
    this.line = new THREE.Mesh(new THREE.BufferGeometry(), mat('line', 'attribute vec2 aT; uniform vec3 A, B; varying vec2 vT; void main(){ vT = aT; vec3 p = mix(A, B, aT.x), s = normalize(cross(B - A, cameraPosition - p)); p += s * aT.y * (.0016 + .00085 * distance(p, cameraPosition)); gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }', 'uniform vec3 tint; uniform float a; varying vec2 vT; void main(){ float e = 1. - vT.y * vT.y; gl_FragColor = vec4(tint, e * smoothstep(0., .10, vT.x) * mix(.60, .20, vT.x) * a); }', { A: { value: V3() }, B: { value: V3() }, tint: { value: V3(1, .7, .3) }, a: { value: 0 } }, { ...over, blending: THREE.AdditiveBlending, side: THREE.DoubleSide }));
    const t = []; for (let i = 0; i <= 10; i++) t.push(i / 10, -1, i / 10, 1); const I = []; for (let i = 0; i < 10; i++) I.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 2, i * 2 + 1, i * 2 + 3); const g = this.line.geometry; g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(66), 3)); g.setAttribute('aT', new THREE.Float32BufferAttribute(t, 2)); g.setIndex(I);
    this.ring.renderOrder = 41; this.line.renderOrder = 40; for (const m of [this.ring, this.line]) { rehearse(m); scene.add(m); } this.p = V3(); this.c = V3(1, .7, .3); this.fresh = true; this.s = 1; this.h = this.f = this.b = this.a = this.miss = 0;
  }
  hide() { this.ring.visible = this.line.visible = false; this.fresh = true; }
  /** from: the hand. to_: where the line ends. look: a key of LOOK. ready: 0..1 until the next throw. miss: how many paces are missing until it would land. line: false for a mark alone */
  show(from, to_, look, ready, eye, dt, miss = 0, line = true) {
    const c = LOOK[look] || LOOK.open, k = this.fresh ? 1 : 1 - Math.exp(-dt * 34), hot = look === 'foe' || look === 'ally', far = look === 'far', s = this.fresh ? 1 : dt * 8; if (this.fresh) this.h = this.a = 0; this.fresh = false; this.p.lerp(to_, k); if (this.p.distanceTo(to_) > 2.5) this.p.copy(to_); this.c.lerp(new THREE.Vector3(...c), Math.min(1, k * .8));
    this.h = to(this.h, +hot, dt * 8); this.f = to(this.f, +far, s); this.b = to(this.b, +(look === 'wall'), s); this.a = to(this.a, far || look === 'wall' ? .8 : look === 'open' ? .85 : 1, dt * 8); if (far) this.miss += (miss - this.miss) * (this.f < .3 ? 1 : k * .5); this.s += ((hot ? 1.22 : look === 'cast' ? 1.15 : far ? 1.34 : .92) - this.s) * k;
    const d = Math.max(.35, this.p.distanceTo(eye)), r = this.ring, u = r.material.uniforms; r.position.copy(this.p).addScaledVector(eye.clone().sub(this.p).normalize(), Math.min(.12, d * .05)); r.scale.setScalar(d * .058 * this.s); r.lookAt(eye); r.updateMatrixWorld(true); u.tint.value.copy(this.c); u.k.value.set(this.a, ready, this.h * this.h * (3 - 2 * this.h), this.b); u.g.value.set(clamp(.08 + this.miss * .16, .08, .78), this.f); r.visible = true;
    const l = this.line.material.uniforms; l.A.value.copy(from); l.B.value.copy(this.p); l.tint.value.copy(this.c); l.a.value = (hot ? .8 : far ? .3 : .55) * this.a; this.line.visible = line;
  }
}

const N = 192, STEP = 2 * Math.PI / N, HALF = .017;          // of the line: half as wide as it is, in metres
/** The circle round you on the ground: whoever's body touches it can be hit, see edge() in sim.js. A thin line of chalk that lies in the light and the shadows of the place. It is clearer where an enemy comes near it, and red towards the one you would hit now. Nothing about it changes faster than in a quarter of a second */
export class Circle {
  constructor(g) {
    this.g = g; const A = [], I = []; for (let i = 0; i <= N; i++) { for (const s of [-1, 1]) A.push(Math.sin(i * STEP), Math.cos(i * STEP), s); if (i < N) I.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 2, i * 2 + 1, i * 2 + 3); }
    const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.Float32BufferAttribute(A, 3)); q.setAttribute('aK', this.k = new THREE.BufferAttribute(new Float32Array((N + 1) * 6), 3).setUsage(THREE.DynamicDrawUsage)); q.setIndex(I); this.now = new Float32Array(N * 3); this.want = new Float32Array(N * 3); this.on = 0;
    // position: the direction from the middle, and which edge of the strip this is. aK: how clear, how red, how much nearer the line comes here. The strip is wide enough for the line however flat one looks at it
    const m = this.m = new THREE.Mesh(q, mat('circle', `attribute vec3 aK; ${LAID} uniform vec4 at; uniform float px; varying vec3 vW; varying vec2 vK; varying float vR;
void main(){
  vec2 c = at.xz + position.xy * (at.w - aK.z); vec3 w = vec3(c.x, top(c), c.y); float d = distance(w, eye), s = clamp((eye.y - w.y) / d, .12, 1.); vR = position.z * 2.6 * (${HALF} + px * d / s); c += position.xy * vR; vW = vec3(c.x, top(c), c.y); vK = aK.xy;
  vec4 v = viewMatrix * vec4(vW, 1.); v.xyz *= 1. - min(.025 / s / max(length(v.xyz), .1), .3); gl_Position = projectionMatrix * v; }`, `uniform float all; varying vec3 vW; varying vec2 vK; varying float vR;
void main(){
  float m = max(vK.x, vK.y), q = abs(vR), p = max(fwidth(vR), 1e-4), w = max(${HALF} * (1. + .35 * m), 1.1 * p), core = smoothstep(w + .55 * p, w * .6 - .55 * p, q), rim = smoothstep(w * 2.2 + p, w * .7, q) * (1. - core);          // never thinner than two pixels, or it would sparkle in the distance
  vec3 li = texture2D(lightMap, mapUv(vW)).rgb, L = skyCol * li.g * 1.25 + keyCol * .62 * li.r * dyn(vW, .002), c = mix(vec3(.80, .74, .64) * L, vec3(.80, .055, .03) * (.55 + .45 * L), vK.y); float a = core * mix(mix(.50, .80, vK.x), .92, vK.y), o = a + rim * (.20 + .14 * m) * (1. - a);
  gl_FragColor = vec4(finish(air(mix(vec3(.030, .024, .030), c, a / max(o, .001)), vW)), o * all); }`, { hMap: { value: g.field.heights }, at: { value: new THREE.Vector4() }, px: { value: .001 }, all: { value: 0 } }, { transparent: true, depthWrite: false, side: THREE.DoubleSide })); rehearse(m); m.renderOrder = 1.9; g.scene.add(m);
  }
  hide() { this.on = 0; this.m.visible = false; }
  /** raises value k by v towards the direction a: in full within half, gone at half + soft */
  paint(a, half, soft, k, v) { const n = Math.ceil((half + soft) / STEP), c = Math.round(a / STEP), w = this.want; for (let i = c - n; i <= c + n; i++) { const d = clamp((half + soft - Math.abs(i * STEP - a)) / soft, 0, 1), j = (i % N + N) % N * 3 + k; w[j] = Math.max(w[j], v * d * d * (3 - 2 * d)); } }
  /** on: whether it is there at all. t: who would be hit now. far: somebody you point at who stands too far off */
  show(on, pos, t, far, dt) {
    const { S, cam } = this.g, m = this.m, u = S.sim.player; this.on = to(this.on, +on, dt * 3); m.visible = this.on > .004; if (!m.visible) return; const E = edge(u), w = this.want.fill(0), way = e => Math.atan2(e.x - u.x, e.y - u.y);
    for (const e of S.sim.near(u.x, u.y, E + 5)) {
      if (e.team === u.team || !e.alive || e.kind === K.FOUNTAIN || !S.sim.canHit(u, e)) continue; const d = dist(u, e), gap = d - e.radius - E, wide = Math.asin(Math.min(.9, e.radius / Math.max(d, .1))), near = 1 - Math.max(0, Math.abs(gap) - .5) / 2.2; if (near > 0) this.paint(way(e), wide, .4, 0, near * (e.kind === K.HERO ? 1 : .6));
      if (e.kind === K.TOWER) { const cut = E - (e.rng + u.radius - e.radius); if (cut > 0 && gap < 4) this.paint(way(e), .15, .3, 2, cut * U); }          // it only counts from where it can answer: there the circle gives way
    }
    if (far) this.paint(way(far), .12, .5, 0, 1); if (t && t.team !== u.team) this.paint(way(t), .10, .45, 1, 1);
    const n = this.now, k = this.k.array, s = dt * 3.5; let moved = false; for (let i = 0; i < N * 3; i++) if (n[i] !== w[i]) { n[i] = to(n[i], w[i], s); moved = true; } if (moved) { for (let i = 0; i <= N; i++) for (let e = 0; e < 2; e++) for (let c = 0; c < 3; c++) k[i * 6 + e * 3 + c] = n[i % N * 3 + c]; this.k.needsUpdate = true; }          // most of the time nothing about it changes: then nothing goes to the card
    const q = m.material.uniforms; q.at.value.set(pos.x, 0, pos.z, E * U); q.all.value = this.on; q.px.value = S.xr ? 1 / 620 : 3 / (cam.projectionMatrix.elements[5] * innerHeight);
  }
}
