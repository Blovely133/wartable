// Giant hands: every power of the skeleton mage is one. Two shapes, a fist and an open hand, each near and far (assets/fx/hands.bin.gz), of burning rock, of layered stone, of water or of wind.
// A hand is said anew in every picture, like a glow on the board: H.put('open', 'stone', x, y, z, { size, to, up }). Whatever is not said is not there. All hands of one kind and shape are one draw call, and all of them are ready before the match begins.
import { THREE, G, SOFT, grab } from '../gfx.js';
import { U, W } from '../world.js';
import { HEAD } from '../spells.js';
import { STAND } from '../grove.js';
const V = () => new THREE.Vector3(), X = V(), Y = V(), Z = V(), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), FILE = new URL('../../assets/fx/hands.bin', import.meta.url).href, early = typeof window === 'undefined' ? null : grab(FILE); if (early) early.catch(() => 0);          // asked for at once, beside everything else a match needs, so that it is there long before the first hand
const KIND = { fire: 0, stone: 1, water: 2, wind: 3 }, SLOTS = 5, MOST = 10;

/** Broken rock, a picture that repeats without a seam. r: how far from a great crack. g: the plate one stands on, each as high as it likes and leaning a little. b: how far from a small crack. a: grain */
function plates(n = 256) {
  const A = new Uint8Array(n * n * 4); let s = 77; const q = () => (s = s * 16807 % 2147483647) / 2147483647, f1 = v => v - Math.floor(v);
  const noise = c => { const P = Float32Array.from({ length: c * c }, () => q() * 2 - 1), at = (i, j) => P[(j % c) * c + i % c], k = t => t * t * (3 - 2 * t); return (x, y) => { x = f1(x) * c; y = f1(y) * c; const i = x | 0, j = y | 0, u = k(x - i), v = k(y - j); return (at(i, j) * (1 - u) + at(i + 1, j) * u) * (1 - v) + (at(i, j + 1) * (1 - u) + at(i + 1, j + 1) * u) * v; }; };
  const net = c => { const P = Array.from({ length: c * c }, () => [q(), q(), q(), q() - .5, q() - .5]); return (x, y) => { x *= c; y *= c; const i = Math.floor(x), j = Math.floor(y); let b = null, bd = 9, bx = 0, by = 0, e = 9; const at = (I, J) => P[((J % c + c) % c) * c + (I % c + c) % c]; for (let J = j - 1; J <= j + 1; J++) for (let I = i - 1; I <= i + 1; I++) { const p = at(I, J), dx = I + p[0] - x, dy = J + p[1] - y, d = dx * dx + dy * dy; if (d < bd) { bd = d; b = p; bx = dx; by = dy; } }
    for (let J = j - 2; J <= j + 2; J++) for (let I = i - 2; I <= i + 2; I++) { const p = at(I, J); if (p === b) continue; const dx = I + p[0] - x, dy = J + p[1] - y, l = Math.hypot(dx - bx, dy - by); if (l > 1e-4) e = Math.min(e, ((dx + bx) * (dx - bx) + (dy + by) * (dy - by)) / 2 / l); } return [e, b[2] + (b[3] * bx + b[4] * by) * 1.1]; }; };
  const big = net(6), small = net(17), N = [9, 9, 23, 23, 61, 61, 5].map(noise), cl = v => Math.min(1, Math.max(0, v)) * 255; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const u = x / n, v = y / n, a = N[0](u, v), b = N[1](u, v), c = N[2](u, v), d = N[3](u, v), g = N[4](u, v), h = N[5](u, v), [e, k] = big(u + a * .035 + c * .018 + g * .006, v + b * .035 + d * .018 + h * .006), [f, m] = small(u + c * .02 + g * .008, v + d * .02 + h * .008), o = (y * n + x) * 4;
    A[o] = cl(e * 2.2); A[o + 1] = cl(.12 + k * .70 + c * .10); A[o + 2] = cl(f * 2.4); A[o + 3] = cl(.5 + g * .28 + h * .16 + (m - .5) * .35 + N[6](u, v) * .1);
  }
  const t = new THREE.DataTexture(A, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
}

