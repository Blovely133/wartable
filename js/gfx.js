// Shared look: mesh loading, textures and the shaders every piece on the board uses.
import * as THREE from '../vendor/three.module.min.js';
export const G = { clip: { value: new THREE.Vector4(0, .8, 0, .85) }, boardInv: { value: new THREE.Matrix4() }, fogMap: { value: null }, keyDir: { value: new THREE.Vector3(-.52, .76, .39).normalize() }, time: { value: 0 }, heroSpot: { value: new THREE.Vector4() }, flatView: { value: 0 }, camRight: { value: new THREE.Vector3(1, 0, 0) }, camUp: { value: new THREE.Vector3(0, 1, 0) }, hMap: { value: null }, hOn: { value: 0 } };
const COMMON = /* glsl */`
uniform vec4 clip; uniform mat4 boardInv; uniform sampler2D fogMap; uniform vec3 keyDir; uniform float time; uniform vec4 heroSpot; uniform float flatView; uniform vec3 camRight; uniform vec3 camUp;
float tableFade(vec3 w, float soft){ return clip.w <= 0. ? 1. : 1. - smoothstep(clip.w - soft, clip.w, distance(w.xz, clip.xz)); }
vec3 litBy(vec3 n){ float k = dot(n, keyDir) * .5 + .5; return mix(vec3(.30,.27,.38), vec3(.56,.64,.80), n.y * .5 + .5) + vec3(1.36,1.20,.94) * k * k; }
float glowOf(vec3 c){ return smoothstep(.95, 1.5, max(c.r, max(c.g, c.b))); }
const vec3 DIM = vec3(.42,.46,.62);
`;
const PIECE = /* glsl */`
attribute vec3 aColor; attribute vec2 aInfo; attribute vec2 aPivot; uniform float S; uniform float CR;
uniform float rich; vec3 pieceColor(){ return pow(aColor * aColor * CR, vec3(rich)); }
`;
const END = '\n#include <colorspace_fragment>\n';
export const mats = {};
function mat(name, vs, fs, uniforms = {}, opt = {}) { return new THREE.ShaderMaterial({ name, uniforms: { ...G, ...uniforms }, vertexShader: COMMON + (opt.piece === false ? '' : PIECE) + vs, fragmentShader: COMMON + fs.replace(/}\s*$/, END + '}'), ...opt.params }); }
const T = { transparent: true, depthWrite: false };

