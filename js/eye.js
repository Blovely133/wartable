// What is the same for everything in a picture is told to the card once, in one piece. three.js tells it to every shader by itself, and again for the second eye: with some sixty shaders that was one order in seven.
// The shaders stay as they are written: when one is built (Material.onBeforeCompile), the names it uses for these things are led to the piece on the card
import { THREE, G } from './gfx.js';
import { W } from './world.js';
/** every number and direction in W, the light and the air of the whole field, and the clock of the board: [who holds it, its kind, its name in the piece]. Those of four first, then those of three, each with a single number to fill it up: so they lie without gaps, as the card wants them (std140) */
const SHARED = (() => {
  const kind = v => typeof v === 'number' ? 'float' : v && v.isVector3 ? 'vec3' : v && v.isVector4 ? 'vec4' : v && v.isMatrix4 ? 'mat4' : '', by = { mat4: [], vec4: [], vec3: [], float: [] }; for (const n in W) { const k = kind(W[n].value); if (k) by[k].push([W[n], k, 'all_' + n]); } by.float.push([G.time, 'float', 'all_clock']);
  const out = [...by.mat4, ...by.vec4]; for (const v of by.vec3) out.push(v, by.float.shift() || [{ value: 0 }, 'float', v[2] + '_']); return [...out, ...by.float];
})(), FROM = 36, SIZE = SHARED.reduce((n, s) => n + { mat4: 16, vec4: 4, vec3: 3, float: 1 }[s[1]], FROM) + 3 >> 2 << 2;
const PIECE = `layout(std140) uniform Eye { highp mat4 eyeP, eyeV; highp vec3 eyeAt; highp float eyeN; ${SHARED.map(([, t, n]) => `highp ${t} ${n};`).join(' ')} };\n#define projectionMatrix eyeP\n#define viewMatrix eyeV\n#define cameraPosition eyeAt\n`;
const led = u => { const out = []; if (u) for (const n in u) for (const s of SHARED) if (u[n] === s[0]) out.push([n, s[2]]); return out; };
/** the text of a shader without its own lines for these names */
const bare = (text, gone) => text.replace(/\buniform\s+((?:highp|mediump|lowp)\s+)?(\w+)\s+([^;{}]+);/g, (all, p = '', type, list) => { const L = list.split(',').map(s => s.trim()), keep = L.filter(n => !gone.has(n)); return keep.length === L.length ? all : keep.length ? `uniform ${p}${type} ${keep.join(', ')};` : ''; });
const M = THREE.Material.prototype, key = M.customProgramCacheKey;
M.onBeforeCompile = function (s) { if (!s.uniforms.around && /\buniform sampler2D around\b/.test(s.fragmentShader)) Object.defineProperty(s.uniforms, 'around', { value: W.around }); /* whoever calms down (CALM in js/gfx.js) gets the picture he looks into by himself */ const L = led(s.uniforms), gone = new Set(L.map(l => l[0])), head = PIECE + L.map(([a, b]) => `#define ${a} ${b}\n`).join(''); s.vertexShader = head + bare(s.vertexShader, gone); s.fragmentShader = head + bare(s.fragmentShader, gone); };
/** two shaders with the same words are only one if they mean the same things by them */
M.customProgramCacheKey = function () { return key.call(this) + led(this.uniforms).join(); };

