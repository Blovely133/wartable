// What every ordinary attack is made of: a thing that flies with a tail of real stuff behind it, a blow one sees land, a blade that goes round, and what lies ready in the hand. A hero's own file only says what theirs is made of:
//   shot: { 2: (q, x, y, z, dt) => L.missile(q, x, y, z, dt, ARROW) }     the thing in the air, by the number of its look (sim.js)
//   struck: s => L.land(s, HIT)                                            it has struck somebody or something; graze: the same for whoever a blade only grazed
//   cleave: s => L.round(s, SWING)                                         a blade goes round
//   stick: s => L.stay(s, ARROW)                                           it has hit a tree or the ground
//   frame() { L.next(ME, (u, g, p, d, own) => ...) }                       what comes next, in every picture
// Places are in paces, times in seconds on the board's clock, as in kit.js.
import { THREE, G, SOFT, CARD } from '../gfx.js';
import { U, W } from '../world.js';
import { K, SWATH } from '../data.js';
import { HEAD } from '../spells.js';
import { Crowd } from './kit.js';
import { More } from './more.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), rnd = (a, b) => a + Math.random() * (b - a), clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, sm = (v, a = 0, b = 1) => { v = clamp((v - a) / (b - a)); return v * v * (3 - 2 * v); }, mix = (a, b, k) => a + (b - a) * k, C = [0, 0, 0, 0], A = V(), B = V(), D = [0, 0, 1];
// ---------------------------------------------------------------- bands: fire, water, dust, wind, edges. They always turn their flat side to you, so a trail has a shape from everywhere but from right behind
/** what a band is made of. flame, wall and cloud stand on the ground or in the air instead of trailing, edge is a hard bright sliver, ink a dark and ragged one, cut the same on somebody who stands right before you. surf is heavy water that is thrown: a tongue, or a lump when it is no longer than wide, and the less there is of it, the more it comes apart into drops. bead is the same for what somebody holds: it may be close to their eyes. vane is a brush stroke of light, dark along both rims, in the colour c; twist is three of them wound round one another, the tail of something that flies */
/** how much of a view full of it counts, for each kind of band (the whole part of its number): see ease() */
const HEAVY = [.6, .7, 1, 0, .5, 1, 1, 0, 1, 1, 0, .5], FADE = HEAVY.map((_, k) => k > 9 ? [.45, 1.5] : k === 9 ? [.6, 1.6] : k > 3 ? [.7, 2] : [.25, .9]), FULL = 3.5, LOW = 1.5;
export const STUFF = { fire: 0, water: 1, dust: 2, wind: 3, flame: 4, flames: 4.3, wall: 5, cloud: 6, edge: 7, ink: 8, cut: 8.25, surf: 9, bead: 9.5, vane: 10, twist: 11 };
/** ROWS: seven places along a band. HULL: how far from its middle it is ever seen there, for every kind (the whole part of its number), seven times three numbers: with as little as nothing of it, with half and with all. It is painted no wider than that. tests/looks.mjs says when a kind is missing */
export const ROWS = [0, .06, .2, .4, .6, .8, 1], HULL = new Float32Array([
  .36, .68, 1, .8, 1, 1, .88, 1, 1, .84, 1, 1, .88, 1, 1, .72, 1, 1, 0, .7, 1,
  .58, 1, 1, .92, 1, 1, .92, 1, 1, 1, 1, 1, 1, 1, 1, .96, 1, 1, .36, 1, 1,
  0, .2, .48, .44, .5, .48, .6, .6, .62, .72, .86, .78, .9, .9, .94, .9, .9, .98, .2, .72, .68,
  .26, .34, .54, .4, .48, .48, .5, .54, .54, .5, .58, .62, .56, .68, .68, .52, .68, .76, 0, .68, .76,
  .84, .88, .92, .82, .94, .98, .82, .94, .98, .72, .88, 1, .24, .68, .96, 0, 0, 1, 0, 0, .12,
  .08, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, .86, .9, 1, .46, .66, .62,
  0, .22, .34, .58, .58, .64, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, .24, .4, .52,
  0, 0, 0, .58, .82, 1, .62, .82, 1, .62, .7, .9, .44, .56, .68, .3, .46, .52, .22, .14, .14,
  0, 0, 0, .74, .9, 1, .72, .94, 1, .74, .9, 1, .64, .8, .92, .66, .7, .94, .4, .46, .38,
  0, .16, 1, .82, .96, 1, .82, .96, 1, .54, .86, 1, .54, .82, 1, .24, .64, 1, 0, .06, 1,
  .26, .34, .42, .18, .5, 1, .14, .7, 1, .12, .76, 1, .1, .74, 1, .18, .58, 1, .24, .32, .58,
  .24, .4, .46, .4, .48, .56, .66, .74, .86, .68, .76, .86, .6, .76, .84, .62, .74, .82, 0, .54, .98]);