export const unitMat = (S, CR, team, building, rich = 1.55) => mat('unit', `
attribute vec4 iAct; attribute vec3 iTint; uniform vec3 teamColor; uniform float building; varying vec3 vT; varying vec3 vR;
mat2 r2(float a){ float s = sin(a), c = cos(a); return mat2(c, s, -s, c); }
void turn(inout vec3 p, inout vec3 n, vec2 v, float a){ mat2 m = r2(a); p.yz = m * (p.yz - v) + v; n.yz = m * n.yz; }
void main(){
  float part = aInfo.x; vec3 p = position * S, n = normal; vec2 pv = aPivot * 8.; float ph = iAct.x, amp = iAct.y, act = iAct.z, t = time + float(gl_InstanceID) * .37;
  if (building > .5) { if (part == 7.) { mat2 m = r2(time * .5); p.xz = m * p.xz; n.xz = m * n.xz; p.y += sin(time * 1.3) * .12; } }
  else {
    float sw = sin(ph) * amp, raise = 0., lean = 0., off = 0.;
    if (act > 0. && act <= 1.) { float up = smoothstep(0., .38, act) * (1. - smoothstep(.42, .56, act)), hit = smoothstep(.42, .54, act) * (1. - smoothstep(.62, 1., act)); raise = up * 1.5 - hit * .75; lean = -up * .16 + hit * .3; off = up * .3 - hit * .2; }
    else if (act > 1.) { float c = sin(min((act - 1.) * 1.25, 1.) * 3.14159); raise = c * 1.9; off = c * 1.7; lean = -c * .14; }
    float br = sin(t * 2.1) * .02;
    if (part == 1. || part == 9.) turn(p, n, pv, sw * .62); else if (part == 2. || part == 8.) turn(p, n, pv, -sw * .62);
    else {
      if (part == 3.) turn(p, n, pv, -sw * .38 - off - br * 2.); else if (part == 4.) turn(p, n, pv, sw * .30 - raise + br * 2.); else if (part == 5.) turn(p, n, pv, -lean * .6 + br);
      else if (part == 6.) { float d = max(0., pv.x - p.y); p.z -= d * (amp * .45 + .06 * sin(t * 2.7 + d * 2.)); p.x += d * .07 * sin(t * 2.1 + d * 3.); p.y += d * amp * .16; }
      else if (part == 7.) { mat2 m = r2(t * 1.4); p.xz = m * p.xz; n.xz = m * n.xz; p.y += sin(t * 2. + p.x) * .05; }
      p.y += abs(cos(ph)) * amp * .09 + br * p.y * .4; turn(p, n, vec2(.6, 0.), lean + amp * .09);
    }
  }
  mat4 M = modelMatrix * instanceMatrix; vec3 o = M[3].xyz; p *= tableFade(o, .05); vec3 wn = normalize(mat3(M) * n); vec4 w = M * vec4(p, 1.);
  vec3 c = pieceColor(); c = mix(c, teamColor * c, aInfo.y / 255.) * iTint; float g = glowOf(c); vec3 v = normalize(cameraPosition - w.xyz); float rm = pow(1. - clamp(dot(wn, v), 0., 1.), 3.);
  vR = mix(vec3(.20,.24,.32), teamColor, .55) * rm * .55 * (1. - g); vT = c * mix(litBy(wn), vec3(1.15), g); vT = mix(vT, vec3(1.5,1.35,1.2), smoothstep(.35, 1., iAct.w) * .32);
  if (building > .5) { vec3 b = (boardInv * vec4(o, 1.)).xyz; vT *= mix(DIM, vec3(1.), smoothstep(.3, .8, texture2D(fogMap, (b.xz + 60.) / 120.).r)); }
  gl_Position = projectionMatrix * viewMatrix * w;
}`, `varying vec3 vT; varying vec3 vR; void main(){ gl_FragColor = vec4(vT + vR, 1.); }`, { S: { value: S }, CR: { value: CR }, teamColor: { value: new THREE.Color(team) }, building: { value: building ? 1 : 0 }, rich: { value: rich } });

export const propMat = (S, CR, sway, tint) => mat('prop', `
uniform float sway; varying vec3 vT; ${tint ? 'attribute vec3 iTint;' : ''}
void main(){
  mat4 M = modelMatrix * instanceMatrix; vec3 o = M[3].xyz, b = (boardInv * vec4(o, 1.)).xyz, p = position * S; float h = max(0., p.y - .5); p.xz += vec2(sin(time * 1.3 + b.x * .35 + b.z * .2), cos(time * 1.1 + b.z * .4)) * h * h * .018 * sway; p *= tableFade(o, .07);
  if (heroSpot.w > 0. && sway > .5 && sway < 1.5) p *= smoothstep(1.2, 4.6, distance(b.xz, heroSpot.xz)) * .55 + .45;
  vec3 wn = normalize(mat3(M) * normal), c = pieceColor() ${tint ? '* iTint' : ''}; float g = glowOf(c), f = smoothstep(.3, .8, texture2D(fogMap, (b.xz + 60.) / 120.).r);
  vT = c * mix(litBy(wn) * .88, vec3(1.), g) * (.92 + .16 * fract(b.x * 3.7 + b.z * 1.9)) * mix(DIM, vec3(1.), f); gl_Position = projectionMatrix * viewMatrix * M * vec4(p, 1.);
}`, `varying vec3 vT; void main(){ gl_FragColor = vec4(vT, 1.); }`, { S: { value: S }, CR: { value: CR }, sway: { value: sway }, rich: { value: 1.5 } });

