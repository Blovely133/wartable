// Shared look: mesh loading, textures and the shaders every piece on the board uses.
import * as THREE from '../vendor/three.module.min.js';
import { LAY } from './land.js';
export const G = { clip: { value: new THREE.Vector4(0, .8, 0, .85) }, boardInv: { value: new THREE.Matrix4() }, fogMap: { value: null }, keyDir: { value: new THREE.Vector3(-.52, .76, .39).normalize() }, time: { value: 0 }, heroSpot: { value: new THREE.Vector4() }, flatView: { value: 0 }, camRight: { value: new THREE.Vector3(1, 0, 0) }, camUp: { value: new THREE.Vector3(0, 1, 0) }, hMap: { value: null }, hOn: { value: 0 }, ...LAY };
/** What we know about the graphics card, found out in load(). slopes: this browser hands its work to Direct3D. There a texture that is read inside of an `if` with texture2D() is read by every point, whatever the `if` says, because the slopes it asks for can only be taken outside. A shader with many kinds then does the work of all of them everywhere: there it has to take the slopes itself, once, and read with textureGrad() in its branches (js/looks/strike.js). Both ways give the same picture */
export const CARD = { slopes: false };
const direct = r => { try { const gl = r.getContext(), e = gl.getExtension('WEBGL_debug_renderer_info'); return /Direct3D|D3D/.test(gl.getParameter(e ? e.UNMASKED_RENDERER_WEBGL : gl.RENDERER)); } catch { return false; } };
const COMMON = /* glsl */`
uniform vec4 clip; uniform mat4 boardInv; uniform sampler2D fogMap; uniform vec3 keyDir; uniform float time; uniform vec4 heroSpot; uniform float flatView, worldR, fieldR; uniform vec3 camRight; uniform vec3 camUp;
float tableFade(vec3 w, float soft){ return clip.w <= 0. ? 1. : 1. - smoothstep(clip.w - soft, clip.w, distance(w.xz, clip.xz)); }
vec3 litBy(vec3 n){ float k = dot(n, keyDir) * .5 + .5; return mix(vec3(.23,.225,.25), vec3(.44,.49,.56), n.y * .5 + .5) + vec3(1.12,1.02,.86) * k * k; }
float glowOf(vec3 c){ return smoothstep(.95, 1.5, max(c.r, max(c.g, c.b))); }
const vec3 DIM = vec3(.42,.46,.62);
`;
const PIECE = /* glsl */`
attribute vec3 aColor; attribute vec2 aInfo; attribute vec2 aPivot; uniform float S; uniform float CR;
uniform float rich; vec3 pieceColor(){ return pow(aColor * aColor * CR, vec3(rich)); }
`;
const END = '\n#include <colorspace_fragment>\n';
/** how bright light is squeezed into what a screen can show, on the field and on the table. Contrast works on brightness alone, so it does not make colours louder; what is almost grey gets a little more colour, what is loud already gets none, and only what shines (magic, eyes, lamps) is given all of it */
export const FINISH = /* glsl */`vec3 finish(vec3 c){ c = max(c, 0.); c = c * (1. + c * .10) / (1. + c * .42) * 1.12; float l = dot(c, vec3(.3,.59,.11)), k = min(l, 1.), m = max(c.r, max(c.g, c.b)), q = 1. - min(c.r, min(c.g, c.b)) / (m + .001); return max(mix(vec3(l), c, mix(mix(1.38, 1., q * q), 1.32, smoothstep(1.05, 1.45, m))) * mix(1., k * (3. - 2. * k), .36), 0.); }
`;
/** the colours of leaves (l: which leaf, s: whose side, t: one of four tones, 4 is the gold of the trees at the mouth of a camp) and of moss. Olive and brown by day, grey violet and dark red at dusk: a wood that shouts takes the eye off the people in front of it */
export const PALETTE = /* glsl */`vec3 pal(float l, float s, float t){ return abs(l - 5.) < .5 || l > 8.5 ? (s < .5 ? (t < .5 ? vec3(.074,.158,.07) : t < 1.5 ? vec3(.07,.152,.086) : t < 2.5 ? vec3(.104,.172,.066) : vec3(.084,.172,.078)) : (t < .5 ? vec3(.106,.122,.166) : t < 1.5 ? vec3(.122,.116,.16) : t < 2.5 ? vec3(.094,.124,.158) : vec3(.122,.132,.18))) : s < .5 ? (t < .5 ? vec3(.196,.292,.086) : t < 1.5 ? vec3(.13,.244,.092) : t < 2.5 ? vec3(.335,.305,.092) : t < 3.5 ? vec3(.102,.21,.1) : vec3(.41,.255,.06)) : (t < .5 ? vec3(.31,.068,.06) : t < 1.5 ? vec3(.126,.110,.146) : t < 2.5 ? vec3(.215,.126,.092) : t < 3.5 ? vec3(.110,.112,.158) : vec3(.275,.245,.33)); }
vec3 moss(float s, float v){ return (s < .5 ? vec3(.085,.119,.034) : s > 1.5 ? vec3(.053,.078,.052) : vec3(.066,.075,.1)) * (.25 + 1.7 * v); }
`;
export function tableMat(name, vs, fs, uniforms = {}, opt = {}) { return new THREE.ShaderMaterial({ name, uniforms: { ...G, ...uniforms }, vertexShader: COMMON + (opt.piece === false ? '' : PIECE) + vs, fragmentShader: COMMON + fs.replace(/}\s*$/, END + '}'), ...opt.params }); }
const T = { transparent: true, depthWrite: false };

