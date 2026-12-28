// Rowan's wood: thorns, roots and leaves. Shapes and shaders only, spells.js says when and where.
// A vine is one tube that knows its whole way beforehand, so it can grow along it and shrink back. It is solid wood, lit like everything else that stands there: nothing here shines into your eyes.
import { THREE } from './gfx.js';
const PI = Math.PI;
/** A tube along z (0 to 1) with thorns on it. x: the angle round its middle. y: how far from its middle, counted in its own thickness */
export function vineShape(sides = 6, steps = 24, thorns = 12) {
  const P = [], I = [], n = sides + 1; for (let i = 0; i <= steps; i++) for (let j = 0; j <= sides; j++) { P.push(j / sides * 2 * PI, 1, i / steps); if (i < steps && j < sides) { const a = i * n + j; I.push(a, a + n, a + 1, a + 1, a + n, a + n + 1); } }
  for (let k = 0; k < thorns; k++) { const t = .07 + .86 * k / (thorns - 1), a = k * 2.4, o = P.length / 3; for (let j = 0; j < 3; j++) P.push(a + Math.cos(j * 2.0944) * .62, .8, t + Math.sin(j * 2.0944) * .012); P.push(a, 3.7, t + .022); I.push(o, o + 1, o + 3, o + 1, o + 2, o + 3, o + 2, o, o + 3); }
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); return g;
}
/** what is solid stands in the same light and the same haze as the field round it. c: its own colour as it should look on the screen */
const lamp = sun => /* glsl */`
uniform sampler2D lightMap; uniform float worldR; const vec3 KEY = vec3(-.601, .621, .501);
vec4 stand(vec3 c, vec3 N, vec3 w, float shine){
  float d = distance(w, cameraPosition), up = N.y * .5 + .5, li = near > .5 ? .55 + .45 * texture2D(lightMap, w.xz / (1.4 * worldR) + .5).r : 1.; vec3 o = c * (mix(vec3(.42,.38,.44), vec3(.60,.64,.72), up) + vec3(.62,.54,.42) * max(dot(N, KEY), 0.)) * li${sun} + c * shine;
  if (near > .5) o = mix(o, mix(vec3(.58,.64,.60), vec3(.50,.43,.58), smoothstep(-7., 7., (w.x - w.z) * .7071)), 1. - exp(-pow(d * .021, 1.35))); return vec4(pow(max(o, 0.), vec3(2.2)), 1.); }
`;
/** The skeleton mage's stone (hands.js, bones.js, bones_tide.js, nobody else): it looks for its light on the map as if the field were still 105 m wide, as it always did, because nothing about him changes. As it should be: lamp('') */
export const STAND = lamp('').replace('(1.4 * worldR)', '105.');
/** The stones, thorns and leaves of the powers. On the sunny side of the river the sun on whatever of them is dark is warmer and stronger, as it is on the ground there: else they would be black holes in a bright view */
export const SUNNY = lamp(' * (1. + near * vec3(.32, .28, .15) * (1. - smoothstep(.25, .62, dot(c, vec3(.3333)))) * smoothstep(7., -7., (w.x - w.z) * .7071) * smoothstep(.55, 1., li))');
export const VINE = [/* glsl */`attribute vec4 iA, iB, iC; varying vec3 vN; varying vec3 vW; varying vec3 vT; flat varying vec2 vK;
// iA: the middle of the ring (x, z), and how high the ground lies where the vine begins and where it ends. iB: where on the ring it begins, how far round it goes, and how far from the middle it begins and ends
// iC: how high it rises, how thick it is, how far it has grown, and what it is: 0 a thorny arch, 1 a root that creeps in and climbs, 2 a bare spike (10 more: an enemy's), with a number of its own behind the point
float kind(){ return mod(floor(iC.w), 10.); }
vec3 way(float t){
  float n = fract(iC.w) * 40., k = kind(), s = sin(3.1416 * clamp(t, 0., 1.)), a = iB.x + iB.y * t, R, y;
  if (k < .5) { R = mix(iB.z, iB.w, t) + .10 * s * sin(t * 8. + n); a += .07 * s * sin(t * 10. + n * 1.7); y = iC.x * pow(s, .75) * (1. + .10 * sin(t * 12. + n * .7)) - .14 * (1. - s); }
  else if (k < 1.5) { float q = smoothstep(.30, 1., t); R = mix(iB.z, iB.w, smoothstep(0., .55, t)) * (1. + .10 * sin(t * 13. + n) * (1. - t * .6)); a += .16 * sin(t * 9. + n * 1.3); y = iC.x * q * (.35 + .65 * q) + .09 * abs(sin(t * 9. + n)) * (1. - q) - .14 * (1. - smoothstep(0., .12, t)); }
  else { R = mix(iB.z, iB.w, t * t); y = iC.x * t - .14 * (1. - t); }
  return vec3(iA.x + cos(a) * R, mix(iA.z, iA.w, t) + y, iA.y + sin(a) * R); }
void main(){
  float t = position.z, k = kind(), grown = clamp((iC.z * 1.15 - t) / .15, 0., 1.), thin = k < .5 ? .5 + .5 * sqrt(max(sin(3.1416 * t), 0.)) : k < 1.5 ? 1. - .84 * t : pow(max(1. - t, 0.), .75); bool tube = abs(position.y - 1.) < .01; float r = !tube && k > .5 ? 0. : position.y;
  vec3 c = way(t), d = normalize(way(t + .012) - way(t - .012)), sx = normalize(cross(d, vec3(.013, 1., .021))), sy = cross(sx, d), n = sx * cos(position.x) + sy * sin(position.x); vec4 w = modelMatrix * vec4(c + n * r * iC.y * thin * grown, 1.);
  vN = mat3(modelMatrix) * n; vW = w.xyz; vT = vec3(position.x, t, tube ? 0. : .25 + (position.y - .8) * .26); vK = vec2(step(9.5, iC.w), fract(iC.w)); gl_Position = projectionMatrix * viewMatrix * w; }`, SUNNY + /* glsl */`varying vec3 vN; varying vec3 vW; varying vec3 vT; flat varying vec2 vK;
void main(){
  if (clip.w > 0. && distance(vW.xz, clip.xz) > clip.w) discard; if (near > .5 && distance(vW, cameraPosition) < .16) discard;
  vec3 N = normalize(vN); if (!gl_FrontFacing) N = -N; float n = texture2D(map, vec2(vT.x * .1592, vT.y * 1.9 + vK.y * 7.)).r, m = texture2D(map, vec2(vT.x * .3183, vT.y * 6. + vK.y * 3.)).r, thorn = step(.01, vT.z);
  vec3 c = mix(vec3(.23,.15,.10), vec3(.56,.40,.25), smoothstep(.25, .75, n * .55 + m * .45)); c = mix(c, mix(vec3(.24,.34,.12), vec3(.42,.52,.18), m), smoothstep(.56, .80, (N.y * .5 + .5) * .55 + n * .45) * .85); c = mix(c, mix(mix(vec3(.50,.24,.12), vec3(.46,.10,.12), vK.x), mix(vec3(1.,.88,.62), vec3(1.,.50,.40), vK.x), smoothstep(.25, 1., vT.z)), thorn);
  float vein = smoothstep(.030, .006, abs(n - .46)) * (1. - thorn) * smoothstep(9., 3.5, near > .5 ? distance(vW, cameraPosition) : 0.); c = mix(c, mix(vec3(1.,.62,.20), vec3(1.,.30,.20), vK.x), vein * .8); gl_FragColor = stand(c, N, vW, vein * .55);
#include <colorspace_fragment>
}`];
/** The white stag out of tools/art/stag.py. Beside each point: how far it goes with a front leg (over 0) or a hind leg (under 0), how far with what is below the knee, and what it is (0 body, .5 antler, 1 a leaf on it) */
export function stagShape(buf) {
  const [n, m, s] = new Uint32Array(buf, 0, 3), g = new THREE.InstancedBufferGeometry(), b = new THREE.InterleavedBuffer(new Int16Array(buf, 16, n * 10), 10), at = (k, c, i) => g.setAttribute(k, new THREE.InterleavedBufferAttribute(b, c, i, true)); at('position', 3, 0); at('normal', 3, 3); at('aL', 3, 6); g.setIndex(new THREE.BufferAttribute(new Uint16Array(buf, 16 + n * 20, m), 1)); g.userData.S = s / 1000; return g;
}
export const STAG = [/* glsl */`attribute vec4 iA, iB, iC; attribute vec3 aL; uniform float S; varying vec3 vN; varying vec3 vW; varying vec3 vO; varying float vG; flat varying vec2 vK;
// iA: the middle of its body, and how big it is. iB: which way it leaps, and how much of it has come apart (under 0: it is on its way out, from its tail to its antlers). iC: how far this leap has got, whether it is there at all, a number of its own, and how much it leaps (0: it stands)
void turn(inout vec3 p, inout vec3 n, vec2 at, float a){ float s = sin(a), c = cos(a); vec2 q = p.zy - at; p.zy = at + vec2(q.x * c - q.y * s, q.x * s + q.y * c); n.zy = vec2(n.z * c - n.y * s, n.z * s + n.y * c); }
float keys(float a, float b, float c, float k){ return mix(mix(a, b, smoothstep(0., .5, k)), c, smoothstep(.45, 1., k)); }
void main(){
  vec3 p = position * S, n = normal; vO = p; vG = aL.z; float side = sign(p.x + .0001), k = clamp(iC.x + side * .06, 0., 1.), w = abs(aL.x) * iC.w, j = aL.y * iC.w;
  if (aL.x > .001) { turn(p, n, vec2(.375, -.64), j * keys(-1.9, -.75, -.10, k)); turn(p, n, vec2(.40, -.02), w * keys(.95, 1.25, .55, k)); }          // in front: tucked under, thrown far ahead, then reaching for the ground
  if (aL.x < -.001) { turn(p, n, vec2(-.62, -.585), j * keys(-.35, -.15, .55, k)); turn(p, n, vec2(-.46, .02), w * keys(-.85, -1.05, .75, k)); }          // behind: pushing off, trailing, then drawn up under it
  p.y += .05 * iC.w * sin(k * 6.2832 + p.z * 1.6) * smoothstep(.2, 0., w); vec3 T = normalize(iB.xyz), R = normalize(cross(vec3(0., 1., 0.), T)), N = cross(T, R); vec4 q = modelMatrix * vec4(iA.xyz + (R * p.x + N * p.y + T * p.z) * iA.w, 1.);
  vW = q.xyz; vN = mat3(modelMatrix) * (R * n.x + N * n.y + T * n.z); vK = vec2(iB.w, iC.z); gl_Position = projectionMatrix * viewMatrix * q; }`, /* glsl */`varying vec3 vN; varying vec3 vW; varying vec3 vO; varying float vG; flat varying vec2 vK;
void main(){
  if (clip.w > 0. && distance(vW.xz, clip.xz) > clip.w) discard; float d = distance(vW, cameraPosition), gone = abs(vK.x), m = texture2D(map, vO.zy * vec2(.55, .55) + vO.x * .3 + vK.y).r * .62 + texture2D(map, vO.yz * 1.7 + vK.y * 3.).r * .38; m = smoothstep(.22, .78, m); float low = smoothstep(-.84, -1.04, vO.y); m = mix(.05 + .15 * m + .80 * clamp(vK.x < 0. ? (vO.z + .95) / 2.2 : (1.65 - vO.y) / 2.6, 0., 1.), .5 + .5 * m, low);
  if (near > .5) gone = max(gone, 1. - smoothstep(1.5, 3.6, d)); gone = max(gone, low * .92); if (m < gone * 1.02) discard;          // it comes apart where it is thin: its hooves are mist, and so is all of it before it could run into your eyes
  vec3 N = normalize(vN), E = normalize(cameraPosition - vW); if (vG > .75 && dot(N, E) < 0.) N = -N; float nv = abs(dot(N, E)), rim = pow(1. - nv, 2.2), up = N.y * .5 + .5;
  float fur = texture2D(map, vec2(vO.z * 1.9 + vO.y * 2.3, vO.y * 1.4 + vO.x * 9. - vO.z * .5)).r; vec3 c = mix(vec3(.36,.42,.44), vec3(.95,.92,.82), smoothstep(.08, .92, up + (fur - .5) * .34)); c *= 1. - .24 * smoothstep(.70, .80, texture2D(map, vec2((vO.z + vO.x * 1.4) * 2.3 + vK.y, vO.y * 7.)).r) * step(vG, .25); c *= 1. - .22 * smoothstep(.10, .0, abs(vO.x)) * smoothstep(-.18, -.42, vO.y); c += vec3(.10,.09,.04) * smoothstep(.45, .8, texture2D(map, vec2(vO.z * .8 - time * .5, vO.y * 1.1) + vK.y).r); float by = near > .5 ? smoothstep(6., 2., d) * step(vG, .25) : 0.; if (by > 0.) { vec2 h = vec2(vO.z * .9 - vO.y * .55 + vO.x * .3, vO.y * 5.3 + vO.x * 7.1 + vO.z * .7); float a = texture2D(map, h).r - .5, b = texture2D(map, h * 2.7 + .31).r - .5; c *= 1. + by * (.62 * a + .50 * b); }          // near your eyes it has hair: locks that lie along its body
  c = mix(c, vec3(1.,.95,.76), rim * mix(.75, .42, by));
  if (vG > .25) c = vG > .75 ? mix(vec3(.40,.54,.20), vec3(.80,.60,.24), fract(vO.x * 7. + vO.y * 5.)) * (.75 + .35 * up) : mix(vec3(.60,.50,.36), vec3(.97,.91,.76), up * .6 + rim * .4);
  else { float e = length(vec2(vO.z - 1.005, vO.y - .862)) * step(.045, abs(vO.x)); if (abs(vO.x) > .045) c = mix(c, vec3(.16,.12,.05), smoothstep(.026, .020, e)); if (abs(vO.x) > .045) c = mix(c, vec3(1.,.93,.55), smoothstep(.012, .008, length(vec2(vO.z - 1.010, vO.y - .870)))); c = mix(c, vec3(.36,.30,.24), smoothstep(1.262, 1.285, vO.z) * .85); }
  c = mix(c, vec3(1.,.95,.80), smoothstep(gone * 1.02 + .10, gone * 1.02, m) * step(.001, gone)); if (near > .5) c = mix(c, mix(vec3(.58,.64,.60), vec3(.50,.43,.58), smoothstep(-7., 7., (vW.x - vW.z) * .7071)), .7 * (1. - exp(-pow(d * .021, 1.35))));
  gl_FragColor = vec4(pow(max(c, 0.), vec3(2.2)), 1.);
#include <colorspace_fragment>
}`];
/** One leaf. It is thrown, slows down in the air, and sails to the ground turning over and over */
export const LEAF = [/* glsl */`uniform float pale; attribute vec4 iA, iB, iC; varying vec2 vT; varying vec3 vN; varying vec3 vW; flat varying float vH;
void main(){ // iA: where it was let go, and how long ago. iB: how fast it left, and how long it lasts. iC: a number of its own, how long it is, its colour (0 green, .5 gold, 1 red), and how fast it sinks
  float t = iA.w, s = iC.x, a = s * 6.2832 + t * (1.4 + 2.6 * fract(s * 7.3)), b = 1.1 * sin(t * 3.1 + s * 11.), z = iC.y * mix(.3, 1., pale) * smoothstep(0., .09, t) * (1. - smoothstep(.74, 1., t / iB.w)); vec3 p = iA.xyz + iB.xyz * (1. - exp(-2.6 * t)) / 2.6; p.y -= iC.w * (t - (1. - exp(-2. * t)) * .5);
  p.xz += .26 * min(1., t * .8) * vec2(sin(t * 2.3 + s * 9.), cos(t * 1.9 + s * 5.)); if (near > .5) z *= smoothstep(.55, 2., distance((modelMatrix * vec4(p, 1.)).xyz, cameraPosition)); /* right before your eyes it would be as large as a plate */ vec3 N = vec3(sin(b) * cos(a), cos(b), sin(b) * sin(a)), T = vec3(-sin(a), 0., cos(a)), B = cross(N, T); vT = uv * 2. - 1.; vec4 w = modelMatrix * vec4(p + (T * vT.x + B * vT.y) * z * .5, 1.);
  vN = mat3(modelMatrix) * N; vW = w.xyz; vH = iC.z; gl_Position = projectionMatrix * viewMatrix * w; }`, SUNNY + /* glsl */`varying vec2 vT; varying vec3 vN; varying vec3 vW; flat varying float vH;
void main(){
  float x = abs(vT.x), y = vT.y; if (x > .56 * pow(max(1. - y * y, 0.), .8) * (1. - .28 * y)) discard; if (clip.w > 0. && distance(vW.xz, clip.xz) > clip.w) discard; if (near > .5 && distance(vW, cameraPosition) < .45) discard;
  vec3 c = vH < .5 ? mix(vec3(.35,.50,.16), vec3(.78,.60,.22), vH * 2.) : mix(vec3(.78,.60,.22), vec3(.64,.23,.13), vH * 2. - 1.), N = normalize(vN); if (!gl_FrontFacing) N = -N; c *= 1. - .30 * smoothstep(.06, .02, x) - .16 * smoothstep(.10, .03, abs(fract(y * 3. + x * 2.2) - .5)); gl_FragColor = stand(c, N, vW, .22);
#include <colorspace_fragment>
}`];
