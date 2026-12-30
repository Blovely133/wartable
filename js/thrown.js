// Weapons in flight, and the four runes that lie on the field. Each hero's own weapon is cut out of their model, spins end over end, and stays standing where it lands. A thunderbolt flies like a spear instead, and soon fizzles out. What the skeleton mage throws is no weapon (looks/bones.js).
import { THREE } from './gfx.js';
import { mat, U } from './world.js';
import { FS } from './actors.js';
const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), m = new THREE.Matrix4(), q = new THREE.Quaternion(), r = new THREE.Quaternion(), a = V3(), b = V3(), c = V3(), one = V3(1, 1, 1), m0 = V3(), FWD = V3(0, 0, 1), SPIN = 27, CAP = 28;
const VS = /* glsl */`
attribute vec4 iA, iB, iC, iD; attribute float aAo; uniform float uS; uniform vec3 uC, uG, uE; varying vec2 vU; varying vec3 vN; varying vec3 vW; varying float vAo; flat varying vec4 vI; flat varying vec4 vC; varying float vL;
varying float vF; void main(){ vF = 1.; vec4 p = vec4(position * uS + uC - uG, 1.); vW = vec3(dot(iA, p), dot(iB, p), dot(iC, p)); vN = vec3(dot(iA.xyz, normal), dot(iB.xyz, normal), dot(iC.xyz, normal)); vU = uv; vAo = aAo; vL = 0.; vI = vec4(iD.w, 1., 0., iD.z); vC = vec4(uE, texture2D(lightMap, mapUv(vec3(iA.w, iB.w, iC.w))).r); gl_Position = projectionMatrix * viewMatrix * vec4(vW, 1.); }`;
/** What stands in somebody at sword's length has its hilt before your eyes and swings with every step he takes. There it goes softly, dot by dot, as a blade in somebody's hand does (NEAR in js/actors.js): nothing ever fills your view. A fade with 2 added to it asks for that */
const CLOSE = FS.replace('float fd = vI.w;', 'float fd = vI.w; if (fd > 1.5) { fd -= 2.; float nr = distance(eye, vW); if (nr < .8 && fract(52.9829189 * fract(dot(floor(gl_FragCoord.xy), vec2(.06711056, .00583715)))) > smoothstep(.34, .8, nr)) discard; }');
/** the sculpts of the runes (tools/art/runes.py), or nothing: then gem and coin stay (js/board.js), and nobody hears about it */
export async function loadRunes(get, tx) {
  try {
    const [{ v, kinds }, b, map] = await Promise.all([get('fp/runes.json', 'json'), get('fp/runes.bin'), tx('runes')]), end = kinds[3]; if (v !== 1 || kinds.length !== 4 || end.i + end.t * 2 !== b.byteLength) return null;
    return { map, kinds: kinds.map(k => { const nm = new THREE.InterleavedBuffer(new Int8Array(b, k.nm, k.n * 4), 4); return { S: k.s, C: V3(...k.c), index: new THREE.BufferAttribute(new Uint16Array(b, k.i, k.t), 1), at: { position: new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(new Int16Array(b, k.p, k.n * 4), 4), 3, 0, true), normal: new THREE.InterleavedBufferAttribute(nm, 3, 0, true), aAo: new THREE.InterleavedBufferAttribute(nm, 1, 3, true), uv: new THREE.BufferAttribute(new Uint16Array(b, k.uv, k.n * 2), 2, true) } }; }) };
  } catch { return null; }
}
const RUNE = ['rune0', 'rune1', 'rune2', 'rune3'], ball = new THREE.Sphere();
export class Thrown {
  constructor(chars, scene, runes) { this.sets = {}; this.stuck = []; this.t = 0; for (const n in chars) if (chars[n].meta.throw && n !== 'bones') this.sets[n] = this.cut(chars[n], scene); this.runes = !!runes; if (runes) runes.kinds.forEach((k, i) => { const s = this.sets[RUNE[i]] = this.make(k.at, k.index, k.S, k.C, V3(), V3(), runes.map, scene); s.size = 1; s.r = k.S * 1.8 + k.C.length(); s.mesh.frustumCulled = true; s.g.boundingSphere = new THREE.Sphere(V3(), 1e4); }); }
  has(name) { return !!this.sets[name]; }
  /** the triangles that belong to the weapon bone, sharing the model's own points and paint */
  cut(ch, scene) {
    const A = ch.at, I = ch.lods[0], keep = [], own = i => A.aBone.getX(i) === ch.weapon && A.aWgt.getX(i) > .5; for (let i = 0; i < I.count; i += 3) { const x = I.getX(i), y = I.getX(i + 1), z = I.getX(i + 2); if (own(x) && own(y) && own(z)) keep.push(x, y, z); }
    const o = ch.weapon * 3, grip = ch.J.slice(o, o + 3), spear = ch.meta.weapon === 'bolt', w = this.make(A, keep, ch.S, V3(...ch.C), V3(...grip), spear ? V3(.35, .7, 1.5) : V3(1, .25, .5), ch.map, scene);
    const tip = ch.meta.tip ? Math.max(.08, ch.meta.tip[2] - grip[2]) : .3; return { ...w, size: ch.size, tip: tip * ch.size, tris: keep.length / 3, spear, life: spear ? 1.1 : 3.2 };
  }
  /** one draw call for all of a kind. at, index: its shape in the numbers of its file, S and C: how large it is and where its middle lies, G: the place it is held by, E: the colour in which it goes out. Only these values differ, the program is one and the same */
  make(at, index, S, C, G, E, map, scene) {
    const g = new THREE.InstancedBufferGeometry(); for (const k of ['position', 'normal', 'uv', 'aAo']) g.setAttribute(k, at[k]); g.setIndex(index); const buf = new THREE.InstancedInterleavedBuffer(new Float32Array(CAP * 16), 16); buf.setUsage(THREE.DynamicDrawUsage); ['iA', 'iB', 'iC', 'iD'].forEach((k, i) => g.setAttribute(k, new THREE.InterleavedBufferAttribute(buf, 4, i * 4))); g.instanceCount = 0;
    const mesh = new THREE.Mesh(g, mat('thrown', VS, CLOSE, { uS: { value: S }, uC: { value: C }, uG: { value: G }, uE: { value: E }, map: { value: map } }, { side: THREE.DoubleSide })); mesh.frustumCulled = false; mesh.matrixAutoUpdate = false; mesh.visible = false; scene.add(mesh); return { g, buf, mesh, n: 0 };
  }
  /** a rune of this kind (0 to 3) in this picture, p in metres. Its sphere goes round all that lie there, so that three.js leaves out what is not in view. In the first second it is as wide as the world: everything is drawn once */
  rune(kind, p, turn) { const s = this.sets[RUNE[kind]], B = s.g.boundingSphere; if (this.t < 1) B.radius = 1e4; else { ball.center.copy(p); ball.radius = s.r; if (s.n) B.union(ball); else B.copy(ball); } this.put(s, p, turn, 1, 0); }
  begin(dt) { this.t += dt; for (const k in this.sets) this.sets[k].n = 0; for (const s of this.stuck) s.t += dt; this.stuck = this.stuck.filter(s => s.t < s.life); for (const s of this.stuck) { const w = Math.exp(-s.t * 9) * Math.sin(s.t * 46) * .22; q.copy(s.q).multiply(r.setFromAxisAngle(a.set(1, 0, 0), w)); this.put(s.set, s.p, q, Math.min(1, (s.life - s.t) / .5), 0); } }
  put(set, p, turn, fade, flash, big = 1) { if (set.n >= CAP) return; const o = set.n++ * 16, e = m.compose(p, turn, one.setScalar(set.size * big)).elements, B = set.buf.array; for (let i = 0; i < 3; i++) { B[o + i * 4] = e[i]; B[o + i * 4 + 1] = e[i + 4]; B[o + i * 4 + 2] = e[i + 8]; B[o + i * 4 + 3] = e[i + 12]; } B[o + 12] = B[o + 13] = 0; B[o + 14] = fade; B[o + 15] = flash; }
  /** one weapon in the air. p in metres, (dx, dy, dz) the way it flies, age in seconds since it left the hand, big: how much larger than life */
  fly(name, p, dx, dy, dz, age, big = 1) { const s = this.sets[name]; if (!s) return; b.set(dx, dy, dz).normalize(); this.aim(b); q.multiply(s.spear ? r.setFromAxisAngle(a.set(0, 0, 1), age * 8) : r.setFromAxisAngle(a.set(1, 0, 0), age * SPIN)); this.put(s, p, q, 1, .12, big); }
  /** stands with its point at p in this picture: in somebody, who may move */
  stand(name, p, dx, dy, dz, big = 1, fade = 1) { const s = this.sets[name]; if (!s) return; b.set(dx, dy, dz).normalize(); this.aim(b); this.put(s, m0.copy(p).addScaledVector(b, -s.tip * big * .72), q, fade + 2, 0, big); }
  /** points +Z along d without rolling over */
  aim(d) { a.set(0, 1, 0).cross(d); if (a.lengthSq() < 1e-4) a.set(1, 0, 0); a.normalize(); c.copy(d).cross(a); return q.setFromRotationMatrix(m.makeBasis(a, c, d)); }
  /** left standing in the ground or a tree, point first */
  stick(name, p, dx, dy, dz) { const s = this.sets[name]; if (!s) return; b.set(dx, dy, dz).normalize(); const f = p.clone().addScaledVector(b, -s.tip * .72); this.stuck.push({ set: s, p: f, q: this.aim(b).clone(), t: 0, life: s.life }); if (this.stuck.length > 14) this.stuck.shift(); }
  end() { for (const k in this.sets) { const s = this.sets[k]; s.g.instanceCount = s.n; s.mesh.visible = s.n > 0 || this.t < 1; if (s.n) { s.buf.clearUpdateRanges(); s.buf.addUpdateRange(0, s.n * 16); s.buf.needsUpdate = true; } } }
  clear() { this.stuck.length = 0; }
}
