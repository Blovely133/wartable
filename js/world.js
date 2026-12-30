// Light, shadow and air shared by everything on the life-size battlefield. Units here are metres.
import { THREE, FINISH } from './gfx.js';
import { U } from './data.js';
import { LAY } from './land.js';
export { U };
const col = (r, g, b) => ({ value: new THREE.Vector3(r, g, b) });
// Sunlight is stronger and warmer than the light of the sky and of the ground, so shade is really dark. The haze is darker than the sky: far away things sink into it instead of turning white
export const W = {
  keyDir: { value: new THREE.Vector3(-.60, .62, .50).normalize() }, keyCol: col(1.82,1.55,1.18), skyCol: col(.4,.48,.61), gndCol: col(.255,.23,.22), time: { value: 0 }, eye: { value: new THREE.Vector3() },
  fogSun: col(.33,.365,.29), fogSun2: col(.27,.37,.35), fogDusk: col(.185,.205,.275), fogDusk2: col(.23,.205,.24), fogAmt: { value: .021 }, shMap: { value: null }, shMat: { value: new THREE.Matrix4() }, shOn: { value: 0 }, lightMap: { value: null }, wind: { value: new THREE.Vector3(.8, 0, .35) }, /** the one light a power throws on the bodies near it (js/looks/kit.js): where it is and 1 / its reach squared, and its colour */ spAt: { value: new THREE.Vector4() }, spCol: { value: new THREE.Vector3() }, /** a wind that runs over the grass: its middle, how far it has got, and how strong (below 0: inwards) */ gust: { value: new THREE.Vector4() }, /** 1 while you move, 0 while you stand: evens out the light on the ground, see TERRAIN */ calm: { value: 0 }, /** 0 to 1: how many powers crowd round your eyes at once. Counted in js/looks/strike.js, used by CALM in js/gfx.js */ crowd: { value: 0 }, /** how much nearer everything counts for CALM: 1, and 5 over the war table */ nigh: { value: 1 }, /** 1 when there is more than one skeleton mage in the match, see CALM in js/gfx.js */ twins: { value: 0 }, ...LAY };
