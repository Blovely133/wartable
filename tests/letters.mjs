// Pages without a browser: how wide a word is comes from the game's own fonts, and a sheet of paper that passes for a canvas writes down every word that is drawn on it. For tests that should not wait for a browser
import fs from 'node:fs'; import zlib from 'node:zlib'; const TAGS = 'cmap head hhea hmtx maxp name OS/2 post cvt fpgm glyf loca prep CFF VORG EBDT EBLC gasp hdmx kern LTSH PCLT VDMX vhea vmtx BASE GDEF GPOS GSUB'.split(' ');
/** letters that were asked for and that the fonts do not have */
export const lost = new Set();
/** a font as (text, size) => width: the tables of a woff2 file that say which picture a letter has and how wide that is. Without kerning, which only makes a line narrower */
export function font(file) {
  const b = fs.readFileSync(new URL(`../assets/${file}.woff2`, import.meta.url)), T = {}; let o = 48, at = 0; const num = () => { let v = 0, c; do { c = b[o++]; v = v * 128 + (c & 127); } while (c & 128); return v; };
  for (let i = 0; i < b.readUInt16BE(12); i++) { const f = b[o++], tag = (f & 63) === 63 ? b.toString('latin1', o, o += 4) : TAGS[f & 63] || f, len = num(), other = /^(glyf|loca)$/.test(tag) ? f >> 6 !== 3 : f >> 6 !== 0, n = other ? num() : len; T[tag] = { at, n, other }; at += n; }
  const d = zlib.brotliDecompressSync(b.subarray(o, o + b.readUInt32BE(20))), t = k => d.subarray(T[k].at, T[k].at + T[k].n), em = t('head').readUInt16BE(18), wide = t('hhea').readUInt16BE(34), h = t('hmtx'), c = t('cmap'), G = new Map();
  for (let i = 0; i < c.readUInt16BE(2); i++) { const s = c.readUInt32BE(8 + i * 8), n = c.readUInt16BE(s + 6), q = (row, j) => s + 14 + (row ? 2 : 0) + row * n + j * 2; if (c.readUInt16BE(s) !== 4) continue; for (let j = 0; j * 2 < n; j++) for (let u = c.readUInt16BE(q(1, j)), z = c.readUInt16BE(q(0, j)), add = c.readUInt16BE(q(2, j)), p = c.readUInt16BE(q(3, j)), a = u; u <= z && u < 65535; u++) { const g = p ? c.readUInt16BE(q(3, j) + p + (u - a) * 2) : u; if (g || !p) G.set(u, g + add & 65535); } }
  return (s, z) => { let w = 0; for (const l of String(s)) { const g = G.get(l.codePointAt(0)); if (g === undefined) lost.add(l); const i = Math.min(g ?? 0, wide - 1); w += T.hmtx.other ? h.readUInt16BE(1 + i * 2) : h.readUInt16BE(i * 4); } return w / em * z; };
}
const FONT = { Grenze: font('grenze'), Barlow: font('barlow'), BarlowM: font('barlow_m') };
/** A canvas that only pretends. words: everything written since it was emptied: s, the box of its letters l, t, r, b, their size z, q how far the word was squeezed, and under what was filled over it later */
export function paper() {
  let box = null; const g = { font: '20px Barlow', textAlign: 'left', fillStyle: '', words: [] }, now = () => { const [, z, f] = /([\d.]+)px (\w+)/.exec(g.font); return [FONT[f], +z]; };
  Object.assign(g, {
    measureText(s) { const [f, z] = now(); return { width: f(s, z) }; }, beginPath() { box = null; }, roundRect(...b) { box = b; },
    fillText(s, x, y, max = Infinity) { const [f, z] = now(), all = f(s, z), w = Math.min(all, max), l = g.textAlign === 'center' ? x - w / 2 : g.textAlign === 'right' ? x - w : x; if (String(s).trim()) g.words.push({ s: String(s).trim(), l, r: l + w, t: y - z * .72, b: y + z * .02, z, q: w / all, under: null }); },
    fill() { if (box && !/^rgba.*, *0?\.\d+\)$/.test(g.fillStyle)) for (const w of g.words) if (box[0] < w.r - 2 && box[0] + box[2] > w.l + 2 && box[1] < w.b - 2 && box[1] + box[3] > w.t + 2) w.under = box; },
  }); return new Proxy(g, { get: (o, k) => k in o ? o[k] : /Gradient$/.test(k) ? () => ({ addColorStop() { } }) : () => 0, set: (o, k, v) => (o[k] = v, true) });
}
/** lets panels believe that there is a page */
export function pretend() { const el = () => { const g = paper(); return { style: {}, getContext: () => g }; }; globalThis.document = { createElement: el }; globalThis.localStorage = { getItem: () => null, setItem() { } }; globalThis.Path2D ||= class { }; }