export const unitMat = (S, CR, team, rich = 1.55) => tableMat('unit', `
attribute vec4 iAct; attribute vec3 iTint; uniform vec3 teamColor; varying vec3 vT; varying vec3 vR;
mat2 r2(float a){ float s = sin(a), c = cos(a); return mat2(c, s, -s, c); }
void turn(inout vec3 p, inout vec3 n, vec2 v, float a){ mat2 m = r2(a); p.yz = m * (p.yz - v) + v; n.yz = m * n.yz; }
void main(){
  float part = aInfo.x; vec3 p = position * S, n = normal; vec2 pv = aPivot * 8.; float ph = iAct.x, amp = iAct.y, act = iAct.z, t = time + float(gl_InstanceID) * .37;
  {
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
  gl_Position = projectionMatrix * viewMatrix * w;
}`, `varying vec3 vT; varying vec3 vR; void main(){ gl_FragColor = vec4(vT + vR, 1.); }`, { S: { value: S }, CR: { value: CR }, teamColor: { value: new THREE.Color(team) }, rich: { value: rich } });

export const solidMat = (S, CR, dim, fall = 0, cut = false) => tableMat('solid', `uniform float dim, fall; varying vec3 vT; varying vec3 vW; void main(){ vec4 w = modelMatrix * vec4(position * S, 1.); vW = w.xyz; vec3 n = normalize(mat3(modelMatrix) * normal), c = pieceColor(), l = litBy(n) * dim; float g = smoothstep(.7, 1.2, max(c.r, max(c.g, c.b))), d = length(w.xz - clip.xz);
  l += vec3(.25,.62,.60) * fall * exp(-max(d - .9, 0.) * .9) * (.4 + .6 * clamp(-n.x * w.x - n.z * w.z + .4, 0., 1.)); l += vec3(.30,.70,.68) * fall * .5 * exp(-abs(d - 4.1) * 1.3) * exp(-abs(w.y - 1.) * .7); vT = c * mix(l, vec3(1.1 + .12 * sin(time * 5. + w.x * 9.)), g); if (fall > 0.) vT *= 1. - smoothstep(3.5, 9., d); gl_Position = projectionMatrix * viewMatrix * w; }`,
  `varying vec3 vT; varying vec3 vW; void main(){ ${cut ? 'if (clip.w > 0. && distance(vW.xz, clip.xz) > clip.w) discard;' : ''} gl_FragColor = vec4(vT, 1.); }`, { S: { value: S }, CR: { value: CR }, dim: { value: dim }, fall: { value: fall }, rich: { value: 1.7 } });

