// The skeleton mage goes to pieces in his own wave: skull, ribs, hips and both gloves tumble along in the water, and at the end they jump back together, gloves first. Everything between them (arms, legs, coat) draws in to the nearest piece and grows out of it again.
// It is his own drawn body, moved bone by bone after its motion has been worked out (js/field.js), so it costs nothing more to draw.
import { THREE } from '../gfx.js';
/** seconds from the end of the wave until every bone is in its place */
export const KNIT = .35;
const V = () => new THREE.Vector3(), Q = () => new THREE.Quaternion(), C = V(), P = V(), N = V(), q0 = Q(), q1 = Q(), e = new THREE.Euler(), M = new THREE.Matrix4(), sm = (v, a, b) => { v = Math.min(1, Math.max(0, (v - a) / (b - a))); return v * v * (3 - 2 * v); }, { sin, cos } = Math;
/** The pieces: the bone each hangs on, how far its middle lies from that joint (T-pose, metres), when it breaks loose, and when it is on its way back.
    way: where it is in the wave (across, up, ahead) and how it is turned, t seconds after he became water. The gloves go like the arms of a swimmer, the skull looks ahead */
const PIECES = [
  { b: 9, at: [.09, 0, .01], out: .03, back: [0, .13], way: t => { const w = 9 * t; P.set(.50 + .06 * cos(w), .86 + .42 * sin(w + 1.2), .86 - .44 * cos(w + 1.2)); e.set(-w - .4, -.5, 1.1); } },
  { b: 13, at: [-.09, 0, .01], out: .05, back: [.02, .15], way: t => { const w = 9 * t; P.set(-.52 - .06 * cos(w), .86 - .42 * sin(w + 1.2), .86 + .44 * cos(w + 1.2)); e.set(-w + 2.7, .5, -1.1); } },
  { b: 5, at: [0, .10, .02], out: 0, back: [.07, .24], way: t => { P.set(.08 + .16 * sin(t * 7), .92 + .13 * sin(t * 11 + 1), 1.06 + .10 * cos(t * 9)); e.set(.35 * sin(t * 8), .5 * sin(t * 6 + .5), .75 * sin(t * 9 + 1)); } },
  { b: 3, at: [0, .06, .01], out: .02, back: [.10, .29], way: t => { const w = 7 * t; P.set(-.18, .62 + .16 * sin(w), .74 - .18 * cos(w)); e.set(w + .6, .4, .7 * sin(w)); } },
  { b: 0, at: [0, .02, 0], out: .04, back: [.14, KNIT], way: t => { const w = 8 * t; P.set(.26, .42 + .16 * cos(w), .42 + .20 * sin(w)); e.set(w * 1.2, 1, .5); } }];
/** which piece every bone goes with, and whether it stays as it is or draws in: hood and hair belong to the skull, fingers to their gloves, the collar (nape) to the ribs. own: seen from inside, arms go with their gloves */
function parts(c, own) { const k = own ? 'mine' : 'all'; c.apart ||= {}; if (c.apart[k]) return c.apart[k]; const of = b => PIECES.findIndex(p => p.b === b); return c.apart[k] = c.par.map((_, i) => { if (own && i > 6 && i < 14 && i !== 10) return [i < 10 ? 0 : 1, i === 9 || i === 13]; for (let b = i; b >= 0; b = c.par[b]) { const n = of(b); if (n >= 0) return [n, n < 3 || b === i || c.names[i - c.nb0] === 'nape']; } return [4, false]; }); }
/** Moves the matrices of an actor whose `surf` counts the seconds since he became water (t) and since he is out of it (end, below 0: not yet). own: you look out of his eyes. Then your gloves stay where your hands are, but as water, and the rest of you is gone */
export function apart(a, own) {
  const c = a.ch, S = a.surf, m = a.m, J = c.J; if (!c.human) return; const of = parts(c, own), D = [];
  PIECES.forEach((p, n) => {
    const b = p.b, o = b * 12, x = J[b * 3] + p.at[0], y = J[b * 3 + 1] + p.at[1], z = J[b * 3 + 2] + p.at[2], k = S.end < 0 ? sm(S.t, p.out, p.out + .11) : 1 - sm(S.end, ...p.back), still = own && n < 2;
    C.set(a.p[b * 3], a.p[b * 3 + 1], a.p[b * 3 + 2]); q0.set(a.q[b * 4], a.q[b * 4 + 1], a.q[b * 4 + 2], a.q[b * 4 + 3]); C.add(N.set(x - J[b * 3], y - J[b * 3 + 1], z - J[b * 3 + 2]).applyQuaternion(q0)); p.way(S.t); if (own) P.set(0, .35, -.25);          // down out of sight
    const T = still ? C.clone() : P.clone().lerp(C, 1 - k); if (!still && S.end >= 0) T.y += .30 * sin(k * 3.1416); q1.setFromEuler(e).multiply(q0.invert()); q0.identity().slerp(q1, still || own ? 0 : k); D.push({ E: M.makeRotationFromQuaternion(q0).elements.slice(), C: C.clone(), T, s: 1 - sm(k, 0, .75) });
  });
  // seen from inside his gloves turn to water where they are (js/looks/bones_tide.js), and his sleeves slip out of them, back out of sight, and up into them again. dry: how big the gloves are, arm: how far up the sleeves are
  const out = S.end < 0, dry = out ? S.t < .09 ? 1 - .3 * sm(S.t, 0, .09) : 0 : S.end > .03 ? .7 + .3 * sm(S.end, .03, .10) : 0, arm = out ? 1 - sm(S.t, 0, .07) : sm(S.end, .06, .19);
  for (let i = 0; i < of.length; i++) {
    const [n, whole] = of[i], { E, C, T, s } = D[n], k = own ? n > 1 ? s : dry : whole ? 1 : s, o = i * 12;
    if (own && n < 2 && !whole && dry) { const h = PIECES[n].b; N.set(a.p[h * 3 - 6] - a.p[h * 3], a.p[h * 3 - 5] - a.p[h * 3 + 1], a.p[h * 3 - 4] - a.p[h * 3 + 2]).normalize().multiplyScalar(.8 * (1 - arm)); m[o + 3] += N.x; m[o + 7] += N.y - .25 * (1 - arm); m[o + 11] += N.z; continue; }
    for (let j = 0; j < 4; j++) { const t = j === 3, x = m[o + j] - (t ? C.x : 0), y = m[o + 4 + j] - (t ? C.y : 0), z = m[o + 8 + j] - (t ? C.z : 0); m[o + j] = (E[0] * x + E[4] * y + E[8] * z) * k + (t ? T.x : 0); m[o + 4 + j] = (E[1] * x + E[5] * y + E[9] * z) * k + (t ? T.y : 0); m[o + 8 + j] = (E[2] * x + E[6] * y + E[10] * z) * k + (t ? T.z : 0); }
  }
}
