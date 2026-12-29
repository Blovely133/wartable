// What Claudia, Marina, Gigi, Sable and Rowan conjure up that sparks alone cannot show: fire that pours and rolls, a rope of water, ghostly whales, lines of writing that hang in the air, and smoke that lies on the ground.
// Everything is in paces, like the rest of the board, so the same spells work at life size and on the war table. They are drawn anew every frame from what is going on; nothing here changes the match.
// Kind to the eyes: each of them comes and goes softly and keeps one brightness in between. What flickers inside is small and never pulses as a whole, and it thins out before it could fill your view.
import { THREE, G, SOFT, LAID, CALM } from './gfx.js';
import { TICK } from './data.js'; import { GROVE } from './abilities.js';
import { U, W } from './world.js';
import { VINE, LEAF, STAG, vineShape, stagShape } from './grove.js'; import { Things } from './things.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), clamp = (v, a, b) => v < a ? a : v > b ? b : v, sm = (v, a, b) => { v = clamp((v - a) / (b - a), 0, 1); return v * v * (3 - 2 * v); }, mix = (a, b, k) => a + (b - a) * k, rnd = (a, b) => a + Math.random() * (b - a), PI = Math.PI;
const v1 = V(), v2 = V(), v3 = V();

/** a small cloudy picture that repeats without a seam: all the fire and all the water is made of it */
function clouds(n = 128) {
  const R = new Float32Array(n * n), A = new Uint8Array(n * n); let s = 9, lo = 9, hi = -9; const q = () => (s = s * 16807 % 2147483647) / 2147483647;
  for (let c = 4, a = 1; c <= 32; c *= 2, a *= .55) {
    const g = Float32Array.from({ length: c * c }, q);
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const X = x / n * c, Y = y / n * c, i = X | 0, j = Y | 0, u = sm(X - i, 0, 1), v = sm(Y - j, 0, 1), I = (i + 1) % c, J = (j + 1) % c; R[y * n + x] += a * mix(mix(g[j * c + i], g[j * c + I], u), mix(g[J * c + i], g[J * c + I], u), v); }
  }
  for (const v of R) { lo = Math.min(lo, v); hi = Math.max(hi, v); } for (let i = 0; i < A.length; i++) A[i] = (R[i] - lo) / (hi - lo) * 255;
  const t = new THREE.DataTexture(A, n, n, THREE.RedFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
}
export const HEAD = /* glsl */`
uniform vec4 clip; uniform float time, near; uniform sampler2D map;
/** thins out between a and b metres from your eyes, in the haze far away, and at the rim of the war table */
float fair(vec3 w, float a, float b){ float d = distance(w, cameraPosition), k = near > .5 ? smoothstep(a, b, d) * exp(-d * .007) : 1.; return clip.w > 0. ? k * (1. - smoothstep(clip.w - .03, clip.w, distance(w.xz, clip.xz))) : k; }
/** c: the colour as it should look on the screen. a: how much of it. cover: how much it hides what is behind it */
vec4 lit(vec3 c, float a, float cover){ return vec4(pow(max(c * a, 0.), vec3(2.2)), a * cover); }
${CALM}/** from the red rim of a flame to its pale heart */
vec3 ember(float f){ vec3 c = mix(vec3(.70,.10,.03), vec3(1.,.44,.08), smoothstep(.12, .5, f)); return mix(c, vec3(1.,.86,.50), smoothstep(.55, 1.05, f)); }
`;
// ---------------------------------------------------------------- a stream from a hand: her Solar Flare, or the rope of Riptide. Drawn three times: the core, ragged flames (or a skin of water) round it, and a faint glow
const STREAM = [`uniform vec3 A, B; uniform vec4 k; varying vec3 vN; varying vec3 vW; varying vec3 vT; flat varying float vH; flat varying vec3 vA;
void main(){ // k: how visible, fire 0 or water 1, half its width at the hand, and further on
  vec3 ax = B - A; float L = max(length(ax), .01), t = position.z, wet = k.y; ax /= L; vec3 sx = normalize(cross(ax, vec3(.01, 1., .02))), sy = cross(sx, ax); vH = float(gl_InstanceID);
  float R = mix(k.z, k.w, smoothstep(0., min(.95, 4. / L), t)) * (1. + mix(.07, .20, wet) * sin(t * L * 2.4 - time * 10. + uv.x * 6.28318 * 2.)); R *= vH > 1.5 ? 2.3 : vH > .5 ? 1.45 : 1.;
  vec2 o = wet * .20 * sin(t * 3.1416) * vec2(sin(t * L * 1.1 - time * 8.), cos(t * L * .8 - time * 6.5)); vec3 n = sx * position.x + sy * position.y; vec4 w = modelMatrix * vec4(A + ax * t * L + sx * o.x + sy * o.y + n * R, 1.);
  vW = w.xyz; vN = mat3(modelMatrix) * n; vA = normalize(mat3(modelMatrix) * ax); vT = vec3(t * L, uv.x, L); gl_Position = projectionMatrix * viewMatrix * w; }`, `uniform vec4 k; uniform float mine; varying vec3 vN; varying vec3 vW; varying vec3 vT; flat varying float vH; flat varying vec3 vA;
void main(){          // how near the middle you look, also when you look along it from the hand it comes from
  vec3 V = normalize(cameraPosition - vW), O = V - vA * dot(V, vA); float along = length(O), nv = abs(dot(normalize(vN), O / max(along, .001))), s = vT.x, n = texture2D(map, vec2(s * .085 - time * 1.15 + vH * .31, vT.y + s * .02)).r * .6 + texture2D(map, vec2(s * .2 - time * 1.9, vT.y * 2. + vH * .43)).r * .4, a, q; n = mix(n, texture2D(map, vec2(s * .62 - time * 4.2, vT.y * 3. + n * .25)).r, .34); vec3 c;
  if (vH > 1.5) { a = pow(nv, 3.) * .22 * smoothstep(.05, .5, along); c = mix(vec3(1.,.46,.14), vec3(.05,.18,.28), k.y); }
  else if (vH > .5) { q = nv * .75 + (n - .5) * 1.5; a = smoothstep(.30, .80, q) * mix(.62, .30, k.y) * smoothstep(.02, .20, along); c = mix(ember(q * .62), vec3(.52,.70,.80), k.y); }
  else if (k.y > .5) { q = pow(1. - nv, 2.2); a = .84 + .14 * q; c = mix(vec3(.030,.105,.165), vec3(.66,.80,.87), clamp(smoothstep(.55, .76, n) * .75 + q * .45, 0., 1.)); }          // dark, with foam that runs along it
  else { q = nv * .92 + (n - .5) * 1.25; a = smoothstep(.10, .55, q) * .95; c = ember(q); }
  a *= k.x * fair(vW, .3, mix(2.4, 1.1, mine)) * smoothstep(0., .3, s) * smoothstep(vT.z, vT.z * mix(.62, .97, k.y), s); gl_FragColor = lit(c, a, .8);
#include <colorspace_fragment>
}`];
// ---------------------------------------------------------------- fire on the ground: the crest of Ember Wave, or the tongues of a campfire
const FLAME = [`uniform vec3 at, dir; uniform vec4 k; varying vec2 vT; varying vec3 vW; flat varying float vI;
void main(){ // k: how visible, wave 0 or campfire 1, half its width, and its height
  float i = float(gl_InstanceID), u = position.x, v = position.y; vI = i; vT = vec2(u, v); vec4 w;
  if (k.y < .5) { float b = 1. - u * u; w = modelMatrix * vec4(at + vec3(-dir.z, 0., dir.x) * u * k.z * (1. + v * .08) + dir * (b * (1. + v * v * .9) - i * .6) + vec3(0., v * k.w * (.4 + .6 * b) * (1. - i * .3), 0.), 1.); }
  else { float a = i * 2.1 + .4, s = i < .5 ? 1. : .56; vec3 o = at + (i < .5 ? vec3(0.) : vec3(cos(a), 0., sin(a)) * .55); w = modelMatrix * vec4(o, 1.); vec3 f = cameraPosition - w.xyz; float z = length(modelMatrix[0].xyz); w.xyz += (normalize(vec3(f.z, 0., -f.x)) * u * k.z + vec3(0., v * k.w, 0.)) * s * z; }
  vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`, `uniform vec4 k; varying vec2 vT; varying vec3 vW; flat varying float vI;
void main(){
  bool wave = k.y < .5; vec2 p = wave ? vec2(vT.x * .50, vT.y * .34) : vec2(vT.x * .22, vT.y * .40); float n = texture2D(map, p + vec2(vI * .37, -time * .55)).r * .6 + texture2D(map, p * 2.1 + vec2(vI * -.23, -time * .95)).r * .4, x = abs(vT.x), f;
  if (wave) f = 1.10 - vT.y * 1.35 + (n - .5) * 1.7; else { float q = x * (1.05 + .9 * vT.y); f = 1.12 - vT.y * .95 - q * q * 1.3 + (n - .5) * 1.25 * (.25 + vT.y); }
  float a = smoothstep(.10, .42, f) * smoothstep(1., wave ? .72 : .85, x) * smoothstep(0., .08, vT.y) * smoothstep(1., .72, vT.y) * k.x * fair(vW, .5, 1.6) * (wave && vI > .5 ? .7 : 1.); if (a < .004) discard; gl_FragColor = lit(ember(f * .92), a * .92, .75);
#include <colorspace_fragment>
}`];
// ---------------------------------------------------------------- ghostly whales. Each follows a way through the air with its whole body, like a train on a track: a leap out of the ground and back into it, or a round
const WHALE = [`attribute vec4 iA, iB, iC; attribute float aF; varying vec3 vN; varying vec3 vW; varying vec4 vB; varying float vU; flat varying float vS;
vec3 way(float s, out vec3 T){
  if (iA.w < .5) { vec3 d = iB.xyz - iA.xyz, p = iA.xyz + d * s; p.y += 4. * iB.w * s * (1. - s); T = d + vec3(0., 4. * iB.w * (1. - 2. * s), 0.); return p; }
  float a = iB.y + s * iB.z; T = vec3(-sin(a) * iB.x, .5 * cos(a * 2. + iB.y * 3.), cos(a) * iB.x) * iB.z; return iA.xyz + vec3(cos(a) * iB.x, iB.w * s + .25 * sin(a * 2. + iB.y * 3.), sin(a) * iB.x); }
void main(){ // iA: where the way begins (or its middle), and leap 0 or round 1. iB: where a leap ends, and how high it goes; or how wide the round is, where it starts, which way, and how far it climbs. iC: where the nose is on that way, how long the whale is, how visible, and a number of its own
  float z = position.z, L = iC.y; vec3 T; way(iC.x, T); way(iC.x - z * L * .6 / max(length(T), .01), T); vec3 c = way(iC.x - z * L / max(length(T), .01), T); T = normalize(T); vec3 S = normalize(cross(vec3(0., 1., 0.), T)), N = cross(T, S), p = position;
  p.y += sin(z * 4.6 - time * 5.2 + iC.w) * z * z * .075; if (aF > .5 && aF < 1.5) p.y += (abs(p.x) - .08) * .55 * sin(time * 2.3 + iC.w); c += (S * p.x + N * p.y) * L; vec4 w = modelMatrix * vec4(c, 1.);
  vW = w.xyz; vN = mat3(modelMatrix) * (S * normal.x + N * normal.y - T * normal.z); vB = vec4(position, aF); vU = normal.y; vS = iA.w < .5 ? -iC.z : iC.z; gl_Position = projectionMatrix * viewMatrix * w; }`, `varying vec3 vN; varying vec3 vW; varying vec4 vB; varying float vU; flat varying float vS;
void main(){
  float nv = dot(normalize(vN), normalize(cameraPosition - vW)); bool fin = vB.w > .5; if (!fin && nv < 0.) discard; nv = abs(nv); float rim = pow(1. - nv, 2.4), belly = fin ? .25 : smoothstep(.15, -.55, vU), z = vB.z; vec3 c = mix(vec3(.052,.098,.138), vec3(.400,.455,.460), belly) * (.70 + .62 * texture2D(map, vB.xz * vec2(7., 3.1) + .17).r);
  c *= 1. - .35 * smoothstep(.30, .46, abs(fract(vB.x * 58.) - .5)) * belly * smoothstep(.52, .40, z) * smoothstep(.02, .08, z); c += vec3(.20,.30,.34) * smoothstep(.62, .74, texture2D(map, vB.xz * vec2(2.6, 1.5) + .3).r) * (1. - belly) * .55;
  if (!fin) { float m = abs(vB.y + .004 + z * z * 1.15); c = mix(c, vec3(.02,.09,.17), smoothstep(.0035, .0012, m) * step(z, .165) * .8); float e = length(vec2(z - .178, vB.y + .014)); c = mix(c, vec3(.23,.34,.38), smoothstep(.0112, .0094, e)); c = mix(c, vec3(.01,.03,.06), smoothstep(.0084, .0066, e)); }
  float k = abs(vS) * fair(vW, 0., .01); if (near > .5) k = abs(vS) * (vS < 0. ? smoothstep(1.5, 3.4, distance(vW, cameraPosition)) : smoothstep(.45, 1.7, distance(vW, cameraPosition))); if (k < .95) { float n = texture2D(map, vB.xz * vec2(4.3, 2.1) + .11).r * .62 + texture2D(map, vB.yz * vec2(9., 6.7) + .4).r * .38; if (k < n) discard; c = mix(c, vec3(.44,.60,.66), smoothstep(.17, .03, k - n)); }
  c += vec3(.08,.19,.25) * rim + vec3(.17,.23,.26) * smoothstep(.62, .97, dot(normalize(vN), vec3(.28,.92,.27))) * (.35 + .8 * texture2D(map, vB.xz * vec2(9., 5.)).r); c = mix(c, vec3(.19,.26,.30), .24); gl_FragColor = lit(c, .99, 1.);          // the great one comes down right on you: it comes apart into foam in time, or its body and tail would flicker over the ground
#include <colorspace_fragment>
}`];
// ---------------------------------------------------------------- lines of writing wound round somebody
const WRITING = [`uniform float pale; attribute vec4 iA, iB; varying vec2 vT; varying vec3 vW; flat varying vec3 vK;
void main(){ // iA: where, and how wide. iB: how tall, how far turned, how visible, and gold 1 or green 0
  float a = uv.x * 6.28318 + iB.y; vec4 w = modelMatrix * vec4(iA.xyz + vec3(cos(a) * iA.w, position.y * iB.x, sin(a) * iA.w), 1.); vT = vec2(uv.x, position.y); vW = w.xyz; vK = vec3(iB.z * mix(.3, 1., pale), iB.w, iA.w); gl_Position = projectionMatrix * viewMatrix * w; }`, `varying vec2 vT; varying vec3 vW; flat varying vec3 vK; float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
void main(){
  vec2 g = vT * vec2(floor(vK.z * 40.), 3.), i = floor(g), f = fract(g); float gap = step(h(floor(i / vec2(5., 1.)) + 3.) * 4.2 + .6, mod(i.x, 5.)) , fine = clamp(fwidth(g.x) * 2.2 - .35, 0., 1.); vec2 q = (f - vec2(.14, .22)) / vec2(.72, .56), d = floor(q * vec2(3., 4.));
  float ink = step(0., min(q.x, q.y)) * step(max(q.x, q.y), .999) * step(.40, h(d + i * 7.31)) * (1. - gap), a = mix(ink, .26, fine) * .85 + smoothstep(.035, .012, min(vT.y, 1. - vT.y)) * .55 + .07; vec3 c = mix(vec3(.42,1.,.55), vec3(1.,.84,.40), vK.y); gl_FragColor = lit(c, a * vK.x * fair(vW, .35, .9) * (gl_FrontFacing ? 1. : .55), .55);
#include <colorspace_fragment>
}`];
// ---------------------------------------------------------------- the open page beside somebody whose fate is written: torn out of a book, and three lines are written on it one after the other. The wetter the ink, the thicker they are, and the further they run down
/** The ink of a script that nobody can read. p.x: along the line, a letter wide each; p.y: from -.5 to .5, up; q: a number of the line's own; w: how broad the pen is */
export const SCRIPT = `float script(vec2 p, float q, float w){
  float i = floor(p.x), a = fract(sin(i * 12.9898 + q * 78.233) * 43758.5453), b = fract(a * 61.7), c = fract(b * 37.3), j = fract(c * 3.); vec2 f = vec2(p.x - i - .5 - p.y * .22, p.y);
  float s = b < .30 ? f.y + .02 : b < .55 ? -f.y - .14 : b < .75 ? f.x - .05 : 1., d = abs(length(vec2(f.x, f.y * 1.08 + .08)) - .27) + max(-s, 0.) * 1.6;
  if (a > .42) d = min(d, max(abs(f.x - (floor(c * 3.) - 1.) * .27), abs(f.y - (j < .4 ? .17 : j < .7 ? 0. : -.17)) - .27)); else if (a > .24 && a < .36) d = max(abs(f.y + .08 + f.x * .3), abs(f.x) - .34);
  return a > .16 ? smoothstep(w, w * .45, d) : 0.; }
`;
const PAGE = [`uniform float pale; attribute vec4 iA, iB; varying vec3 vW; varying vec2 vT; flat varying vec4 vK;
void main(){ // iA: where, and half its height. iB: how many lines are on it, how visible it is, how wet the ink is (below 0: a golden page, whose last line is struck out while the number of lines goes from 3 to 4), how far it is open (0: clapped shut)
  vec3 o = (modelMatrix * vec4(iA.xyz, 1.)).xyz, f = normalize(cameraPosition - o), r = normalize(cross(vec3(0., 1., 0.), f)), u = cross(f, r); float s = length(modelMatrix[0].xyz) * iA.w, w = .05 * sin(time * 2.3 + iA.x * 5.) + .07; vT = uv * 2. - 1.; vK = vec4(iB.x, iB.y * mix(.4, 1., pale) * fair(o, .35, .7), iB.z, iB.w);
  vec2 q = vec2(vT.x * .68 * (.04 + .96 * iB.w), vT.y); q = vec2(q.x * cos(w) - q.y * sin(w), q.x * sin(w) + q.y * cos(w)); vW = o + (r * q.x + u * q.y) * s; gl_Position = projectionMatrix * viewMatrix * vec4(vW, 1.); }`, `varying vec3 vW; varying vec2 vT; flat varying vec4 vK; ${SCRIPT}
void main(){
  vec2 q = vT; float n = texture2D(map, q * .45 + .37).r, m = texture2D(map, q * 1.6 + .11).r, e = min(min(1. - abs(q.y) - .03 * m - .01, 1. - q.x - .04 * m - .01), q.x + 1. - .06 - .26 * abs(n - .5) - .10 * m), page = smoothstep(0., .03, e); if (page < .01) discard; vec3 c = mix(vec3(.40,.31,.19), vec3(.77,.69,.53), smoothstep(0., .30, e + (n - .5) * .3) * .75 + .25) * (.86 + .22 * m);
  float ink = 0., wet = max(vK.z, 0.); for (float i = 0.; i < 3.; i++) { // each line: writing that nobody can read, a stroke under the last one. Wet ink runs down
    float t = clamp(vK.x - i, 0., 1.), y = .56 - i * .56, x = q.x, o = texture2D(map, vec2(x * .35 + i * .41, .2 + i * .3)).r - .5, on = smoothstep(-.82, -.78, x) * smoothstep(t * 1.62 - .80, t * 1.62 - .84, x);
    float u = script(vec2((x + .80) * 6.4 + o * .7, (q.y - y + .02) * 3. + o * .5), i * 3. + 5., .115 + .08 * wet), l = step(1.5, i) * smoothstep(.030 + .03 * wet, .012, abs(q.y - y + .29 + .02 * sin(x * 4.))), c0 = floor(x * 8. + i * 3.), h = fract(sin(c0 * 12.9 + i * 7.1) * 43758.55), d = smoothstep(.50, .18, abs(fract(x * 8. + i * 3.) - .5)) * step(q.y, y) * smoothstep(y - .06 - .75 * wet * h * t - .04, y - .06 - .75 * wet * h * t, q.y) * step(.42, h) * step(.04, wet); ink = max(ink, max(max(u, l), d) * on); }
  c = mix(c, vec3(.040,.036,.055), ink * .95); if (vK.z < 0.) { float t = clamp(vK.x - 3., 0., 1.), s = smoothstep(.095, .055, abs(q.y + .54 - .17 * q.x + .035 * sin(q.x * 5.)) + .05 * (m - .5)) * smoothstep(-.94, -.88, q.x) * smoothstep(t * 1.90 - .94, t * 1.90 - 1., q.x); c = mix(c, vec3(1.,.64,.15) * (.62 + .75 * m), max(s, smoothstep(.10, .04, e) * .85)); } gl_FragColor = lit(c, page * vK.y, .97);
#include <colorspace_fragment>
}`];