const BILL = `vec3 f = normalize(cameraPosition - o), r = normalize(cross(vec3(0.,1.,0.), f)), u = cross(f, r); if (flatView > .5) { r = camRight; u = camUp; }`;
/** Many powers at once turn calm, not pale. A flash is a change of BRIGHTNESS. So while powers crowd round you (all_crowd, js/world.js), whatever is near your eyes, all of it up to 4 m and nothing from 8 m on, keeps its shape and its colour, and only its brightness comes nearer to that of the world behind it: white foam turns blue grey, fire a deep orange. w: where this point is. s: 1 calm, 2 calm, and falling to dots where it is closer than 1.2 m, for the small solid pieces that fly about (stones, planks, leaves, scraps), 0 never, for the signs of your things, for what you hold yourself and for the marks you aim by, 3 calm, and right before your eyes calmer still, even when it comes alone, for the whirlwind: you may be in the middle of it, and its streaks go round you, 4 calm, for the marks on the ground, which say apart how much of them there is; between 0 and 1 so much of the calm. The skeleton mage keeps his look in every crowd, for the players want nothing about him changed: 0 for his great hands, half of the calm for his wave, flames, cracks and dust, all of it for his winds; but with two of him in one match (all_twins) he is as calm as the others. A material says so in its defines as CALMS.
    How bright the world is there it looks up in a small picture of the surroundings (js/around.js; roots of the light, as on the screen). A guess by the direction alone was wrong wherever it counts: at the rim of the trees before a bright sky, on the sun in the river. b: that brightness, a little less where the sun stands in the river, or it would shine through whatever lies on the water. l: the brightness of this point, D: six tenths of the difference between them. Of a small one nearly all of D stays, of a large one less and less, never more than .12: so the ribs of the whale and the joints in the stone can still be seen, and a white wall cannot.
    With all_crowd 0 nothing changes at all. (The first thing it does: at the rim of a triangle a card may look a little outside of it, and pow of less than nothing is no number at all. That becomes nothing here. Else it would be a black point, and a row of them along every lightning.) Whoever has this text in front of a shader that knows its vW and ends with colorspace_fragment goes through here by itself (the define below): all that begins with HEAD (js/spells.js), the lightning, the glows, the marks */
