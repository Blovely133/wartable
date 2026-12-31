// Brings the little soldiers, catapults and beasts of the war table (assets/pieces.*) to the heights that js/sizes.js wants, without making them anew. No browser, no server.
//   node tools/dev/piecesize.mjs            may be run as often as you like: every piece knows how high it stands (h, in paces) and is only changed when the list says something else
import fs from 'node:fs'; import zlib from 'node:zlib'; import SIZES from '../../js/sizes.js'; const A = new URL('../../assets/', import.meta.url), J = JSON.parse(fs.readFileSync(new URL('pieces.json', A), 'utf8')), B = zlib.gunzipSync(fs.readFileSync(new URL('pieces.bin.gz', A)));
/** what somebody is called among the pieces, and how high they stood before pieces carried their own height */
const WHO = { footman: ['creep_melee_sun', 1.95], acolyte: ['creep_ranged_sun', 2.0], husk: ['creep_melee_dusk', 1.95], priest: ['creep_ranged_dusk', 2.15], siege_sun: ['siege_sun', 1.79], siege_dusk: ['siege_dusk', 1.79], boar: ['neutral_boar', 2.5], brute: ['neutral_brute', 3.6], fenmaw: ['boss_fenmaw', 4.8], treeling: ['treeling', 1.9] };
let changed = 0; for (const [who, want] of Object.entries(SIZES.table.pieces)) {
  const [n, first] = WHO[who] || ['neutral_' + who, want], m = J.meshes[n]; if (!m) { console.log(who, 'has no piece yet: node tools/dev/pieces.mjs', who); continue; } const k = want / (m.h ?? first); m.h = want; if (Math.abs(k - 1) < 1e-6) continue; changed++; m.s *= k;
  for (let i = 0; i < m.n * 2; i++) { const o = m.v + i * 2; B.writeInt16LE(Math.max(-32767, Math.min(32767, Math.round(B.readInt16LE(o) * k))), o); }          // the height and the depth about which legs, arms and head turn
  console.log(who, 'x', k.toFixed(3), '->', want, 'paces');
}
fs.writeFileSync(new URL('pieces.json', A), JSON.stringify(J)); if (changed) fs.writeFileSync(new URL('pieces.bin.gz', A), zlib.gzipSync(B, { level: 9 })); console.log(changed ? changed + ' pieces changed' : 'all pieces stand as high as they should');