// ---------------------------------------------------------------- Sable's smoke: soft puffs that lie on the ground. None of it rises above a knee, so it never hides what is in front of your eyes
const SMOKE = [`attribute vec4 iA, iB; varying vec2 vT; varying vec3 vW; varying vec3 vP; varying float vH; flat varying vec3 vK;
void main(){ // iA: where on the ground, and how wide. iB: how tall, a number of its own, how visible, and a friend's 0 or an enemy's 1
  float s = length(modelMatrix[0].xyz), h = iB.x * .62; vec3 o = (modelMatrix * vec4(iA.xyz + vec3(0., h, 0.), 1.)).xyz, f = normalize(cameraPosition - o), r = normalize(cross(vec3(0., 1., 0.), f)), u = cross(f, r); vT = uv * 2. - 1.; vK = iB.yzw;
  vec3 q = r * vT.x * iA.w + u * vT.y * mix(iB.x, iA.w * .8, smoothstep(.12, .80, f.y)); vP = iA.xyz + q; vW = o + q * s; vH = h + q.y; gl_Position = projectionMatrix * viewMatrix * vec4(vW, 1.); }`, 'uniform float worldR; ' + LAID + ` varying vec2 vT; varying vec3 vW; varying vec3 vP; varying float vH; flat varying vec3 vK;
void main(){          // all of them are cut out of the same drifting clouds, so they melt into one
  float y = near > .5 ? (vW.y - top(vW.xz)) / .7 : vH, d = length(vT); vec2 p = vP.xz + vP.y * vec2(.6, -.8) + vK.x * .12; float n = texture2D(map, p * .11 + vec2(time * .012, -time * .017)).r * .5 + texture2D(map, p * .29 - vec2(time * .029, time * .010)).r * .5;
  float a = smoothstep(1., .12, d) * smoothstep(.22, .64, n + .20 * (1. - d)) * smoothstep(-.02, .22, y) * smoothstep(.84, .46, y); if (a < .004) discard;
  float l = clamp(y * .75 + (n - .30) * 1.5, 0., 1.); vec3 c = mix(vec3(.45,.41,.59), vec3(.64,.58,.85), l); c = mix(c, mix(vec3(.62,.40,.43), vec3(.88,.55,.60), l), vK.z); gl_FragColor = lit(c, a * vK.y * .74 * fair(vW, .5, 1.35), .78);
#include <colorspace_fragment>
}`];
// ---------------------------------------------------------------- the bomb on its way: a small dark ball, on the war table with a glowing seam
const BOMB = [`attribute vec4 iA, iB; varying vec3 vN; varying vec3 vW; varying vec3 vP;
void main(){ // iA: where, and how big. iB: how far it has rolled, and which way it flies
  float s = sin(iB.x), c = cos(iB.x), l = dot(position.xz, iB.yz); vec2 q = position.xz - l * iB.yz; vec3 p = vec3(q + iB.yz * (l * c + position.y * s), position.y * c - l * s).xzy; vP = position; vN = mat3(modelMatrix) * p; vec4 w = modelMatrix * vec4(iA.xyz + p * iA.w, 1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`, `varying vec3 vN; varying vec3 vW; varying vec3 vP;
void main(){
  vec3 N = normalize(vN), V = normalize(cameraPosition - vW); float nv = max(dot(N, V), 0.), seam = smoothstep(.15, .06, abs(vP.x)), fuse = smoothstep(.86, .95, vP.y); vec3 c = vec3(.055,.045,.085) + vec3(.20,.17,.30) * (.5 + .5 * N.y) + vec3(.34,.26,.55) * pow(1. - nv, 3.); c = near > .5 ? vec3(.045,.043,.052) + vec3(.13,.125,.145) * (.5 + .5 * N.y) + vec3(.20,.19,.24) * pow(1. - nv, 3.) + vec3(.13,.10,.18) * seam : mix(c, vec3(.78,.52,1.), max(seam, fuse)); gl_FragColor = lit(c, 1., 1.);
#include <colorspace_fragment>
}`];
// ---------------------------------------------------------------- the small knives it throws
const KNIFE = [`attribute vec4 iA, iB; varying vec3 vW; varying float vZ; flat varying float vS;
void main(){ // iA: where, and how long. iB: which way it flies, how steeply, and how visible
  float a = time * 19. + iA.w * 40. + iB.x * 5., s = sin(a), c = cos(a); vec3 d = normalize(vec3(iB.x, iB.z, iB.y)), r = normalize(cross(vec3(0., 1., 0.), d)), u = cross(d, r); vec2 q = vec2(position.x * c - position.y * s, position.x * s + position.y * c); vZ = position.z; vS = iB.w; vec4 w = modelMatrix * vec4(iA.xyz + (r * q.x + u * q.y + d * position.z) * iA.w, 1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`, `varying vec3 vW; varying float vZ; flat varying float vS;
void main(){
  vec3 N = normalize(cross(dFdx(vW), dFdy(vW))), V = normalize(cameraPosition - vW); float g = abs(dot(N, normalize(V + vec3(.25, .9, .15)))); vec3 c = vZ < -.20 ? vec3(.10,.07,.16) : mix(vec3(.34,.33,.48), vec3(.90,.90,1.), g * g); gl_FragColor = lit(c, vS * fair(vW, .4, .9), 1.);
#include <colorspace_fragment>
}`];
// ---------------------------------------------------------------- the mark of a blow from behind: two cuts, one across the other
const CUT = [`attribute vec4 iA, iB; varying vec2 vT; varying vec3 vW; flat varying vec2 vK;
void main(){ // iA: where, and how big. iB: how far it has got, and how visible
  vec3 o = (modelMatrix * vec4(iA.xyz, 1.)).xyz, f = normalize(cameraPosition - o), r = normalize(cross(vec3(0., 1., 0.), f)), u = cross(f, r); vT = uv * 2. - 1.; vK = iB.xy; vW = o + (r * vT.x + u * vT.y) * length(modelMatrix[0].xyz) * iA.w; gl_Position = projectionMatrix * viewMatrix * vec4(vW, 1.); }`, `varying vec2 vT; varying vec3 vW; flat varying vec2 vK;
void main(){
  float a = 0., h = 0.; for (int i = 0; i < 2; i++) { vec2 p = i < 1 ? vec2(vT.x + vT.y, vT.y - vT.x) * .7071 : vec2(vT.y - vT.x, -vT.x - vT.y) * .7071; float s = p.x, t = p.y + .16 * (1. - s * s) - .10, w = .085 * (1. - s * s), g = smoothstep(s - .06, s + .06, (vK.x * 2.6 - float(i) * .7) * 2. - 1.) * step(abs(s), 1.); a = max(a, g * smoothstep(w * 3.2 + .001, 0., abs(t))); h = max(h, g * smoothstep(w, w * .4, abs(t)) * step(.004, w)); }
  if (a < .004) discard; gl_FragColor = lit(mix(vec3(.56,.30,1.), vec3(.97,.92,1.), h), max(a * a * .6, h * .85) * vK.y * fair(vW, .22, .5), .85);
#include <colorspace_fragment>
}`];

