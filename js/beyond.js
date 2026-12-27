// The land beyond the rim, where nobody can walk. It goes on where the ground of the field ends, rises into hills under wood and ends before the mountains that are painted on the sky: one mesh, and rows of trees on it, which js/field.js draws together with all its other far trees. So from no place on the field one sees the world end.
import { THREE } from './gfx.js';
import { U, mat } from './world.js';
/** in paces from the middle: rows of points round the field, a square at first (the ground of js/ground.js ends at 128, the first row lies under it), then rounder and rounder. How many points a row has */
const RINGS = [121, 128.3, 135, 144, 157, 175, 200, 235, 285, 340, 400], ROUND = 96;
/** rows of trees: how far out, how far from one to the next, how large. The first two stand on the ground of the field. Only behind the two homes one looks out freely, elsewhere the trees at the rim stand before them: there every other one is left out */
const ROWS = [[116.5, 5, 1], [122, 5, 1.05], [128.6, 5, 1.1], [135.5, 5.2, 1.1], [143, 5.5, 1.1], [152, 6, 1.15], [163, 7, 1.2], [178, 8.5, 1.25], [200, 11, 1.35], [235, 14, 1.45], [285, 18, 1.6], [336, 23, 1.7]];
const step = (a, b, v) => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); }, { sin, hypot, abs, max } = Math;
/** 0 to 1: long quiet hills */
const hill = (x, z) => .5 + .25 * sin(x * .023 + z * .011 + 1.1) + .17 * sin(z * .031 - x * .017 + 4) + .1 * sin(x * .061 + 2.2) * sin(z * .053 + .7);
/** a place s out, u: how far round, from 0 to 4 */
const spot = (u, s) => { const n = ((u | 0) + 4) % 4, t = (u - Math.floor(u)) * 2 - 1, [a, b] = [[t, -1], [1, t], [-t, 1], [-1, -t]][n], k = step(140, 330, s), l = hypot(a, b), m = 1 - k + k * 1.03 / l; return [a * s * m, b * s * m]; };
const VS = `attribute vec3 nrm; varying vec3 vW; varying vec3 vN; void main(){ vW = position; vN = nrm; gl_Position = projectionMatrix * viewMatrix * vec4(position, 1.); }`, FS = `
uniform sampler2DArray tiles; uniform sampler2D macro, detail; varying vec3 vW; varying vec3 vN; void main(){
  float s = max(abs(vW.x), abs(vW.z)) / U, sd = sideOf(vW); bool dusk = sd > .5; float a = texture2D(detail, vW.xz * .019).r, b = texture2D(detail, vW.zx * .071 + .3).r, n = a * .55 + b * .45, k = smoothstep(118., dusk ? 132. : 146., s + (a - .5) * 20.), wood = smoothstep(150., 215., s + (b - .5) * 40.); vec3 N = normalize(vN);
  /* at the rim the painted ground as if in a mirror, then the floor of a wood, and far out the crowns of one: light on top, dark between them */
  vec3 t = texture(tiles, vec3(vW.xz * .37, dusk ? 5. : 0.)).rgb * texture(tiles, vec3(vW.zx * .083, dusk ? 5. : 0.)).rgb * 21.8, g = texture2D(macro, edgeUv(vW)).rgb, f = mix(mix(vec3(.052,.062,.026), vec3(.148,.152,.066), n), mix(vec3(.074,.078,.096), vec3(.166,.166,.194), n), sd), o = mix(g, f, k) * mix(vec3(1.), t, .7);
  float cl = smoothstep(.86, .70, N.y); if (cl > .01) { vec2 q = abs(N.x) > abs(N.z) ? vW.zy : vW.xy; o = mix(o, (dusk ? vec3(.100,.100,.122) : vec3(.178,.16,.124)) * texture(tiles, vec3(q * .19, 6.)).rgb * 4.6, cl); }
  o = mix(o, mix(mix(vec3(.034,.054,.030), vec3(.150,.178,.070), smoothstep(.38, .62, n)), mix(vec3(.058,.063,.082), vec3(.160,.158,.184), smoothstep(.38, .62, n)), sd), wood);
  gl_FragColor = vec4(finish(air(o * (mix(gndCol, skyCol, N.y * .5 + .5) * (.62 + .5 * n) + keyCol * max(dot(N, keyDir), 0.) * mix(.55, .85, n)), vW)), 1.);
}`;
/** builds the land into field.root and gives back its trees: like the entries of field.trees, all of them pictures */
export function beyond(field, macro, tiles, detail) {
  const A = (x, z) => field.hAt(x, z), at = (x, z) => { const s = max(abs(x), abs(z)), k = Math.min(1, 114 / s), a = x * k, b = z * k, w = max(0, s - 128) * .55, along = abs(x) > abs(z) ? [0, 1] : [1, 0], g = step(126, 290, s); let e = 0; for (let i = -2; i <= 2; i++) e += A(a + along[0] * w * i / 2, b + along[1] * w * i / 2) / 5; return e * (1 - .35 * g) + g * (2 + 16 * hill(x, z)) - (s < 125 ? 1.4 : s < 129 ? .12 : 0); };
  const P = [], I = [], m = RINGS.length; for (let i = 0; i < ROUND; i++) for (const s of RINGS) { const [x, z] = spot(i * 4 / ROUND, s); P.push(x * U, at(x, z) * U, z * U); }
  for (let i = 0; i < ROUND; i++) for (let j = 0; j < m - 1; j++) { const a = i * m + j, b = (i + 1) % ROUND * m + j; if ((i + j) & 1) I.push(a, b, a + 1, a + 1, b, b + 1); else I.push(a, b, b + 1, a, b + 1, a + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); g.setAttribute('nrm', g.attributes.normal); g.deleteAttribute('normal'); const o = new THREE.Mesh(g, mat('beyond', VS, FS, { macro: { value: macro }, tiles: { value: tiles }, detail: { value: detail } })); o.frustumCulled = o.matrixAutoUpdate = false; o.renderOrder = .75; field.root.add(o);
  // a tree stands on the triangles as they are drawn, not on the hills they are cut from
  const T = []; let q = 7; const r = () => (q = q * 16807 % 2147483647) / 2147483647, p = (i, j, a) => P[(i % ROUND * m + j) * 3 + a];
  for (const [far, gap, size] of ROWS) { const n = Math.round(8 * far * (1 - .2 * step(140, 330, far)) / gap); for (let i = 0; i < n; i++) {
    const u = (i + .5 + (r() - .5) * .75) / n * 4, s = far + (r() - .5) * gap * 1.1; let [x, z] = spot(u, s), y; const c = r(), few = r(), low = s < 170 && r() < .30; if (abs(x - z) < 13 && s < 160 /* the river goes on */ || few < .62 * step(.35, .6, abs(x + z) / (abs(x) + abs(z)))) continue;
    if (s < 127.5) y = A(x, z) * U; else { let j = 1; while (j < m - 2 && RINGS[j + 1] < s) j++; const k = max(0, (s - RINGS[j]) / (RINGS[j + 1] - RINGS[j])), v = u / 4 * ROUND, a = v | 0, f = v - a, on = c => (p(a, j, c) * (1 - f) + p(a + 1, j, c) * f) * (1 - k) + (p(a, j + 1, c) * (1 - f) + p(a + 1, j + 1, c) * f) * k; x = on(0) / U; y = on(1); z = on(2) / U; }
    const side = +(x > z), l = r(); T.push({ x: x * U, y: y - .3, z: z * U, r: r() * 6.28, s: size * (low ? 1.5 : .82 + .36 * r()), k: low ? 12 + (c > .5) : c < .58 ? 4 + (r() * 3 | 0) : side ? 7 + (r() * 3 | 0) : r() * 4 | 0, t: l < .62 ? 1 : l < .92 ? 3 : 2, side }); } }
  return T;
}