const VS = /* glsl */`attribute float aO; attribute vec4 aN, aC, iA, iB, iC, iD, iE; varying vec3 vP; varying vec3 vN; varying vec3 vW; varying vec3 vM; varying float vO; varying float vR; flat varying vec4 vK; flat varying float vS; flat varying float vF; flat varying vec4 vH; uniform float time;
// position: where on the hand (its length is 1). aO: how open it lies there. aN: which way it looks, and -1 deep in a crack to 1 on a worn edge (-2: broken open). aC: the middle of the piece it belongs to; how big that piece is (in thousandths) and, behind the point, a number of its own
// iA: where it is, and how big. iB: how it is turned. iC: how far the fingers are bent, how long since it broke, how fast its pieces fly, how hot it is. iD: four numbers of its own. iE: how much of it there is, its seed, what it is made of (8 more: a left hand), how wide the fingers are spread
vec3 turn(vec4 q, vec3 v){ return v + 2. * cross(q.xyz, cross(q.xyz, v) + q.w * v); }
vec3 spin(vec3 v, vec3 a, float w){ float c = cos(w); return v * c + cross(a, v) * sin(w) + a * dot(a, v) * (1. - c); }
#ifdef BEND
void bend(inout vec3 p, inout vec3 n, float k, float wide){ // the fingers roll in from the knuckles on, all of them along one bow
  float l = max(p.y - .47, 0.), own = 1. - smoothstep(.355, .42, p.x); p.x += p.x * wide * l * own; k *= own; k = abs(k) < .002 ? .002 : k; float a = l * k / .53, r = .53 / k, z = p.z; if (l <= 0.) return; p.y = .47 + sin(a) * r - z * sin(a); p.z = (1. - cos(a)) * r + z * cos(a); n.yz = vec2(n.y * cos(a) - n.z * sin(a), n.y * sin(a) + n.z * cos(a)); }
#endif
void main(){
  vec3 p = position.xyz, n = aN.xyz, m = aC.xyz, o = vec3(0.), e = n; float s = fract(aC.w), z = iA.w, kind = mod(iE.z, 8.);
#ifdef BEND
  bend(m, e, iC.x, iE.w); bend(p, n, iC.x, iE.w);
#endif
  vP = position.xyz; vM = aN.xyz; vO = aO; vR = aN.w;
  if (iC.y > 0.) { // it has broken: from the finger tips down when nothing drives it apart, all at once when something does
    float t = max(iC.y - (1. - smoothstep(.5, 3., iC.z)) * ((1. - clamp(aC.y, 0., 1.)) * .16 + .10 * s), 0.); vec3 r = vec3(fract(s * 17.3), fract(s * 31.7), fract(s * 47.1)) - .5, d = normalize(m - vec3(0., MID, 0.) + r * .35), a = normalize(r + vec3(.01, .02, .03)); float w = t * (1.2 + 5. * s) * (1. + .22 * iC.z);
    float l = max(length(p - m), 1e-4), k = smoothstep(.02, .45, t) * .72; vec3 q = (p - m) * mix(1., floor(aC.w) * .00095 / l, k); n = normalize(mix(n, q / length(q), k * (aN.w < -1.5 ? 1. : .5))); p = m + spin(q, a, w) * smoothstep(0., .45, iE.x * 1.45 - s * .45) * (1. - .5 * smoothstep(0., 3.5, t * iC.z)); n = spin(n, a, w); d.x *= iE.z > 7.5 ? -1. : 1.; o = (turn(iB, d) + vec3(0., .35, 0.)) * iC.z * (.45 + .75 * fract(s * 7.7)) * (1. - exp(-3.2 * t)) * .45 + vec3(r.x, 0., r.z) * t * .8; o.y -= 7. * t * t; }
  if (kind > 2.5) { // wind flows, and can be wrung (iD.y: how far) into a funnel that stands on the finger tips (iD.z: how much of one)
    float y = p.y, S = iE.y, a = iD.y * y, c = cos(a), q = sin(a); p.xz += .030 * vec2(sin(y * 9. + S * 9. - time * 4.), sin(y * 8. + S * 5. + 2. - time * 4.4)) + .014 * vec2(sin(y * 23. + p.x * 6. - S * 17. - time * 7.), sin(y * 21. + p.x * 5. + S * 7. - time * 6.2)); p.xz = mat2(c, q, -q, c) * p.xz * (1. + iD.z * (.55 - 1.35 * clamp(y, 0., 1.))); n.xz = mat2(c, q, -q, c) * n.xz; }
  if (iE.z > 7.5) { p.x = -p.x; n.x = -n.x; }
  vec4 w = modelMatrix * vec4(iA.xyz + turn(iB, p) * z + o, 1.); vW = w.xyz; vN = mat3(modelMatrix) * turn(iB, n); vK = iD; vS = iE.y; vF = iE.x; vH = vec4(iC.w, kind + (iE.z > 7.5 ? .25 : 0.), step(.0001, iC.y), z * length(modelMatrix[0].xyz)); gl_Position = projectionMatrix * viewMatrix * w; if (iC.y <= 0. && aN.w < -1.5) gl_Position = vec4(0., 0., 2., 1.); }`;          // what lies inside is not there until it breaks