const BAND = [/* glsl */`uniform vec3 hull[${HULL.length / 3}]; attribute vec4 iA, iB, iC, iD; varying float vE; varying vec2 vT; varying vec3 vW; varying float vA; flat varying vec4 vK; flat varying vec4 vC;
void main(){ // iA: where its head is, and half its width. iB: which way it trails, and how long. iC: what it is made of; how much of it there is; a number of its own. iD: another colour than it has by itself, and how much of that
  float s = length(modelMatrix[0].xyz); vec4 w = modelMatrix * vec4(iA.xyz + iB.xyz * (iC.x > 3.5 ? uv.x * iB.w : uv.x * (iB.w + iA.w) - iA.w), 1.); vec3 d = normalize(mat3(modelMatrix) * iB.xyz + 1e-5), e = normalize(cameraPosition - w.xyz), x = cross(d, e); vec3 z = hull[int(iC.x) * ${ROWS.length} + int(position.x + .5)]; float am = clamp(iC.y, 0., 1.); vE = uv.y * 2. - 1.; float side = vE * (am < .5 ? mix(z.x, z.y, am * 2.) : mix(z.y, z.z, am * 2. - 1.)); w.xyz += x / max(length(x), .02) * side * iA.w * s;
  vA = abs(dot(d, e)); vT = vec2(uv.x, side); vK = vec4(iC.xyz, iB.w / max(iA.w, .001)); vC = iD; vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`, /* glsl */`varying float vE; varying vec2 vT; varying vec3 vW; varying float vA; flat varying vec4 vK; flat varying vec4 vC; float tx(vec2 p){ return texture2D(map, p).r; }
/** The map inside of a branch, SLOPES as CARD.slopes in js/gfx.js has it. Whoever writes something new here: what stands in a branch reads with tl() and nothing else. Its place is x and y of the place where this kind goes on from (see slopes() below), so many times as wide, sx and sy, and moved about as you like */
#ifdef SLOPES
vec2 gX, gY; float tl(float x, float y, float sx, float sy){ vec2 s = vec2(sx, sy); return textureGrad(map, vec2(x, y), gX * s, gY * s).r; }
void slopes(vec2 x, vec2 y){ gX = vec2(x.x, y.x); gY = vec2(x.y, y.y); }
#else
#define tl(x, y, sx, sy) tx(vec2(x, y))
#define slopes(x, y)
#endif
/** lumps of dust, z: how fast they roll */
float lump(vec2 p, vec3 f, float q, vec3 z){ return tl(p.x * f.x + q, p.y * f.x * .9 - time * z.x, f.x, f.x * .9) * .50 + tl(p.x * f.y - q * 1.7, p.y * f.y - time * z.y, f.y, f.y) * .33 + tl(p.x * f.z + q * 2.3, p.y * f.z - time * z.z, f.z, f.z) * .17; }
/** how far beside strand i of a twist a point lies, in half widths of the strand, and z: how far in front it runs there */
float strand(float u, float v, float L, float q, float i, out float z){ float y = v * L, o = y * .78 - time * 15. + q + i * 2.3, n = tl(y * .05 + q + i * .37, u * .10 + i * .5, .10, .05) - .5; z = cos(o); return (u - sin(o) * (.62 - .09 * i) * mix(.55, 1., smoothstep(0., .30, v)) - n * .30 * v) / max(mix(.07, .34, abs(z)) * (1. - .27 * i) * pow(max(1. - v, 0.), .6) * mix(.5, 1., smoothstep(0., .12, v)), .012); }
void main(){
  float u = vT.y, v = vT.x, K = vK.x, L = vK.w, q = vK.z * 7., a, f, cover = .5, x = u, y = v * L, w = 0., b = 0., A, B; vec3 c; vec2 at = vec2(v * .7 + q, u * .10 - time * .2), dV = vec2(dFdx(v), dFdy(v)), dU = vec2(dFdx(u), dFdy(u));
#ifdef SLOPES
  vec2 od = mod(floor(gl_FragCoord.xy), 2.), by = (1. - 2. * od) * vec2(dFdx(od.x), dFdy(od.y));          // on which side the point lies with which the card itself would compare this one, 1 or -1: it always looks at four points together. Out here, like everything with dFdx: one of them inside of a branch, and all points go through all branches again
#endif
  // A: what each kind reads first of all, B: what it reads next, which may depend on it. From (x, y) on all the rest lies at even distances
  if (K < 1.5 || K > 2.5 && K < 3.5) { y = v * (L + 1.) - 1.; at = K < .5 ? vec2(u * .10 + q, y * .07 - time * .8) : vec2(u * .16 + q, y * .055 - time * .95); } else if (K < 2.5) { x = u / (.30 + .70 * v); at = vec2(x * .10 + q, y * .09 - time * .45); } else if (K < 4.5) { x = u / max(L, .05); at = vec2(x * .8 + q, .3); }
  else if (K < 6.5) { x = u / max(L, .05); y = v; at = vec2(x * .21 + q, y * .189 - time * .10); } else if (K > 9.8) at = vec2(y * .05 + q, u * .10); else if (K > 8.5) at = L < 2.6 ? vec2(u * .40 - q, (2. * v - 1.) * .40 - time * .30) : vec2(.13 + q, y * .055 - time * .32);
  A = tx(at);
  if (K < .5) { w = max(y, 0.) / max(L, .01); x = u + (A - .5) * 1.7 * w; at = vec2(x * .19 + q, y * .062 - time * .85); } else if (K < 1.5) at = vec2(u * .37 - q, y * .13 - time * 1.9); else if (K < 2.5) at = vec2(x * .24 - q * 1.7, y * .24 - time * .80);
  else if (K > 3.5 && K < 4.5) { float l = min(1.3 / max(L, .05), 1.); b = (.20 * u * u + (A - .5) * .20) * l * l; y = (v - b) / (1. - b); at = vec2(x * .22 + q, y * .15 - time * .30); } else if (K > 4.5 && K < 6.5) at = vec2(x * .50 - q * 1.7, y * .50 - time * .17);
  else if (K > 9.8) { float o = y * .78 - time * 15. + q; x = K > 10.5 ? (u - sin(o) * .62 * mix(.55, 1., smoothstep(0., .30, v)) - (A - .5) * .30 * v) / max(mix(.07, .34, abs(cos(o))) * pow(1. - v, .6) * mix(.5, 1., smoothstep(0., .12, v)), .012) : (u - (A - .5) * .5) / max(pow(sin(3.14159 * pow(v, .8)), .6), .012); at = vec2(y * .042 - time + q * 1.3, x * .16 * max(vC.w, 1.)); }
  else if (K > 8.5) { if (L < 2.6) { y = 2. * v - 1.; at = vec2(x * .95 + q * 1.7, y * .95 - time * .55); } else { x = u + (A - .5) * 1.3 * v; at = vec2(x * .22 - q, y * .085 - time * .42); } } else if (K > 6.5) at = vec2(v * 2.6 - q, u * .5);
  B = tx(at); if (K > 3.5 && K < 4.5) x += (B - .5) * .8 * y; slopes(vec2(dFdx(x), dFdy(x)), vec2(dFdx(y), dFdy(y)));
  if (vK.x < 1.5 || vK.x > 2.5 && vK.x < 3.5) {
    float n = A, m = B, r = abs(u + (n - .5) * 1.1 * v), head = smoothstep(0., .9 / (L + 1.), v);
    if (vK.x < .5) { // fire: it sways the more the further back it is, and comes apart there
      float k = B * .36 + tl(x * .43 - q * 1.3, y * .125 - time * 1.6, .43, .125) * .40 + tl(x * .95 + q * 2.1, y * .33 - time * 2.9, .95, .33) * .24; r = length(vec2(x, min(y, 0.)));
      f = (k - .5) * (1.6 + 2.2 * w) + .84 - r * r * (1.05 + .4 * w) - w * .55 - w * w * .75 - (1. - vK.y) * .75; a = smoothstep(0., .18, f) * .62 + .34 * smoothstep(.2, .7, f); c = ember(clamp(f * .95 + .02 - .16 * w, 0., 1.)); a *= smoothstep(-1., -.6, y) * smoothstep(1., .86, v); cover = .80; }
    else if (vK.x < 1.5) { f = 1. - r * (1.3 + 1.6 * v) + (m - .5) * (.6 + 2.8 * v) + (n - .5) * .8; a = smoothstep(.15, .50, f) * head * pow(1. - v, .6) * .80; c = mix(vec3(.05,.29,.30), vec3(.84,.93,.91), smoothstep(.42, .85, f)); cover = .8; }
    else { float w = y * .85 - time * 17. + q, g = .26 + .34 * v, k = 0.; for (float i = 0.; i < 3.; i++) { float s = sin(w + i * 2.0944) * g, z = cos(w + i * 2.0944); k += smoothstep(.17, .0, abs(u - s)) * (.55 + .45 * z); } a = min(k, 1.) * head * pow(1. - v, .7) * .80 * (.55 + .9 * n); c = vec3(.86,.95,.97); cover = .75; }
  } else if (vK.x < 2.5) { // dust that is pressed out of a gap: it widens as it goes
    vec3 F = vec3(.10, .24, .60), Z = vec3(.45, .80, 1.3); float k = A * .50 + B * .33 + tl(x * F.z + q * 2.3, y * F.z - time * Z.z, F.z, F.z) * .17, h; f = (k - .5) * 2.4 + .9 - x * x - v * v * v * 1.1; if (f <= 0.) discard; h = lump(vec2(x - .35, y + .25), F, q, Z); a = smoothstep(0., .60, f) * smoothstep(0., .14, v) * smoothstep(1., .72, v) * .92; c = mix(vec3(.50,.385,.26), vec3(.95,.85,.69), clamp(.45 + (k - h) * 2.4, 0., 1.)); cover = .95;
  } else if (vK.x < 4.5) { // flames, several side by side, eaten away towards their tips
    float e = tl(x * 2.3 + q * 2.1, y * .75 - time * 1.4, 2.3, .75); f = (tl(x * .46 + q, y * .13 - time * .36, .46, .13) * .34 + tl(x * 1.05 - q * 1.3, y * .27 - time * .74, 1.05, .27) * .42 + e * .24 - .5) * 3.2 + (1. - y) * .95 - y * y * 1.1 - .16 - u * u * u * u * 2.1 - (1. - vK.y) * .95;
    float low = vK.x > 4.2 ? .42 : mix(.22, .72, smoothstep(.24, .62, vA)); a = (smoothstep(0., .16, f) * .62 + .34 * smoothstep(.2, .7, f)) * smoothstep(-.01, low, y + low * (e - .5) * 1.5 - .16 * u * u * u * u) * smoothstep(1., .66, abs(u) + (e - .5) * .30);          // rounded at its foot and at its sides, and never cut off straight
    c = ember(clamp(f * .80 + .04 - .10 * y, 0., 1.)); cover = .85;
  } else if (vK.x < 6.5) { // a wall of dust, or a round cloud of it
    bool ball = vK.x > 5.5; vec3 F = vec3(.21, .50, 1.2), Z = vec3(.10, .17, .30); float k = A * .50 + B * .33 + tl(x * F.z + q * 2.3, y * F.z - time * Z.z, F.z, F.z) * .17, h; f = (k - .5) * 2.6 + (ball ? .95 - 1.5 * (u * u + (2. * v - 1.) * (2. * v - 1.)) : (1. - y * y * 1.35) * .85 - .12 - abs(u * u * u) * 1.3); if (f <= 0.) discard; h = lump(vec2(x - .10, y + .16), F, q, Z); a = smoothstep(0., .60, f) * (ball ? 1. : smoothstep(-.02, .16, v)) * .92; c = mix(vec3(.50,.385,.26), vec3(.95,.85,.69), clamp(.42 + (k - h) * 2.4 + .30 * y, 0., 1.)); cover = .95;
  } else if (vK.x > 9.8) { // strokes of light, as if painted with a dry brush: pale in the middle, darker further out and dark along the rim, so they show before the sky as well as before the wood. twist: three of them that wind round one another. The strength of its colour, where it is more than 1, says how many more hairs the brush has: for large ones
    bool tw = vK.x > 10.5; float m = max(vC.w, 1.); vec4 S = vec4(0.), F = vec4(0.); vec3 p = vC.w > 0. ? vC.rgb : vec3(.92,.74,.28), w; for (float i = 0.; i < (tw ? 3. : 1.); i++) {
      float z = tw ? cos(y * .78 - time * 15. + q) : 1., l = B;
      if (i > .5) { // the second and the third strand lie elsewhere: their slopes are taken by hand, from the points beside this one
        slopes(dU, dV * L); x = strand(u, v, L, q, i, z);
#ifdef SLOPES
        float e; vec2 h = vec2(strand(u + by.x * dU.x, v + by.x * dV.x, L, q, i, e), strand(u + by.y * dU.y, v + by.y * dV.y, L, q, i, e)) - x; slopes(h * by, dV * L);
#endif
        l = tl(y * .042 - time + q * 1.3 + i * .21, x * .16 * m + i * .4, .16 * m, .042); }
      l = l * .6 + tl(y * .11 - time * 1.7 + q + i * .33, x * .42 * m + i * .2, .42 * m, .11) * .4; float g = tl(y * .03 - time * 1.3 + q + i * .6, x * .95 * m + i * .3, .95 * m, .03) - .5, d = abs(x) + max(.52 - l, -.10) * (tw ? 1.3 + 2. * v : 1.5) + (1. - vK.y) * 1.2 + (tw ? smoothstep(.45, 1., v) * .35 : 0.) + max(-.06 - g, 0.) * (m - 1.) * 3., h = 1. - d, k = (1. - smoothstep(.74, .98, d)) * .95;
      w = mix(p * .08 + vec3(.012,.011,.007), p * (tw ? vec3(.56,.69,.52) : vec3(.60,.60,.44)) * (.62 + .55 * l), smoothstep(.02, .40, h)); w = mix(w, p * (1.02 + .45 * g), smoothstep(.34, .78, h + g * .35)); w = mix(w, mix(p, vec3(1.,.97,.82), .70), smoothstep(.80, 1.02, h + g * .5) * smoothstep(-.1, .6, z)) * mix(.42, 1., smoothstep(-.6, .2, z));
      if (z < 0.) S = mix(S, vec4(w, 1.), k); else F = mix(F, vec4(w, 1.), k); }
    S = S * (1. - F.a) + F; a = S.a; c = S.rgb / max(a, .001); if (tw) a *= smoothstep(0., .05, v); cover = .95;
  } else if (vK.x > 8.5) { // heavy water: dark blue, light and see-through where it is thin, foam only in torn patches on the side it goes to
    float e = 1. - vK.y, h, m = B - .5, g, t, s, lead;
    if (L < 2.6) { vec2 p = vec2(x, y); float r = length(p), k = atan(p.x, p.y) / 6.28319; m = A - .5; g = B - .5; h = textureLod(map, vec2(k + q, .31 + q), 0.).r; t = textureLod(map, vec2(k * 3. + q * 1.3, r * .10 - time * .16 + q), 0.).r - .5;
      f = 1. - r / max(.24 + .95 * h + .30 * t, .12) + (g * .45 + t * 1.0) * r - e * (.85 + 1.5 * m + .9 * (g + .5) * r); s = mix(m + g * .5, t, smoothstep(.25, .7, r)); lead = v; }
    else { t = tl(.71 - q, y * .10 - time * .38, 0., .10) - .5; g = tl(x * .62 + q * 1.7, y * .21 - time * .75, .62, .21) - .5; w = (.50 + .95 * t) * (1. - .55 * v) + .28 * (1. - v); float k = smoothstep(0., .9 / L, v) * smoothstep(1., .80, v);
      f = (w * k - abs(x)) * 1.9 + .10 + (g * 1.1 + m * .7) * (.35 + 1.15 * v) - v * v * .30 - (1. - k) * .55 - e * (.95 + 1.8 * g + 1.2 * m); s = m * 1.1 + g * .2; lead = 1. - v; }          // a tongue swells, gets thin and breaks: its outline is never two straight lines
    a = smoothstep(0., .13, f); float deep = smoothstep(0., .60, f), str = s * .8 + g * .3; c = mix(vec3(.030,.098,.130), vec3(.062,.205,.255), smoothstep(-.16, .18, str)); c = mix(c, vec3(.15,.41,.49), clamp((1. - deep) * .72 + smoothstep(.08, .26, str) * .55, 0., 1.));
    c = mix(c, mix(vec3(.42,.60,.67), vec3(.84,.92,.95), smoothstep(-.02, .16, g + s * .4)), clamp((smoothstep(.62, .12, f + g * .8) * smoothstep(-.03, .07, g + m * .45) * 1.2 + smoothstep(.17, .27, s) * .8) * (.30 + .70 * lead), 0., 1.) * .95); a *= mix(.70, 1., deep); cover = .92;
  } else { // a sliver with hard sides that runs out into a point. ink: ragged, and it drips apart
    bool ink = vK.x > 7.5; float n = A - .5, m = B - .5; w = smoothstep(0., .16, v) * pow(1. - v, .85); f = 1. - abs(u + n * (ink ? .9 : .30) * v) / max(w, .015) + m * (ink ? 1.6 : .7) * (.3 + v) - (1. - vK.y) * .5; a = smoothstep(0., ink ? .20 : .14, f) * .96; c = ink ? mix(vec3(.05,.045,.07), vec3(.20,.18,.26), smoothstep(.3, 1.1, f)) : mix(vec3(.62), vec3(1.), smoothstep(.15, .75, f)); cover = ink ? .95 : .85; }
  if (vC.w > 0. && vK.x < 9.8) { float l = dot(c, vec3(.30,.55,.15)); c = mix(c, mix(vC.rgb * .38, mix(vC.rgb, vec3(1.), vC.w > 1. ? 0. : .55 * l), smoothstep(.10, .85, l)), min(vC.w, 1.)); }          // the same stuff in another colour, from its shadow to its light
  a *= smoothstep(1., .75, abs(vE)) * (vK.x < .5 || vK.x > 3.5 && vK.x < 4.5 || vK.x > 8.5 ? smoothstep(0., .22, vK.y) : vK.y) * (vK.x > 3.5 ? (vK.x > 9.8 ? fair(vW, .45, 1.5) : vK.x > 9.2 ? fair(vW, .28, .6) : vK.x > 8.1 && vK.x < 8.4 ? fair(vW, .35, 1.05) : fair(vW, .7, 2.)) * smoothstep(1., .93, vA) : fair(vW, .25, .9) * smoothstep(.96, .80, vA)); if (a < .004) discard; gl_FragColor = lit(c, a, cover);          // a band one looks along is not seen, it would only hide what it trails behind
#include <colorspace_fragment>
}`], BANDS = 320;
class Bands {
  constructor(board) {
    const g = this.g = new THREE.InstancedBufferGeometry(), I = []; for (let i = 0; i + 1 < ROWS.length; i++) I.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 2, i * 2 + 1, i * 2 + 3); g.setIndex(I); g.setAttribute('position', new THREE.Float32BufferAttribute(ROWS.flatMap((_, i) => [i, 0, 0, i, 0, 0]), 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(ROWS.flatMap(v => [v, 0, v, 1]), 2)); const b = this.b = new THREE.InstancedInterleavedBuffer(new Float32Array(BANDS * 16), 16).setUsage(THREE.DynamicDrawUsage); for (let i = 0; i < 4; i++) g.setAttribute('i' + 'ABCD'[i], new THREE.InterleavedBufferAttribute(b, 4, i * 4)); g.instanceCount = 0;
    const s = board.spells; this.m = new THREE.Mesh(g, new THREE.ShaderMaterial({ name: 'band', defines: CARD.slopes ? { SLOPES: 1 } : {}, uniforms: { clip: G.clip, time: G.time, near: s.near, map: s.map, hull: { value: HULL } }, vertexShader: HEAD + BAND[0], fragmentShader: HEAD + BAND[1], side: THREE.DoubleSide, transparent: true, depthWrite: false, ...SOFT })); this.m.frustumCulled = false; this.m.matrixAutoUpdate = false; this.m.renderOrder = 6; board.add(this.m); this.n = this.most = 0; this.warm = 2;
  }
  put(x, y, z, w, dx, dy, dz, len, kind, some, seed, c, k) { if (this.n >= BANDS) return; const o = this.n++ * 16, B = this.b.array; B[o] = x; B[o + 1] = y; B[o + 2] = z; B[o + 3] = w; B[o + 4] = dx; B[o + 5] = dy; B[o + 6] = dz; B[o + 7] = len; B[o + 8] = kind; B[o + 9] = some; B[o + 10] = seed; B[o + 11] = 0; if (c) { B[o + 12] = c[0]; B[o + 13] = c[1]; B[o + 14] = c[2]; B[o + 15] = k; } else B[o + 12] = B[o + 13] = B[o + 14] = B[o + 15] = 0; }
  /** hands over what was said since the last picture. In the first ones it is drawn, empty, so that it is ready when it is wanted */
  done() { if (this.warm > 0 && this.warm--) this.put(0, -9, 0, .001, 0, 1, 0, .001, 0, 0, 0); const n = this.most = this.n; this.m.visible = n > 0; this.g.instanceCount = n; if (n) { this.b.clearUpdateRanges(); this.b.addUpdateRange(0, n * 16); this.b.needsUpdate = true; } this.n = 0; }
}
// ---------------------------------------------------------------- the way of a blade that goes round: a sickle of torn air with a hard edge outside, or of dust and grit. It hangs in the air for a moment where it has passed
const ARC = [/* glsl */`uniform highp sampler2D hMap; uniform float worldR; attribute vec4 iA, iB, iC, iD; varying vec2 vQ; varying vec3 vW; varying float vL; flat varying vec4 vC; flat varying vec4 vK;
void main(){ // position: along (0 where it began, 1 where the blade is), across (0 inside, 1 the outer edge). iA: the middle, and when. iB: the angle it begins at, how far it goes round, how far out, how long that takes. iC: its colour, how strong. iD: made of (0 air and steel, 1 dust), a number of its own, how long it hangs, how much it leans
  float t = now - iA.w, k = clamp(t / iB.w, 0., 1.), e = 1. - (1. - k) * (1. - k); if (t < 0. || t >= iB.w + iD.z) { gl_Position = vec4(2., 2., 2., 1.); return; }
  float u = position.x, g = u * e, a = iB.x + iB.y * g, w = pow(sin(3.14159 * pow(max(u, .0001), 1.7)), .75) * mix(.20, .46, smoothstep(0., 1., g)) * (iD.x > .5 ? .8 : 1.), r = iB.z * (1. - (1. - position.y) * w); vec3 p = iA.xyz + vec3(cos(a), 0., sin(a)) * r; p.y += iD.w * (g * 2. - 1.) * r - (1. - position.y) * w * iB.z * .60;          // a bowl rather than a plate: out of one's own eyes one looks onto its face, not along its edge
 
  vec4 m = modelMatrix * vec4(p, 1.); if (near > .5) m.y = max(m.y, texture2D(hMap, (m.xz / .7 + worldR + .5) / (2. * worldR + 1.)).r + .16); vW = m.xyz; vQ = vec2(u, position.y); vL = a * iB.z; vK = iD; vC = vec4(iC.rgb, iC.w * (1. - smoothstep(0., 1., clamp((t - iB.w * g) / (iD.z + iB.w * (1. - g)), 0., 1.)))); gl_Position = projectionMatrix * viewMatrix * m; }`, /* glsl */`varying vec2 vQ; varying vec3 vW; varying float vL; flat varying vec4 vC; flat varying vec4 vK;
void main(){ // the lines run the way the blade went, broken where the air closes again
  float v = vQ.y, s = vK.y * 5., n = texture2D(map, vec2(vL * .035 + s, v * .55 + s)).r, m = texture2D(map, vec2(vL * .10 - s, v * 1.7)).r, a, f; vec3 c; if (vK.x < .5) {
    f = (n * .6 + m * .55) - mix(.78, .40, v * v) + (vC.a - 1.) * .55; float b = pow(sin(3.14159 * pow(max(vQ.x, .0001), 1.3)), .7), z = .965 - .20 * b * smoothstep(.34, .70, n * .7 + m * .3), edge = smoothstep(z, z + .025 + .05 * b, v) * smoothstep(1., .985, v) * smoothstep(.30, .70, b); a = max(smoothstep(0., .10, f) * (.25 + .60 * v), edge * smoothstep(.1, .5, vC.a)); c = mix(vC.rgb * .55, mix(vC.rgb * 1.2, vec3(1.), .40), max(edge, smoothstep(.05, .35, f) * v));          // its edge is a crescent: widest where the blow is, torn, and gone at both ends. A line of one width would be a wire across the whole view
    a *= smoothstep(0., .10, vC.a); }
  else { float h = texture2D(map, vec2(vL * .12 + s + .05, v * .8 - .08)).r, k = texture2D(map, vec2(vL * .12 + s, v * .8)).r * .6 + m * .4; f = (k - .5) * 2.4 + .55 - (v * 2. - 1.) * (v * 2. - 1.) * .9 + (vC.a - 1.) * 1.1; a = smoothstep(0., .5, f) * .9; c = vC.rgb * (.55 + .9 * clamp(.45 + (k - h) * 2.2, 0., 1.)); }
  a *= smoothstep(0., .06, vQ.x) * smoothstep(1., .985, vQ.x) * fair(vW, .5, 1.5); if (a < .004) discard; gl_FragColor = lit(c, min(a, 1.), .80);
#include <colorspace_fragment>
}`], fan = (n = 40, m = 3) => { const P = [], I = []; for (let i = 0; i <= n; i++) for (let j = 0; j <= m; j++) { P.push(i / n, j / m, 0); const a = i * (m + 1) + j; if (i < n && j < m) I.push(a, a + 1, a + m + 1, a + 1, a + m + 2, a + m + 1); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); return g; };
// ---------------------------------------------------------------- what comes off somebody who is struck
/** by hero, in the order of HEROES: stone and iron, leather, charred cloth, wet cloth, dark leather, silk, paper and brass, iron, wool, scales, paper, bark, bone */
const SKIN = [[.46, .44, .42], [.42, .30, .18], [.30, .20, .16], [.36, .48, .52], [.20, .18, .24], [.42, .10, .16], [.62, .40, .30], [.44, .46, .52], [.56, .40, .22], [.30, .42, .46], [.66, .62, .52], [.34, .28, .18], [.72, .68, .58]];
/** and by kind: a soldier of either side, a catapult, the beasts, walls */
const HIDE = { [K.MELEE]: [[.60, .52, .38], [.34, .32, .42]], [K.RANGED]: [[.62, .56, .46], [.36, .32, .44]], [K.SIEGE]: [[.44, .32, .20], [.34, .28, .28]], [K.BOAR]: [.30, .22, .15], [K.BRUTE]: [.40, .42, .32], [K.BOSS]: [.28, .33, .26] };
/** the colour of the pieces that jump off somebody */
export const crumbs = e => { if (!e) return [.5, .45, .4]; if (e.kind === K.HERO) return SKIN[e.hero] || SKIN[1]; if (e.isBuilding) return e.team ? [.40, .38, .46] : [.72, .66, .56]; const h = HIDE[e.kind] || HIDE[K.BOAR]; return Array.isArray(h[0]) ? h[e.team & 1] : h; };

