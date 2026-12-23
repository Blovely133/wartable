// Reduces a mesh without moving its points, so every kept point still knows where it came from. Called by figure.py: node simplify.mjs <file without ending>
import fs from 'node:fs'; import { pathToFileURL } from 'node:url';
const { MeshoptSimplifier: M } = await import(pathToFileURL(`${process.env.WARTABLE_TOOLS || '../wartable-tools'}/node_modules/meshoptimizer/index.js`).href).catch(() => import('meshoptimizer')); await M.ready; if ('useExperimentalFeatures' in M) M.useExperimentalFeatures = true;
const fn = process.argv[2], h = JSON.parse(fs.readFileSync(fn + '.json', 'utf8')), b = fs.readFileSync(fn + '.bin'), part = i => { const [t, o, n] = h.parts[i]; return new (t === 'uint32' ? Uint32Array : Float32Array)(b.buffer.slice(b.byteOffset + o, b.byteOffset + o + n * 4)); };
const V = part(0), A = part(1), I = part(2), stride = A.length / (V.length / 3), out = [];
const cut = (idx, target, err, w, flags) => M.simplifyWithAttributes(idx, V, 3, A, stride, w, null, Math.min(idx.length, target * 3), err, flags)[0];
if (h.mode === 'far') out.push(cut(I, h.targets[0], 1, [.3, .3, .3, 1.2, 1.2], ['Permissive'])); // may join pieces of paint that are not neighbours on the picture, but only where the colours agree: see far.py
else if (h.mode === 'near') { let r = I; for (const e of [.004, .012, .05, .2, 1]) { r = cut(I, h.targets[0], e, [.35, .35, .35], ['Prune']); if (r.length / 3 <= h.targets[0] * 1.08) break; } out.push(r); }
else for (const [k, t] of h.targets.entries()) { // the near level is the mesh itself; the others are cut from it and share its points
  if (!k && I.length / 3 <= t * 1.05) { out.push(I); continue; } let r = I; for (const e of [[.01], [.03, .08, .2], [.08, .2, .5]][Math.min(k, 2)]) { r = cut(I, t, e, [.3, .3, .3, .45, .45], k && e < .1 ? ['Prune'] : []); if (r.length / 3 <= t * 1.12) break; }
  if (k && r.length / 3 > t * 1.5 && M.simplifySloppy) { const q = M.simplifySloppy(I, V, 3, null, t * 3, .1); const z = Array.isArray(q[0]) || q[0]?.length ? q[0] : q; if (z.length > 180) r = z; } out.push(r); }
out.forEach((r, i) => fs.writeFileSync(`${fn}.${i}.out`, Buffer.from(r.buffer, r.byteOffset, r.byteLength))); console.log(JSON.stringify(out.map(r => r.length / 3)));
