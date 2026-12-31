// Cuts a mesh down without moving its points, so every point that stays still knows which bone holds it and where it lies in the picture. Called by live.py: node live.mjs <file without ending>
// <file>.json: k numbers a point beside its place (directions, places in the picture, bones), what each of them weighs, and the jobs: how many triangles, how large an error at most (one after the other until it is enough), flags of meshoptimizer
import fs from 'node:fs'; import { pathToFileURL } from 'node:url';
const { MeshoptSimplifier: M } = await import(pathToFileURL(`${process.env.WARTABLE_TOOLS || '../wartable-tools'}/node_modules/meshoptimizer/index.js`).href).catch(() => import('meshoptimizer')); await M.ready; if ('useExperimentalFeatures' in M) M.useExperimentalFeatures = true;
const fn = process.argv[2], h = JSON.parse(fs.readFileSync(fn + '.json', 'utf8')), b = fs.readFileSync(fn + '.bin'), part = i => { const [t, o, n] = h.parts[i]; return new (t === 'uint32' ? Uint32Array : Float32Array)(b.buffer.slice(b.byteOffset + o, b.byteOffset + o + n * 4)); };
const V = part(0), A = part(1), I = part(2), out = [];
for (const j of h.jobs) {
  let r = I; for (const e of j.errors) { r = M.simplifyWithAttributes(I, V, 3, A, h.k, h.weights, null, Math.min(I.length, j.target * 3), e, j.flags)[0]; if (r.length / 3 <= j.target * 1.002) break; } out.push(r);
}
out.forEach((r, i) => fs.writeFileSync(`${fn}.${i}.out`, Buffer.from(r.buffer, r.byteOffset, r.byteLength))); console.log(JSON.stringify(out.map(r => r.length / 3)));