const IN = 'varying vec3 vP; varying vec3 vN; varying vec3 vW; varying vec3 vM; varying float vO; varying float vR; flat varying vec4 vK; flat varying float vS; flat varying float vF; flat varying vec4 vH; uniform sampler2D rock; uniform vec2 open;\n';
/** rock. Of fire: black plates with light between them, hottest where the fingers fold. Of earth: layers of old ground, with soil in every fold, roots at the wrist and moss where rain would lie */
const ROCK = STAND + /* glsl */`
vec4 broken(vec3 p){ vec3 w = pow(abs(vM), vec3(6.)); w /= w.x + w.y + w.z; return texture2D(rock, p.yz) * w.x + texture2D(rock, p.zx + .37) * w.y + texture2D(rock, p.xy + .71) * w.z; }
/** the same once more and finer, from one side only: the grain for whoever stands right before it */
vec4 grain(vec3 p){ vec3 w = abs(vM); return texture2D(rock, w.x > max(w.y, w.z) ? p.yz : w.y > w.z ? p.zx : p.xy); }
/** the surface goes up and down with h */
vec3 bump(vec3 N, float h, float k){ vec3 a = dFdx(vW), b = dFdy(vW), r = cross(b, N), s = cross(N, a); float d = dot(a, r); return normalize(abs(d) * N - sign(d) * (dFdx(h) * r + dFdy(h) * s) * k); }
void main(){
  if (clip.w > 0. && distance(vW.xz, clip.xz) > clip.w) discard; bool fire = vH.y < .5, inside = vR < -1.5; float d = distance(vW, cameraPosition); vec4 t = broken(vP * (fire ? 1.05 : .80) + vS * 3.7);
  float end = 1.;
#ifndef BEND
  if (fire) end = vP.z + .47 - (t.g - .5) * .16 - (t.a - .5) * .06;
#endif
  if (end < 0. || near > .5 && smoothstep(open.x, open.y, vH.z > .5 ? d * .5 : d) < t.a * .9 + .05 || vH.z < .5 && vF < t.a * .9 + .05) discard;          // it opens before anybody's eyes, and crumbles away from its cracks
  vec3 N = normalize(vN), V = normalize(cameraPosition - vW), c, glow = vec3(0.); float hot = vH.x, fold = 1. - vO, far = near > .5 ? smoothstep(30., 6., d) : .7, great = smoothstep(.0, .26, t.r), small = smoothstep(.0, .30, t.b);
  vec4 z = grain(vP * 3.1 + vS); float close = near > .5 ? smoothstep(7., 2., d) : 0., tiny = smoothstep(.0, .22, z.r); N = bump(N, great * .50 + t.g * .60 + small * .16 + t.a * .20 + close * (z.g * .16 + z.a * .06 + tiny * .04), .012 * far * vH.w);
  if (fire) {
    float n = texture2D(map, vP.xy * .45 + vP.z * .35 + vec2(-time * .04, time * .10) + vS).r, here = hot * clamp(.26 + 1.6 * (n - .34) + .9 * fold, .16, 1.25), w = .035 + .15 * here, k = max(1. - t.r / w, 0.), q = max(1. - t.b / .20, 0.) * smoothstep(.45, .9, here);
    c = mix(vec3(.17,.155,.15), vec3(.42,.39,.375), t.g * .75 + t.a * .35) * mix(.55, 1., great) * (.5 + .5 * vO); c = mix(c, vec3(.62,.58,.55), smoothstep(.30, .95, vR + t.a * .5) * .45); c += vec3(.42,.07,.015) * exp(-t.r * 5.) * here;
    float g = k * (.36 + .62 * here) + q * .22 + smoothstep(.22, .62, fold) * (.52 + .70 * n) * hot; if (inside) { c = mix(vec3(.20,.15,.13), vec3(.40,.32,.28), t.g) * mix(.6, 1., great); g = (smoothstep(.19, .11, vO + (t.a - .5) * .08) * (.40 + .6 * n) + k * .7) * hot; }
    if (!inside) g += smoothstep(.10, .0, end) * (.35 + .45 * n) * hot; if (!inside && !gl_FrontFacing) g = (.04 + 1.05 * smoothstep(.34, .68, n + (t.a - .5) * .2)) * hot;
    c += vec3(1., .34, .07) * hot * (pow(1. - max(dot(N, V), 0.), 3.) * .30 + max(-N.y, 0.) * .08); glow = ember(g) * smoothstep(.04, .55, g);
  } else {
    float y = vP.y * 7.5 + vP.x * 1.1 + (t.g - .5) * .7 + (texture2D(map, vP.xz * .7 + vP.y * .1 + vS).r - .5) * 2.4, i = floor(y), f = fract(y), h = fract(sin(i * 12.9 + floor(vS * 8.)) * 43758.5), e = fract(h * 7.3), lay = smoothstep(.0, .14, f) * smoothstep(1., .94, f), n = texture2D(map, vec2(vP.x + vP.z, vP.y * .3) * 1.6 + vS).r;
    c = mix(vec3(.58,.49,.38), vec3(.90,.80,.64), h); c = mix(c, vec3(.72,.53,.39), step(.74, e)); c = mix(c, vec3(.60,.565,.50), step(e, .16)); c *= .72 + .34 * t.g + .30 * (t.a - .4); c *= mix(.48, 1., lay) * mix(.52, 1., great) * mix(.84, 1., small); c = mix(c, vec3(.92,.86,.74), smoothstep(.30, 1.15, vR + (t.a - .5) * .8 + (t.g - .5) * .7) * .42);
    vec3 raw = c * vec3(1.10, 1.03, .96); float soil = smoothstep(.45, .85, fold + (t.a - .5) * .4) * .9 + .85 * smoothstep(.10, -.14, vP.y + (t.g - .5) * .3) + vK.x * smoothstep(.50, .30, texture2D(map, vec2(vP.x * 1.9 + vP.z * 1.5, vP.y * .30 + time * 1.2)).r) * .9; c = mix(c, vec3(.36,.255,.17) * (.6 + .8 * t.a), clamp(soil * (1. - .7 * vK.y), 0., .92));
    float r = texture2D(map, vec2(vP.x * 1.5 + vP.z * 1.1 + t.a * .02, vP.y * .55) + vS * 1.7).r, root = smoothstep(.030, .012, abs(r - .47)) * smoothstep(.46, .16, vP.y + t.g * .1); c = mix(c, mix(vec3(.30,.20,.12), vec3(.68,.52,.35), smoothstep(-.02, .02, r - .47)), root * .85);
    c = mix(c, mix(vec3(.24,.30,.10), vec3(.46,.50,.20), t.a), smoothstep(.55, .95, N.y * .75 + t.g * .35 + (n - .5) * .9) * .75); c *= .72 + .48 * vO; if (inside) c = raw * (.70 + .5 * t.g); c = mix(c, c * vec3(1.28,1.36,1.52) + .05, vK.y);
  }
  c *= mix(1., mix(.80, 1.04, tiny) * (.62 + .46 * z.g + .34 * z.a), close);
  gl_FragColor = stand(c, N, vW, .03); gl_FragColor.rgb += pow(glow * (near > .5 ? exp(-d * .009) : 1.), vec3(2.2)) * 1.1;
#include <colorspace_fragment>
}`;
/** a left hand is a mirrored right one, so what looks at you there counts as a back: only the outside of either is drawn */
const OUT = 'void main(){ if (gl_FrontFacing == (fract(vH.y) > .1)) discard; ';
/** until the wave and the wind bring their own (js/looks/bones_tide.js) */
const WATER = /* glsl */`vec4 water(void){ vec3 V = normalize(cameraPosition - vW), N = normalize(vN); float n = texture2D(map, vP.xy * .8 + vec2(0., -time * .45) + vS).r, m = texture2D(map, vP.zy * 2.1 + vec2(time * .21, -time * .9)).r, f = pow(1. - abs(dot(N, V)), 2.), foam = smoothstep(.60, .82, n * .5 + m * .5 + .28 * smoothstep(.70, 1., vP.y) + .25 * max(vR, 0.)); vec3 c = mix(vec3(.03,.17,.19), vec3(.12,.46,.47), clamp(f + .5 * m - .1, 0., 1.)); return lit(mix(c, vec3(.80,.93,.92), foam), vF * fair(vW, .7, 2.2) * mix(.74, .95, max(f, foam)), .92); }`;
/** storm in the shape of a hand, of the same dust as the whirlwind (js/looks/bones_tide.js): sand at the finger tips, grey as clouds towards the wrist, which is lost in the sky. Its streaks run round it aslant, k[0]: how much more. What there is of it (fade) goes in shreds */
const WIND = /* glsl */`vec4 wind(void){
  vec3 N = normalize(vN), V = normalize(cameraPosition - vW); if (dot(N, V) < 0.) N = -N; float x = vP.x + vP.z * .6 + vP.y * (.9 + vK.x), y = vP.y, n = texture2D(map, vec2(x * .9 + vS, y * .34 + time * .20)).r, m = texture2D(map, vec2(x * 2.3 + vS * 3. - vP.z * .8, y * .62 + time * .62)).r, t = texture2D(map, vec2(x * 5.2 - vS + vP.z, y * 1.25 + time * 1.25)).r, d = n * .26 + m * .50 + t * .24;
  float there = vF * smoothstep(-.22, .26, y + (n - .5) * .6), a = smoothstep(.02, .90, dot(N, V) + (n - .5) * .70 + (t - .5) * .50) * smoothstep(0., .16, there * 1.02 - (d - .18) * 1.2) * mix(.45, 1., smoothstep(.30, .48, d)) * .95 * fair(vW, 1.4, 4.4); if (a < .01) discard;
  vec3 c = mix(mix(vec3(.80,.70,.55), vec3(.80,.745,.65), smoothstep(0., .35, 1. - y)), vec3(.60,.63,.675), smoothstep(.35, 1.05, 1. - y)); N = normalize(N + vec3(m - .5, (n - .5) * .6, t - .5) * .7); c *= mix(.58, 1.08, smoothstep(.36, .54, d)) * (.76 + .28 * max(dot(N, vec3(-.601, .621, .501)), 0.) + .06 * N.y) * mix(.60, 1., vO); return lit(mix(c, c * 1.25 + .04, smoothstep(.56, .64, d)), a, .95); }`;

