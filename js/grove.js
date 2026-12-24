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
const STAND = /* glsl */`
uniform sampler2D lightMap; const vec3 KEY = vec3(-.601, .621, .501);
vec4 stand(vec3 c, vec3 N, vec3 w, float shine){
  float d = distance(w, cameraPosition), up = N.y * .5 + .5, li = near > .5 ? .55 + .45 * texture2D(lightMap, w.xz / 105. + .5).r : 1.; vec3 o = c * (mix(vec3(.42,.38,.44), vec3(.60,.64,.72), up) + vec3(.62,.54,.42) * max(dot(N, KEY), 0.)) * li + c * shine;
  if (near > .5) o = mix(o, mix(vec3(.58,.64,.60), vec3(.50,.43,.58), smoothstep(-7., 7., (w.x - w.z) * .7071)), 1. - exp(-pow(d * .021, 1.35))); return vec4(pow(max(o, 0.), vec3(2.2)), 1.); }
`;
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
  vN = mat3(modelMatrix) * n; vW = w.xyz; vT = vec3(position.x, t, tube ? 0. : .25 + (position.y - .8) * .26); vK = vec2(step(9.5, iC.w), fract(iC.w)); gl_Position = projectionMatrix * viewMatrix * w; }`, STAND + /* glsl */`varying vec3 vN; varying vec3 vW; varying vec3 vT; flat varying vec2 vK;
void main(){
  if (clip.w > 0. && distance(vW.xz, clip.xz) > clip.w) discard; if (near > .5 && distance(vW, cameraPosition) < .16) discard;
  vec3 N = normalize(vN); if (!gl_FrontFacing) N = -N; float n = texture2D(map, vec2(vT.x * .1592, vT.y * 1.9 + vK.y * 7.)).r, m = texture2D(map, vec2(vT.x * .3183, vT.y * 6. + vK.y * 3.)).r, thorn = step(.01, vT.z);
  vec3 c = mix(vec3(.23,.15,.10), vec3(.56,.40,.25), smoothstep(.25, .75, n * .55 + m * .45)); c = mix(c, mix(vec3(.24,.34,.12), vec3(.42,.52,.18), m), smoothstep(.56, .80, (N.y * .5 + .5) * .55 + n * .45) * .85); c = mix(c, mix(mix(vec3(.50,.24,.12), vec3(.46,.10,.12), vK.x), mix(vec3(1.,.88,.62), vec3(1.,.50,.40), vK.x), smoothstep(.25, 1., vT.z)), thorn);
  float vein = smoothstep(.030, .006, abs(n - .46)) * (1. - thorn) * smoothstep(9., 3.5, near > .5 ? distance(vW, cameraPosition) : 0.); c = mix(c, mix(vec3(.62,1.,.26), vec3(1.,.36,.26), vK.x), vein * .8); gl_FragColor = stand(c, N, vW, vein * .6);
#include <colorspace_fragment>
}`];
/** One leaf. It is thrown, slows down in the air, and sails to the ground turning over and over */
export const LEAF = [/* glsl */`attribute vec4 iA, iB, iC; varying vec2 vT; varying vec3 vN; varying vec3 vW; flat varying float vH;
void main(){ // iA: where it was let go, and how long ago. iB: how fast it left, and how long it lasts. iC: a number of its own, how long it is, its colour (0 green, .5 gold, 1 red), and how fast it sinks
  float t = iA.w, s = iC.x, a = s * 6.2832 + t * (1.4 + 2.6 * fract(s * 7.3)), b = 1.1 * sin(t * 3.1 + s * 11.), z = iC.y * smoothstep(0., .09, t) * (1. - smoothstep(.74, 1., t / iB.w)); vec3 p = iA.xyz + iB.xyz * (1. - exp(-2.6 * t)) / 2.6; p.y -= iC.w * (t - (1. - exp(-2. * t)) * .5);
  p.xz += .26 * min(1., t * .8) * vec2(sin(t * 2.3 + s * 9.), cos(t * 1.9 + s * 5.)); vec3 N = vec3(sin(b) * cos(a), cos(b), sin(b) * sin(a)), T = vec3(-sin(a), 0., cos(a)), B = cross(N, T); vT = uv * 2. - 1.; vec4 w = modelMatrix * vec4(p + (T * vT.x + B * vT.y) * z * .5, 1.);
  vN = mat3(modelMatrix) * N; vW = w.xyz; vH = iC.z; gl_Position = projectionMatrix * viewMatrix * w; }`, STAND + /* glsl */`varying vec2 vT; varying vec3 vN; varying vec3 vW; flat varying float vH;
void main(){
  float x = abs(vT.x), y = vT.y; if (x > .56 * pow(max(1. - y * y, 0.), .8) * (1. - .28 * y)) discard; if (clip.w > 0. && distance(vW.xz, clip.xz) > clip.w) discard; if (near > .5 && distance(vW, cameraPosition) < .45) discard;
  vec3 c = vH < .5 ? mix(vec3(.42,.72,.16), vec3(.98,.80,.22), vH * 2.) : mix(vec3(.98,.80,.22), vec3(.86,.22,.14), vH * 2. - 1.), N = normalize(vN); if (!gl_FrontFacing) N = -N; c *= 1. - .30 * smoothstep(.06, .02, x) - .16 * smoothstep(.10, .03, abs(fract(y * 3. + x * 2.2) - .5)); gl_FragColor = stand(c, N, vW, .22);
#include <colorspace_fragment>
}`];