export const AIR = /* glsl */`
uniform vec3 keyDir, keyCol, skyCol, gndCol, eye, fogSun, fogSun2, fogDusk, fogDusk2, wind; uniform float time, fogAmt, shOn, worldR, fieldR; uniform mat4 shMat; uniform sampler2D lightMap;
const float U = .7;
/** where this place lies on the pictures of the whole world, and in the table of its heights */
vec2 mapUv(vec3 w){ return w.xz / (2. * worldR * U) + .5; }
/** the same for places beyond the edge of the pictures: there they go on as if in a mirror, instead of drawing their last row out into stripes */
vec2 edgeUv(vec3 w){ return 1. - abs(1. - abs(mapUv(w))); }
vec2 highUv(vec2 p){ return (p / U + worldR + .5) / (2. * worldR + 1.); }
/** 0 on the Sunreach side of the river, 1 on the Duskmere side */
float sideOf(vec3 w){ return smoothstep(-7., 7., (w.x - w.z) * .7071); }
/** the colour of the air at a place: honey in the wood left of the sunny home and sea green in the one below it, slate in the upper dusky wood and ash in the right one */
vec3 haze(vec3 w){ float s = smoothstep(-32., 32., (w.x + w.z) * .7071); return mix(mix(fogSun, fogSun2, s), mix(fogDusk, fogDusk2, s), sideOf(w)); }
/** how much of it lies between the eye and a place. It thins out upwards, by half every three metres: counted is the mean of all heights on the way */
float hazed(vec3 w){ float a = max(eye.y + .6, 0.), b = max(w.y + .6, 0.), p = exp(-a * .22), q = b - a, m = abs(q) < .05 ? p : (p - exp(-b * .22)) / (q * .22); return .95 - .95 * exp(-pow(distance(w, eye) * fogAmt, 1.35) * 1.36 * m); }
vec3 air(vec3 c, vec3 w){ vec3 d = w - eye; float L = length(d), f = hazed(w); vec3 a = haze(eye + d * .8); float s = pow(max(dot(d / max(L, .01), keyDir), 0.), 6.); a += vec3(.47,.37,.25) * s * .42; return mix(c, a, f); }
${FINISH}`;
export const SHADE = /* glsl */`
uniform sampler2DShadow shMap;
float dyn(vec3 w, float bias){ if (shOn < .5) return 1.; vec4 q = shMat * vec4(w, 1.); vec3 p = q.xyz; if (p.x < .01 || p.y < .01 || p.x > .99 || p.y > .99 || p.z > 1.) return 1.; p.z -= bias; const float t = 1. / 1024.; float s = texture(shMap, p + vec3(-.7,-.35,0.) * t) + texture(shMap, p + vec3(.35,-.7,0.) * t) + texture(shMap, p + vec3(.7,.35,0.) * t) + texture(shMap, p + vec3(-.35,.7,0.) * t); vec2 e = smoothstep(vec2(.5), vec2(.42), abs(p.xy - .5)); return mix(1., s * .25, e.x * e.y); }
`;
const END = '\n#include <colorspace_fragment>\n';
/** how bright it is round you, js/around.js. now: somebody needs it in this picture. It stands aside, in no list of W's: whoever looks into it gets it in js/eye.js, and three.js complains when somebody copies a material that has a painted picture among its values */
Object.defineProperty(W, 'around', { value: { value: null, now: false } });
export function mat(name, vs, fs, uniforms = {}, params = {}) { return new THREE.ShaderMaterial({ name, uniforms: { ...W, ...uniforms }, vertexShader: AIR + vs, fragmentShader: AIR + SHADE + fs.replace(/}\s*$/, END + '}'), ...params }); }
/** Before every picture three.js asks every single thing of the scene for its place, hidden or not. A quiet group answers for all of its own: hidden it only remembers that it was asked, and what lies in it and never moves (matrixAutoUpdate false, nothing below it) is not asked again */
export function quiet(g) { const ask = g.updateMatrixWorld; g.updateMatrixWorld = function (all) { if (!this.visible) { if (all || this.matrixAutoUpdate) this.matrixWorldNeedsUpdate = true; return; } if (all || this.matrixAutoUpdate || this.matrixWorldNeedsUpdate) return ask.call(this, all); for (const c of this.children) if (c.matrixAutoUpdate || c.matrixWorldNeedsUpdate || c.children.length) c.updateMatrixWorld(false); }; return g; }
/** One shadow map that follows the player: characters, creeps and anything else that moves. */
export class Shadows {
  constructor(size = 1024, r = 13) { this.r = r; this.size = size; const d = new THREE.DepthTexture(size, size, THREE.UnsignedIntType); d.compareFunction = THREE.LessEqualCompare; d.minFilter = d.magFilter = THREE.LinearFilter; this.rt = new THREE.WebGLRenderTarget(size, size, { depthTexture: d, depthBuffer: true, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, generateMipmaps: false }); this.cam = new THREE.OrthographicCamera(-r, r, r, -r, 1, 60); this.scene = new THREE.Scene(); this.scene.matrixWorldAutoUpdate = false; W.shMap.value = d; this.bias = new THREE.Matrix4().set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1); }
  render(renderer, c) {
    const cam = this.cam, k = W.keyDir.value, tx = 2 * this.r / this.size; cam.position.copy(c).addScaledVector(k, 30); cam.up.set(0, 1, 0); cam.lookAt(c); cam.updateMatrixWorld(); cam.matrixWorldInverse.copy(cam.matrixWorld).invert();
    const o = new THREE.Vector3().applyMatrix4(cam.matrixWorldInverse); const dx = o.x - Math.round(o.x / tx) * tx, dy = o.y - Math.round(o.y / tx) * tx; cam.position.add(new THREE.Vector3(dx, dy, 0).transformDirection(cam.matrixWorld).multiplyScalar(Math.hypot(dx, dy))); cam.updateMatrixWorld(); cam.matrixWorldInverse.copy(cam.matrixWorld).invert(); W.shMat.value.multiplyMatrices(this.bias, cam.projectionMatrix).multiply(cam.matrixWorldInverse);
    const cur = renderer.getRenderTarget(), xr = renderer.xr.enabled, au = renderer.shadowMap.autoUpdate; renderer.xr.enabled = false; renderer.shadowMap.autoUpdate = false; renderer.setRenderTarget(this.rt); renderer.clear(true, true, false); renderer.render(this.scene, cam); renderer.xr.enabled = xr; renderer.shadowMap.autoUpdate = au; renderer.setRenderTarget(cur); W.shOn.value = 1;
  }
}
/** Loads name.astc on devices that can read it, name.webp everywhere else. */
export async function texture(name, get, astc, opt = {}) {
  let t; const srgb = opt.linear ? THREE.NoColorSpace : THREE.SRGBColorSpace;
  if (astc && !opt.webp) { const b = await get(`fp/${name}.astc`), n = new DataView(b).getUint32(0, true), h = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))), o = 4 + n; const mm = h.levels.map(l => ({ width: l[0], height: l[1], data: new Uint8Array(b, o + l[2], l[3]) })), F = THREE['RGBA_ASTC_' + h.block + '_Format']; t = h.depth ? new THREE.CompressedArrayTexture(mm, h.levels[0][0], h.levels[0][1], h.depth, F) : new THREE.CompressedTexture(mm, h.levels[0][0], h.levels[0][1], F); t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = false; }
  else if (opt.array) { // a tall strip of square pictures becomes one layered texture
    const strip = await createImageBitmap(new Blob([await get(`fp/${name}.webp`)]), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }), n = strip.width, k = strip.height / n; t = new THREE.DataArrayTexture(null, n, n, k); t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.source.dataReady = false; t.userData.fill = async r => { for (let i = 0; i < k; i++) { const s = new THREE.Texture(await createImageBitmap(strip, 0, i * n, n, n, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' })); s.flipY = false; s.colorSpace = srgb; s.generateMipmaps = false; s.needsUpdate = true; r.copyTextureToTexture(s, t, null, new THREE.Vector3(0, 0, i)); s.dispose(); } strip.close(); }; }
  else { t = new THREE.Texture(await createImageBitmap(new Blob([await get(`fp/${name}.webp`)]), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' })); t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.premultiplyAlpha = false; }
  t.flipY = false; t.magFilter = THREE.LinearFilter; t.colorSpace = srgb; t.anisotropy = opt.aniso || 2; if (opt.repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.needsUpdate = true; return t;
}