export const CALM = /* glsl */`
#ifndef CALMS
#define CALMS 1.
#endif
#ifdef gl_FragColor
uniform sampler2D around;
vec4 calm(vec4 c, vec3 w, float s){ c = max(vec4(0.), c);
  float d = all_nigh / gl_FragCoord.w, k = all_crowd * smoothstep(8., 4., d) * min(s, 1.), A = c.a; if (s > 2.5 && s < 3.5) k = max(k, .7 * smoothstep(4., 2., d)); if (k <= 0.) return c; if (s > 1.5 && s < 2.5 && A > .99 && fract(52.9829189 * fract(dot(floor(gl_FragCoord.xy), vec2(.06711056, .00583715)))) < k * smoothstep(1.2, .6, d)) discard; if (s > 3.5) c.a = 1.;
  vec3 v = normalize(w - cameraPosition), p = sqrt(max(c.rgb, 0.)); float b = clamp(textureLod(around, vec2(atan(v.x, v.z) * .15915494 + .5, v.y * .5 + .5), 0.).r, .08, .82), l = sqrt(dot(c.rgb, vec3(.2126, .7152, .0722))), a = max(c.a, min(1., l / (b + .125 / b))), D = (l - a * b) * (s > 2.5 && s < 3.5 ? mix(.3, .6, smoothstep(2.5, 5.5, d)) : .6), to = a * b + D / (1. + abs(D) / .12);
  p = mix(p, to < l ? p * to / max(l, 1e-4) : p + to - l, k); return vec4(p * p, s > 3.5 ? A : mix(c.a, a, k)); }
#define linearToOutputTexel(c) linearToOutputTexel(calm(c, vW, CALMS))
#endif
`;
/** Camera-facing quads placed by board position: health bars, glows and text share this layout. */
export const barMat = () => tableMat('bar', `attribute vec4 iPos; attribute vec4 iA; attribute vec4 iC; varying vec2 vU; flat varying vec4 vA; flat varying vec3 vC; void main(){ vA = iA; vC = iC.rgb; vU = uv; vec3 o = (modelMatrix * vec4(iPos.xyz, 1.)).xyz; float k = length(modelMatrix[0].xyz); ${BILL} vec2 q = (uv - .5) * vec2(iPos.w, iC.w) * k; gl_Position = projectionMatrix * viewMatrix * vec4(o + r * q.x + u * q.y, 1.); }`,
  `varying vec2 vU; flat varying vec4 vA; flat varying vec3 vC; void main(){ bool two = vA.y >= 0.; float bx = .018, by = two ? .07 : .14, sp = two ? .32 : 0.; vec3 k = vec3(.012,.010,.016); vec2 p = vU; if (p.x > bx && p.x < 1. - bx && p.y > by && p.y < 1. - by) { float x = (p.x - bx) / (1. - 2. * bx); if (p.y > sp + (two ? .04 : 0.)) { k = x < vA.x ? vC * (.72 + .5 * p.y) : vec3(.035,.03,.045); if (x >= vA.x - vA.z && x < vA.x) k = mix(k, vec3(.8,.9,1.), .75); if (vA.w > 1. && fract(x * vA.w) < .02 * vA.w && x < vA.x) k *= .45; } else if (two && p.y < sp) k = x < vA.y ? vec3(.10,.32,.85) : vec3(.03,.03,.06); } gl_FragColor = vec4(k, .94); }`, {}, { piece: false, params: { ...T, depthTest: false } });
/** Light that hides a little of what is behind it: src + dst * (1 - alpha). With alpha 0 it is plain added light, as on the war table. From inside, forty sparks on top of each other come out hardly brighter than one of them and keep their colour; simply added up they were a white wall before your eyes */
export const SOFT = { blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor };
/** a flat piece with eight corners for whatever is round and soft: a square would be painted in its corners too, a sixth of it, and nobody would see it. Its sides touch where those of a square would (uv 0 and 1) */
export const octagon = () => { const g = new THREE.BufferGeometry(), P = [], T = []; for (let i = 0; i < 8; i++) { const a = (i + .5) * Math.PI / 4, x = Math.cos(a) * .5412, y = Math.sin(a) * .5412; P.push(x, y, 0); T.push(x + .5, y + .5); } g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(T, 2)); g.setIndex([0, 1, 2, 0, 2, 3, 0, 3, 4, 0, 4, 5, 0, 5, 6, 0, 6, 7]); return g; };
export const glowMat = () => tableMat('glow', `attribute vec4 iPos; attribute vec4 iA; attribute vec4 iC; varying vec2 vU; varying vec3 vW; flat varying vec4 vC; flat varying float vK; uniform float hOn; void main(){ vC = iC; vK = floor(iA.w / 16.); vU = (uv * 2. - 1.) * (vK < .5 && hOn > .5 ? .90 : .96); /* further out it is black */ float st = iA.w - vK * 16., lg = 1. + st; vec3 o = (modelMatrix * vec4(iPos.xyz, 1.)).xyz; float k = length(modelMatrix[0].xyz); if (hOn > .5) { float nd = distance(o, cameraPosition); vC.a *= max(smoothstep(.35, 1.7, nd), smoothstep(.10, .28, nd) * smoothstep(.075, .045, iPos.w * k)) * exp(-nd * .012) * .72; k *= .55 + .45 * smoothstep(.4, 2.4, nd); vC.a *= min(1., .42 * nd / max(iPos.w * k, .001)); lg = min(lg, .5 * nd / max(iPos.w * k, .001)); } ${BILL} if (st > 0.) { vec3 ax = normalize(mat3(modelMatrix) * iA.xyz); u = ax * lg; r = normalize(cross(ax, f)); } vW = o + (r * vU.x + u * vU.y) * iPos.w * k; gl_Position = projectionMatrix * viewMatrix * vec4(vW, 1.); }`,
  CALM + `uniform float hOn; varying vec2 vU; varying vec3 vW; flat varying vec4 vC; flat varying float vK; void main(){ float d = length(vU), a = vK < .5 ? pow(max(0., 1. - d), 2.2) : vK < 1.5 ? max(0., 1. - d) * (.012 / (abs(vU.x * vU.y) + .012)) : pow(max(0., 1. - d), .9) * .8; if (hOn > .5) { vec3 o = pow(vC.rgb * a * vC.a * .92 + mix(vC.rgb, vec3(1.), .5) * pow(a, 5.) * vC.a * .40, vec3(1.75)); gl_FragColor = vec4(o, .78 * min(1., pow(max(o.r, max(o.g, o.b)), .4545))); } else gl_FragColor = vec4(vC.rgb * a * vC.a + vec3(1.) * pow(a, 4.) * vC.a * .7, 0.); }`, {}, { piece: false, params: { ...T, ...SOFT, side: THREE.DoubleSide } });