export class Strikes extends More {
  constructor(board) { super(board); this.bands = new Bands(board); this.arcs = new Crowd(board, 16, fan(), 4, 'arc', ARC, 6); this.crowds.push(this.arcs); this.air0 = new Map(); this.told = []; this.late = new Map(); this.gone = new Map(); this.spin = new Map(); this.casts = []; this.full = FULL; this.tame = .4; this.felt = -9; }
  clear() { super.clear(); if (!this.bands) return; this.bands.warm = 2; this.air0.clear(); this.told.length = 0; this.late.clear(); this.gone.clear(); this.spin.clear(); this.casts.length = 0; this.felt = -9; }
  // ---------------------------------------------------------------- bands
  /** One band in this picture: say it again for every picture. Its head is at (x, y, z), it trails along (dx, dy, dz). kind: a key of STUFF, w: half its width, len: how long, some: how much of it there is (0 to 1), c: another colour, k: how much of that. k above 1: all of it, and its lights do not turn white, so that dark stuff stays dark */
  band(kind, x, y, z, dx, dy, dz, { w = .2, len = 2, some = 1, seed = 0, c = null, k = 1 } = {}) { const l = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1; this.bands.put(x, y, z, w, dx / l, dy / l, dz / l, len, STUFF[kind], some, seed, c, k); }
  /** Something flies apart from one spot as n bands, for `sec`. from: [x, z], most of them this way. low: how far down the lowest go (-1 to 1), out: how far they start from the middle when they are out */
  star(x, y, z, kind, { n = 6, len = 1.2, w = .22, sec = .36, some = 1, low = -.3, out = .4, from = null, c = null, k = 1 } = {}) {
    n = Math.ceil(n * this.much(x, z)); const F = Array.from({ length: n }, (_, i) => { const a = (i + rnd(0, .7)) / n * 6.283, h = rnd(low, 1), q = Math.sqrt(Math.max(0, 1 - h * h)), f = from ? .75 : 0; return [Math.cos(a) * q + f * (from ? from[0] : 0), h, Math.sin(a) * q + f * (from ? from[1] : 0), mix(.5, 1.55, Math.random() ** 1.6), Math.random()]; });
    this.during(sec, (t, j) => { const go = 1 - (1 - j) ** 3, a = some * (1 - j) ** .8; for (const f of F) this.band(kind, x + f[0] * go * out, y + f[1] * go * out, z + f[2] * go * out, f[0], f[1], f[2], { w: w * Math.sqrt(f[3]) * (.4 + .6 * go), len: len * f[3] * go, some: a, seed: f[4], c, k }); });
  }
  /** What a dash looks like out of the eyes of whoever makes it: pieces of their own stuff come towards them and stream past, left, right and below, well away from the cross, as long as it lasts and however far it goes. Say it again for every picture. d: [x, z] the way, t: for how long it goes on already, v: how often one of them passes in a second */
  rush(d, t, { kind = 'dust', n = 9, w = .17, len = 1.5, c = null, k = 1, some = 1, seed = 0, v = 3 } = {}) {
    if (!this.inside) return; const E = this.board.eye, on = some * Math.min(1, t / .05), low = this.board.hAt(E.x + d[0] * 2, E.z + d[1] * 2) + .15, die = q => { const s = Math.sin(q * 12.9898) * 43758.5453; return s - Math.floor(s); };
    for (let i = 0; i < n; i++) { const e = i * 1.37 + seed, h = t * v * (.8 + .4 * die(e * 2.1)) + die(e * 3.7), m = h - Math.floor(h), j = die(e + Math.floor(h) * 5.9), a = (i / (n - 1) * 1.36 - .18 + .10 * (j - .5)) * Math.PI, X = Math.cos(a), Y = -Math.sin(a), R = 1.35 + 1.0 * j, f = 5.4 - 4.9 * m; // from the right over the ground to the left
      this.band(kind, E.x + d[0] * f - d[1] * X * R, Math.max(low, E.y - .15 + Y * R * .85), E.z + d[1] * f + d[0] * X * R, d[0] + d[1] * X * .45, -Y * .30, d[1] - d[0] * X * .45, { w: w * (.7 + .6 * j), len: len * (.75 + .5 * die(e * 7.3)), some: on * Math.sin(m * 3.1415) ** .5, seed: e * .31, c, k }); }
  }
  /** What somebody carries for a while, out of their own eyes: n pieces of it go round them low, at the lower edge of their view, for `sec` or for as long as going() says so. h: how high over the ground, r: how far out, turn: how fast they go round, over: how much of the ring they fill */
  belt(u, sec, { going = null, kind = 'twist', n = 6, w = .1, r = 2.45, h = .95, turn = .5, c = null, k = 1, some = .9, over = .86, seed = 0 } = {}) {
    this.during(sec, t => { if (!u.alive || going && !going(t)) return false; if (!this.own(u)) return; const p = this.body(u, 0, 0, B), on = some * Math.min(1, t / .3, (sec - t) / .3), a0 = 6.283 / n, len = 2 * r * Math.sin(a0 / 2) * over * 1.08; if (on <= .02) return;
      for (let i = 0; i < n; i++) { const a = t * turn + i * a0, X = Math.cos(a), Z = Math.sin(a), b = a + a0 * over / 2 + 1.5708, y = .10 * Math.sin(a * 2 + i); this.band(kind, p.x + X * r, p.y + h + y, p.z + Z * r, Math.cos(b), -y / len, Math.sin(b), { w, len, some: on, seed: seed + i * .37, c, k }); } });
  }
  /** balls of dust that swell where something has broken */
  cloud(x, y, z, { n = 3, w = .6, sec = .6, out = .6, some = .8, c = null } = {}) { n = Math.ceil(n * this.much(x, z)); const k = this.bare(x, z, w); some *= .4 + .6 * k; const F = Array.from({ length: n }, (_, i) => [(i + rnd(0, .8)) / n * 6.283, rnd(-.2, .7), rnd(.8, 1.2), Math.random()]); this.during(sec, (t, j) => { const go = 1 - (1 - j) ** 3; for (const f of F) { const r = w * f[2] * (.35 + .65 * go); this.band('cloud', x + Math.cos(f[0]) * out * go, y + f[1] * out * go - r, z + Math.sin(f[0]) * out * go, 0, 1, 0, { w: r, len: r * 2, some: some * (1 - j) ** 1.1, seed: f[3], c }); } }); }
  /** How large your own ordinary attack is drawn when it lands `far` paces from you: all of it from six paces on, two fifths of it at two, so that it is as large in your view there as further off. An enemy who stands right before you is struck again and again in the same spot of your view, and what fills it would flicker there (tests/light.mjs, blows) */
  close_(far) { return this.board.fp ? mix(this.tame, 1, sm(far, 2, 6)) : 1; }
  /** the same for a blow s, as index.js gives it to struck(), whoever deals it: a friend who strikes three times a second right beside you flickers before your eyes as much as you do. 1 for what strikes you, that lies to the side (land), and for your own blade, that never lands anywhere else */
  tamed(s) { const E = this.board.eye; return (!s.own && (s.vis >= 0 || !s.mine) && E ? this.close_(Math.hypot(s.x - E.x, s.z - E.z)) : 1) * (s.mine ? this.quick(s.u) : 1); }
  /** Your own blows are drawn smaller the faster they follow each other: all of it from .7 of a second between two on, down to .55 of it at three a second. Or they flicker, and pieces of the last ones always hang before the one you strike */
  quick(u) { return this.board.fp && u && u.attackTime ? clamp(u.attackTime() / .7, .55, 1) : 1; }
  /** how far away the first enemy is on the way of what you have just thrown */
  reach(q, dx, dz) { let far = 9; for (const e of this.S.sim.units) { if (!e.alive || e.team === q.team) continue; const X = e.x - q.x, Z = e.y - q.y, a = X * dx + Z * dz; if (a > 0 && a < far && Math.abs(X * dz - Z * dx) < 1 + (e.radius || .5)) far = a; } return far; }
  // ---------------------------------------------------------------- a thing in flight
  /** What somebody throws, in this picture: call it from the look's own shot() with the same o every time. It leaves the hand or weapon that is drawn, flies as far as the rules say, and when its way ends in the empty air it sinks and goes out.
      o: { body: [shape, { size, thick, c, hot, glow }], or several of them, each with `at`: so far before (or behind) the middle; or a function (p, d, k, roll, s) that draws it itself
           spin: turns a second round its length, tumble: head over heels, from: how small it leaves your own hand (it has its size three paces on)
           tail: [[kind, { w, len, some, c, k, at }], ...] bands behind it: len is the most, they are never longer than its way so far
           wake: { kind, n, open, w, len, some, c, turn, rough } n bands that stand off it like the water off a bow, open radians wide, and go round `turn` times a second (rough: how unlike each other they are, 0 to 1.4: five alike are a star out of a comic, seen from behind): those have a shape from every side, also for whoever threw it and for whoever it comes at
           rings: { every, r0, r1, sec, g, c } rings of torn air it leaves behind, one every so many paces: seen from right behind, out of one's own eyes
           shed: { every, ...what chips() knows } what crumbles off it (from your own hand only two paces on: nearer, a crumb is as large as a fist)
           light: [colour, how strong, how wide], floor: the same for the light on the ground below, lost(p, d, s): instead of sinking } */
  missile(q, x, y, z, dt, o) {
    const b = this.board, now = this.now, s = q.look ||= this.leave(q, x, y, z, o), vx = q.x - q.px, vy = q.h - q.ph, vz = q.y - q.py, l = Math.hypot(vx, vy, vz); if (l > .01) { D[0] = vx / l; D[1] = vy / l; D[2] = vz / l; } else { D[0] = q.dx ?? s.d[0]; D[1] = q.dh ?? s.d[1]; D[2] = q.dy ?? s.d[2]; }
    // where it really went since the last picture: from the hand it was drawn in it bends over to its way
    const gx = x - s.x, gy = y - s.y, gz = z - s.z, g = Math.hypot(gx, gy, gz); if (g > .02) { const f = q.off ? clamp(1 - Math.hypot(q.off.x, q.off.y, q.off.z) * .5, .3) : 1; for (let i = 0; i < 3; i++) s.d[i] = mix([gx, gy, gz][i] / g, D[i], f); } s.x = x; s.y = y; s.z = z; s.way += g; s.t = now;
    const own = this.own(q.src), E = b.eye, near = b.fp && !own ? mix(.45, 1, Math.min(1, Math.hypot(x - E.x, y - E.y, z - E.z) * U / 4)) : 1, k = (own && b.fp ? mix(o.from ?? .4, 1, sm(s.way, 0, 3)) * (s.tame ??= this.close_(s.reach ??= this.reach(q, s.d[0], s.d[2])) * this.quick(q.src)) : 1) * near * (b.fp ? 1 : 1.5); s.k = k; this.body_(o, x, y, z, s.d, k, s, s.way); s.o = o; this.air0.set(q, s);
    if (o.rings && b.fp) { const r = o.rings; while (s.way > s.ring) { const f = s.way - s.ring; s.ring += r.every; this.air(x - s.d[0] * f, y - s.d[1] * f, z - s.d[2] * f, ...s.d, { n: 1, r0: (r.r0 ?? .10) * k, r1: (r.r1 ?? .5) * k, far: r.far ?? .3, sec: r.sec ?? .3, g: r.g ?? .7, c: r.c || [.80, .90, .95], whole: !!r.whole }); } }
    if (o.shed && b.fp && !(own && s.way < 2) && (s.due -= dt) < 0) { s.due = o.shed.every ?? .05; this.chips(x, y, z, { n: 1, r: .1, out: .8, up: .8, size: .07, life: .6, ...o.shed }); }
    if (o.light) { const [c, a, r] = o.light; C[0] = c[0]; C[1] = c[1]; C[2] = c[2]; C[3] = a * (own ? .6 : 1); b.glow(x, y, z, r * k, C); } if (o.floor) { const [c, a, r] = o.floor; C[0] = c[0]; C[1] = c[1]; C[2] = c[2]; C[3] = a * (s.tame ? sm(s.tame, .4, 1) : 1); b.decal(x, b.hAt(x, z), z, r, C, 0, 0, .05); }
  }
  /** its first picture: what lies ready in that hand is gone now */
  leave(q, x, y, z, o) { if (q.src) this.gone.set(q.src.id, this.now); const l = Math.hypot(q.x - q.px, q.y - q.py, q.h - q.ph) || 1; return { x, y, z, d: [(q.x - q.px) / l, (q.h - q.ph) / l, (q.y - q.py) / l], way: 0, ring: o.rings ? .5 : 0, due: 0, seed: Math.random(), roll: Math.random() * 6.28, k: 1, id: q.src ? q.src.id : -1, t: this.now, born: this.now }; }
  body_(o, x, y, z, d, k, s, way, some = 1) {
    const age = this.now - s.born, roll = s.roll + (o.spin || 0) * 6.283 * age; let [dx, dy, dz] = d; if (o.tumble) { const w = o.tumble * 6.283 * age, c = Math.cos(w), n = Math.sin(w), h = Math.hypot(dx, dz) || 1; [dx, dy, dz] = [dx * c - dy * n * dx / h, dy * c + n * h, dz * c - dy * n * dz / h]; }
    if (typeof o.body === 'function') o.body(A.set(x, y, z), d, k * some, roll, s); else for (const [kind, p] of typeof o.body[0] === 'string' ? [o.body] : o.body) { const f = (p.at || 0) * k; this.solid(kind, x + dx * f, y + dy * f, z + dz * f, dx, dy, dz, { ...p, size: (p.size ?? 1) * k * some, roll }); }
    if (o.wake) { const w = o.wake, n = w.n ?? 4, h = Math.hypot(dx, dz) || .01, ax = dz / h, az = -dx / h, bx = -dy * dx / h, by = h, bz = -dy * dz / h, q = roll * (w.turn ?? 1), c = Math.cos(w.open ?? .7), g = Math.sin(w.open ?? .7), f = (w.at ?? .5) * k, len = Math.min(way * .8, (w.len ?? 1.1) * k); if (len > .1) for (let i = 0; i < n; i++) { const R = w.rough || 0, e = R ? Math.abs(Math.sin((i + 1) * 12.99 + s.seed * 78.2) * 437.5) % 1 - .5 : 0, j = 1 + R * e, a = q + (i + R * (Math.abs(e * 7.3) % 1 - .5)) * 6.283 / n, u = Math.cos(a), v = Math.sin(a), X = ax * u + bx * v, Y = by * v, Z = az * u + bz * v, r = (w.r ?? .06) * k; this.band(w.kind || 'edge', x + dx * f + X * r, y + dy * f + Y * r, z + dz * f + Z * r, X * g - dx * c, Y * g - dy * c, Z * g - dz * c, { w: (w.w ?? .12) * k * Math.sqrt(j), len: len * j, some: (w.some ?? .8) * some, seed: s.seed + i * .37, c: w.c || null, k: w.k ?? 1 }); } }
    for (const [kind, p] of o.tail || []) { const f = -(p.at || 0) * k, len = Math.min(way - (p.at || 0) * k, (p.len ?? 3) * k); if (len > .1) this.band(kind, x + d[0] * f, y + d[1] * f, z + d[2] * f, -d[0], -d[1], -d[2], { w: (p.w ?? .2) * k, len, some: (p.some ?? 1) * some, seed: s.seed + (p.at || 0), c: p.c || null, k: p.k ?? 1 }); }
  }
  /** its way is over and nobody was there: it sinks, turns its nose down and goes out */
  sink(s) { const o = s.o, d = s.d.slice(), p = V(s.x, s.y, s.z), g = this.board.top(p.x, p.z); if (o.lost) return o.lost(p, d, s); this.during(.42, (t, k, dt) => { const v = 16 * (1 - k) ** 2; p.x += d[0] * v * dt; p.y += d[1] * v * dt; p.z += d[2] * v * dt; d[1] -= 2.6 * dt; const l = Math.hypot(...d); for (let i = 0; i < 3; i++) d[i] /= l; if (p.y < g + .1) return false; this.body_(o, p.x, p.y, p.z, d, s.k, s, 99, 1 - sm(k, .45, 1)); }); }
  /** it has hit a tree or the ground, and stays there for a while, trembling at first. s: from index.js, o: as for missile, and stay: how long, deep: how much of it is in there */
  stay(s, o) {
    const l = Math.hypot(s.dx, s.dy, s.dz) || 1; s = { ...s, dx: s.dx / l, dy: s.dy / l, dz: s.dz / l };
    this.told.push([s.x, s.z]); const list = typeof o.body === 'function' ? [] : typeof o.body[0] === 'string' ? [o.body] : o.body, c = this.soil(s.x, s.z), k = this.much(s.x, s.z); this.chips(s.x, s.y, s.z, { n: 7, r: .08, out: 2.4, up: 3, size: .11, c, thin: 1.8, dir: [-s.dx, -s.dz], fan: 1.3 }); this.dust(s.x, s.y, s.z, { n: 2, r: .1, wide: .7, out: 1, up: .3, thick: .4, life: .6 }); if (!this.board.fp || k < .4) return;
    for (const [kind, p] of list) { const z = (p.size ?? 1) * (o.small ?? .8), f = z * (.5 - (o.deep ?? .22)) - (p.at || 0), a = V(s.x - s.dx * f, s.y - s.dy * f, s.z - s.dz * f); this.fly(kind, a, a.clone().addScaledVector(A.set(s.dx, s.dy, s.dz), .001), { ...p, sec: .001, stay: o.stay ?? 2, deep: .5, size: z }); }
  }
  // ---------------------------------------------------------------- a blow lands
  /** Somebody is struck: pieces of what they are made of jump off, and what struck them bursts. s: what index.js gives to struck() and graze(). When it is you, it is half as large and lies to the side of whoever struck, so your view stays free.
      o: { star: [kind, what star() knows], chips: what chips() knows (splinters of what struck), bits: how many pieces of theirs (4), grain: how large (.13), dust: how much (1), fly: [x, z] where the splinters go (back at whoever struck), ring: { r1, g, c } a ring of air on them,
           cut: [shape, { size, thick, c, sec }] what stays in them for a moment, light: [colour, how strong, how wide], more(s, p, k): whatever else } */
  land(s, o = {}) {
    const e = s.e, own = s.own, T = this.tamed(s), k = (s.k ?? 1) * (s.crit ? 1.3 : 1) * (own ? .5 : 1) * T, side = own ? 1.7 : 0, p = V(s.x - s.dx * side, s.y + (own ? .1 : 0), s.z - s.dz * side), back = [-s.dx, -s.dz], fly = o.fly || back, c = crumbs(e), rush = own && this.now - this.felt < .25; if (own) this.felt = this.now; this.told.push([s.x, s.z]);          // rush: several strike you at once. What comes within a quarter of a second of the last blow is thinner and goes without its extras, or it flickers
    if (o.star) { const [kind, q] = o.star; this.star(p.x, p.y, p.z, kind, { from: back, ...q, n: Math.max(2, Math.round((q.n ?? 6) * (s.k ?? 1) * (.5 + .5 * T))), len: (q.len ?? 1.2) * k, w: (q.w ?? .22) * k, some: (q.some ?? 1) * (own ? rush ? .45 : .8 : 1) }); }
    if (o.chips) this.chips(p.x, p.y, p.z, { n: 7, r: .12, out: 3.4, up: 3.6, size: .11, dir: fly, fan: 1.5, ...o.chips, ...(k !== 1 ? { n: Math.max(2, Math.round((o.chips.n ?? 7) * Math.min(1.4, k + .2 * T))), size: (o.chips.size ?? .11) * Math.min(1.2, k + .1 * T) } : {}) });
    const bits = o.bits ?? 4; if (bits) this.chips(p.x, p.y, p.z, { n: Math.max(1, Math.round(bits * k)), r: .14, out: 3, up: 3.8, size: (o.grain ?? .13) * Math.min(1, k + .15), c, thin: 1.3, dir: fly, fan: 1.3, life: 1.1 });
    if (o.dust !== 0 && k > .3) this.cloud(p.x, p.y, p.z, { n: Math.round(2 + k), w: .42 * k * (o.dust ?? 1), out: .45 * k, sec: .5, some: .55, c: c.map(v => v * .8 + .18) });
    if (o.ring) this.air(p.x, p.y, p.z, back[0], .001, back[1], { n: 1, r0: .15, r1: (o.ring.r1 ?? 1.2) * k, far: .35, sec: o.ring.sec ?? .32, g: o.ring.g ?? .7, c: o.ring.c || [.85, .92, .95] });
    if (o.light) this.light(p.x, p.y, p.z, { r: o.light[2] ?? 3, c: o.light[0], g: (o.light[1] ?? .6) * k, life: .3 });
    if (o.cut && e && e.alive && !own && (s.k ?? 1) >= 1 && !e.isBuilding) { const [kind, q] = o.cut; this.wear(e, kind, { n: 1, into: true, where: 'breast', way: this.side(e, e.x + back[0], e.y + back[1]), sec: .8, ...q }); }
    if (o.more && !rush) o.more(s, p, k, this);
  }
  // ---------------------------------------------------------------- a blade goes round
  /** The way of a blade through everybody before it: a sickle from one side to the other, as far as the rules let it reach. Whoever it only grazes is struck in the picture when it gets to them. s: what index.js gives to cleave().
      o: { kind: 'air' (torn air with a hard edge) or 'dust', c, g: how strong, h: how high above the ground, lean: how much it falls from where it begins to where it ends, sec: how long it takes, hang: how long one sees it afterwards, way: 1 or -1 (nothing: the way the weapon is really going), grit: how much it tears off the ground } */
  round(s, { kind = 'air', c = [.80, .88, .95], g = 1, h = 1.5, lean = .22, sec = .13, hang = .20, way = 0, grit = 0, far = s.far } = {}) {
    const m = this.me; if (this.own(s.u)) g *= .4 + .6 * this.quick(s.u); if (m && this.board.fp && m !== s.u && (s.e === m || s.ids.includes(m))) { far = Math.min(far, Math.max(1.3, Math.hypot(m.x - s.x, m.y - s.z) - 1.5)); if (this.now - this.felt < .45) g *= .55; }          // whoever is struck sees it pass before their eyes, not behind their back, and paler if somebody else has just struck them
    const b = this.board, w = way || this.turning(s.u) || (s.u.an & 1 ? -1 : 1), a = Math.atan2(s.dz, s.dx), from = a - w * SWATH.arc, y = b.hAt(s.x, s.z), z = this.own(s.u) ? Math.min(h, 1.35) : h; this.arcs.add(this.now + sec + hang, s.x, y + z, s.z, this.now, from, w * SWATH.arc * 2, far, sec, c[0], c[1], c[2], g, kind === 'dust' ? 1 : 0, Math.random(), hang, -lean);
    for (const e of s.ids) { let q = Math.atan2(e.y - s.z, e.x - s.x) - from; q = Math.atan2(Math.sin(q), Math.cos(q)) * w; this.late.set(e.id, [this.now, sec * (1 - Math.sqrt(1 - clamp(q / (SWATH.arc * 2), 0, .98)))]); }
    if (grit) for (let i = 0; i < 5; i++) { const j = (i + .5) / 5, q = from + w * SWATH.arc * 2 * j, X = s.x + Math.cos(q) * far * .8, Z = s.z + Math.sin(q) * far * .8; this.later(sec * (1 - Math.sqrt(1 - j)), () => { const p = this.ground(X, Z, B); this.dust(p.x, p.y, p.z, { n: 1, r: .1, wide: .9 * grit, out: 1.2, up: .3, thick: .45, life: .7 }); this.chips(p.x, p.y, p.z, { n: Math.round(2 * grit), r: .3, out: 2.4, up: 3, size: .11, dir: [-Math.sin(q) * w, Math.cos(q) * w], fan: .6 }); }); }
  }
  /** which way somebody's weapon goes round at this moment: 1, -1, or 0 if it hardly moves */
  turning(u) { const s = this.spin.get(u.id); return s && this.now - s.t < .25 && Math.abs(s.v) > 1.5 ? Math.sign(s.v) : 0; }
  // ---------------------------------------------------------------- what lies ready
  /** Calls f(u, g, p, d, own) in every picture for every hero of that number who stands there (and for their likenesses): what they throw next lies ready in their hand. g: how far it has come, 0 right after the last one has left to 1, and less where somebody else swings it right before your eyes. In your own quick hands there is nothing: three times in two seconds it would come, jump and go right before your eyes, and flicker. p: the hand, d: which way it points. late, sec: when the next one begins to show and how long that takes, for an attack that takes a second; quicker hands are quicker
      at: 'R', 'L' or 'tip' */
  next(hero, f, { at = 'R', late = .18, sec = .30 } = {}) {
    const b = this.board, now = this.now, all = this.S.sim.units, H = this.crew ||= { of: null, at: 0, n: 0, all: [] }; if (H.of !== all || H.at !== now || H.n !== all.length) { H.of = all; H.at = now; H.n = all.length; let n = 0; for (const u of all) if (u.kind === K.HERO || u.echo) H.all[n++] = u; H.all.length = n; } /* every hero's file asks: looked for once a picture */ for (const u of H.all) { const who = u.kind === K.HERO ? u.hero : u.echo ? u.echo.hero : -1; if (who !== hero || !u.alive || u.wave > 0 || !b.pos.has(u.id)) continue; const a = b.fp && b.live.get(u.id); if (a && (a.hidden || a.fade < .3)) continue; const own = this.own(u), w = u.attackTime ? u.attackTime() : 1, k = Math.min(1, w / .8), t = now - (this.gone.get(u.id) ?? -9), g = sm(t, late * k, (late + sec) * k) * (own ? sm(w, .55, .85) : 1); if (g <= .02) continue;
      this.hand(u, at, A); const h = own && this.S.xr && this.hook.ray?.(); if (h) { D[0] = h.x; D[1] = h.y; D[2] = h.z; } else { D[0] = Math.sin(u.face); D[1] = 0; D[2] = Math.cos(u.face); } const o = b.fp && !own && b.eye, by = o ? mix(.3, 1, sm(Math.hypot(A.x - o.x, A.y - o.y, A.z - o.z), .7, 2.4)) : 1; f(u, g * by, A, D.slice(), own); }
  }
  // ---------------------------------------------------------------- once a picture
  frame(dt, sim, fp, inside) {
    super.frame(dt, sim, fp, inside); const now = this.now;
    for (const [q, s] of this.air0) if (s.t < now) { this.air0.delete(q); if (!sim.projs.includes(q) && !this.told.some(p => Math.hypot(p[0] - s.x, p[1] - s.z) < 3.5) && this.board.inView(A.set(s.x, s.y, s.z), 0)) this.sink(s); } this.told.length = 0;
    if (dt > 0) for (const u of sim.heroes) if (!u.ps && u.alive && fp) { this.hand(u, 'tip', A); const p = this.body(u, 0, 0, B), q = Math.atan2(A.z - p.z, A.x - p.x), s = this.spin.get(u.id); if (!s) this.spin.set(u.id, { a: q, v: 0, t: now }); else { const v = Math.atan2(Math.sin(q - s.a), Math.cos(q - s.a)) / dt; s.v = mix(s.v, v, Math.min(1, dt * 18)); s.a = q; s.t = now; } }
    for (const [id, l] of this.late) if (now - l[0] > 1) this.late.delete(id);
  }
  /** somebody has cast a power (index.js): room() counts those near you */
  tally(u) { const m = this.me; if (m && u && Math.hypot(u.x - m.x, u.y - m.y) < 26) this.casts.push(this.now); }
  /** How much of the view all that is large, soft or dark may cover together: FULL for a power or two, less with each more of the last 2.5 seconds, LOW from five on. So one power keeps its size, and ten do not take the light away */
  room() { const C = this.casts, t = this.now; while (C.length && !(t - C[0] >= 0 && t - C[0] < 2.5)) C.shift(); return mix(this.full, Math.min(this.full, LOW), clamp((C.length - 2) / 3)); }
  /** Many powers at once. What is large, soft or dark before your eyes is added up in every picture, bands and puffs of dust, as the part of the view it covers (1 is about a third of it). Above what room() gives, all of it gets paler together, within a quarter of a second, and comes back as slowly: so a fight of ten with five great powers in the same moment neither darkens your view nor flickers in it. One power alone stays below */
  ease(dt) {
    const b = this.board, E = b.eye, me = this.me, A = this.bands.b.array, n = this.bands.n, now = this.now; let sum = 0; if (!b.fp || !E || !me) { this.heavy = 0; this.pale.value = 1; return; }
    for (let i = 0; i < n; i++) { const o = i * 16, F = FADE[A[o + 8] | 0], L = A[o + 7], R = (F[0] + .14 * (F[1] - F[0])) / U; if ((A[o] - E.x) ** 2 + (A[o + 1] - E.y) ** 2 + (A[o + 2] - E.z) ** 2 > R * R) continue; let far = 0; for (let k = 0; k < 3; k++) far = Math.max(far, (A[o] + A[o + 4] * L * k * .5 - E.x) ** 2 + (A[o + 1] + A[o + 5] * L * k * .5 - E.y) ** 2 + (A[o + 2] + A[o + 6] * L * k * .5 - E.z) ** 2); if (Math.sqrt(far) * U < F[0] + .14 * (F[1] - F[0])) A[o + 3] = A[o + 7] = 0; }          // faded out before your eyes from end to end: it would be painted over the whole view, and nobody would see it
    const fx = Math.sin(me.face), fz = Math.cos(me.face); // written out for the bands and for the dust: a function in here that adds to the sum would leave a new number behind for every one of them. FADE and .7, 1.9: where it begins to fade before your eyes, as in the shaders
    for (let i = 0; i < n; i++) { const o = i * 16, h = HEAVY[A[o + 8] | 0]; if (h && A[o + 9] > 0) { const l = A[o + 7] * .5, F = FADE[A[o + 8] | 0], x = A[o] + A[o + 4] * l - E.x, y = A[o + 1] + A[o + 5] * l - E.y, z = A[o + 2] + A[o + 6] * l - E.z, d = x * x + y * y + z * z; if (d > 6 && x * fx + z * fz < .25 * Math.sqrt(d)) continue; sum += Math.min(.5, 1.4 * A[o + 3] * A[o + 7] / Math.max(d, 1)) * (Math.min(1, A[o + 9]) * h) * sm(Math.sqrt(d) * U, F[0], F[1]); } }
    const P = this.puff, Q = P.b.array; for (let i = 0; i < P.top; i++) { const o = i * P.w, k = (now - Q[o + 3]) / Q[o + 7]; if (!(k > 0 && k < 1)) continue; const e = 1 - (1 - k) ** 2, r = mix(Q[o + 14], Q[o + 11], e), x = Q[o] + Q[o + 4] * Q[o + 7] * .3 * e - E.x, y = Q[o + 1] + Q[o + 5] * k * Q[o + 7] - E.y, z = Q[o + 2] + Q[o + 6] * Q[o + 7] * .3 * e - E.z, d = x * x + y * y + z * z; if (d > 6 && x * fx + z * fz < .25 * Math.sqrt(d)) continue; sum += Math.min(.5, 2.2 * r * r * Q[o + 15] / Math.max(d, 1)) * (Q[o + 13] * (1 - k)) * sm(Math.sqrt(d) * U, .7, 1.9); }
    if (!Number.isFinite(sum)) sum = 0; /* one thing without a number must never take all the others with it for good */ this.heavy = sum; const p = this.pale; p.value += (Math.min(1, this.room() * this.keeps / Math.max(sum, .01)) - p.value) * Math.min(1, dt * 9); if (p.value > .985) return; for (let i = 0; i < n; i++) if (HEAVY[A[i * 16 + 8] | 0]) { A[i * 16 + 9] *= p.value; A[i * 16 + 3] *= .5 + .5 * p.value; }
  }
  done(dt = 1 / 72) { super.done(); this.ease(dt); this.bands.done(); }
}
void W;
