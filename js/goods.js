// The things of the shop, to look at from every side: what the card is about hangs a hand's breadth before the page and turns. In the headset it is really there, for both eyes.
// On a flat screen the page has a window in that place (glass in shop.js), and the thing is drawn behind it, into the game's own picture: nothing is copied. A phone keeps the small picture.
// Nothing is loaded ahead. A hand that rests on a thing fetches the four files of that one. Until all of it is there, and for good if a file cannot be had, the card shows its picture.
import { THREE, FINISH } from './gfx.js';
import { ITEMS } from './data.js';
const R = Math.PI / 180, HOME = new URL('../assets/goods/', import.meta.url).href, FILES = ['.bin.gz', '.webp', 'n.webp', 'g.webp'];
/** Where it hangs, in metres on a page .9 wide. z: how far its middle is from the page. high, wide, deep: how far it may reach from there, whichever way it turns. eye: how far away you are. round: seconds for one turn */
const HANG = { z: .075, high: .076, wide: .1, deep: .068, eye: .98, round: 9 };
/** Where your eyes are as a rule, in metres from the middle of a page .9 wide: out on the field, and at the war table. The stage is up on the right of the page, you look at it from the left and from below. So all of it, the thing and its lamp, is turned to that place, once and for all: it begins with the view of its picture, and it does not follow your head */
const EYES = [[0, -.05, .98], [-.02, .14, 1.73]];
/** How it comes and goes, in seconds. ask: so long a hand rests on a thing before its files are fetched. rest: the same for one that is there already. next: and so long the one before stays at least, or a hand that runs over the shelves would make it flicker. keep: so many stay on the graphics card, 12.6 MB each */
const SWAP = { out: .06, in: .15, ask: .15, rest: .06, next: .34, keep: 4 };
/** A game is running while a thing goes over to the graphics card. rows: so much of a picture goes at once, 1024 wide a fifth of a megabyte, .6 ms on a processor as slow as a headset's. ms: and when so long has gone by, the rest waits for the next picture of the game. most: and never more strips than that in one, for the graphics card has to take them in as well */
const SEND = { rows: 48, ms: .35, most: 3 };
/** Its own light, the same by day and at dusk and the same as in its picture: a warm lamp up on the left, a cold light behind it on the right. All of it in the stage's own frame: right, up, towards you. The relief is the way each spot looks, in the thing's own frame, turn brings it into the stage's. The gleam: red is shine, green is light of its own */
const THING = [`uniform mat3 page; varying vec3 vE; varying vec2 vU; void main(){ vU = uv; vec4 w = modelMatrix * vec4(position, 1.); vE = (cameraPosition - w.xyz) * page; gl_Position = projectionMatrix * viewMatrix * w; }`, FINISH + /* glsl */`
uniform sampler2D paint, relief, gleam; uniform mat3 turn; uniform vec2 at; varying vec3 vE; varying vec2 vU; const vec3 LAMP = normalize(vec3(-.62, .64, .46)), BACK = normalize(vec3(.80, .26, -.54)), SIDE = normalize(vec3(.88, .20, .10)), WARM = vec3(2.70, 2.22, 1.62), COLD = vec3(.42, .60, .95);
void main(){
  vec3 al = texture2D(paint, vU).rgb, n = texture2D(relief, vU).rgb * 2. - 1., N = normalize(turn * n), E = normalize(vE), R = reflect(-E, N), X = dFdx(N), Y = dFdy(N); vec2 g = texture2D(gleam, vU).rg; float sp = g.r, nh = max(dot(N, normalize(LAMP + E)), 0.), k = 10. + 60. * sp;
  float w = 1. / (1. + k * (min(.25, .25 * (dot(X, X) + dot(Y, Y))) + max(0., .98 / length(n) - 1.)));          // where the relief is finer than a point of the picture its shine is wider and weaker, or it would glitter while the thing turns
  vec3 c = al * (mix(vec3(.17, .14, .13), vec3(.34, .37, .46), N.y * .5 + .5) + WARM * .95 * smoothstep(-.22, 1., dot(N, LAMP)));
  c += (WARM * sp * (1.25 * w * pow(nh, k * w) + .55 * sp * smoothstep(.45, .92, dot(R, LAMP))) + COLD * .30 * sp * sp * smoothstep(.55, .95, dot(R, SIDE))) * mix(vec3(1.), al * 2.4, .65);
  c += COLD * pow(1. - clamp(dot(N, E), 0., 1.), 2.6) * smoothstep(-.15, .75, dot(N, BACK)) * (.15 + al * 2.25);
  c = mix(c, al * 2. * at.y, g.g); gl_FragColor = vec4(finish(c), at.x);
  #include <colorspace_fragment>
}`];
/** The stage on top of the card, in points from its middle: the violet glow that is painted there (glow in shop.js), the shadow the thing throws, and a soft light in its colour where it shines by itself. on: how much of all that, whether it has round corners, how much of the thing. spot: where it shines, how far, how strongly */
const PIT = [`varying vec2 vP; void main(){ vP = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }`, /* glsl */`uniform vec3 on, glow; uniform vec4 spot; uniform vec2 half_; varying vec2 vP;
void main(){
  vec2 q = (vP - vec2(16., -24.)) / vec2(104., 100.), e = half_ - abs(vP); float r = clamp((length(vP) - 8.) / 222., 0., 1.), s = max(0., 1. - dot(q, q)), h = distance(vP, spot.xy) / spot.z;
  vec3 c = r < .55 ? mix(vec3(87., 80., 119.), vec3(42., 37., 64.), r / .55) : mix(vec3(42., 37., 64.), vec3(20., 17., 30.), (r - .55) / .45); c = c / 255. * (1. - .55 * s * s * on.z);
  c = 1. - (1. - c) * (1. - glow * spot.w * on.z * exp(-h * h) * smoothstep(0., 50., min(e.x, e.y)));
  float w = vP.y > 0. ? 10. : 0.; vec2 k = w - e; gl_FragColor = vec4(c, on.x * mix(1., clamp(.5 + w - length(max(k, 0.)) - min(max(k.x, k.y), 0.), 0., 1.), on.y));
}`];
const spin = new THREE.Quaternion(), sway = new THREE.Quaternion(), lean = new THREE.Euler(), was = new THREE.Vector4(), look = new THREE.Vector3(), lit = new THREE.Vector3(), aim = new THREE.Vector3(), M = new THREE.Matrix4(), box = new THREE.Box2(), spot = new THREE.Vector2();
const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), soft = k => k * k * (3 - 2 * k);
/** What a whole turn sweeps is round, as if it came from a lathe: line is its outline, the points that reach farthest to one of 33 sides, each how high up it is and how far from the axis. This is how far it reaches from its middle towards x, y, z */
const SIDES = Array.from({ length: 33 }, (_, n) => (n / 32 - .5) * Math.PI), reach = ({ line, axis, mid }, x, y, z) => { const m = axis.dot(aim.set(x, y, z)), o = Math.sqrt(Math.max(0, aim.lengthSq() - m * m)); let r = -9; for (let n = 0; n < line.length; n += 2) r = Math.max(r, line[n] * m + line[n + 1] * o); return r - mid.dot(aim); };
/** One file. A headset's Wi-Fi drops out for a moment now and then: three tries. What is not there at all is not asked for again */
async function get(name, stop) {
  for (let n = 0; ; n++) {
    let r = null; try { r = await fetch(HOME + name, { signal: stop }); if (r.ok) return /gz$/.test(name) ? await unpack(await r.arrayBuffer()) : /json$/.test(name) ? await r.json() : await r.blob(); } catch (e) { if (stop.aborted || e.never) throw e; }
    if (r && !r.ok && r.status < 500 && r.status !== 429) throw broken(name + ' ' + r.status); if (n > 1) throw Error(name); await new Promise(f => setTimeout(f, 500 * 3 ** n)); if (stop.aborted) throw Error(name);
  }
}
/** never: no use to try again */
const broken = s => Object.assign(Error(s), { never: true });
/** a server may have opened it on the way already */
const unpack = async b => { const h = new Uint8Array(b, 0, Math.min(2, b.byteLength)); if (h[0] !== 31 || h[1] !== 139) return b; try { return await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); } catch { throw broken('gzip'); } };