export const groundMat = (ground, detail) => mat('ground', `varying vec3 vW; varying vec2 vB; varying vec2 vU; void main(){ vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; vB = position.xz; vU = (position.xz + 60.) / 120.; gl_Position = projectionMatrix * viewMatrix * w; }`,
  `uniform sampler2D ground, detail; varying vec3 vW; varying vec2 vB; varying vec2 vU; void main(){ float d = clip.w > 0. ? distance(vW.xz, clip.xz) - clip.w : -1.; if (d > 0.) discard; vec3 c = texture2D(ground, vU).rgb; float k = texture2D(detail, vB / 7.).r * .6 + texture2D(detail, vB / 2.3).r * .4; c *= .62 + .86 * k; c *= 1.24 * mix(vec3(.40,.44,.60), vec3(1.), smoothstep(.3, .8, texture2D(fogMap, vU).r)); c = mix(c, vec3(.30,.78,.74), smoothstep(-.022, 0., d) * .75); gl_FragColor = vec4(c, 1.); }`, { ground: { value: ground }, detail: { value: detail } }, { piece: false });
export const waterMat = detail => mat('water', `varying vec3 vW; varying vec2 vB; void main(){ vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; vB = position.xz; gl_Position = projectionMatrix * viewMatrix * w; }`,
  `uniform sampler2D detail; varying vec3 vW; varying vec2 vB; void main(){ if (clip.w > 0. && distance(vW.xz, clip.xz) > clip.w) discard; float t = (vB.x + vB.y) * .7071, s = (vB.x - vB.y) * .7071; s -= 1.3 * sin(t * .13) + .7 * sin(t * .31); if (abs(s) > 5.6) discard; vec2 q = vec2(t, s); float a = texture2D(detail, q * vec2(.045,.11) + vec2(-time * .022, 0.)).r, b = texture2D(detail, q * vec2(.08,.16) + vec2(-time * .035, time * .006)).r, n = a + b - 1., e = abs(s) + n * 1.6, foam = smoothstep(4., 4.7, e) + smoothstep(.17, .24, n);
  vec3 c = mix(mix(vec3(.045,.20,.24), vec3(.07,.34,.36), clamp(n * 2. + .5, 0., 1.)), vec3(.62,.86,.82), clamp(foam, 0., 1.) * .6); gl_FragColor = vec4(c * mix(vec3(.40,.44,.60), vec3(1.), smoothstep(.3, .8, texture2D(fogMap, (vB + 60.) / 120.).r)), (1. - smoothstep(4.4, 5.6, abs(s))) * .82); }`, { detail: { value: detail } }, { piece: false, params: T });
export const solidMat = (S, CR, dim, fall = 0, cut = false) => mat('solid', `uniform float dim, fall; varying vec3 vT; varying vec3 vW; void main(){ vec4 w = modelMatrix * vec4(position * S, 1.); vW = w.xyz; vec3 n = normalize(mat3(modelMatrix) * normal), c = pieceColor(), l = litBy(n) * dim; float g = smoothstep(.7, 1.2, max(c.r, max(c.g, c.b))), d = length(w.xz - clip.xz);
  l += vec3(.25,.62,.60) * fall * exp(-max(d - .9, 0.) * .9) * (.4 + .6 * clamp(-n.x * w.x - n.z * w.z + .4, 0., 1.)); l += vec3(.30,.70,.68) * fall * .5 * exp(-abs(d - 4.1) * 1.3) * exp(-abs(w.y - 1.) * .7); vT = c * mix(l, vec3(1.1 + .12 * sin(time * 5. + w.x * 9.)), g); if (fall > 0.) vT *= 1. - smoothstep(3.5, 9., d); gl_Position = projectionMatrix * viewMatrix * w; }`,
  `varying vec3 vT; varying vec3 vW; void main(){ ${cut ? 'if (clip.w > 0. && distance(vW.xz, clip.xz) > clip.w) discard;' : ''} gl_FragColor = vec4(vT, 1.); }`, { S: { value: S }, CR: { value: CR }, dim: { value: dim }, fall: { value: fall }, rich: { value: 1.7 } });

