// The things powers throw, as sculpts: the whale, the rock, the slab, the plate, the thorn, the barb, the paper ball, the rocket, the cracker and the firewood (tools/art/pieces.py packs them into assets/fp/pieces.*).
// Every one lies in the space of the simple shape it takes the place of (SHAPES in solids.js, whaleShape in js/spells.js), so nobody who throws something has to know which of the two it is. Things.put in more.js stays the one door. Without the files the simple shapes stay, and nobody hears about it.
import { THREE, G } from '../gfx.js';
import { W } from '../world.js';
import { SUNNY } from '../grove.js';
import { HEAD } from '../spells.js';          // used only when something is built: js/spells.js reads this file too
const CAP = 96, HOW = 64, WHITE = [1, 1, 1], RUDDY = [1.1, .42, .32], EMBER = [1.3, .5, .12], X = new THREE.Vector3(), Y = new THREE.Vector3(), Z = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0), SIDE = new THREE.Vector3(1, 0, 0);
/** What a sculpt is made of. 0: its paint is grey and the power gives the colour. 1: it brings its own. 2: grey as well, and it shines dully, like broken glass. 3: grey, and warm far round its cracks: they are thin, and sap glows through the bark */
const MADE = { rock: 0, slab: 0, plate: 0, thorn: 3, barb: 2, shell: 1, rocket: 1, cracker: 1, billet: 1 };
/** a sum over a file, made the same way by the packer */
const sum = b => { const w = new Uint32Array(b, 0, b.byteLength >> 2); let h = b.byteLength; for (let i = 0; i < w.length; i++) h = Math.imul(h ^ w[i], 16777619); return h >>> 0; };
/** The ten sculpts, or nothing: then the simple shapes stay. tx(name, get): the picture. All that is fetched is held against the sums in pieces.json, so files of two versions never come together, nor half a file */
export async function loadPieces(get, tx) {
  try {
    const got = {}, [J, b, map] = await Promise.all([get('fp/pieces.json', 'json'), get('fp/pieces.bin'), tx('pieces', async f => { const v = await get(f); got.astc = /astc$/.test(f); got.sum = sum(v); return v; })]); if (J.v !== 1 || sum(b) !== J.sums.bin || got.sum !== J.sums[got.astc ? 'astc' : 'webp']) return null;
    const kinds = {}; for (const k of J.kinds) {
      const g = new THREE.InstancedBufferGeometry(), at = new THREE.InterleavedBuffer(new Int16Array(b, k.p, k.n * 4), 4); g.setAttribute('position', new THREE.InterleavedBufferAttribute(at, 3, 0, true)); if (k.name === 'whale') g.setAttribute('aF', new THREE.InterleavedBufferAttribute(at, 1, 3, true));
      g.setAttribute('normal', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(new Int8Array(b, k.nm, k.n * 4), 4), 3, 0, true)); g.setAttribute('uv', new THREE.BufferAttribute(new Uint16Array(b, k.uv, k.n * 2), 2, true)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(b, k.i, k.t), 1)); g.instanceCount = 0; kinds[k.name] = { g, gain: k.gain, pin: k.pin };
    } return kinds.whale && Object.keys(MADE).every(k => kinds[k]) ? { map, S: J.s, kinds } : null;
  } catch { return null; }
}
// ---------------------------------------------------------------- everything but the whale
const PIECE = [/* glsl */`attribute vec4 iA, iB, iC, iD; uniform float S; varying vec3 vN; varying vec3 vW; varying vec2 vT; flat varying vec4 vC; flat varying vec3 vG; flat varying vec2 vH; flat varying float vM;
void main(){ // The numbers of SOLID in more.js, with the same meaning. iA: the middle, and how long it is. iB: which way it points (longer than 1: see mine in Things), and how far it has rolled. iC: its colour, and how hot it is. iD: how thick for its length (below 0: real stone) and, in steps of ${HOW}, what it is made of, and the colour of the heat
  float how = floor(abs(iD.x) / ${HOW}.), thick = abs(iD.x) - how * ${HOW}., mm = dot(iB.xyz, iB.xyz); vM = mm > 2. ? 0. : mm > 1.2 ? 1. : 2.; bool stone = iD.x < 0.; vec3 z = iB.xyz * (mm > 2. ? .5 : mm > 1.2 ? .8 : 1.), x = normalize(cross(abs(z.y) > .99 ? vec3(1., 0., 0.) : vec3(0., 1., 0.), z)), y = cross(z, x), q = position * (S * iA.w), n = normal;
  q.xy *= thick; n.z *= thick; float c = cos(iB.w), s = sin(iB.w); q.xy = vec2(q.x * c - q.y * s, q.x * s + q.y * c); n.xy = vec2(n.x * c - n.y * s, n.x * s + n.y * c);
  vec4 m = modelMatrix * vec4(iA.xyz + x * q.x + y * q.y + z * q.z, 1.); vW = m.xyz; vN = mat3(modelMatrix) * (x * n.x + y * n.y + z * n.z); vT = uv; vC = iC; vG = iD.yzw; vH = vec2(how, stone ? iA.w > .81 ? 2. : 1. : 0.); gl_Position = projectionMatrix * viewMatrix * m; }`, /* glsl */`uniform sampler2D skin; varying vec3 vN; varying vec3 vW; varying vec2 vT; flat varying vec4 vC; flat varying vec3 vG; flat varying vec2 vH; flat varying float vM;
void main(){ // a large stone right before your eyes falls to dots, as it always did
  if (clip.w > 0. && distance(vW.xz, clip.xz) > clip.w) discard; vec3 v = cameraPosition - vW; float r = length(v); if (near > .5 && vH.y > 1.5 && r < .8 && fract(52.9829189 * fract(dot(floor(gl_FragCoord.xy), vec2(.06711056, .00583715)))) > smoothstep(.34, .8, r)) discard;
  // the picture. Its fourth layer: whole where it is whole, less the deeper a point lies in a crack. Once more from one of its small versions: the warmth that lies round a crack. The grey ones are read as the eye sees them, for c is a colour as it should look on the screen
  vec4 t = texture2D(skin, vT); bool own = vH.x > .5 && vH.x < 1.5, glass = vH.x > 1.5 && vH.x < 2.5; vec3 N = normalize(vN), b = vC.rgb * (own ? t.rgb : sqrt(t.rgb) * 2.); float deep = (1. - t.a) * 1.186, k = 0.;
  if (vC.w > 0.) { float warm = (1. - texture2D(skin, vT, 2.2).a) * 1.186; k = min((deep * 1.1 + warm * (glass ? .15 : vH.x > 2.5 ? 1.3 : .5)) * min(vC.w, 1.), 1.) * (vH.y > .5 ? .85 : glass ? .62 : .95); if (vH.y < .5) k = clamp(k + max(vC.w - 1., 0.), 0., 1.); }          // only what is no real stone glows all over when it is very hot
  float w = vH.y > .5 ? smoothstep(4.6, 2.3, r) : 0., q = .15 * w * smoothstep(.55, -.15, dot(N, KEY)); if (w > 0.) N = normalize(N + vec3(0., 1.3 * w, 0.)); vec4 o = stand(mix(b, vG, k), N, vW, vH.y > .5 ? k * .8 + q : k * 1.2);          // stone close to you is never black on its dark side
  if (glass) { vec3 E = v / r, R = reflect(-E, N); o.rgb += (vec3(.040,.034,.044) * pow(max(dot(R, KEY), 0.), 14.) + vec3(.006,.005,.008) * smoothstep(.1, .9, R.y) + vec3(.012,.009,.013) * pow(1. - abs(dot(N, E)), 3.)) * (1. - k) * exp(-pow(r * .021, 1.35)); } gl_FragColor = o;
#include <colorspace_fragment>
}`];
/** One mesh for each kind, all with one program and one picture. Said anew for every picture, as everything in Things is; a kind nobody says is not drawn */
export class Pieces {
  constructor(board, real, door) {
    const s = board.spells, u = { clip: G.clip, time: G.time, near: s.near, map: s.map, lightMap: W.lightMap, worldR: G.worldR, skin: { value: real.map }, S: { value: real.S } }; this.m = new THREE.ShaderMaterial({ name: 'pieces', defines: { CALMS: 'vM' }, uniforms: u, vertexShader: HEAD + PIECE[0], fragmentShader: HEAD + SUNNY + PIECE[1] }); this.door = door; this.sets = {}; this.all = []; const N = CAP * 16; this.b = new THREE.InstancedInterleavedBuffer(new Float32Array(Object.keys(MADE).length * N), 16).setUsage(THREE.DynamicDrawUsage);          // one for all kinds, so that all of them go to the card in one order
    for (const kind in MADE) {
      const { g, gain, pin } = real.kinds[kind], at = this.all.length * N, b = { array: this.b.array.subarray(at, at + N) }; for (let i = 0; i < 4; i++) g.setAttribute('i' + 'ABCD'[i], new THREE.InterleavedBufferAttribute(this.b, 4, at + i * 4)); const o = new THREE.Mesh(g, this.m); o.name = kind; o.frustumCulled = false; o.matrixAutoUpdate = false; o.visible = false; board.add(o); this.all.push(this.sets[kind] = { n: 0, o, g, b, gain, pin, how: MADE[kind] * HOW });
    }
    /** the wood of a campfire: five leaning together, their burnt ends in the middle (campfire in js/spells.js). q: how large, k: how much it burns. Said so that they lie just where logs() has its own */
    s.billets = (x, y, z, q, k) => { for (let l = 0; l < 5; l++) { const a = l * 2 * Math.PI / 5 + .3, e = a + 2.9, x0 = Math.cos(a) * .78, z0 = Math.sin(a) * .78, x1 = Math.cos(e) * .12, y1 = .52 + l * .03, z1 = Math.sin(e) * .12, dx = x1 - x0, dy = y1 - .05, dz = z1 - z0, L = Math.sqrt(dx * dx + dy * dy + dz * dz); door.put('billet', x + (x0 + x1) / 2 * q, y + (.05 + y1) / 2 * q, z + (z0 + z1) / 2 * q, dx, dy, dz, L * q, l * 2.4, WHITE, k, .77 / L, EMBER); } return true; };
  }
  /** as in Things, which asks here first. False: this one is not a sculpt, or it is to look like water or paper */
  put(kind, x, y, z, dx, dy, dz, size, roll, c, hot, thick, glow, mine) {
    const s = this.sets[kind]; if (!s || hot < 0 || hot > 6.5) return false; if (s.n >= CAP) return true; const o = s.n++ * 16, B = s.b.array, l = (Math.sqrt(dx * dx + dy * dy + dz * dz) || 1) * (mine === true ? .5 : mine ? .8 : 1), g = s.gain * (thick < 0 ? .90 : s.how === 2 * HOW ? .88 : s.how === HOW ? 1 : 1.07);          // as light as the simple shape beside it, near and far (measured: a crack is dark, and a round thing shows more of its side in the shade)
    if (kind === 'slab') { size *= 1.05; const q = Math.abs(roll) * 97.31; if (q - Math.floor(q) > .5) roll += Math.PI; }          // the stones of one wall: every other one shows its back. Each of them keeps its number as long as it stands. A little larger than the simple ones, for they grow narrow at the top: so a wall of them is as closed as it was
    B[o] = x; B[o + 1] = y; B[o + 2] = z; B[o + 3] = size; B[o + 4] = dx / l; B[o + 5] = dy / l; B[o + 6] = dz / l; B[o + 7] = roll; B[o + 8] = c[0] * g; B[o + 9] = c[1] * g; B[o + 10] = c[2] * g; B[o + 11] = hot; B[o + 12] = thick < 0 ? thick - s.how : thick + s.how; B[o + 13] = glow[0]; B[o + 14] = glow[1]; B[o + 15] = glow[2]; return true;
  }
  /** Something of Tamaya's (js/looks/tamaya.js) that would else be put together from several shapes, as large as all of them together at the size k: the packer has measured that (pin: size, mid, thick). (x, y, z): the way it looks, one long. Gives the end of its fuse, if it has one. red: of red paper, fat: how much thicker */
  bundle(kind, p, x, y, z, k, roll, out = null, red = false, fat = 1) {
    const { pin } = this.sets[kind], m = pin.mid * k, s = pin.size * k, t = pin.thick * fat; this.door.put(kind, p.x + x * m, p.y + y * m, p.z + z * m, x, y, z, s, roll, red ? RUDDY : WHITE, 0, t, EMBER); if (!out || !pin.fuse) return out;
    Z.set(x, y, z); X.crossVectors(Math.abs(y) > .99 ? SIDE : UP, Z).normalize(); Y.crossVectors(Z, X); const f = pin.fuse, c = Math.cos(roll), n = Math.sin(roll), a = f[0] * t, b = f[1] * t; return out.set(p.x + x * m, p.y + y * m, p.z + z * m).addScaledVector(X, (a * c - b * n) * s).addScaledVector(Y, (a * n + b * c) * s).addScaledVector(Z, f[2] * s);
  }
  /** a new match: whatever was still said for a picture of the old one is forgotten */
  clear() { for (const s of this.all) s.n = 0; }
  /** hands over what was said since the last picture. warm: every kind once, unseen, in the first pictures of a match */
  done(warm) {
    let from = -1, to = 0; for (let i = 0; i < this.all.length; i++) { const s = this.all[i]; if (warm && !s.n) { const B = s.b.array; B.fill(0, 0, 16); B[1] = -9; B[3] = .001; B[5] = 1; B[12] = s.how + 1; s.n = 1; } const n = s.n; s.o.visible = n > 0; s.g.instanceCount = n; if (n) { if (from < 0) from = i * CAP * 16; to = (i * CAP + n) * 16; } s.n = 0; }
    if (from >= 0) { this.b.clearUpdateRanges(); this.b.addUpdateRange(from, to - from); this.b.needsUpdate = true; }
  }
}
// ---------------------------------------------------------------- the whale
const WHALE = [`attribute vec4 iA, iB, iC; attribute float aF; uniform float S, made; varying vec2 vT; varying vec3 vN; varying vec3 vW; varying vec4 vB; varying float vU; flat varying float vS;
vec3 way(float s, out vec3 T){
  if (iA.w < .5) { vec3 d = iB.xyz - iA.xyz, p = iA.xyz + d * s; p.y += 4. * iB.w * s * (1. - s); T = d + vec3(0., 4. * iB.w * (1. - 2. * s), 0.); return p; }
  float a = iB.y + s * iB.z; T = vec3(-sin(a) * iB.x, .5 * cos(a * 2. + iB.y * 3.), cos(a) * iB.x) * iB.z; return iA.xyz + vec3(cos(a) * iB.x, iB.w * s + .25 * sin(a * 2. + iB.y * 3.), sin(a) * iB.x); }
void main(){ // iA: where the way begins (or its middle), and leap 0 or round 1. iB: where a leap ends, and how high it goes; or how wide the round is, where it starts, which way, and how far it climbs. iC: where the nose is on that way, how long the whale is, how visible, and a number of its own
  float z = position.z * S, L = iC.y; vec3 T; way(iC.x, T); way(iC.x - z * L * .6 / max(length(T), .01), T); vec3 c = way(iC.x - z * L / max(length(T), .01), T); T = normalize(T); vec3 S0 = normalize(cross(vec3(0., 1., 0.), T)), N = cross(T, S0), p = position * S; vT = uv;
  p.y += sin(z * 4.6 - time * 5.2 + iC.w) * z * z * .075; if (made > .5) p.y += aF * (abs(p.x) - .08) * .55 * sin(time * 2.3 + iC.w); else if (aF > .5 && aF < 1.5) p.y += (abs(p.x) - .08) * .55 * sin(time * 2.3 + iC.w); c += (S0 * p.x + N * p.y) * L; vec4 w = modelMatrix * vec4(c, 1.);
  vW = w.xyz; vN = mat3(modelMatrix) * (S0 * normal.x + N * normal.y - T * normal.z); vB = vec4(p, aF); vU = normal.y; vS = iA.w < .5 ? -iC.z : iC.z; gl_Position = projectionMatrix * viewMatrix * w; }`, `varying vec3 vN; varying vec3 vW; varying vec4 vB; varying float vU; flat varying float vS; varying vec2 vT; uniform sampler2D skin; uniform float made;
void main(){
  float nv = dot(normalize(vN), normalize(cameraPosition - vW)), rim; vec3 c;
  if (made > .5) { // The sculpt brings its own colours. It comes apart from what is nearest to you on, in long torn strips that run along its body, with lace between them, and never along one line round you: that was a hole in a pipe. Where it is torn one sees no sky through it but the foam it is made of
    vec3 paint = texture2D(skin, vT).rgb; c = paint * mix(1.4, .98, smoothstep(.12, .36, dot(paint, vec3(.3333)))); rim = pow(1. - clamp(nv, 0., 1.), 2.4); float z = vB.z, d = distance(vW, cameraPosition), k = abs(vS) * fair(vW, 0., .01); bool leap = vS < 0., inner = gl_FrontFacing;          // its way turns left and right about, so what looks at you counts as a back
    if (near > .5) k = abs(vS) * (leap ? smoothstep(inner ? 2.6 : 1.9, inner ? 5. : 3., d) : smoothstep(.45, 1.7, d));
    if (k < .95) { float a = texture2D(map, vec2(vB.x * 7.3 + vB.y * 3.1, z * 1.35) + .11).r, b = texture2D(map, vec2(vB.y * 9.7 - vB.x * 4.3, z * 2.9) + .43).r, e = texture2D(map, vec2(vB.x * 21. + vB.y * 13., z * 11.)).r, n = clamp((a * .55 + b * .30 + e * .15 - .5) * 1.55 + .5, .02, .98); if (k < n) discard; float f = smoothstep(.17, .02, k - n); c = mix(c, vec3(.40,.55,.61) + .34 * (e - .5), f); rim *= 1. - f; }
    if (inner) { float a = texture2D(map, vec2(vB.x * 11. + vB.y * 6., z * 1.7 + time * .12)).r, e = texture2D(map, vec2(vB.y * 23. - vB.x * 17., z * 7. + time * .3)).r; c = mix(vec3(.12,.24,.31), vec3(.41,.55,.61), smoothstep(.24, .78, a * .5 + e * .5 + .12 * smoothstep(5., 2., d))) * (.86 + .28 * texture2D(map, vec2(vB.x + vB.y, z) * 47.).r) * clamp(.60 + 1.7 * dot(paint, vec3(.3333)), .72, 1.3); rim = 0.; }          // the foam keeps a hint of back and belly and of the grooves, or it is only a ball
  } else {          // the shape made of rings and leaves
    bool fin = vB.w > .5; if (!fin && nv < 0.) discard; nv = abs(nv); rim = pow(1. - nv, 2.4); float belly = fin ? .25 : smoothstep(.15, -.55, vU), z = vB.z; c = mix(vec3(.052,.098,.138), vec3(.400,.455,.460), belly) * (.70 + .62 * texture2D(map, vB.xz * vec2(7., 3.1) + .17).r);
    c *= 1. - .35 * smoothstep(.30, .46, abs(fract(vB.x * 58.) - .5)) * belly * smoothstep(.52, .40, z) * smoothstep(.02, .08, z); c += vec3(.20,.30,.34) * smoothstep(.62, .74, texture2D(map, vB.xz * vec2(2.6, 1.5) + .3).r) * (1. - belly) * .55;
    if (!fin) { float m = abs(vB.y + .004 + z * z * 1.15); c = mix(c, vec3(.02,.09,.17), smoothstep(.0035, .0012, m) * step(z, .165) * .8); float e = length(vec2(z - .178, vB.y + .014)); c = mix(c, vec3(.23,.34,.38), smoothstep(.0112, .0094, e)); c = mix(c, vec3(.01,.03,.06), smoothstep(.0084, .0066, e)); }
    float k = abs(vS) * fair(vW, 0., .01); if (near > .5) k = abs(vS) * (vS < 0. ? smoothstep(1.5, 3.4, distance(vW, cameraPosition)) : smoothstep(.45, 1.7, distance(vW, cameraPosition))); if (k < .95) { float n = texture2D(map, vB.xz * vec2(4.3, 2.1) + .11).r * .62 + texture2D(map, vB.yz * vec2(9., 6.7) + .4).r * .38; if (k < n) discard; c = mix(c, vec3(.44,.60,.66), smoothstep(.17, .03, k - n)); }
  }
  c += vec3(.08,.19,.25) * rim + vec3(.17,.23,.26) * smoothstep(.62, .97, dot(normalize(vN), vec3(.28,.92,.27))) * (.35 + .8 * texture2D(map, vB.xz * vec2(9., 5.)).r); c = mix(c, vec3(.19,.26,.30), .24); gl_FragColor = lit(c, .99, 1.);          // the great one comes down right on you: it comes apart into foam in time, or its body and tail would flicker over the ground
#include <colorspace_fragment>
}`];
/** The great and the small whales of js/spells.js: the sculpt if it is there, else the shape made of rings. crowd(shape, shader): one mesh drawn many times */
export function whales(board, crowd, shape) { const real = board.D?.extra?.pieces, c = crowd(real ? real.kinds.whale.g : shape(), WHALE); Object.assign(c.m.material.uniforms, { S: { value: real ? real.S : 1 }, made: { value: +!!real }, skin: { value: real ? real.map : c.m.material.uniforms.map.value } }); c.simple = shape; return c; }