/** Storm has no edges: the shape without its folds, every triangle cut in four and the whole rounded off (after Loop), with normals of its own */
function soft(q) {
  const at = new Map(), of = [], P = [], T = [], E = new Map(), I = [], key = (a, b) => Math.min(a, b) * 1e4 + Math.max(a, b); for (let i = 0; i < q.P.length; i += 4) { const k = [0, 1, 2].map(j => Math.round(q.P[i + j] * 4e3)).join(); if (!at.has(k)) { at.set(k, P.length); P.push([q.P[i], q.P[i + 1], q.P[i + 2], 0, 0]); } const j = at.get(k); P[j][3] += q.P[i + 3]; P[j][4]++; of.push(j); }
  for (const p of P) p[3] /= p.pop(); for (let i = 0; i < q.I.length; i += 3) { const t = [0, 1, 2].map(k => of[q.I[i + k]]); if (new Set(t).size === 3) T.push(t); }
  const n = P.length, sum = P.map(() => [0, 0, 0, 0, 0]); for (const t of T) t.forEach((a, k) => { const b = t[(k + 1) % 3], c = t[(k + 2) % 3], j = key(a, b); if (!E.has(j)) { E.set(j, P.length); P.push([0, 1, 2, 3].map(i => (P[a][i] + P[b][i]) * .375)); for (const [u, v] of [[a, b], [b, a]]) { for (let i = 0; i < 4; i++) sum[u][i] += P[v][i]; sum[u][4]++; } } const m = P[E.get(j)]; for (let i = 0; i < 4; i++) m[i] += P[c][i] * .125; });
  for (let i = 0; i < n; i++) { const s = sum[i], b = s[4] === 3 ? 3 / 16 : 3 / 8 / s[4]; P[i] = P[i].map((v, k) => v * (1 - b * s[4]) + s[k] * b); }
  for (const [a, b, c] of T) { const u = E.get(key(a, b)), v = E.get(key(b, c)), w = E.get(key(c, a)); I.push(a, u, w, u, b, v, w, v, c, u, v, w); }
  const N = P.map(() => [0, 0, 0, 0]); for (let i = 0; i < I.length; i += 3) { const [a, b, c] = [P[I[i]], P[I[i + 1]], P[I[i + 2]]], u = b.map((v, k) => v - a[k]), w = c.map((v, k) => v - a[k]); [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]].forEach((v, k) => { for (let j = 0; j < 3; j++) N[I[i + j]][k] += v; }); }
  return { P: new Float32Array(P.flat()), N: new Float32Array(N.flatMap(v => { const l = Math.hypot(...v) || 1; return v.map(k => k / l); })), I: new Uint16Array(I) };
}