const BILL = `vec3 f = normalize(cameraPosition - o), r = normalize(cross(vec3(0.,1.,0.), f)), u = cross(f, r); if (flatView > .5) { r = camRight; u = camUp; }`;
/** Camera-facing quads placed by board position: health bars, glows and text share this layout. */
export const barMat = () => mat('bar', `attribute vec4 iPos; attribute vec4 iA; attribute vec4 iC; varying vec2 vU; flat varying vec4 vA; flat varying vec3 vC; void main(){ vA = iA; vC = iC.rgb; vU = uv; vec3 o = (modelMatrix * vec4(iPos.xyz, 1.)).xyz; float k = length(modelMatrix[0].xyz); ${BILL} vec2 q = (uv - .5) * vec2(iPos.w, iC.w) * k; gl_Position = projectionMatrix * viewMatrix * vec4(o + r * q.x + u * q.y, 1.); }`,
  `varying vec2 vU; flat varying vec4 vA; flat varying vec3 vC; void main(){ bool two = vA.y >= 0.; float bx = .018, by = two ? .07 : .14, sp = two ? .32 : 0.; vec3 k = vec3(.012,.010,.016); vec2 p = vU; if (p.x > bx && p.x < 1. - bx && p.y > by && p.y < 1. - by) { float x = (p.x - bx) / (1. - 2. * bx); if (p.y > sp + (two ? .04 : 0.)) { k = x < vA.x ? vC * (.72 + .5 * p.y) : vec3(.035,.03,.045); if (x >= vA.x - vA.z && x < vA.x) k = mix(k, vec3(.8,.9,1.), .75); if (vA.w > 1. && fract(x * vA.w) < .02 * vA.w && x < vA.x) k *= .45; } else if (two && p.y < sp) k = x < vA.y ? vec3(.10,.32,.85) : vec3(.03,.03,.06); } gl_FragColor = vec4(k, .94); }`, {}, { piece: false, params: { ...T, depthTest: false } });
/** Light that hides a little of what is behind it: src + dst * (1 - alpha). With alpha 0 it is plain added light, as on the war table. From inside, forty sparks on top of each other come out hardly brighter than one of them and keep their colour; simply added up they were a white wall before your eyes */
export const SOFT = { blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor };
export const glowMat = () => mat('glow', `attribute vec4 iPos; attribute vec4 iA; attribute vec4 iC; varying vec2 vU; flat varying vec4 vC; flat varying float vK; uniform float hOn; void main(){ vC = iC; vU = uv * 2. - 1.; vK = floor(iA.w / 16.); float st = iA.w - vK * 16.; vec3 o = (modelMatrix * vec4(iPos.xyz, 1.)).xyz; float k = length(modelMatrix[0].xyz); if (hOn > .5) { float nd = distance(o, cameraPosition); vC.a *= smoothstep(.35, 1.7, nd) * exp(-nd * .012) * .72; k *= .55 + .45 * smoothstep(.4, 2.4, nd); vC.a *= min(1., .42 * nd / max(iPos.w * k, .001)); } ${BILL} if (st > 0.) { vec3 ax = normalize(mat3(modelMatrix) * iA.xyz); u = ax * (1. + st); r = normalize(cross(ax, f)); } gl_Position = projectionMatrix * viewMatrix * vec4(o + (r * vU.x + u * vU.y) * iPos.w * k, 1.); }`,
  `uniform float hOn; varying vec2 vU; flat varying vec4 vC; flat varying float vK; void main(){ float d = length(vU), a = vK < .5 ? pow(max(0., 1. - d), 2.2) : vK < 1.5 ? max(0., 1. - d) * (.012 / (abs(vU.x * vU.y) + .012)) : pow(max(0., 1. - d), .9) * .8; if (hOn > .5) { vec3 o = pow(vC.rgb * a * vC.a * .92 + mix(vC.rgb, vec3(1.), .5) * pow(a, 5.) * vC.a * .40, vec3(1.75)); gl_FragColor = vec4(o, .78 * min(1., pow(max(o.r, max(o.g, o.b)), .4545))); } else gl_FragColor = vec4(vC.rgb * a * vC.a + vec3(1.) * pow(a, 4.) * vC.a * .7, 0.); }`, {}, { piece: false, params: { ...T, ...SOFT, side: THREE.DoubleSide } });