export const textMat = atlas => tableMat('text', `attribute vec4 iPos; attribute vec4 iA; attribute vec4 iC; varying vec2 vU; flat varying vec4 vC; void main(){ vC = iC; vU = vec2(iA.x + uv.x / 16., iA.y + (1. - uv.y) / 6.); vec3 o = (modelMatrix * vec4(iPos.xyz, 1.)).xyz; ${BILL} vec2 q = (vec2(iA.z, 0.) + uv - .5) * iA.w; gl_Position = projectionMatrix * viewMatrix * vec4(o + r * q.x + u * q.y, 1.); }`,
  `uniform sampler2D atlas; varying vec2 vU; flat varying vec4 vC; void main(){ vec4 t = texture2D(atlas, vU); if (t.a < .02) discard; gl_FragColor = vec4(mix(vec3(.02,.015,.03), vC.rgb, t.r), t.a * vC.a); }`, { atlas: { value: atlas } }, { piece: false, params: { ...T, depthTest: false } });
/** Flat marks on the ground. kinds: 0 shadow, 1 ring, 2 area with sweep, 3 arrow lane, 4 burst, 5 dashed range, 6 storm, 9 the rear of somebody: prog is the angle it opens to */
/** What is laid on the ground lies on the river, not on its bed: a finger's breadth above the water (WATER in field.js), in metres */
export const SEA = -.55;
/** The same for the graphics card (whoever uses it has to know `worldR`): how high the ground is at p, or the water, whichever is higher. For whatever has the field's heights as hMap. Board.top says it to the processor */
export const LAID = `uniform highp sampler2D hMap; float top(vec2 p){ return max(texture2D(hMap, (p / .7 + worldR + .5) / (2. * worldR + 1.)).r, ${SEA}); }`;
/** The marks. In first person every point of one lies on the ground or on the water by itself, just as far above it as Board.decal says. lo and hi: how far from the middle this kind begins and ends; whoever changes a kind below has to look at them too */
export const decalMat = () => tableMat('decal', LAID + `attribute vec2 aD; varying vec2 vU; varying vec3 vW; flat varying vec4 vQ; flat varying vec4 vC; uniform float hOn; void main(){ mat4 I = instanceMatrix; vQ = vec4(I[0].w, I[1].w, I[2].w, 4.); /* w: what it does while many powers crowd round you, see CALM. Shadows, lights and rings turn calm; whatever says where something will come down, how far you reach or whom you mean stays as it is: 2, 3, 5, 7, 9, 10, and a ring you aim by, which comes as 1.25 */ if (vQ.x > 1.1 && vQ.x < 3.6 || vQ.x > 4.6 && vQ.x < 5.6 || vQ.x > 6.6 && vQ.x < 7.6 || vQ.x > 8.6 && vQ.x < 10.6) vQ.w = 0.; vC = vec4(I[0].y, I[1].x, I[1].z, I[2].y); /* the seven places Board fills in where a flat piece has only 0 */ I[0] = vec4(I[0].x, 0., I[0].z, 0.); I[1] = vec4(0., I[1].y, 0., 0.); I[2] = vec4(I[2].x, 0., I[2].z, 0.); vU = uv;
  float px = .08 / max(vQ.z, .3), lo = 0., hi = 1.; if (vQ.x > .5 && vQ.x < 1.5) { lo = .93 - px; hi = .93 + px; } else if (vQ.x > 2.5 && vQ.x < 3.5) hi = 9.; else if (vQ.x > 3.5 && vQ.x < 4.5) { lo = vQ.y - .55; hi = vQ.y; } else if (vQ.x > 6.5 && vQ.x < 7.5) lo = .97 - .7 / vQ.z; mat4 M = modelMatrix * I; vec3 q = M[3].xyz - cameraPosition; float R = length(M[0].xyz), D = length(q) + R, far = .002 * D * D / (max(abs(q.y), .2) * R); /* far off one point of the picture reaches over several pieces, and those beside the ring have their share in its colour */ if (aD.y < lo - far || aD.x >= hi + far) { gl_Position = vec4(2., 2., 2., 1.); return; }
  vC.a *= tableFade(M[3].xyz, .04); vec4 w = M * vec4(position, 1.); if (hOn > .5) { w.y += top(w.xz); vC.rgb *= 1.12; } vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; if (hOn > .5) gl_Position.z -= .0012 * gl_Position.w; }`,
  '#define CALMS vQ.w\n' + CALM + `varying vec2 vU; varying vec3 vW; flat varying vec4 vQ; flat varying vec4 vC; void main(){ vec2 p = vU * 2. - 1.; float d = length(p), a = 0., px = .05 / max(vQ.z, .3), y = 1. - vU.y;
#define an atan(p.y, p.x)
 
  if (vQ.x < .5) a = (1. - smoothstep(.25, 1., d)) * .55; else if (vQ.x < 1.5) a = 1. - smoothstep(px * .5, px * 1.6, abs(d - .93));
  else if (vQ.x < 2.5) { a = (d < .95 ? .16 : 0.) + 1. - smoothstep(px * .6, px * 1.8, abs(d - .95)); a += (d < vQ.y * .95 ? .30 : 0.) + (1. - smoothstep(0., px * 2., abs(d - vQ.y * .95))) * .4 * step(.01, vQ.y); }
  else if (vQ.x < 3.5) { float e = abs(p.x); a = (e < .96 ? .18 : 0.) + (1. - smoothstep(.03, .10, abs(e - .92))) * .8; float ch = fract((1. - y) * vQ.z * .5 - time * 1.4 + e * .5); a += smoothstep(.75, 1., ch) * .35 * step(e, .9); a *= smoothstep(0., .06, 1. - y); }
  else if (vQ.x < 4.5) { float w = vQ.y; a = (1. - smoothstep(w - .28, w, d)) * smoothstep(w - .55, w - .05, d) * (1. - w) * 2.2; }
  else if (vQ.x < 5.5) a = (1. - smoothstep(px * .4, px * 1.4, abs(d - .97))) * step(.45, fract(an * 6.366 + time * .4)) + (d < .97 ? .035 : 0.);
  else if (vQ.x > 6.5 && vQ.x < 7.5) a = smoothstep(.97 - .7 / vQ.z, .97, d) * (1. - smoothstep(.97, .97 + px, d));
  else if (vQ.x > 10.5) { float s = (an / 6.28318 + .5) * 9. + vQ.y, i = mod(floor(s), 9.), z = d * 7., e = floor(z); vec2 r = fract(sin(vec2(e * 7.7, e * 7.7 + 7.7) + i * 12.9 + vQ.y * 41.) * 4375.85); float l = .55 + .45 * fract(sin(i * 78.2 + vQ.y * 31.) * 4375.85), w = abs(fract(s) - .5 - (mix(r.x, r.y, z - e) - .5) * .85) * d * .698; a = d < l ? 1. - smoothstep(.45, 1., w / ((.06 + .012 * vQ.z) * (1. - d / l) + .008) * vQ.z) : 0.; }
  else if (vQ.x > 9.5) { vec2 q = vec2(abs(p.x) + abs(p.y), abs(abs(p.x) - abs(p.y))) * .7071; float f = px * .6; a = max(1. - smoothstep(px * .2, px * .75, abs(d - .78)), smoothstep(f, -f, max(max(q.x - .97, .83 - q.x), (q.y - .75 * (q.x - .82)) * .8))) + (d < .78 ? .05 : 0.); }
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
/** a picture n times, each half as large as the one before. Exact halves: a small one stays as clear as the large one, and nothing shimmers */
const halves = (b, n) => { const o = [b]; while (o.length < n) { const p = o[o.length - 1], c = document.createElement('canvas'); c.width = p.width / 2; c.height = p.height / 2; c.getContext('2d').drawImage(p, 0, 0, c.width, c.height); o.push(c); } return o; };
export async function load(renderer, onProgress, more) {
  CARD.slopes = direct(renderer); const A = new URL('../assets/', import.meta.url).href, astc = astcWorks(renderer); let got = 0; const total = astc ? 51.9e6 : 42.2e6, bump = n => { got += n; onProgress(Math.min(1, got / total)); };
  const get = async (f, type) => { const b = await grab(A + f, bump); return type === 'json' ? JSON.parse(new TextDecoder().decode(b)) : b; };
  const img = async (f, opt = {}) => { const i = await createImageBitmap(new Blob([await get(f)]), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }), t = new THREE.Texture(i); t.flipY = false; t.colorSpace = opt.linear ? THREE.NoColorSpace : THREE.SRGBColorSpace; if (opt.repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = opt.aniso || 1; t.generateMipmaps = opt.mips !== false; if (opt.mips === false) t.minFilter = THREE.LinearFilter; t.needsUpdate = true; return t; };
  const face = (n, f) => new FontFace(n, `url(${A}${f}.woff2)`).load().then(x => document.fonts.add(x)).catch(() => 0);
  const [map, idx, bin, extra, detail, sky, icons, things, faces, mini] = await Promise.all([get('map.json', 'json'), get('pieces.json', 'json'), get('pieces.bin'), more ? more(get) : null, img('detail.png', { linear: true, repeat: true }), img('sky.webp', { mips: false }), get('icons.webp'), get('things.webp'), get('faces.webp'), get('minimap.jpg'), face('Grenze', 'grenze'), face('Barlow', 'barlow'), face('BarlowM', 'barlow_m')]);
  const bmp = b => createImageBitmap(new Blob([b])), geo = {};
  for (const [n, m] of Object.entries(idx.meshes)) { const g = new THREE.BufferGeometry(), at = (k, T, s, i, norm) => g.setAttribute(k, new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(T, s), i, 0, norm)); at('position', new Int16Array(bin, m.p, m.n * 4), 4, 3, true); at('normal', new Int8Array(bin, m.nm, m.n * 4), 4, 3, true); at('aColor', new Uint8Array(bin, m.c, m.n * 4), 4, 3, true); at('aInfo', new Uint8Array(bin, m.a, m.n * 4), 4, 2, false); g.setAttribute('aPivot', new THREE.BufferAttribute(new Int16Array(bin, m.v, m.n * 2), 2, true)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(bin, m.i, m.t), 1)); g.userData = { S: m.s, rich: m.r }; /* r: how much richer its colours were painted than they are */ g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), m.s * 1.8); geo[n] = g; }
  return { map, geo, CR: idx.range, extra, big: async () => bmp(await get('sheet.jpg')), stag: () => get('fp/stag.bin'), detail, sky, icons: await bmp(icons), things: halves(await bmp(things), 3), faces: await bmp(faces), mini: await bmp(mini) };
}
export { THREE };