export class Goods {
  /** e: the page as main.js keeps it. p: the page itself, q: the board it hangs on in the headset, s, x, y: how large and where it stands on a flat screen. r: what draws */
  constructor(e, r) {
    // list: what goods.json says, of: which entry of it belongs to which thing. files: what has come, in the order of ITEMS, kept for the whole visit. off: what cannot be had, 1: until the shop is opened again, 2: at all. near: what is on the graphics card, the one looked at last at the end. job: the one on its way. wait: so many ms its files may take before they are asked for again
    Object.assign(this, { e, r, list: null, of: null, files: [], off: [], near: new Map(), job: null, wait: 3e4, open: false, lost: false, now: -1, want: -1, hold: false, k: 0, w: 0, t: 0, still: 0, last: 9 }); const at = v => ({ value: v }), [px, py, w, h] = e.p.pit, tri = new THREE.BufferGeometry(), far = new THREE.Sphere(new THREE.Vector3(), 9);
    // until the first thing is there a single triangle keeps the place, so that the shader is made behind the loading screen with all the others
    tri.setAttribute('position', new THREE.BufferAttribute(new Int16Array(12), 4, true)); tri.setAttribute('uv', new THREE.BufferAttribute(new Uint16Array(6), 2, true)); tri.setIndex(new THREE.BufferAttribute(new Uint16Array([0, 1, 2]), 1)); tri.boundingSphere = far; this.none = tri;
    const mesh = (g, name, u, [vertexShader, fragmentShader], order, more) => { const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ name, uniforms: u, vertexShader, fragmentShader, transparent: true, ...more })); m.renderOrder = order; m.frustumCulled = m.visible = false; e.q.add(m); return m; };
    this.u = { paint: at(null), relief: at(null), gleam: at(null), turn: at(new THREE.Matrix3()), page: at(new THREE.Matrix3()), at: at(new THREE.Vector2(1, 1)) }; this.v = { on: at(new THREE.Vector3()), glow: at(new THREE.Vector3()), spot: at(new THREE.Vector4(0, 0, 1, 0)), half_: at(new THREE.Vector2(w / 2, h / 2)) };
    // Out on the field the page lies over everything, however near it is. rub makes room for the thing in the depth of the picture, so that it is drawn over all that, too, and yet its own near parts cover its far ones
    this.pit = mesh(new THREE.PlaneGeometry(w + 8, h + 8), 'pit', this.v, PIT, 20.3, { depthWrite: false }); this.rub = mesh(new THREE.BoxGeometry(HANG.wide * 2.1, HANG.high * 2.1, HANG.deep * 2.1), 'rub', {}, ['void main(){ gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', 'void main(){ gl_FragColor = vec4(0.); }'], 20.4, { colorWrite: false, depthFunc: THREE.AlwaysDepth, side: THREE.BackSide }); this.m = mesh(tri, 'good', this.u, THING, 20.5);
    // before a flat screen, out on the field, at the war table. x, y: how far from the middle of the stage it hangs, so that you see it there. q, m: how it is turned
    const s = e.q.userData.w / e.p.W, mx = (px + (w - e.p.W) / 2) * s, my = ((e.p.H - h) / 2 - py) * s; this.views = [[0, 0, HANG.eye], ...EYES.map(([x, y, z]) => [x - mx, y - my, z])].map(([x, y, z]) => { const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(-Math.atan2(y, Math.hypot(x, z)), Math.atan2(x, z), 0, 'YXZ')); return { x: x * HANG.z / z, y: y * HANG.z / z, q, m: new THREE.Matrix4().makeRotationFromQuaternion(q) }; });
    this.eye = new THREE.PerspectiveCamera(2 * Math.atan(h / 2 * s / HANG.eye) / R, w / h, .3, 2); this.eye.position.z = HANG.eye; this.stage = new THREE.Scene();
    // a graphics card that has lost everything gets it again the next time somebody looks
    r.domElement.addEventListener('webglcontextlost', () => { this.leave(); this.lost = true; for (const i of [...this.near.keys()]) this.free(i); }); r.domElement.addEventListener('webglcontextrestored', () => { this.lost = false; });
  }
  /** May the page keep its window open for thing i? It draws itself anew whenever the gold ticks: what hangs there already stays, however short a time it has been there */
  has(i) { return this.open && this.near.has(i) && (this.now === i || this.last > SWAP.next - SWAP.rest); }
  /** the shop is shut. What is still on its way may arrive, and nothing more is done with it before somebody opens the shop again */
  leave() { const j = this.job; if (j && this.files[j.i]) this.drop(); this.open = false; this.now = this.want = -1; this.k = this.w = 0; this.last = 9; this.m.visible = this.pit.visible = this.rub.visible = false; if (this.e.p.glass) this.e.p.mend(); }
  // ---------------------------------------------------------------- the files
  /** What there is. If that cannot be had, or if nobody answers, the pictures stay, and it is asked for again when somebody opens the shop the next time. The first answer counts */
  async read() { try { const L = (await get('goods.json', new AbortController().signal)).things, of = ITEMS.map(t => L.findIndex(a => a.name === t.name && a.n > 0)); if (!this.of) { this.list = L; this.of = of; } } catch { } }
  /** One step on the way of thing i to the graphics card. Whoever rests on another thing meanwhile gets that one, and nothing else is on its way. A line can fall silent without breaking off: what has not come after half a minute is asked for once more, and then has twice as long, for a line may also just be slow */
  bring(i) {
    if (this.off[i] || !this.of || !(this.of[i] >= 0)) return; if (this.job && this.job.i !== i) this.drop(); const j = this.job; if (!j) { this.fetch(this.job = { i, n: this.of[i], stop: new AbortController(), maps: [], made: [], work: null, since: performance.now() }); return; } if (!j.work) { if (performance.now() - j.since > this.wait) { this.wait *= 2; this.drop(); } return; }
    const t = performance.now(); let n = 0; try { do { const s = j.work.next(); if (s.done) { this.job = null; return; } if (s.value) n++; } while (n < SEND.most && performance.now() - t < SEND.ms); } catch { this.off[i] = 2; this.drop(); }
  }
  async fetch(j) {
    const { i, n, stop } = j, a = this.list[n]; try {
      const f = this.files[i] || await Promise.all(FILES.map(x => get(n + x, stop.signal))); if (f[0].byteLength !== a.n * 12 + a.t * 2) throw broken('half a shape'); if (!this.files[i]) this.wait = Math.max(3e4, 2 * (performance.now() - j.since)); this.files[i] = f; if (this.job !== j) return; if (!this.open) { this.job = null; return; }
      const maps = await Promise.all(f.slice(1).map(b => createImageBitmap(b, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }))).catch(() => { throw broken('half a picture'); }); j.maps = maps; if (this.job !== j) { for (const b of maps) b.close(); return; } j.work = this.send(j, a, f[0]);
    } catch (e) { if (this.job !== j) return; this.job = null; this.off[i] = e.never ? 2 : 1; if (e.never) this.files[i] = null; }
  }
  /** what was on its way is not wanted any more */
  drop() { const j = this.job; this.job = null; j.stop.abort(); for (const b of j.maps) b.close(); for (const t of j.made) t.dispose(); }
  free(i) { const T = this.near.get(i); this.near.delete(i); T.g.dispose(); for (const t of T.maps) t.dispose(); }
  /** Everything of one thing, a small piece before each yield. It turns round its own upright axis, so what counts for how large it may be and where its middle is, on each of the three stages, is the room it needs for a whole turn. rest is the view of its picture, from which it starts: how far round it one has walked, from how high up one looks, how the picture is tilted */
  *send(j, a, b) {
    const P = new Int16Array(b, 0, a.n * 4), I = new Uint16Array(b, a.n * 12, a.t), [yaw, high, roll] = a.rest.map(v => v * R), rest = new THREE.Quaternion().setFromEuler(new THREE.Euler(high, -yaw, roll, 'ZXY')), line = new Float32Array(66), far = new Float32Array(33), up = SIDES.map(Math.sin), out = SIDES.map(Math.cos); let top = 0;
    for (let n = 0; n < a.t; n++) { if (I[n] > top) top = I[n]; if (n % 2048 === 2047) yield; } if (top >= a.n) throw broken('half a shape');
    for (let n = 0; n < P.length; n += 4) { const u = P[n + 1], v = Math.sqrt(P[n] * P[n] + P[n + 2] * P[n + 2]); for (let s = 0; s < 33; s++) { const w = u * up[s] + v * out[s]; if (!n || w > far[s]) { far[s] = w; line[s * 2] = u / 32767; line[s * 2 + 1] = v / 32767; } } if (n % 512 === 508) yield; } yield;
    for (const [n, m] of j.maps.entries()) {
      const { width: w, height: h } = m, from = new THREE.Texture(m), t = new THREE.FramebufferTexture(w, h); from.flipY = t.flipY = false; from.premultiplyAlpha = t.premultiplyAlpha = false; t.colorSpace = n ? THREE.NoColorSpace : THREE.SRGBColorSpace; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = 4; j.made.push(t); this.r.initTexture(t); yield;
      for (let y = 0, k = Math.ceil(SEND.rows * 1024 / w); y < h; y += k) { box.min.set(0, y); box.max.set(w, Math.min(h, y + k)); if (y + k >= h) t.generateMipmaps = true; /* with the last piece come the smaller pictures */ this.r.copyTextureToTexture(from, t, box, spot.set(0, y)); yield 1; } m.close();
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(new Uint16Array(b, a.n * 8, a.n * 2), 2, true)); g.setIndex(new THREE.BufferAttribute(I, 1)); g.boundingSphere = this.none.boundingSphere;
    const views = this.views.map(({ q }) => { const S = { line, axis: new THREE.Vector3(0, 1, 0).applyQuaternion(rest).applyQuaternion(q), mid: new THREE.Vector3(), size: 9 }, E = [[1, 0, 0], [0, 1, 0], [0, 0, 1]], hi = E.map(e => reach(S, ...e)), lo = E.map(e => reach(S, ...e.map(v => -v))); [HANG.wide, HANG.high, HANG.deep].forEach((v, c) => { S.size = Math.min(S.size, v * 2 / (hi[c] + lo[c])); }); S.mid.set(...hi.map((v, c) => (v - lo[c]) / 2)); return S; }); this.near.set(j.i, { g, maps: j.made, rest, views, glow: a.glow && new THREE.Vector3(...a.glow.map(v => Math.pow(v, 1 / 2.2))), at: new THREE.Vector3(...a.at || [0, 0, 0]) });
    for (const i of this.near.keys()) if (this.near.size > SWAP.keep && i !== this.now && i !== j.i) this.free(i);
  }
  // ---------------------------------------------------------------- every picture
  /** Just before the picture is drawn. xr: in the headset, where it hangs before the page. field: out there, not at the war table. eye: where you look from. Costs nothing while the shop is shut */
  frame(dt, xr, field, eye) {
    const { p, q } = this.e, { m, pit, rub, u, v } = this; if (!p.visible || p.tall || this.lost) { if (this.open) this.leave(); return; } if (!this.open) { this.open = true; for (const i in this.off) if (this.off[i] === 1) this.off[i] = 0; if (!this.of) this.read(); } if (xr && p.glass) p.mend();
    dt = clamp(dt, 0, .05); const i = p.shown, T = this.near.get(i); if (i !== this.want) { this.want = i; this.still = 0; this.hold = this.has(i); } else this.still += dt; this.last = Math.min(9, this.last + dt); if (!T && this.still > SWAP.ask) this.bring(i);
    // the one before goes, the next one comes. A page that has shut its window shows a picture again
    if (!xr && !p.glass) { this.w = 0; if (this.now !== i) this.now = -1; } if (this.now >= 0 && this.now !== i && (this.k -= dt / SWAP.out) <= 0) this.now = -1;
    if (this.now < 0) { this.k = 0; if (T && !p.dirty && this.still >= SWAP.rest && this.last >= SWAP.next) { this.now = i; this.first = this.w < .5; this.t = this.last = 0; this.near.delete(i); this.near.set(i, T); m.geometry = T.g; [u.paint.value, u.relief.value, u.gleam.value] = T.maps; if (T.glow) v.glow.value.copy(T.glow); else v.glow.value.set(0, 0, 0); } } if (this.now === i && i >= 0) { this.k = Math.min(1, this.k + dt / SWAP.in); this.hold = true; }
    this.w = clamp(this.w + (this.now === i && T ? dt / SWAP.in : this.hold && T ? 0 : -dt / SWAP.out), 0, 1); const N = this.near.get(this.now), w = soft(this.w); m.visible = !!N; rub.visible = xr && field && !!N; pit.visible = this.w > 0; if (!xr && w > p.glass) p.clear(w); if (!N && !pit.visible) return;
    const s = q.userData.w / p.W, home = xr ? q : this.stage, X = xr ? (p.stand[0] - p.W / 2) * s : 0, Y = xr ? (p.H / 2 - p.stand[1]) * s : 0; if (m.parent !== home) home.add(pit, rub, m); pit.position.set(X, Y, 0); pit.scale.setScalar(s); const P = pit.material; P.depthTest = !xr || !field; P.depthWrite = !xr; P.depthFunc = xr ? THREE.LessEqualDepth : THREE.AlwaysDepth;
    // The first one, whose picture is still there. Behind the window it is whole at once, for the page itself lets it through little by little. In the headset it comes a little sooner than the stage behind it, or its picture would fade before it is there
    const e = !N ? 0 : this.first && this.now === i ? xr ? soft(Math.min(1, this.k * 1.7)) : 1 : soft(this.k); v.on.value.set(xr ? w : 1, xr ? 1 : 0, e); if (!N) return;
    if (xr) look.copy(eye).applyMatrix4(M.copy(q.matrixWorld).invert()); else look.set(0, 0, HANG.eye); const n = xr ? field ? 1 : 2 : 0, V = this.views[n], S = N.views[n], z = Math.max(look.z, .4), t = this.t += dt, a = (t - .8 * (1 - Math.exp(-t / .8))) * Math.PI / HANG.round, breath = 1 + .045 * Math.sin(t * 1.8);
    // It keeps its place in the room. But for an eye that leans to the side, or in, it would soon stand before the words beside its stage. So all it sweeps stays between planes through the eye and the four borders (.004 beyond them): it gives way as soon as it reaches one, and becomes smaller where there is no room between two. The .003 and .006 are for its swaying
    const bx = p.pit[2] / 2 * s + .004, by = p.pit[3] / 2 * s + .004, r = (X + bx - look.x) / z, l = (X - bx - look.x) / z, o = (Y + by - look.y) / z, b = (Y - by - look.y) / z, r1 = reach(S, 1, 0, r), l1 = reach(S, -1, 0, -l), o1 = reach(S, 0, 1, o), b1 = reach(S, 0, -1, -b), f = 1 - HANG.z / z, k = Math.min(S.size, 2 * (bx * f - .003) / (r1 + l1), 2 * (by * f - .006) / (o1 + b1));
    m.position.set(clamp(X + V.x, X - bx - l * HANG.z + k * l1 + .003, X + bx - r * HANG.z - k * r1 - .003), clamp(Y + V.y, Y - by - b * HANG.z + k * b1 + .006, Y + by - o * HANG.z - k * o1 - .006) + .003 * Math.sin(t * 1.3), HANG.z); rub.position.copy(m.position); m.scale.setScalar(k * (.9 + .1 * soft(this.k))); m.position.addScaledVector(S.mid, -m.scale.x); m.quaternion.copy(sway.setFromEuler(lean.set(.05 * Math.sin(t * 1.1), 0, .03 * Math.sin(t * .8)))).multiply(N.rest).multiply(spin.set(0, Math.sin(a), 0, Math.cos(a)));
    // its lamp hangs on the stage, which is turned towards you: the shader counts in the frame of the stage
    u.at.value.set(e, breath); u.turn.value.setFromMatrix4(M.makeRotationFromQuaternion(m.quaternion)); m.quaternion.premultiply(V.q); u.page.value.setFromMatrix4(xr ? M.multiplyMatrices(q.matrixWorld, V.m) : V.m); if (!N.glow) { v.spot.value.w = 0; return; }
    lit.copy(N.at).multiplyScalar(m.scale.x).applyQuaternion(m.quaternion).add(m.position); const g = z / (z - lit.z); v.spot.value.set((look.x + (lit.x - look.x) * g - X) / s, (look.y + (lit.y - look.y) * g - Y) / s, 60, .42 * breath);
  }
  /** a flat screen, after the game's own picture: what one sees through the window of the page */
  paint() { const { p, s, x, y } = this.e, b = p.pit; if (this.open && p.glass > 0) this.draw(x + b[0] * s, innerHeight - y - (b[1] + b[3]) * s, b[2] * s, b[3] * s); }
  draw(x, y, w, h) { const r = this.r; r.getViewport(was); r.autoClear = false; r.setViewport(x - 1, y - 1, w + 2, h + 2); r.setScissor(x - 1, y - 1, w + 2, h + 2); r.setScissorTest(true); try { r.render(this.stage, this.eye); } finally { /* else the world goes into this small window from now on */ r.setScissorTest(false); r.setViewport(was); r.autoClear = true; } }
  /** a shader is only finished when something is painted with it: once behind the loading screen, in a corner */
  rehearse() { const L = [this.pit, this.rub, this.m]; this.stage.add(...L); for (const m of L) m.visible = true; this.draw(0, 0, 8, 8); for (const m of L) m.visible = false; this.e.q.add(...L); }
}