export const textMat = atlas => mat('text', `attribute vec4 iPos; attribute vec4 iA; attribute vec4 iC; varying vec2 vU; flat varying vec4 vC; void main(){ vC = iC; vU = vec2(iA.x + uv.x / 16., iA.y + (1. - uv.y) / 6.); vec3 o = (modelMatrix * vec4(iPos.xyz, 1.)).xyz; ${BILL} vec2 q = (vec2(iA.z, 0.) + uv - .5) * iA.w; gl_Position = projectionMatrix * viewMatrix * vec4(o + r * q.x + u * q.y, 1.); }`,
  `uniform sampler2D atlas; varying vec2 vU; flat varying vec4 vC; void main(){ vec4 t = texture2D(atlas, vU); if (t.a < .02) discard; gl_FragColor = vec4(mix(vec3(.02,.015,.03), vC.rgb, t.r), t.a * vC.a); }`, { atlas: { value: atlas } }, { piece: false, params: { ...T, depthTest: false } });
/** Flat marks on the ground. kinds: 0 shadow, 1 ring, 2 area with sweep, 3 arrow lane, 4 burst, 5 dashed range, 6 storm, 9 the rear of somebody: prog is the angle it opens to */
export const decalMat = () => mat('decal', `attribute vec4 iAct; attribute vec4 iC; varying vec2 vU; flat varying vec4 vQ; flat varying vec4 vC; uniform highp sampler2D hMap; uniform float hOn; float gh(vec2 p){ return texture2D(hMap, (p / .7 + 75.5) / 151.).r; } void main(){ vQ = iAct; vC = iC; vU = uv; mat4 M = modelMatrix * instanceMatrix; vC.a *= tableFade(M[3].xyz, .04); vec4 w = M * vec4(position, 1.); if (hOn > .5) { w.y += max(gh(w.xz), -.55) - max(gh(M[3].xz), -.55); vC.rgb *= 1.12; } gl_Position = projectionMatrix * viewMatrix * w; if (hOn > .5) gl_Position.z -= .0012 * gl_Position.w; }`,
  `varying vec2 vU; flat varying vec4 vQ; flat varying vec4 vC; void main(){ vec2 p = vU * 2. - 1.; float d = length(p), a = 0., px = .05 / max(vQ.z, .3), an = atan(p.y, p.x), y = 1. - vU.y;
  if (vQ.x < .5) a = (1. - smoothstep(.25, 1., d)) * .55; else if (vQ.x < 1.5) a = 1. - smoothstep(px * .5, px * 1.6, abs(d - .93));
  else if (vQ.x < 2.5) { a = (d < .95 ? .16 : 0.) + 1. - smoothstep(px * .6, px * 1.8, abs(d - .95)); a += (d < vQ.y * .95 ? .30 : 0.) + (1. - smoothstep(0., px * 2., abs(d - vQ.y * .95))) * .4 * step(.01, vQ.y); }
  else if (vQ.x < 3.5) { float e = abs(p.x); a = (e < .96 ? .18 : 0.) + (1. - smoothstep(.03, .10, abs(e - .92))) * .8; float ch = fract((1. - y) * vQ.z * .5 - time * 1.4 + e * .5); a += smoothstep(.75, 1., ch) * .35 * step(e, .9); a *= smoothstep(0., .06, 1. - y); }
  else if (vQ.x < 4.5) { float w = vQ.y; a = (1. - smoothstep(w - .28, w, d)) * smoothstep(w - .55, w - .05, d) * (1. - w) * 2.2; }
  else if (vQ.x < 5.5) a = (1. - smoothstep(px * .4, px * 1.4, abs(d - .97))) * step(.45, fract(an * 6.366 + time * .4)) + (d < .97 ? .035 : 0.);
  else if (vQ.x > 6.5 && vQ.x < 7.5) a = smoothstep(.97 - .7 / vQ.z, .97, d) * (1. - smoothstep(.97, .97 + px, d));
  else if (vQ.x > 8.5) { float q = abs(mod(an - vQ.y + 3.14159, 6.28318) - 3.14159); a = (1. - smoothstep(1.17, 1.22, q)) * (smoothstep(.2, .95, d) * .34 + (1. - smoothstep(px * .6, px * 2., abs(d - .95))) * .7) + (1. - smoothstep(px * .5, px * 1.5, abs(q - 1.222) * d)) * step(.3, d) * .6; }
  else a = (1. - smoothstep(.8, 1., d)) * (.20 + .35 * smoothstep(.45, .6, sin(an * 3. + d * 9. - time * 5.) * .5 + .5)) + 1. - smoothstep(px * .6, px * 2., abs(d - .95));
  if (d > 1. && (vQ.x < 2.6 || vQ.x > 3.6)) a = 0.; gl_FragColor = vec4(vC.rgb, clamp(a * vC.a, 0., 1.)); }`, {}, { piece: false, params: { ...T, side: THREE.DoubleSide } });