/** Who tells the card about a picture, for every renderer. three.js calls this hook of a scene when the eyes of the picture are known and nothing is drawn yet. A page with a renderer of its own (tests/pages) is set up here by itself */
const TELL = new WeakMap(); THREE.Scene.prototype.onBeforeRender = (r, s, c) => { if (!TELL.has(r)) tellOnce(r); TELL.get(r)(c); };
/** Pictures that many shaders look at. Each keeps one place on the card, behind the sixteen that three.js deals out anew for every shader: there it is put once, and stays. `map` is one of them only in the shaders of the powers, which all share one; people and things that fly bring their own */
const MANY = new Set(['shMap', 'lightMap', 'shade', 'hMap', 'heights', 'detail', 'nature', 'tiles', 'macro', 'paint', 'bones', 'builds', 'tone', 'atlas', 'plate', 'ways', 'shapes', 'herd', 'around']), OWNMAP = /^(actor|glass.*|thrown|sky|far|Mesh.*|Points.*)$/, places = new WeakMap(), FIRST = 16, LAST = 31; let free = FIRST, place = 0, heard, from = null, via = null, turn = 0;
const placed = t => { if (t !== from) { from = t; via = Object.create(t); via.allocateTextureUnit = () => place; } return via; };
/** turn: which call of render this is. In each of them a shader asks for such a picture once: it cannot lose its place in between */
const settle = p => { p.settled = true; for (const q of p.getUniforms().seq) if (q.size === undefined && (MANY.has(q.id) || q.id === 'map' && !OWNMAP.test(p.name))) { const set = q.setValue; let last = null, then = -1; q.setValue = function (gl, v, t) { heard = t; if (v === last && turn === then) return; let u = v ? places.get(v) : undefined; if (u === undefined && v && free <= LAST) places.set(v, u = free++); if (u === undefined) set.call(this, gl, v, t); else { place = u; set.call(this, gl, v, placed(t)); last = v; then = turn; } }; } };
/** where a shared picture has its place, or undefined */
export const placeOf = t => places.get(t);

