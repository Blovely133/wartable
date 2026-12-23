// Shows where your hand is pointing: a small ring at the far end, and a faint line leading to it.
import { THREE } from './gfx.js';
import { mat } from './world.js';
const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), over = { transparent: true, depthTest: false, depthWrite: false };
export const LOOK = { foe: [1, .10, .05], ally: [.25, 1, .35], open: [1, .74, .34], far: [.62, .36, .30], wall: [.45, .46, .55], cast: [.30, .92, .85] };

export class Reticle {
  constructor(scene) {
    // The ring always looks the same size and is drawn over everything. It fills up as the next throw gets ready.
    this.ring = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), mat('ring', 'varying vec2 vU; void main(){ vU = uv * 2. - 1.; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', `uniform vec3 tint; uniform vec3 k; varying vec2 vU; void main(){
      float r = length(vU), w = max(fwidth(r), .004) * 1.3, an = atan(vU.x, vU.y) / 6.28318; an = an < 0. ? an + 1. : an; vec2 q = abs(vU);
      float ring = smoothstep(w, -w, abs(r - .58) - .050), dot_ = smoothstep(w, -w, r - .085), tick = smoothstep(w, -w, abs(q.x - q.y) - .062) * smoothstep(w, -w, abs(r - .80) - .115) * k.z, ink = max(max(smoothstep(w * 2., -w, abs(r - .58) - .10), smoothstep(w * 2., -w, r - .15)), smoothstep(w * 2., -w, abs(q.x - q.y) - .12) * smoothstep(w * 2., -w, abs(r - .80) - .16) * k.z);
      float full = k.y >= 1. ? 1. : mix(.30, 1., step(an, k.y)), on = max(max(max(ring * full, dot_), tick), smoothstep(w, -w, abs(vU.x + vU.y) * .707 - .055) * step(r, .58) * -k.z); gl_FragColor = vec4(mix(vec3(.012, .010, .018), tint * 1.15, clamp(on * 1.15, 0., 1.)), max(on, ink * .55) * k.x); }`, { tint: { value: V3(1, .7, .3) }, k: { value: V3(1, 1, 0) } }, over));
    this.line = new THREE.Mesh(new THREE.BufferGeometry(), mat('line', 'attribute vec2 aT; uniform vec3 A, B; varying vec2 vT; void main(){ vT = aT; vec3 p = mix(A, B, aT.x), s = normalize(cross(B - A, cameraPosition - p)); p += s * aT.y * (.0016 + .00085 * distance(p, cameraPosition)); gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }', 'uniform vec3 tint; uniform float a; varying vec2 vT; void main(){ float e = 1. - vT.y * vT.y; gl_FragColor = vec4(tint, e * smoothstep(0., .10, vT.x) * mix(.60, .20, vT.x) * a); }', { A: { value: V3() }, B: { value: V3() }, tint: { value: V3(1, .7, .3) }, a: { value: 1 } }, { ...over, blending: THREE.AdditiveBlending, side: THREE.DoubleSide }));
    const t = []; for (let i = 0; i <= 10; i++) t.push(i / 10, -1, i / 10, 1); const I = []; for (let i = 0; i < 10; i++) I.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 2, i * 2 + 1, i * 2 + 3); const g = this.line.geometry; g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(66), 3)); g.setAttribute('aT', new THREE.Float32BufferAttribute(t, 2)); g.setIndex(I);
    this.ring.renderOrder = 41; this.line.renderOrder = 40; for (const m of [this.ring, this.line]) { m.frustumCulled = false; m.visible = false; scene.add(m); } this.p = V3(); this.c = V3(1, .7, .3); this.fresh = true; this.s = 1;
  }
  hide() { this.ring.visible = this.line.visible = false; this.fresh = true; }
  /** from: the hand. to: where the line ends. look: a key of LOOK. ready: 0..1 until the next throw. line: false on a flat screen */
  show(from, to, look, ready, eye, dt, line = true) {
    const c = LOOK[look] || LOOK.open, k = this.fresh ? 1 : 1 - Math.exp(-dt * 34), hot = look === 'foe' || look === 'ally'; this.fresh = false; this.p.lerp(to, k); if (this.p.distanceTo(to) > 2.5) this.p.copy(to); this.c.lerp(new THREE.Vector3(...c), Math.min(1, k * .8)); this.s += ((hot ? 1.22 : 1) - this.s) * k;
    const d = Math.max(.35, this.p.distanceTo(eye)), r = this.ring, u = r.material.uniforms; r.position.copy(this.p).addScaledVector(eye.clone().sub(this.p).normalize(), Math.min(.12, d * .05)); r.scale.setScalar(d * .058 * this.s); r.lookAt(eye); r.updateMatrixWorld(true); u.tint.value.copy(this.c); u.k.value.set(look === 'far' || look === 'wall' ? .7 : 1, ready, hot ? 1 : look === 'wall' ? -1 : 0); r.visible = true;
    const l = this.line.material.uniforms; l.A.value.copy(from); l.B.value.copy(this.p); l.tint.value.copy(this.c); l.a.value = hot ? .95 : .7; this.line.visible = line;
  }
}