/** a whale one pace long, nose at 0 and tail at 1: its body in rings, then the fins as single leaves (aF 1: the long arms, 2: tail and back) */
function whaleShape() {
  const Z = [0, .018, .05, .10, .16, .23, .31, .40, .49, .58, .67, .75, .83, .90, .95, 1], W = [.010, .033, .053, .073, .089, .099, .102, .098, .089, .075, .058, .043, .029, .019, .014, .009], T = [.006, .018, .030, .043, .055, .065, .072, .073, .068, .059, .048, .038, .028, .021, .017, .011], D = [.010, .035, .057, .078, .093, .099, .096, .086, .073, .059, .045, .034, .025, .019, .015, .010], N = 18, P = [], F = [], I = [];
  Z.forEach((z, i) => { for (let j = 0; j < N; j++) { const a = j / N * 2 * PI, y = Math.cos(a); P.push(Math.sin(a) * W[i], y * (y > 0 ? T[i] : D[i]), z); F.push(0); if (i) { const k = (j + 1) % N, o = (i - 1) * N, n = i * N; I.push(o + j, n + j, o + k, o + k, n + j, n + k); } } });
  for (const [z, i] of [[0, 0], [1.004, (Z.length - 1) * N]]) { const c = P.length / 3; P.push(0, 0, z); F.push(0); for (let j = 0; j < N; j++) i ? I.push(i + j, c, i + (j + 1) % N) : I.push(c, i + j, i + (j + 1) % N); }
  const body = I.length, leaf = (f, S) => { const o = P.length / 3; for (const s of S) { P.push(...s[0], ...s[1]); F.push(f, f); } for (let i = 0; i + 1 < S.length; i++) { const a = o + i * 2; I.push(a, a + 1, a + 2, a + 2, a + 1, a + 3); } };
  for (const s of [1, -1]) {
    leaf(1, [0, .22, .45, .68, .88, 1].map((t, i) => { const c = [.046, .046, .040, .031, .018, .002][i], x = s * (.078 + .23 * t), y = -.046 - .055 * t, z = .30 + .10 * t + .11 * t * t; return [[x, y, z - c], [x, y, z + c]]; }));
    leaf(2, [0, .2, .45, .7, .9, 1].map((t, i) => { const c = [.030, .038, .034, .025, .013, .002][i], x = s * .185 * t; return [[x, .012 * t, .955 + .075 * t * t - c + .02], [x, .012 * t, .955 + .085 * t * t + c + .012]]; }));
  }
  leaf(2, [[[0, .050, .60], [0, .046, .70]], [[0, .072, .655], [0, .066, .712]], [[0, .088, .70], [0, .087, .715]]]);
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); const n = g.attributes.normal; for (let i = 0; i < F.length; i++) if (F[i]) Math.abs(P[i * 3]) < 1e-6 && P[i * 3 + 1] > .04 ? n.setXYZ(i, 1, 0, 0) : n.setXYZ(i, 0, 1, 0); else { const x = P[i * 3], y = P[i * 3 + 1]; if (n.getX(i) * x + n.getY(i) * y < 0) n.setXYZ(i, -n.getX(i), -n.getY(i), -n.getZ(i)); }
  g.setAttribute('aF', new THREE.Float32BufferAttribute(F, 1)); g.userData.body = body; return g;
}
/** five charred logs leaning together, with embers in their cracks */
function logs() {
  const P = [], C = [], I = [], N = 7, a = V(), b = V(), d = V(), x = V(), y = V(), p = V();
  for (let l = 0; l < 5; l++) { const q = l * 2 * PI / 5 + .3; a.set(Math.cos(q) * .78, .05, Math.sin(q) * .78); b.set(Math.cos(q + 2.9) * .12, .52 + l * .03, Math.sin(q + 2.9) * .12); d.copy(b).sub(a).normalize(); x.set(0, 1, 0).cross(d).normalize(); y.crossVectors(d, x); const o = P.length / 3; for (const [c, r, g] of [[a, .10, .5], [b, .085, 1]]) for (let j = 0; j < N; j++) { const w = j / N * 2 * PI, h = (j * 7 + l) % 3 ? 0 : g; p.copy(c).addScaledVector(x, Math.cos(w) * r).addScaledVector(y, Math.sin(w) * r); P.push(p.x, p.y, p.z); C.push(.045 + h * .55, .028 + h * .13, .020 + h * .02); } for (let j = 0; j < N; j++) { const k = (j + 1) % N; I.push(o + j, o + k, o + N + j, o + k, o + N + k, o + N + j); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); return g;
}

export class Spells {
  constructor(board) {
    this.board = board; this.near = { value: 0 }; this.pale = { value: 1 }; /* below 1 while more is going on than eyes can bear: see ease in looks/strike.js */ this.map = { value: clouds() }; this.on = []; this.t = 0; this.warm = 2;
    const mat = (name, [vs, fs], u = {}) => new THREE.ShaderMaterial({ name, uniforms: { clip: G.clip, time: G.time, near: this.near, map: this.map, pale: this.pale, ...u }, vertexShader: HEAD + vs, fragmentShader: HEAD + fs, transparent: true, depthWrite: false, side: THREE.DoubleSide, ...SOFT }), solid = (name, [vs, fs]) => new THREE.ShaderMaterial({ name, uniforms: { clip: G.clip, time: G.time, near: this.near, map: this.map, pale: this.pale, lightMap: W.lightMap, worldR: G.worldR, S: { value: 1 } }, vertexShader: HEAD + vs, fragmentShader: HEAD + fs, side: THREE.DoubleSide }), add = (g, m, order) => { const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.matrixAutoUpdate = false; o.renderOrder = order; board.add(o); return o; };
    /** n meshes that share a program but have numbers of their own; and one mesh drawn n times */
    const pool = (n, g, name, src, own, order) => ({ n: 0, all: Array.from({ length: n }, () => add(g, mat(name, src, own()), order)) }), crowd = (n, g, name, src, slots, order, make = mat) => { const b = new THREE.InstancedInterleavedBuffer(new Float32Array(n * slots.length * 4), slots.length * 4).setUsage(THREE.DynamicDrawUsage); slots.forEach((s, i) => g.setAttribute(s, new THREE.InterleavedBufferAttribute(b, 4, i * 4))); g.instanceCount = 0; return { n: 0, cap: n, w: slots.length * 4, b, g, m: add(g, make(name, src), order) }; };
    const inst = (g, n) => { const o = new THREE.InstancedBufferGeometry(); o.index = g.index; for (const k of ['position', 'uv']) if (g.attributes[k]) o.setAttribute(k, g.attributes[k]); o.instanceCount = n; return o; };
    const sheet = (nx, ny) => { const P = [], I = [], n = nx + 1; for (let y = 0; y <= ny; y++) for (let x = 0; x <= nx; x++) { P.push(x / nx * 2 - 1, y / ny, 0); if (x < nx && y < ny) { const a = y * n + x; I.push(a, a + 1, a + n, a + 1, a + n + 1, a + n); } } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); return g; };
    const pipe = (() => { const P = [], T = [], I = [], N = 12, S = 30; for (let i = 0; i <= S; i++) for (let j = 0; j <= N; j++) { const a = j / N * 2 * PI; P.push(Math.cos(a), Math.sin(a), i / S); T.push(j / N, i / S); if (i < S && j < N) { const q = i * (N + 1) + j; I.push(q, q + 1, q + N + 1, q + 1, q + N + 2, q + N + 1); } } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(T, 2)); g.setIndex(I); return g; })(), hoop = (() => { const P = [], T = [], I = [], N = 40; for (let i = 0; i <= N; i++) for (const y of [0, 1]) { P.push(0, y, 0); T.push(i / N, y); if (i < N && y) { const a = i * 2; I.push(a, a + 1, a + 2, a + 2, a + 1, a + 3); } } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(T, 2)); g.setIndex(I); return g; })();
    this.streams = pool(6, inst(pipe, 3), 'stream', STREAM, () => ({ A: { value: V() }, B: { value: V() }, k: { value: new THREE.Vector4() }, mine: { value: 0 } }), 6); const fl = () => ({ at: { value: V() }, dir: { value: V() }, k: { value: new THREE.Vector4() } }); this.waves = pool(4, inst(sheet(20, 7), 2), 'flame', FLAME, fl, 6); this.fires = pool(3, inst(sheet(6, 6), 4), 'flame', FLAME, fl, 6); const lm = new THREE.MeshBasicMaterial({ vertexColors: true }), lg = logs(); this.logs = this.fires.all.map(() => add(lg, lm, 0));
    this.whales = crowd(12, whaleShape(), 'whale', WHALE, ['iA', 'iB', 'iC'], 6); this.whales.m.material.depthWrite = true; this.lines = crowd(16, inst(hoop, 0), 'writing', WRITING, ['iA', 'iB'], 7); this.pages = crowd(8, inst(new THREE.PlaneGeometry(1, 1), 0), 'page', PAGE, ['iA', 'iB'], 9); this.puffs = crowd(120, inst(new THREE.PlaneGeometry(1, 1), 0), 'smoke', SMOKE, ['iA', 'iB'], 6); Object.assign(this.puffs.m.material.uniforms, { hMap: G.hMap, worldR: W.worldR }); this.bombs = crowd(4, inst(new THREE.SphereGeometry(1, 16, 12), 0), 'bomb', BOMB, ['iA', 'iB'], 6); const blade = new THREE.OctahedronGeometry(1); blade.scale(.085, .032, .5); this.knives = crowd(64, inst(blade, 0), 'knives', KNIFE, ['iA', 'iB'], 7); this.cuts = crowd(6, inst(new THREE.PlaneGeometry(1, 1), 0), 'cut', CUT, ['iA', 'iB'], 9);
    this.vines = crowd(140, vineShape(), 'vine', VINE, ['iA', 'iB', 'iC'], 0, solid); this.leaves = crowd(220, inst(new THREE.PlaneGeometry(1, 1), 0), 'leaf', LEAF, ['iA', 'iB', 'iC'], 0, solid); this.herd = crowd(4, inst(new THREE.PlaneGeometry(1, 1), 0), 'stag', STAG, ['iA', 'iB', 'iC'], 0, solid); this.run = new Map(); this.things = new Things(this, (n, g, name, src, slots) => crowd(n, g, name, src, slots, 0, solid)); this.crowds = [this.herd, this.whales, this.lines, this.pages, this.puffs, this.bombs, this.knives, this.cuts, this.vines, this.leaves, ...this.things.crowds]; /* what they do while many powers crowd round you, see CALM in js/gfx.js */ for (const c of [this.pages, this.knives, this.leaves, this.things.shards, this.things.few]) c.m.material.defines.CALMS = '2.'; for (const n in this.things.likes) this.things.likes[n].m.material.defines.CALMS = '0.';
  }
  clear() { this.on.length = 0; this.run.clear(); this.things.clear(); this.warm = 2; }
  /** the white stag's body has arrived (assets/fp/stag.bin.gz). Until then you see only its light and its leaves */
  body(buf) { const g = stagShape(buf), c = this.herd; ['iA', 'iB', 'iC'].forEach((s, i) => g.setAttribute(s, new THREE.InterleavedBufferAttribute(c.b, 4, i * 4))); g.instanceCount = 0; c.g = c.m.geometry = g; c.m.material.uniforms.S.value = g.userData.S; this.stag = true; this.warm = Math.max(this.warm, 2); }
  // ---------------------------------------------------------------- one of each, for this frame
  put(c) { if (c.n >= c.cap) return; const A = c.b.array, o = c.n++ * c.w - 1; for (let i = 1; i < arguments.length; i++) A[o + i] = arguments[i]; }          // number by number, not as an array: it is said for every vine and every leaf in every picture
  /** a stream from (a) to (b): r0 wide at the hand, r1 further on. mine: it leaves your own hand. Anybody else's thins out well before it could fill your view */
  stream(a, b, wet, r0, r1, vis, mine) { const s = this.streams, m = s.all[s.n]; if (!m || vis < .01) return; s.n++; const u = m.material.uniforms; u.A.value.copy(a); u.B.value.copy(b); u.k.value.set(vis, wet, r0, r1); u.mine.value = +!!mine; }
  /** a crest of fire r wide on both sides that rolls along (dx, dz) */
  crest(x, y, z, dx, dz, r, vis) { const s = this.waves, m = s.all[s.n]; if (!m) return; s.n++; const u = m.material.uniforms; u.at.value.set(x, y, z); u.dir.value.set(dx, 0, dz); u.k.value.set(vis, 0, r, 2.3); }
  campfire(x, y, z, vis, grow) { const s = this.fires, m = s.all[s.n]; if (!m) return; const l = this.logs[s.n++], u = m.material.uniforms; u.at.value.set(x, y + .12, z); u.k.value.set(vis, 1, .78 * grow, 2.5 * grow); const q = .6 + .4 * grow; l.matrix.makeScale(q, q, q).setPosition(x, y, z); l.matrixWorldNeedsUpdate = true; l.visible = true; }
  writing(x, y, z, r, h, turn, vis, gold = 0) { this.put(this.lines, x, y, z, r, h, turn, vis, gold); }
  // ---------------------------------------------------------------- things that go on for a while. f(age) draws one and says whether it goes on
  start(f) { this.on.push({ t: 0, f }); }
  /** the end of somebody's weapon: your own hand, the drawn body, or a point over the piece on the war table */
  hand(u, out, fist) { const b = this.board, f = fist ? this.fist : this.tip, own = f && f(u.x, u.y); if (own) return out.copy(own); const a = b.fp && b.live.get(u.id); if (a) return a.tip(out).multiplyScalar(1 / U); const p = b.pos.get(u.id) || u, x = p.x, z = p.z ?? u.y; return out.set(x + Math.sin(u.face) * .7, b.hAt(x, z) + 1.9, z + Math.cos(u.face) * .7); }
  /** Solar Flare. It lies where the rules say it burns, at the height you point */
  beam(sim, id) {
    let out = 0, last = 0, mine = false; const A = V(), B = V(), b = this.board; this.start(t => {
      const u = sim.byId(id), q = u && u.alive && u.beam; if (!q) { out += t - last; last = t; if (out > .32) return false; this.stream(A, B, 0, .07, .42, (1 - out / .32) ** 1.5 * .9, mine); return true; } mine = u.player && b.fp && !!this.tip && !!this.tip(u.x, u.y); last = t; const al = b.alpha; let d = q.a - q.pa; if (d > PI) d -= 2 * PI; if (d < -PI) d += 2 * PI; const a = q.pa + d * al, x = u.px + (u.x - u.px) * al + Math.cos(a) * q.len, z = u.py + (u.y - u.py) * al + Math.sin(a) * q.len, g = b.hAt(x, z);
      this.hand(u, A); B.set(x, clamp(A.y + (this.slope && u.player && b.fp ? this.slope() : 0) * q.len, g + .7, g + 2.6), z); this.stream(A, B, 0, .07, .42, sm(t, 0, .25), mine); const n = b.fp ? .5 : .3; if (Math.random() < n) { const k = rnd(.15, .95); b.spark(mix(A.x, B.x, k), mix(A.y, B.y, k), mix(A.z, B.z, k), rnd(-1, 1), rnd(.5, 2.5), rnd(-1, 1), rnd(.3, .6), rnd(.16, .34), [1.5, .6, .15], -1); } if (!(u.player && b.fp && b.real)) b.glow(A.x, A.y, A.z, .7, [1.4, .7, .25, .5]);
      let m = 0; const cx = Math.cos(a), cz = Math.sin(a); for (const e of sim.units) { if (!e.alive || e.team === u.team || m > 5) continue; const p = b.pos.get(e.id) || { x: e.x, z: e.y }, dx = p.x - x + cx * q.len, dz = p.z - z + cz * q.len, l = dx * cx + dz * cz; if (l > .5 && l < q.len && Math.abs(dx * cz - dz * cx) < q.r + e.radius) { m++; const f = l / q.len; b.glow(p.x - cx * .6, mix(A.y, B.y, f), p.z - cz * .6, 1.5, [1.5, .78, .25, .85 * sm(t, .1, .4)]); } }
      const v = sm(t, 0, .3); for (let i = 0, d = 1.2 + t * 9 % 1.5; i < 9 && d < q.len * .9; i++, d += 1.5) { const f = d / q.len; b.glow(mix(A.x, B.x, f), mix(A.y, B.y, f), mix(A.z, B.z, f), mix(.3, .62, sm(d, 0, 4)), [1.5, 1.05, .5, .42 * v * sm(d, 1, 2.6)]); }          // light inside it, or you look down an empty pipe from your own hand
      return true;
    });
  }
  /** the rope that reels somebody in. Afterwards it falls apart */
  rope(sim, id, from, sec) { const A = V(), B = V(), b = this.board; this.start(t => { const e = sim.byId(id), u = sim.byId(from); if (!e || !u) return false; const k = t < sec ? 1 : 1 - (t - sec) / .3; if (k <= 0) return false; this.hand(u, A); const x = e.px + (e.x - e.px) * b.alpha, z = e.py + (e.y - e.py) * b.alpha; B.set(x, b.hAt(x, z) + 1.5, z); this.stream(A, B, 1, .06, .15, k, u.player && b.fp && !!this.tip && !!this.tip(u.x, u.y)); if (t < sec && Math.random() < .6) b.spark(x + rnd(-.4, .4), B.y + rnd(-.5, .5), z + rnd(-.4, .4), rnd(-1, 1), rnd(0, 2), rnd(-1, 1), .4, .3, [.4, .95, 1.2], 9); return true; }); }
  hearth(x, z, life) { const b = this.board; let n = 0; this.start(t => { if (t > life + .4) return false; const y = b.top(x, z), k = sm(t, 0, .45) * (1 - sm(t, life - .5, life + .35)); this.campfire(x, y, z, k, .55 + .45 * k); b.glow(x, y + .9, z, 2.4, [1.2, .55, .18, .20 * k]); if ((n += .16) > 1) { n = 0; b.spark(x + rnd(-.5, .5), y + rnd(.6, 1.6), z + rnd(-.5, .5), rnd(-.4, .4), rnd(1.6, 3), rnd(-.4, .4), rnd(.7, 1.3), rnd(.12, .24), [1.6, .7, .2], -.6); } return true; }); }
  /** three small whales that swim round her as long as the rules let them (z: the zone) */
  pod(sim, id, r, life) { const b = this.board, a0 = rnd(0, 6); this.start(t => { const u = sim.byId(id); if (t > life || !u || !u.alive) return false; const p = b.pos.get(id); if (!p) return true; const k = sm(t, 0, .5) * (1 - sm(t, life - .6, life)); for (let i = 0; i < 3; i++) this.put(this.whales, p.x, p.y + 1.55 + .35 * (i - 1), p.z, 1, r * .80, a0 + i * 2 * PI / 3, 1, 0, t * 1.7, 2.1, k * .95, i * 2.1); return true; }); }
  /** one whale swims once round everybody who hears her, and climbs away */
  song(x, z) { const b = this.board, y = b.hAt(x, z), a0 = rnd(0, 6), T = 2.2; this.start(t => { if (t > T) return false; this.put(this.whales, x, y + .8, z, 1, 4.6, a0, 1, .55, t * 2.1, 5, sm(t, 0, .5) * (1 - sm(t, T - .8, T)) * .85, 1); return true; }); }
  /** Leviathan: out of the ground behind her, over her head, and down on (x, z) when the rules say so */
  leap(fx, fz, x, z, sec) {
    const b = this.board; let dx = x - fx, dz = z - fz, d = Math.hypot(dx, dz); if (d < .5) { dx = 1; dz = 0; d = 1; } const D = Math.max(15, d + 7), sx = x - dx / d * D, sz = z - dz / d * D, y0 = b.hAt(sx, sz) - 1.2, y1 = b.hAt(x, z) - .6, H = 7.5, L = 10.5; let up = false;
    this.start(t => { const k = t / sec * 1.02; if (k > 1.75) return false; if (!up && k > .08) { up = true; b.burst(b.at(sx, sz, .2), 16, 7, .8, .7, [.4, .9, 1.2], 12, 1); b.mark(b.at(sx, sz), 3.4, .7, 4, [.4, .85, 1]); } this.put(this.whales, sx, y0, sz, 0, x, y1, z, H, k, L, sm(t, 0, .2) * (1 - sm(k, 1.45, 1.75)), 0); if (Math.random() < .7 && k < 1) { const q = clamp(k - rnd(0, .5), 0, 1); b.spark(mix(sx, x, q) + rnd(-1, 1), mix(y0, y1, q) + 4 * H * q * (1 - q) + rnd(-1, .4), mix(sz, z, q) + rnd(-1, 1), 0, -1, 0, .7, .34, [.35, .8, 1.1], 8); } return true; });
  }
  /** a page over somebody's head, until what is written on it comes true */
  fate(sim, id, sec) { const b = this.board; this.start(t => { const e = sim.byId(id); if (!e || !e.alive || !e.fate) return false; const p = b.pos.get(id); if (!p) return true; const h = b.tall(e) + (b.fp ? .75 : 2.2), s = b.fp ? clamp(Math.hypot(p.x - b.eye.x, p.y + h - b.eye.y, p.z - b.eye.z) * .045, .42, 1.3) : 1.3; this.put(this.pages, p.x, p.y + h + s * .6 + .08 * Math.sin(t * 2.4), p.z, s, clamp(t / sec, 0, 1) * 3, sm(t, 0, .3), 0, 1); return true; }); }
  /** what she leaves behind when she turns the page: lines that wind faster and faster round the place, until they fly apart */
  still(x, z, sec) { const b = this.board, y = b.hAt(x, z); this.start(t => { const k = t / sec; if (k > 1.22) return false; const v = sm(t, 0, .2) * (1 - sm(k, 1, 1.22)), g = 1 + Math.max(0, k - 1) * 9; for (let i = 0; i < 3; i++) this.writing(x, y + .35 + i * .72, z, (1.05 + .12 * i) * g, .34, (i & 1 ? -1 : 1) * (t * 1.2 + k * k * 2.4) + i * 2, v * .95); return true; }); }
  /** Sable's bomb: a moment in the fist, then down on p in sec seconds. id: who throws it */
  bomb(sim, id, p, sec) {
    const b = this.board, A = V(), r = b.fp ? .05 : .30, c = b.fp ? [.36, .35, .42] : [.46, .22, 1], n = b.fp ? 9 : 6, wide = b.fp ? .10 : .42; let from = false; const at = (k, o) => { const L = Math.hypot(p.x - A.x, p.z - A.z); return o.set(mix(A.x, p.x, k), mix(A.y, p.y + .1, k * k * .35 + k * .65) + (b.fp ? .22 : .7 + L * .32) * k * (1 - k), mix(A.z, p.z, k)); };
    this.start(t => { const u = sim.byId(id); if (!from || t < sec * .35) { if (!u) return false; this.hand(u, A, true); from = true; } const k = Math.max(0, t / sec - .35) / .65; if (k > 1) return false; const dx = p.x - A.x, dz = p.z - A.z, L = Math.hypot(dx, dz) || 1; at(k, v1); this.put(this.bombs, v1.x, v1.y, v1.z, r, t * 17, dx / L, dz / L, 0); for (let i = 1; i < n; i++) { if (k < i * .06) break; at(k - i * .06, v2); b.glow(v2.x, v2.y, v2.z, wide * (1 - i * .06), [c[0], c[1], c[2], .5 * (1 - i / n)]); } return true; });
  }
  /** What it leaves, from wait to end: small knives in every direction, low over the ground, and the smoke. It rolls outwards, turns very slowly, and thins out. foe: an enemy threw it */
  smoke(x, z, r, wait, end, foe) {
    const b = this.board, H = (X, Z) => Math.max(b.hAt(X, Z), b.top(X, Z) - .2) /* on the river, low, but not on its bed */, N = Math.round(2.16 * r * r), P = Array.from({ length: N }, (_, i) => { const q = Math.sqrt((i + .5) / N), a = i * 2.39996 + rnd(-.25, .25); return { a, q: q * (r - .72), w: rnd(.92, 1.3) * (b.fp ? 1 : 1.12), h: rnd(.40, .54), n: rnd(0, 9), s: rnd(.05, .13) * (i & 1 ? 1 : .6) }; }), K = Array.from({ length: 16 }, (_, i) => ({ a: i * PI / 8 + rnd(-.12, .12), l: rnd(.88, 1.04), h: rnd(.25, .62), s: rnd(.9, 1.2) }));
    this.start(t => {
      if (t > end) return false; const g = t - wait; if (g < 0) return true; const k = 1 - Math.exp(-g * 6.5), v = sm(g, 0, .22) * (1 - sm(t, end - .75, end)); for (const e of P) { const a = e.a + g * e.s, X = x + Math.cos(a) * e.q * k, Z = z + Math.sin(a) * e.q * k; this.put(this.puffs, X, H(X, Z), Z, e.w * (.45 + .55 * k), e.h, e.n, v, foe); }
      if (g < .42) { const q = 1 - (1 - clamp(g / .34, 0, 1)) ** 2, y = H(x, z), w = 1 - sm(g, .28, .42); for (const e of K) { const c = Math.cos(e.a), s = Math.sin(e.a), d = .2 + q * r * e.l, X = x + c * d, Z = z + s * d, Y = mix(y, H(X, Z), q) + .18 + e.h * 4 * q * (1 - q * .82) * .55; this.put(this.knives, X, Y, Z, e.s * (b.fp ? .46 : .75), c, s, e.h * (1 - q * 2.2), w); b.glow(X - c * .3, Y, Z - s * .3, b.fp ? .2 : .26, [.5, .34, 1, (b.fp ? .30 : .10) * w], 2, c, 0, s, 2.6); } } return true;
    });
  }
  /** The cloak closes: threads of dusk are drawn in from all round. own: round yourself, and well below your eyes */
  dusk(sim, id, own) { const b = this.board, N = own ? 26 : 20, T = .55, S = Array.from({ length: N }, (_, i) => ({ a: i * 6.2832 / N + rnd(-.2, .2), y: rnd(0, 1), d: rnd(0, .12), l: rnd(.8, 1.15) })); this.start(t => { const p = b.pos.get(id), u = sim.byId(id); if (t > T + .12 || !p || !u || !u.alive) return false; for (const e of S) { const k = clamp((t - e.d) / T, 0, 1); if (k <= 0 || k >= 1) continue; const q = 1 - k * k, a = e.a + k * 1.5, R = (own ? .5 : .12) + 1.35 * e.l * q, y = own ? .1 + .75 * e.y * k : .15 + mix(.25, 1.5, e.y) * (.4 + .6 * k), c = Math.cos(a), s = Math.sin(a); b.glow(p.x + c * R, p.y + y, p.z + s * R, b.fp ? .11 : .14, [.40, .20, 1, (b.fp ? .85 : .30) * sm(k, 0, .25) * (1 - sm(k, .7, 1))], 2, -c * k - s * .8, .25, -s * k + c * .8, 5); } return true; }); }
  /** Where a blow from behind landed */
  cut(x, y, z, size) { this.start(t => { if (t > .40) return false; this.put(this.cuts, x, y, z, size, Math.min(1, t / .13), 1 - sm(t, .18, .40), 0, 0); return true; }); }
  // ---------------------------------------------------------------- Rowan
  /** One vine. v: where on the ring it begins, how far round it goes, from how far out to how far in, how high, how thick, what it is (see grove.js), and the ground at both ends. g: how far it has grown */
  vine(x, z, v, g, foe = 0) { if (g > .01) this.put(this.vines, x, z, v.y0, v.y1, v.a, v.w, v.r0, v.r1, v.h, v.k, g, v.n + 10 * foe); }
  /** the same, rooted in the ground round (x, z) */
  grow(x, z, L) { const b = this.board, big = b.fp ? 1 : 1.45; return L.map(([a, w, r0, r1, h, k, n, late = 0]) => ({ a, w, r0, r1, h, k: k * big, n: n + rnd(.02, .98), late, y0: b.hAt(x + Math.cos(a) * r0, z + Math.sin(a) * r0), y1: b.hAt(x + Math.cos(a + w) * r1, z + Math.sin(a + w) * r1) })); }
  /** n leaves let go at (x, y, z): how fast outwards and upwards, how long they last, between which two colours (0 green, .5 gold, 1 red), from how wide a place */
  shed(n, x, y, z, out, up, life, h0, h1, wide = .4) { const L = Array.from({ length: this.board.fp ? n : Math.ceil(n * .6) }, () => { const a = rnd(0, 6.2832), s = out * rnd(.35, 1), w = wide * Math.sqrt(rnd(0, 1)); return [x + Math.cos(a) * w, y + rnd(-.3, .3), z + Math.sin(a) * w, Math.cos(a) * s, up * rnd(.4, 1), Math.sin(a) * s, life * rnd(.65, 1), rnd(0, 1), (this.board.fp ? .26 : .46) * rnd(.7, 1.2), rnd(h0, h1), rnd(.55, 1)]; }); this.start(t => { if (t > life) return false; const c = this.leaves, A = c.b.array; for (const l of L) if (t < l[6] && c.n < c.cap) { const o = c.n++ * c.w; A[o] = l[0]; A[o + 1] = l[1]; A[o + 2] = l[2]; A[o + 3] = t; for (let i = 3; i < 11; i++) A[o + 1 + i] = l[i]; } return true; }); }          // straight into the list, as put() does it: there are up to 220 of them
  /** Bramble Ring: thorns shoot up round (x, z) at wait and stand until end. Lower than your eyes, so whoever is caught still sees what is coming */
  brambles(x, z, r, wait, end, foe) {
    const q = 2 * PI, L = []; for (let i = 0; i < 12; i++) L.push([i * q / 12 + rnd(-.1, .1), (i & 1 ? -1 : 1) * rnd(.62, .82), r + rnd(-.10, .12), r + rnd(-.10, .12), rnd(.95, 1.32), rnd(.082, .112), 0, rnd(0, .08)]); for (let i = 0; i < 9; i++) L.push([i * q / 9 + rnd(-.15, .15), (i & 1 ? 1 : -1) * rnd(.85, 1.05), r + rnd(-.24, -.04), r + rnd(.04, .24), rnd(.5, .8), rnd(.066, .088), 0, rnd(0, .06)]); for (let i = 0; i < 13; i++) L.push([i * q / 13 + rnd(-.1, .1), rnd(-.12, .12), r + .02, r + rnd(.35, .62), rnd(.8, 1.25), rnd(.12, .16), 2, rnd(0, .05)]);
    const V = this.grow(x, z, L); this.start(t => { if (t > end + .55) return false; const down = 1 - sm(t, end, end + .5); for (const v of V) this.vine(x, z, v, sm(t, wait - .22 + v.late, wait + v.late * .6) * down, foe); return true; });
  }
  /** Rootwalk: roots creep towards him and climb, and in the place where he wants to go they come out of the ground, so everybody who can see it knows. When he is there, or it is broken off, they let go. sec: how long it takes */
  rootwalk(sim, id, tx, tz, sec, [nA, nB] = [9, 9]) {
    const b = this.board, u0 = sim.byId(id); if (!u0) return; const x = u0.x, z = u0.y, own = u0.player && b.fp && this.inside, ring = (n, h0, h1, r0, r1) => Array.from({ length: n }, (_, i) => [i * 2 * PI / n + rnd(-.2, .2), rnd(1.5, 2.4), r0 * rnd(.85, 1.15), r1 * rnd(.9, 1.15), rnd(h0, h1), rnd(.075, .115), 1, rnd(0, .18)]), A = this.grow(x, z, own ? ring(nA, .55, .95, 2, .62) : ring(nA, 1.5, 2.3, 1.9, .5)), B = this.grow(tx, tz, u0.player ? ring(nB, .7, 1.1, 2, .75) : ring(nB, 1.5, 2.3, 1.9, .5)), spot = { team: u0.team, isBuilding: false, invis: 0, x: tx, y: tz };
    let off = -1, k = 0, there = false, sa = 0, sb = 0, last = 0; const leaf = Array.from({ length: 12 }, () => [rnd(0, 6.28), rnd(.8, 1.3), rnd(0, 1), rnd(0, 1)]); this.start(t => {
      const u = sim.byId(id), on = off < 0 && u && u.alive && u.chanTo && Math.hypot(u.chanTo.x - tx, u.chanTo.y - tz) < .01, dt = t - last; last = t; if (on) k = clamp(1 - (u.chan - b.alpha * TICK) / sec, 0, 1); else if (off < 0) { off = t; there = !!u && u.alive && Math.hypot(u.x - tx, u.y - tz) < 2; if (there) this.shed(20, tx, b.hAt(tx, tz) + .5, tz, 4.5, 3, 2.2, 0, .55); }
      const q = off < 0 ? 0 : (t - off) / .8; if (q >= 1) return false; const me = sim.me, all = !sim.player || !u; sa = clamp(sa + (all || u0.team === me || sim.seen({ ...spot, x, y: z }, me) ? dt : -dt) * 5, 0, 1); sb = clamp(sb + (all || sim.seen(spot, me) ? dt : -dt) * 5, 0, 1); const let_ = 1 - sm(q, 0, 1), open = there ? 1.3 * sm(q, 0, .7) : 0;
      for (const v of A) this.vine(x, z, v, sm(k, v.late, .8 + v.late) * let_ * sa, 0); for (const v of B) { v.r1 += (v.r1 < 2.2 ? open * dt * 1.6 : 0); this.vine(tx, tz, v, sm(k, v.late, .8 + v.late) * let_ * sb, 0); } if (off >= 0) return true;
      const c = u0.team === me || all ? [.80, .70, .36] : [1, .26, .18]; if (sa > .5) b.decal(x, b.hAt(x, z), z, 1.9, [c[0], c[1], c[2], .55], 1, 0, .07); if (sb > .5) { b.decal(tx, b.hAt(tx, tz), tz, 2, [c[0], c[1], c[2], .9], 1, 0, .08); b.decal(tx, b.hAt(tx, tz), tz, .3 + 1.7 * k, [c[0], c[1], c[2], .5], 1, 0, .07); }
      for (const l of leaf) for (const [X, Z, s, low] of [[x, z, sa, own], [tx, tz, sb, false]]) { const f = (t * .42 + l[2]) % 1, a = l[0] + t * 1.9, R = l[1] * (own ? 1.15 : 1), z_ = Math.sin(f * PI) * s * sm(k, 0, .2); if (z_ > .05) this.put(this.leaves, X + Math.cos(a) * R, b.hAt(X, Z) + .1 + f * (low ? .9 : 1.9), Z + Math.sin(a) * R, t + 1, 0, 0, 0, 1e4, l[3], (b.fp ? .22 : .42) * z_, l[2] * .4, 0); } return true;
    });
  }
  /** one of his trees comes out of the ground: a handful of roots and leaves */
  sprout(x, z) { const b = this.board, V = this.grow(x, z, Array.from({ length: 6 }, (_, i) => [i * PI / 3 + rnd(-.3, .3), rnd(-.9, -.4), .25, rnd(.9, 1.3), rnd(.18, .4), rnd(.06, .09), 1, rnd(0, .1)])); this.shed(9, x, b.hAt(x, z) + .5, z, 2.6, 3, 1.9, 0, .35); this.start(t => { if (t > .95) return false; for (const v of V) this.vine(x, z, v, sm(t, v.late, .25 + v.late) * (1 - sm(t, .45, .9))); return true; }); }
  /** The white stags, between two ticks of the rules: one great leap from each enemy to the next, with leaves and light behind it. When it has struck for the last time it runs on a little and comes apart */
  hunt(dt, sim, inside) {
    const b = this.board, al = b.alpha, u = sim.player, all = !u, big = b.fp ? 1.7 : 2.4, live = new Set(), E = b.eye, lit = b.fp ? 1 : .22;
    const show = (s, x, y, z, slope, gone) => {
      const vis = 1 - gone; if (this.stag) this.put(this.herd, x, y, z, big, Math.sin(s.yaw), slope, Math.cos(s.yaw), s.gone ? -gone : gone, s.ph, 1, s.n, s.leaps); const l = s.way[s.way.length - 1]; if (!s.still && (!l || Math.hypot(x - l.x, y - l.y, z - l.z) > .8)) { s.way.push({ x, y, z, t: 0, v: vis }); if (s.way.length > 26) s.way.shift(); }
      if (vis > .1) { if (!b.fp) b.glow(x, y + .3, z, big * 2.1, [1, .92, .68, .30 * lit * vis]); s.leaf += dt; if (s.leaf > .05) { s.leaf = 0; this.shed(b.fp ? 2 : 1, x, y - .3, z, 1.5, 1.2, 1.9, .05, .65, .6); } }
    }, tail = s => { if (b.fp) { s.way.length = 0; return; } for (const p of s.way) { p.t += dt; const q = 1 - p.t / .6; if (q > 0) b.glow(p.x, p.y - p.t * .7, p.z, big * (.22 + .62 * q), [1, .90, .64, .34 * lit * q * p.v]); } };
    for (const g of sim.stags) {
      live.add(g.id); let s = this.run.get(g.id); if (!s) this.run.set(g.id, s = { n: rnd(0, 9), age: 0, leaf: 0, ph: 0, leaps: 0, way: [], from: null, to: null, last: null, see: all || g.team === sim.me ? 1 : 0 }); s.age += dt;
      if (g.k > 0) s.last = { fx: g.fx, fy: g.fy, t: g.t, far: g.far, k: g.k }; const L = s.last || { fx: g.fx, fy: g.fy, t: g.t, far: g.far, k: 0 }, k = g.k > 0 ? mix(g.pk, g.k, al) : s.last ? mix(L.k, 1, al) : 0;          // in the tick in which it strikes, it is still ending the leap before
      const dx = L.t.x - L.fx, dz = L.t.y - L.fy, d = Math.hypot(dx, dz) || 1, X = dx / d, Z = dz / d; if (!s.to || s.t !== L.t) {          // it takes shape in front of you, strikes you from in front of you and runs past beside you: never out of your own eyes, nor through them
        if (!s.to) { let fx = X * 2, fz = Z * 2; if (inside) { const ax = L.fx + fx - E.x, az = L.fy + fz - E.z, r = g.src === u ? 0 : Math.hypot(L.fx - E.x, L.fy - E.z); if (Math.hypot(ax, az) < 5.4) { const p = r > .3 ? (L.fx - E.x) / r : X, q = r > .3 ? (L.fy - E.z) / r : Z; fx = E.x + p * 5.4 - L.fx; fz = E.z + q * 5.4 - L.fy; } } s.to = [fx, fz]; }
        s.from = s.to; s.to = inside && L.t === u ? [-X * 4.2, -Z * 4.2] : [0, 0]; s.t = L.t; const lx = L.t.x + s.to[0] - L.fx - s.from[0], lz = L.t.y + s.to[1] - L.fy - s.from[1], l = Math.hypot(lx, lz) || 1, rx = L.fx + s.from[0] - E.x, rz = L.fy + s.from[1] - E.z; s.past = inside && L.t !== u && rx * lx + rz * lz < 0 ? [lx / l, lz / l, rx * lz - rz * lx < 0 ? -1 : 1] : null;
      }
      let x = mix(g.px, g.x, al) + mix(s.from[0], s.to[0], k), z = mix(g.py, g.y, al) + mix(s.from[1], s.to[1], k); if (s.past) { const [p, q, w] = s.past, rx = x - E.x, rz = z - E.z, a = rx * p + rz * q, h = Math.abs(rx * q - rz * p), o = Math.max(0, 3.8 - h) * w * Math.exp(-a * a / 32) * sm(Math.hypot(x - L.fx - s.from[0], z - L.fy - s.from[1]), 0, 3.5); x += q * o; z -= p * o; } const y0 = b.hAt(L.fx, L.fy), y1 = b.hAt(L.t.x, L.t.y), H = Math.min(5.5, 1 + L.far * .09), yaw = Math.atan2(X, Z); s.yaw = s.yaw === undefined ? yaw : s.yaw + Math.atan2(Math.sin(yaw - s.yaw), Math.cos(yaw - s.yaw)) * (1 - Math.exp(-dt * 18)); s.ph += (k - s.ph) * (1 - Math.exp(-dt * 24));
      const y = Math.max(mix(y0, y1, k), b.hAt(x, z)) + big + H * 4 * k * (1 - k), seen = all || g.team === sim.me || sim.seen({ team: g.team, isBuilding: false, invis: 0, x: g.x, y: g.y }, sim.me); const up = g.wait > 0 ? sm(GROVE.rear - g.wait + al * TICK, GROVE.rear * .5, GROVE.rear) : 1; s.see = clamp(s.see + (seen ? dt : -dt) * 6, 0, 1); s.leaps += (up - s.leaps) * (g.wait > 0 ? 1 : 1 - Math.exp(-dt * 20)); s.slope = g.wait > 0 ? up * .62 : (s.slope || 0) + (clamp((H * 4 * (1 - 2 * k) + y1 - y0) / Math.max(5, d) * .8, -.7, .8) - (s.slope || 0)) * (1 - Math.exp(-dt * 22)); s.still = g.wait > 0; s.lift = g.wait > 0 ? up * .33 * big : (s.lift || 0) * Math.exp(-dt * 7); s.at = [x, y + s.lift, z]; tail(s); if (s.see > .02) show(s, ...s.at, s.slope, 1 - sm(s.age, 0, .5) * s.see);
    }
    for (const [id, s] of this.run) if (!live.has(id)) {
      s.gone = (s.gone || 0) + dt; const q = s.gone / 1; if (q >= 1 || !s.at) { this.run.delete(id); continue; } const v = 26 * (1 - q) * (1 - q) + 4; s.at[0] += Math.sin(s.yaw) * v * dt; s.at[2] += Math.cos(s.yaw) * v * dt; s.at[1] += (2.6 - 1.2 * q) * dt; s.slope += (.25 - s.slope) * (1 - Math.exp(-dt * 7)); s.ph += (.3 - s.ph) * (1 - Math.exp(-dt * 9)); tail(s); if (s.see > .02) show(s, ...s.at, s.slope, Math.max(sm(q, 0, .85), 1 - s.see));
    }
  }
  // ---------------------------------------------------------------- once a frame, after the board has placed everybody
  frame(dt, sim, fp, inside) {
    this.near.value = +fp; const b = this.board, al = b.alpha; for (const p of [this.streams, this.waves, this.fires]) p.n = 0; for (const c of this.crowds) c.n = 0; this.inside = inside; for (const l of this.logs) l.visible = false;
    const on = this.on; if (on.length) { let k = 0; const more = this.on = this.more || []; this.more = null; for (const e of on) { const r = e.f(e.t); e.t += dt; if (r) on[k++] = e; } for (const e of more) on[k++] = e; on.length = k; more.length = 0; this.more = more; this.on = on; }          // one of them may have started another
    for (const q of sim.projs) if ((q.vis === 27 || q.vis === 28) && !b.looks.shots[q.vis]) {
      const x = q.px + (q.x - q.px) * al, z = q.py + (q.y - q.py) * al; q.age = (q.age || 0) + dt; if (q.vis === 27) { this.crest(x, b.hAt(x, z), z, q.dx, q.dy, q.r * 1.05, sm(q.age, 0, .18) * sm(q.left, 0, 2.5)); if (Math.random() < .8) { const k = rnd(-1, 1); b.spark(x - q.dy * k * q.r, b.hAt(x, z) + rnd(.3, 1.5), z + q.dx * k * q.r, q.dx * 5, rnd(1.5, 4), q.dy * 5, rnd(.35, .7), rnd(.18, .4), [1.6, .62, .16], 1); } }
      else { this.hand(q.src, v1); v2.set(x, b.hAt(x, z) + 1.5, z); this.stream(v1, v2, 1, .06, .16, 1); b.glow(x, v2.y, z, .75, [.3, .85, 1.15, .6]); if (Math.random() < .7) b.spark(x, v2.y, z, rnd(-1, 1), rnd(0, 1.5), rnd(-1, 1), .4, .3, [.45, 1, 1.25], 8); }
    }
    if (sim.stags.length || this.run.size) this.hunt(dt, sim, inside); this.things.frame(dt, sim, inside);
    for (const h of sim.heroes) {
      if (!h.alive) continue; const p = b.pos.get(h.id), own = h.player && inside; if (!p) continue;
      if (h.graceT > 0 && !this.things.holds(h.id)) { h.graceA = Math.min(1, (h.graceA || 0) + dt * 3); const v = h.graceA * Math.min(1, h.graceT * 2.5); this.writing(p.x, p.y + (own ? 1.22 : 1.35), p.z, own ? 1.3 : 1.05, own ? .28 : .36, b.t * (own ? .35 : .7), v * (own ? .7 : 1), 1); this.writing(p.x, p.y + .5, p.z, own ? 1.5 : 1.25, .30, -b.t * .55 + 2, v * .8, 1); } else h.graceA = 0;
    }
    for (const p of [this.streams, this.waves, this.fires]) p.all.forEach((m, i) => { m.visible = i < p.n || this.warm > 0; if (i >= p.n) m.material.uniforms.k.value.x = 0; }); if (this.warm > 0 && !this.fires.n) { const l = this.logs[0]; l.matrix.makeScale(0, 0, 0); l.matrixWorldNeedsUpdate = true; l.visible = true; }          // in a match's first frames everything is drawn once, unseen, so that the first spell finds its shader ready and does not halt the picture
    for (const c of this.crowds) { if (!c.n && this.warm > 0) { c.b.array.fill(0); c.b.array[c.w - 3] = 1e-4; c.n = 1; } c.g.instanceCount = c.n; c.m.visible = c.n > 0; if (c.n) { c.b.clearUpdateRanges(); c.b.addUpdateRange(0, c.n * c.w); c.b.needsUpdate = true; } } if (this.warm > 0) this.warm--;
  }
}