export function tellOnce(R) {
  const gl = R.getContext(), step = gl.getParameter(gl.UNIFORM_BUFFER_OFFSET_ALIGNMENT), STEP = Math.ceil(SIZE * 4 / step) * step, EYES = 4, data = new Float32Array(EYES * STEP / 4), who = [], paint = R.render, draw = R.renderBufferDirect; let ring, at = 0, n = 0, seen = null;
  const put = (m, o) => data.set(m.elements, o);
  // eight of them in turn, a fresh one for every call of render: none is written while the card may still be reading it
  const make = () => { ring = Array.from({ length: 8 }, () => { const b = gl.createBuffer(); gl.bindBuffer(gl.UNIFORM_BUFFER, b); gl.bufferData(gl.UNIFORM_BUFFER, EYES * STEP, gl.DYNAMIC_DRAW); return b; }); gl.bindBufferRange(gl.UNIFORM_BUFFER, 0, ring[0], 0, SIZE * 4); };
  const add = c => {
    let o = n * STEP / 4; const e = c.matrixWorld.elements; who[n++] = c; put(c.projectionMatrix, o); put(c.matrixWorldInverse, o + 16); data[o + 32] = e[12]; data[o + 33] = e[13]; data[o + 34] = e[14]; o += FROM;
    for (let i = 0; i < SHARED.length; i++) { const s = SHARED[i], v = s[0].value; switch (s[1]) { case 'float': data[o++] = v; break; case 'vec3': data[o++] = v.x; data[o++] = v.y; data[o++] = v.z; break; case 'vec4': data[o++] = v.x; data[o++] = v.y; data[o++] = v.z; data[o++] = v.w; break; default: put(v, o); o += 16; } }
  };
  /** before anything is drawn: all eyes of this call at once */
  const tell = c => { if (bound !== theirs) lay(theirs); const to = R.getRenderTarget(); state = R.state; props = R.properties; info = R.info; where = to === null ? 0 : to.isXRRenderTarget ? 1 : 2; turn++; for (const p of R.info.programs) if (!p.settled && p.isReady()) settle(p); n = 0; seen = null; at = (at + 1) % ring.length; if (c.isArrayCamera) for (const q of c.cameras) add(q); else add(c); gl.bindBuffer(gl.UNIFORM_BUFFER, ring[at]); gl.bufferSubData(gl.UNIFORM_BUFFER, 0, data, 0, n * STEP / 4); };
  const look = c => { let i = 0; while (i < n && who[i] !== c) i++; if (i === n) { tell(c); i = 0; } seen = c; gl.bindBufferRange(gl.UNIFORM_BUFFER, 0, ring[at], i * STEP, SIZE * 4); };
  // The short way. m.quick: what three.js found out about a material (its program, its values), o.quick: the same for a thing (its bindings, the kind of its corners)
  let state, props, info, T, where = 0, era = 0, own = false, bound = null, theirs = null, lastP, lastM, X = null; const O3 = THREE.Object3D.prototype, BG = THREE.BufferGeometry.prototype, PICS = new Set([gl.SAMPLER_2D, gl.SAMPLER_3D, gl.SAMPLER_CUBE, gl.SAMPLER_2D_ARRAY, gl.SAMPLER_2D_SHADOW, gl.SAMPLER_CUBE_SHADOW, gl.SAMPLER_2D_ARRAY_SHADOW, gl.INT_SAMPLER_2D, gl.UNSIGNED_INT_SAMPLER_2D]), OWN = /^(projectionMatrix|viewMatrix|cameraPosition|isOrthographic|logDepthBufFC|toneMappingExposure|receiveShadow|center|_gl_DrawID|(directional|spot|point)Shadow.*|bind.*|bone.*|batching.*|morph.*|probes.*|clipping.*)$/;          // OWN: what three.js sets by itself. A shader that asks for one of these goes the long way
  const idle = function () { return this; }, GL = Object.getPrototypeOf(gl); gl.bindVertexArray = v => { bound = v; if (!own) theirs = v; GL.bindVertexArray.call(gl, v); };
  const lay = v => { own = true; gl.bindVertexArray(v); own = false; };          // three.js must go on believing that its own bindings are the last ones: they are put back before it draws
  for (const n of ['setAttribute', 'deleteAttribute', 'setIndex', 'dispose']) { const was = BG[n]; BG[n] = function (a, b) { this.laid = (this.laid || 0) + 1; return was.call(this, a, b); }; } { const was = M.dispose; M.dispose = function () { this.quick = undefined; was.call(this); }; }
  const feed = (list, U) => { T.resetTextureUnits(); for (let i = 0; i < list.length; i++) { const u = list[i], v = U[u.id]; if (v.needsUpdate !== false) u.setValue(gl, v.value, T); } };
  /** remembers what three.js has just found out, if the thing is one of the ordinary kind */
  const learn = (g, m, o, k) => {
    T = heard; if (!T || k !== null || !o.isMesh || o.isBatchedMesh && !(X && g.index) || o.isSkinnedMesh || !m.isShaderMaterial || m.wireframe || m.lights || m.fog || m.clipping || m.uniformsGroups.length || Object.keys(g.morphAttributes).length || !g.index && !g.attributes.position) return;
    const P = props.get(m), p = P.currentProgram, I = g.index, B = I ? { Uint8Array: gl.UNSIGNED_BYTE, Uint16Array: gl.UNSIGNED_SHORT, Uint32Array: gl.UNSIGNED_INT }[I.array.constructor.name] : 1; if (!p || !p.settled || !P.uniformsList || !B || P.__version !== m.version) return; const map = p.getUniforms().map, kind = o.isBatchedMesh ? 2 : o.isInstancedMesh ? 1 : 0; let r = m.quick;
    if (r === undefined || r.p !== p || r.v !== m.version || r.era !== era || r.where !== where || r.kind !== kind || r.list !== P.uniformsList) { for (const id in map) if (map[id].addr !== null && !(id === 'bones' && P.uniforms.bones) && (map[id].seq || OWN.test(id))) return; m.quick = r = { p, v: m.version, era, where, kind, list: P.uniformsList, U: P.uniforms, pics: P.uniformsList.filter(u => PICS.has(u.type)), mv: map.modelViewMatrix, nm: map.normalMatrix, mm: map.modelMatrix, hook: false }; }
    if (o.onBeforeRender !== O3.onBeforeRender || o.onAfterRender !== O3.onAfterRender) r.hook = true;          // somebody may change values between two things: then they are looked at every time
   
    o.quick = { r, g, laid: g.laid, vao: theirs, I, iv: I ? I.version : 0, type: B, bytes: I ? I.array.BYTES_PER_ELEMENT : 1 }; if (!r.mv && !r.nm) { o.modelViewMatrix.multiplyMatrices = idle; o.normalMatrix.getNormalMatrix = idle; }
  };
  const quick = (q, r, g, m, o) => {
    const p = lastP = r.p, I = q.I, d = g.drawRange; state.setMaterial(m, o.matrixWorld.determinantAffine() < 0); state.useProgram(p.program);
    if (r.hook || p.fed !== m || p.then !== turn || m.uniformsNeedUpdate === true) { feed(r.list, r.U); p.fed = m; p.then = turn; m.uniformsNeedUpdate = false; } else if (r.pics.length) feed(r.pics, r.U);          // for the second eye only the pictures: other things may have taken their places
    if (r.mv !== undefined) r.mv.setValue(gl, o.modelViewMatrix); if (r.nm !== undefined) r.nm.setValue(gl, o.normalMatrix); if (r.mm !== undefined) r.mm.setValue(gl, o.matrixWorld);
    const from = Math.max(d.start, 0), n = Math.min(d.start + d.count, I ? I.count : g.attributes.position.count) - from; if (n < 0 || n === Infinity) return; if (bound !== q.vao) lay(q.vao);
    if (r.kind === 2) { const A = o._multiDrawCounts, N = o._multiDrawCount; if (N === 0) return; X.multiDrawElementsWEBGL(gl.TRIANGLES, A, 0, q.type, o._multiDrawStarts, 0, N); let all = 0; for (let i = 0; i < N; i++) all += A[i]; info.update(all, gl.TRIANGLES, 1); }
    else if (r.kind === 1 || g.isInstancedBufferGeometry) { const N = r.kind === 1 ? o.count : Math.min(g.instanceCount, g._maxInstanceCount !== undefined ? g._maxInstanceCount : Infinity); if (N === 0) return; if (I) gl.drawElementsInstanced(gl.TRIANGLES, n, q.type, from * q.bytes, N); else gl.drawArraysInstanced(gl.TRIANGLES, from, n, N); info.update(n, gl.TRIANGLES, N); }
    else { if (I) gl.drawElements(gl.TRIANGLES, n, q.type, from * q.bytes); else gl.drawArrays(gl.TRIANGLES, from, n); info.update(n, gl.TRIANGLES, 1); }
  };
  const long = (c, s, g, m, o, k) => {
    if (bound !== theirs) lay(theirs); if (o.modelViewMatrix.multiplyMatrices === idle) { delete o.modelViewMatrix.multiplyMatrices; delete o.normalMatrix.getNormalMatrix; o.modelViewMatrix.multiplyMatrices(c.matrixWorldInverse, o.matrixWorld); o.normalMatrix.getNormalMatrix(o.modelViewMatrix); }
    let p = props.get(m).currentProgram; if (m.isShaderMaterial && p !== undefined && p.fed !== m && lastP === p && lastM === m) m.uniformsNeedUpdate = true;          // it would think its values are still there
    draw(c, s, g, m, o, k); lastP = p = props.get(m).currentProgram; lastM = m; if (p !== undefined) { p.fed = m; p.then = turn; } if (R.short) learn(g, m, o, k);
  };
  const many = () => { X = R.extensions.has('WEBGL_multi_draw') ? R.extensions.get('WEBGL_multi_draw') : null; };
  R.short = !new URLSearchParams(location.search).has('long'); make(); many(); R.domElement.addEventListener('webglcontextrestored', () => { era++; heard = undefined; bound = theirs = null; make(); many(); });
  TELL.set(R, tell);
  R.render = function (s, c) { n = 0; seen = null; paint.call(R, s, c); if (bound !== theirs) lay(theirs); };
  R.renderBufferDirect = (c, s, g, m, o, k) => { if (c !== seen) look(c); const q = o.quick, r = m.quick; if (q !== undefined && r !== undefined && q.r === r && q.g === g && q.laid === g.laid && q.I === g.index && (q.I === null || q.iv === q.I.version) && r.v === m.version && r.era === era && r.where === where && k === null && R.short) quick(q, r, g, m, o); else long(c, s, g, m, o, k); };
}