/** the pieces a hand breaks into: the triangles round n places far from each other, with what is broken closed behind them */
function pieces(P, N, I, S, core) {
  const T = I.length / 3, of = new Int32Array(T), key = i => `${Math.round(P[i * 4] * 4e3)},${Math.round(P[i * 4 + 1] * 4e3)},${Math.round(P[i * 4 + 2] * 4e3)}`; for (let t = 0; t < T; t++) { let b = 1e9; const c = [0, 1, 2].map(k => (P[I[t * 3] * 4 + k] + P[I[t * 3 + 1] * 4 + k] + P[I[t * 3 + 2] * 4 + k]) / 3); S.forEach((s, j) => { const d = (s[0] - c[0]) ** 2 + (s[1] - c[1]) ** 2 + (s[2] - c[2]) ** 2; if (d < b) { b = d; of[t] = j; } }); }
  const oP = [], oN = [], oC = [], oI = [], mid = S.map(() => [0, 0, 0, 0]), sat = S.map(() => new Map()), rim = S.map(() => new Map()), num = S.map((s, j) => (j * .618034 + .13) % 1);
  for (let t = 0; t < T; t++) { const m = mid[of[t]]; for (let k = 0; k < 3; k++) { const i = I[t * 3 + k] * 4; m[0] += P[i]; m[1] += P[i + 1]; m[2] += P[i + 2]; m[3]++; } } for (const m of mid) if (m[3]) for (let k = 0; k < 3; k++) m[k] /= m[3]; const out = S.map(() => [0, 0, 0]), wide = S.map(() => [0, 0]), tip = []; for (let t = 0; t < T; t++) { const m = mid[of[t]], w = wide[of[t]], q = out[of[t]]; for (let k = 0; k < 3; k++) { const i = I[t * 3 + k] * 4; w[0] += Math.hypot(P[i] - m[0], P[i + 1] - m[1], P[i + 2] - m[2]); w[1]++; for (let c = 0; c < 3; c++) q[c] += N[i + c]; } }
  S.forEach((_, j) => { const [d, n] = wide[j], r = n ? d / n : 0, m = mid[j], q = out[j].map(v => n ? v / n * r : 0); tip[j] = [0, 1, 2].map(k => m[k] - q[k] * 1.2); for (let k = 0; k < 3; k++) m[k] -= q[k] * .5; num[j] = num[j] * .99 + Math.floor(r * 1000); });
  const add = (j, p, o, n, e) => { oP.push(p[0], p[1], p[2], o); oN.push(n[0], n[1], n[2], e); oC.push(mid[j][0], mid[j][1], mid[j][2], num[j]); return oP.length / 4 - 1; };
  for (let t = 0; t < T; t++) { const j = of[t]; for (let k = 0; k < 3; k++) { const i = I[t * 3 + k], n = I[t * 3 + (k + 1) % 3]; if (!sat[j].has(i)) sat[j].set(i, add(j, [P[i * 4], P[i * 4 + 1], P[i * 4 + 2]], P[i * 4 + 3], [N[i * 4], N[i * 4 + 1], N[i * 4 + 2]], N[i * 4 + 3])); oI.push(sat[j].get(i)); const a = key(i), b = key(n); rim[j].has(b + '|' + a) ? rim[j].delete(b + '|' + a) : rim[j].set(a + '|' + b, [i, n]); } }
  if (core) S.forEach((s, j) => { if (!mid[j][3]) return; const c = tip[j]; for (const [a, b] of rim[j].values()) { const A = [0, 1, 2].map(k => P[a * 4 + k]), B = [0, 1, 2].map(k => P[b * 4 + k]), u = A.map((v, k) => v - c[k]), w = B.map((v, k) => v - c[k]), n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]], l = Math.hypot(...n) || 1, f = n.reduce((d, v, k) => d + v * ((A[k] + B[k] + c[k]) / 3 - mid[j][k]), 0) < 0 ? -1 : 1, q = n.map(v => v / l * f), [E, F] = f < 0 ? [B, A] : [A, B]; oI.push(add(j, E, .3, q, -2), add(j, F, .3, q, -2), add(j, c, .1, q, -2)); } });
  return { P: new Float32Array(oP), N: new Float32Array(oN), C: new Float32Array(oC), I: new Uint16Array(oI) };
}