// ---------------------------------------------------------------- loading
/** Draws one pixel through a tiny compressed texture and a layered one. True only when both come back the right colour. */
export function astcWorks(r) {
  if (r.astcOK !== undefined) return r.astcOK; return r.astcOK = r.extensions.has('WEBGL_compressed_texture_astc') && tryAstc(r);
}
function tryAstc(r) {
  const made = []; try {
    const blk = (R, G, B) => { const b = new Uint8Array(16); b.set([252, 253, 255, 255, 255, 255, 255, 255]); new Uint16Array(b.buffer, 8).set([R, G, B, 1].map(v => v * 65535)); return b; }, two = (a, b) => { const o = new Uint8Array(32); o.set(a); o.set(b, 16); return o; }, red = blk(1, 0, 0), green = blk(0, 1, 0), F = THREE.RGBA_ASTC_8x8_Format, set = t => { t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = false; t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; made.push(t); return t; };
    const a = set(new THREE.CompressedTexture([{ width: 16, height: 8, data: two(red, red) }, { width: 8, height: 4, data: red }], 16, 8, F)), b = set(new THREE.CompressedArrayTexture([{ width: 8, height: 8, data: two(red, green) }, { width: 4, height: 4, data: two(red, green) }], 8, 8, 2, F)), rt = new THREE.WebGLRenderTarget(1, 1, { depthBuffer: false }), sc = new THREE.Scene(), m = new THREE.ShaderMaterial({ uniforms: { a: { value: a }, b: { value: b } }, vertexShader: 'void main(){ gl_Position = vec4(position.xy * 2., 0., 1.); }', fragmentShader: 'uniform sampler2D a; uniform mediump sampler2DArray b; void main(){ gl_FragColor = vec4(texture2D(a, vec2(.5)).r, texture(b, vec3(.5, .5, 1.)).g, texture(b, vec3(.5, .5, 1.)).r, 1.); }', depthTest: false }), q = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), m), px = new Uint8Array(4), xr = r.xr.enabled; q.frustumCulled = false; sc.add(q); r.xr.enabled = false; r.setRenderTarget(rt); r.render(sc, new THREE.Camera()); r.readRenderTargetPixels(rt, 0, 0, 1, 1, px); r.setRenderTarget(null); r.xr.enabled = xr; rt.dispose(); m.dispose(); q.geometry.dispose(); return px[0] > 240 && px[1] > 240 && px[2] < 15;
  } catch (e) { r.setRenderTarget(null); return false; } finally { for (const t of made) t.dispose(); }
}
/** Fetches a file as bytes. Binaries are stored gzipped and opened here; bump(n) hears about every n bytes that arrive. */
/** A busy server, or a headset's Wi-Fi that drops out for a moment, must not stop the whole game from loading: five tries, each after a longer wait */
export async function grab(url, bump = () => 0) {
  for (let i = 0; ; i++) { let n = 0; try { return await once(url, v => { n += v; bump(v); }); } catch (e) { bump(-n); if (e.final || i > 3) throw e; await new Promise(r => setTimeout(r, [400, 1200, 3000, 6000][i])); } }
}
async function once(url, bump) {
  const z = /\.(bin|astc)$/.test(url), r = await fetch(z ? url + '.gz' : url); if (!r.ok) throw Object.assign(Error(url.split('/').pop() + ' ' + r.status), { final: r.status < 500 && r.status !== 429 }); let b; if (!r.body) { b = await r.arrayBuffer(); bump(b.byteLength); } else { const rd = r.body.getReader(), parts = []; let n = 0; for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); n += value.length; bump(value.length); } const out = new Uint8Array(n); let o = 0; for (const p of parts) { out.set(p, o); o += p.length; } b = out.buffer; }
  const h = new Uint8Array(b, 0, Math.min(2, b.byteLength)); if (!z || h[0] !== 31 || h[1] !== 139) return b; if (typeof DecompressionStream === 'undefined') throw Object.assign(Error('this browser is too old, please update it'), { final: true }); return new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
}
export async function load(renderer, onProgress, more) {
  const A = new URL('../assets/', import.meta.url).href, astc = astcWorks(renderer); let got = 0; const total = astc ? 33.4e6 : 25.1e6, bump = n => { got += n; onProgress(Math.min(1, got / total)); };
  const get = async (f, type) => { const b = await grab(A + f, bump); return type === 'json' ? JSON.parse(new TextDecoder().decode(b)) : b; };
  const img = async (f, opt = {}) => { const i = await createImageBitmap(new Blob([await get(f)]), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }), t = new THREE.Texture(i); t.flipY = false; t.colorSpace = opt.linear ? THREE.NoColorSpace : THREE.SRGBColorSpace; if (opt.repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = opt.aniso || 1; t.generateMipmaps = opt.mips !== false; if (opt.mips === false) t.minFilter = THREE.LinearFilter; t.needsUpdate = true; return t; };
  const groundTex = async () => {
    if (!astc) return img('ground.jpg', { aniso: 4 });
    const got_ = await Promise.all([get('ground.astc.json', 'json'), get('ground.astc.bin')]).catch(() => null); if (!got_) return img('ground.jpg', { aniso: 4 }); const [lv, buf] = got_, t = new THREE.CompressedTexture(lv.map(l => ({ width: l[0], height: l[1], data: new Uint8Array(buf, l[2], l[3]) })), lv[0][0], lv[0][1], THREE.RGBA_ASTC_6x6_Format); t.colorSpace = THREE.SRGBColorSpace; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = 4; t.needsUpdate = true; return t;
  };
  const face = (n, f) => new FontFace(n, `url(${A}${f}.woff2)`).load().then(x => document.fonts.add(x)).catch(() => 0);
  const [map, idx, bin, extra, detail, sky, icons, faces, mini] = await Promise.all([get('map.json', 'json'), get('pieces.json', 'json'), get('pieces.bin'), more ? more(get) : null, img('detail.png', { linear: true, repeat: true }), img('sky.webp', { mips: false }), get('icons.webp'), get('faces.webp'), get('minimap.jpg'), face('Grenze', 'grenze'), face('Barlow', 'barlow'), face('BarlowM', 'barlow_m')]);
  const bmp = b => createImageBitmap(new Blob([b])), geo = {};
  for (const [n, m] of Object.entries(idx.meshes)) { const g = new THREE.BufferGeometry(), at = (k, T, s, i, norm) => g.setAttribute(k, new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(T, s), i, 0, norm)); at('position', new Int16Array(bin, m.p, m.n * 4), 4, 3, true); at('normal', new Int8Array(bin, m.nm, m.n * 4), 4, 3, true); at('aColor', new Uint8Array(bin, m.c, m.n * 4), 4, 3, true); at('aInfo', new Uint8Array(bin, m.a, m.n * 4), 4, 2, false); g.setAttribute('aPivot', new THREE.BufferAttribute(new Int16Array(bin, m.v, m.n * 2), 2, true)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(bin, m.i, m.t), 1)); g.userData = { S: m.s, rich: m.r }; /* r: how much richer its colours were painted than they are */ g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), m.s * 1.8); geo[n] = g; }
  const blank = new THREE.DataTexture(new Uint8Array([62, 74, 58, 255]), 1, 1); blank.needsUpdate = true; return { map, geo, CR: idx.range, extra, ground: blank, table: groundTex, big: async () => bmp(await get('sheet.jpg')), stag: () => get('fp/stag.bin'), detail, sky, icons: await bmp(icons), faces: await bmp(faces), mini: await bmp(mini) };
}
export { THREE };