export class Hands {
  /** own: { water, wind }, the text of the shaders for those two, see WATER and WIND */
  constructor(board, own = {}) { this.board = board; this.sets = []; this.until = 0; this.own = own; this.rock = { value: plates() }; this.ready = (early || grab(FILE)).then(b => this.build(b)).catch(e => console.warn('no giant hands:', e.message)); }
  build(buf) {
    const n = new Uint32Array(buf, 0, 1)[0], J = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n))), o = 4 + n, s = this.board.spells, rock = this.rock;
    const all = [['rock', ROCK, -1, { side: THREE.DoubleSide }], ['water', IN + (this.own.water || WATER) + OUT + 'gl_FragColor = water();\n#include <colorspace_fragment>\n}', 6, { side: THREE.DoubleSide, forceSinglePass: true, transparent: true, depthWrite: true, ...SOFT }], ['wind', IN + (this.own.wind || WIND) + OUT + 'gl_FragColor = wind();\n#include <colorspace_fragment>\n}', 5.8, { side: THREE.DoubleSide, forceSinglePass: true, transparent: true, depthWrite: true, ...SOFT }]];
    for (const shape of ['fist', 'open']) {
      const L = J[shape].map(q => { const p = new Int16Array(buf, o + q.p, q.v * 4), m = new Int8Array(buf, o + q.n, q.v * 4); return { P: Float32Array.from(p, (v, i) => v / 32767 * (i % 4 < 3 ? q.s : 1)), N: Float32Array.from(m, v => v / 127), I: new Uint16Array(buf, o + q.i, q.t * 3) }; }), A = L[0], S = [[A.P[0], A.P[1], A.P[2]]]; while (S.length < 26) { let b = -1, w = 0; for (let i = 0; i < A.P.length; i += 4) { let d = 9; for (const c of S) d = Math.min(d, (A.P[i] - c[0]) ** 2 + (A.P[i + 1] - c[1]) ** 2 + (A.P[i + 2] - c[2]) ** 2); if (d > b) { b = d; w = i; } } S.push([A.P[w], A.P[w + 1], A.P[w + 2]]); }
      L.forEach((q, far) => { const hard = pieces(q.P, q.N, q.I, S, far ? null : [0, 0, 0]); for (const [name, fs, order, opt] of all) { const air = name === 'wind' && shape === 'open' && soft(q), g = air ? pieces(air.P, air.N, air.I, S) : hard;
        const G1 = new THREE.InstancedBufferGeometry(); const at = new THREE.InterleavedBuffer(g.P, 4); G1.setAttribute('position', new THREE.InterleavedBufferAttribute(at, 3, 0)); G1.setAttribute('aO', new THREE.InterleavedBufferAttribute(at, 1, 3)); G1.setAttribute('aN', new THREE.BufferAttribute(g.N, 4)); G1.setAttribute('aC', new THREE.BufferAttribute(g.C, 4)); G1.setIndex(new THREE.BufferAttribute(name === 'rock' || far || air ? g.I : g.I.slice(0, q.I.length), 1)); const b = new THREE.InstancedInterleavedBuffer(new Float32Array(MOST * SLOTS * 4), SLOTS * 4).setUsage(THREE.DynamicDrawUsage); for (let i = 0; i < SLOTS; i++) G1.setAttribute('i' + 'ABCDE'[i], new THREE.InterleavedBufferAttribute(b, 4, i * 4)); G1.instanceCount = 0;
        const mt = new THREE.ShaderMaterial({ name: 'hand ' + name, defines: { CALMS: name === 'wind' ? '3.' : 'all_twins', MID: shape === 'open' ? '.38' : '0.', ...(shape === 'open' ? { BEND: 1 } : {}) }, uniforms: { clip: G.clip, time: G.time, near: s.near, map: s.map, lightMap: W.lightMap, rock, open: { value: new THREE.Vector2(.5, 1.1) } }, vertexShader: VS, fragmentShader: HEAD + (name === 'rock' ? IN : '') + fs, ...opt }), m = new THREE.Mesh(G1, mt), front = name === 'wind' ? new THREE.Mesh(G1, new THREE.ShaderMaterial({ name: 'front of wind', defines: mt.defines, uniforms: mt.uniforms, vertexShader: VS, fragmentShader: HEAD + fs.replace('gl_FragColor = wind();', 'gl_FragColor = wind(); if (gl_FragColor.a < .30) discard;'), ...opt, colorWrite: false, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 2 })) : null; if (front) { front.frustumCulled = front.matrixAutoUpdate = front.visible = false; front.renderOrder = order - .01; this.board.add(front); }          /* laid down first: through the torn outside nobody looks into the roots of its fingers */ m.frustumCulled = false; m.matrixAutoUpdate = false; m.renderOrder = order; m.visible = false; this.board.add(m); this.sets.push({ shape, name, far, m, front, b, n: 0 });
      } });
    }
    this.at = Object.fromEntries(this.sets.map(q => [q.shape + q.name + q.far, q])); this.until = this.board.t + .5;
  }
  /** One hand in this very picture. shape: 'fist' or 'open', kind: 'fire', 'stone', 'water' or 'wind'. An open hand stands on its wrist (x, y, z), `up` is where its fingers point and `to` where its palm looks. A fist has its middle there, `to` is where the knuckles point and `up` where the back of the hand looks.
      size: from the wrist to the finger tips, in paces. curl: how far the fingers roll in. fall: seconds since it broke, burst: how fast its pieces fly. heat: how it glows. fade: how much of it there is. k: four numbers of its own (stone: how much soil runs off it, how pale it is, wind: how much more aslant its streaks run, how far it is wrung, how much of a funnel it is) */
  put(shape, kind, x, y, z, { size = 3, to = [0, 0, 1], up = [0, 1, 0], left = false, curl = 0, spread = 0, fall = 0, burst = 0, heat = 1, fade = 1, seed = 0, k = null } = {}) {
    const q = this.at && this.at[shape + (KIND[kind] < 2 ? 'rock' : kind) + this.level(x, y, z, size)]; if (!q || q.n >= MOST || size <= 0 || fade <= 0) return; if (kind === 'wind') W.around.now = true; /* it is calm before your eyes also when it comes alone, see CALM in js/gfx.js */ Z.set(...to); Y.set(...up); if (shape === 'open') { Y.normalize(); X.crossVectors(Y, Z).normalize(); Z.crossVectors(X, Y); } else { Z.normalize(); X.crossVectors(Y, Z).normalize(); Y.crossVectors(Z, X); }
    Q.setFromRotationMatrix(M.makeBasis(X, Y, Z)); const a = q.b.array, o = q.n++ * SLOTS * 4; a[o] = x; a[o + 1] = y; a[o + 2] = z; a[o + 3] = size; a[o + 4] = Q.x; a[o + 5] = Q.y; a[o + 6] = Q.z; a[o + 7] = Q.w; a[o + 8] = curl; a[o + 9] = fall; a[o + 10] = burst; a[o + 11] = heat; for (let i = 0; i < 4; i++) a[o + 12 + i] = k ? k[i] || 0 : 0; a[o + 16] = fade; a[o + 17] = seed; a[o + 18] = KIND[kind] + (left ? 8 : 0); a[o + 19] = spread;
  }
  level(x, y, z, size) { const b = this.board, e = b.eye; return b.fp && Math.hypot(x - e.x, y - e.y, z - e.z) < 5 + size * 3.2 ? 0 : 1; }
  clear() { this.until = this.board.t + .5; }
  /** once a picture, after everybody has said theirs. For a moment at the beginning of a match all of them are drawn empty, so nothing has to be prepared in a fight */
  frame() { const warm = this.board.t < this.until; for (const q of this.sets) { if (!q.n && warm) { q.b.array.fill(0, 0, SLOTS * 4); q.n = 1; } q.m.visible = q.n > 0; if (q.front) q.front.visible = q.m.visible; q.m.geometry.instanceCount = q.n; if (q.n) { q.b.clearUpdateRanges(); q.b.addUpdateRange(0, q.n * SLOTS * 4); q.b.needsUpdate = true; } q.n = 0; } }
}
