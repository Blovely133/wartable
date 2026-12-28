// What your powers and your things do: one card that stands on the upper edge of your bar for as long as you point at a picture there, and beside the shop for what lies in it. js/facts.js knows what is true and no canvas, this file knows where, when and how it is shown and no rules
import { THREE } from './gfx.js';
import { C, Pane } from './hud.js';
import * as facts from './facts.js';
const B = 'Barlow, "Barlow Condensed", sans-serif', M = 'BarlowM, "Barlow Condensed", sans-serif', G = 'Grenze, Georgia, serif', LINE = 'rgba(196,145,63,.3)', WARN = '#ff8a72', TIP = 16, LOW = 378, ROW = 1130, SPACE = /(?<!(?:^| )\+?\d[\d.,]*%?) /;
/** The two forms of a card, in points: side by side, and one under the other for a narrow screen. Z: the smallest letters there are on it. BIG: the numbers of the level you have. LH: from line to line */
const WIDE = [1300, 540], TALL = [720, 1100], Z = 36, BIG = 45, LH = 43;
const font = (z, f) => `${f === M ? 500 : 600} ${z}px ${f}`;
/** what weakens it, magic resistance or armour, in the colours of intelligence and strength */
const SORT = { magic: '#66b6ff', physical: '#f2694a' };
/** For the row above you, where a card would hang in the field: one line. What the next level changes, three things at most; and a power you have not learnt yet says what it does. k measures it */
export function change(d, k) { if (!d.level) return d.text; let s = '', n = 3; for (const { name, v } of d.rows) { if (v[d.level] === v[d.level - 1]) continue; const t = `${s}${s && ' · '}${name}: ${v[d.level - 1]} to ${v[d.level]}`; if (!n-- || k.wide(t, 40) > ROW) break; s = t; } return s; }

/** Draws what facts say. It is measured first and painted after that: on is false while it only measures */
export class Card {
  /** D: the pictures the game has loaded */
  constructor(D, tall = false, k = 1) { this.D = D; this.c = document.createElement('canvas'); this.x = this.c.getContext('2d'); this.k = 0; this.fit(tall, k); this.on = false; this.h = this.top = 0; this.least = 99; this.tight = []; this.seen = new Map(); }
  /** another form, or more pixels to a point. True if the canvas has another size now */
  fit(tall, k) { [this.W, this.H] = tall ? TALL : WIDE; if (tall === this.tall && k === this.k) return false; this.tall = tall; this.k = k; this.c.width = Math.round(this.W * k); this.c.height = Math.round(this.H * k); return true; }
  box(x, y, w, h, fill, line, lw = 2, r = 8) { if (!this.on) return; const g = this.x, k = line ? lw : 0; g.beginPath(); g.roundRect(x + k / 2, y + k / 2, w - k, h - k, r); if (fill) { g.fillStyle = fill; g.fill(); } if (line) { g.strokeStyle = line; g.lineWidth = lw; g.stroke(); } }
  disc(x, y, r, c) { if (!this.on) return; const g = this.x; g.fillStyle = c; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }
  /** how wide a text is. Kept until the next card: its height is asked for before it is painted, and that of the three others too */
  wide(s, z, f = B) { const k = z + f + s; let w = this.seen.get(k); if (w === undefined) { this.x.font = font(z, f); this.seen.set(k, w = this.x.measureText(s).width); } return w; }
  /** text on a line. max: no wider than that, it is squeezed. Gives back how wide it came out */
  txt(s, x, y, z, c, f = B, a = 'left', max) { const w = this.wide(s, z, f); if (this.on) { const g = this.x; this.least = Math.min(this.least, z); if (max && w > max) this.tight.push(`${s} (${(max / w).toFixed(2)})`); g.font = font(z, f); g.fillStyle = c; g.textAlign = a; g.textBaseline = 'alphabetic'; g.fillText(s, x, y, max); } return Math.min(w, max || w); }
  /** a text in lines no wider than w. No word alone on the last one, and a number stays with what it counts */
  lines(s, w, z = Z, f = M) { const L = []; let l = ''; for (const q of s.split(SPACE)) if (l && this.wide(l + ' ' + q, z, f) > w) { L.push(l); l = q; } else l = l ? l + ' ' + q : q; if (L.length && l && !l.includes(' ')) { const a = L.pop().split(SPACE); if (a.length > 2) l = a.pop() + ' ' + l; L.push(a.join(' ')); } return l ? [...L, l] : L; }
  /** the fonts have no arrow */
  arrow(x, y, s, c) { if (!this.on) return; const g = this.x; g.strokeStyle = c; g.lineWidth = s * .2; g.lineCap = g.lineJoin = 'round'; g.beginPath(); g.moveTo(x - s / 2, y); g.lineTo(x + s / 2, y); g.moveTo(x + s * .12, y - s * .36); g.lineTo(x + s / 2, y); g.lineTo(x + s * .12, y + s * .36); g.stroke(); }
  /** a brass frame with a light in it, and in that what paint draws */
  frame(x, y, s, paint) { if (!this.on) return; const g = this.x, l = g.createRadialGradient(x + s / 2, y + s / 2, 4, x + s / 2, y + s / 2, s * .75); l.addColorStop(0, '#575077'); l.addColorStop(1, '#1b1730'); g.save(); g.beginPath(); g.roundRect(x, y, s, s, 12); g.clip(); g.fillStyle = l; g.fillRect(x, y, s, s); try { paint(g); } finally { g.restore(); } this.box(x - 2, y - 2, s + 4, s + 4, null, C.brass, 3, 13); }
  pic(i, x, y, s) { this.frame(x, y, s, g => g.drawImage(this.D.icons, i % 8 * 128, (i >> 3) * 128, 128, 128, x, y, s, s)); }
  /** the picture of a thing. what: which one it is. Once the things have a sheet of their own, hud.js knows how to draw from it (goods) */
  good(n, what, x, y, s) { const f = Pane.prototype.goods; f && what !== undefined ? this.frame(x, y, s, () => f.call(this, what, x, y, s)) : this.pic(n, x, y, s); }
  name(s, x, y, w) { let z = 56; while (z > 44 && this.wide(s, z, G) > w) z--; this.txt(s, x, y, z, C.pale, G, 'left', w); }
  /** how high the body of a card gets by itself, in either form */
  size(d, o = {}, tall = this.tall) { const was = this.tall; this.on = false; this.tall = tall; const h = Math.ceil(this.body(d, { ...o, least: 0 }, 0)); this.tall = was; return h; }
  body(d, o, Y) { return this.tall ? this.high(d, o, Y) : this.flat(d, o, Y); }
  /** d: what facts say. key: the name of the button. at: where its tongue points, in points (left out: no tongue). under: it hangs from the bar instead of standing on it. least: its body is at least so high, so that nothing jumps from one power to the next */
  draw(d, o = {}) {
    const g = this.x, h = this.h = Math.max(o.least || 0, this.size(d, o)), tip = o.at === undefined ? 0 : TIP, y = this.top = o.under ? tip : this.H - tip - h; g.setTransform(this.k, 0, 0, this.k, 0, 0); g.clearRect(0, 0, this.W, this.H); this.on = true; this.least = 99; this.tight = []; this.box(0, y, this.W, h, C.ink, C.brass, 4, 16);
    if (tip) { const e = o.under ? y + 3 : y + h - 3, t = o.under ? y - tip + 2 : y + h + tip - 2, a = Math.max(40, Math.min(this.W - 40, o.at)); g.fillStyle = C.ink; g.strokeStyle = C.brass; g.lineWidth = 4; g.lineJoin = 'round'; g.beginPath(); g.moveTo(a - 24, e); g.lineTo(a, t); g.lineTo(a + 24, e); g.fill(); g.stroke(); g.fillRect(a - 21, o.under ? e - 1 : e - 5, 42, 6); }
    this.body(d, o, y); this.on = false; return this;
  }
  /** who and why on the left, the numbers on the right */
  flat(d, o, Y) { const p = d.cost === undefined, l = this[p ? 'power' : 'thing'](d, o, 24, Y + 24, 500), r = this[p ? 'table' : 'gives'](d, 544, Y + 14, 742, Math.max(l - Y - 6, (o.least || 0) - 28)); return Math.max(l + 22, r + 14) - Y; }
  /** or one under the other */
  high(d, o, Y) { const p = d.cost === undefined, l = this[p ? 'power' : 'thing'](d, o, 24, Y + 24, 672); return this[p ? 'table' : 'gives'](d, 12, l + 18, 696, (o.least || 0) + Y - l - 32) + 14 - Y; }

  power(d, o, x, y, w) {
    const s = 116, k = o.key, X = x + s + 22; this.pic(d.icon, x, y, s); this.name(d.name, X, y + 46, w - s - 22); let a = X; if (k) { const q = this.wide(k, Z) + 22; this.box(X, y + 67, q, 48, C.slate2); this.txt(k, X + 11, y + 103, Z, C.aqua); a += q + 14; }
    const from = d.from > 1 ? `from hero level ${d.from}` : '', [t, c] = d.level === null ? [from, C.dust] : d.can ? [d.level ? `${k ? 'picks' : 'ready for'} level ${d.level + 1}` : k ? 'learns it' : 'ready to learn', C.aqua] : [d.level ? `Level ${d.level} of ${d.top}` : from || 'not learnt yet', C.dust]; this.txt(t, a, y + 103, Z, c, B, 'left', x + w - a);
    y += s + 48; const q = d.sort ? this.wide(' · ' + d.sort, Z) : 0, e = this.txt(d.kind, x, y, Z, C.brass, B, 'left', w - q); if (q) this.txt(d.sort, x + e + q - this.wide(d.sort, Z), y, Z, SORT[d.sort]); y += 46; for (const l of this.lines(d.text, w)) { this.txt(l, x, y, Z, C.pale, M); y += LH; }
    if (!d.later.length) return y - 32; for (const t of d.later) { this.disc(x + 24, y + 16, 24, '#4a4380'); this.txt(String(t.at), x + 24, y + 29, Z, C.pale, B, 'center'); this.txt('Talent: ' + t.text, x + 62, y + 29, Z, C.dust, M, 'left', w - 62); y += 56; } return y - 20;
  }
  /** a column for each level. The one you have stands on gold, the one a level-up can bring on aqua. Next to the word the level of yours that allows the next one, if you cannot have it yet. Below a line what does not grow */
  table(d, x, y, w, least) {
    const n = d.top, cw = this.tall ? n === 3 ? 116 : 101 : n === 3 ? 124 : 108, R = x + w - 12, L = R - cw * n, step = 54, head = 52, g = this.x, y0 = y, now = (d.level ?? 0) - 1, next = d.can ? d.level : -1, col = i => L + cw * i, gap = 34, flow = []; let row = null, used = 0;
    for (const [a, b] of d.same) { const q = this.wide(a, Z, M) + 11 + this.wide(b, Z); if (!row || used + gap + q > R - x - 20) { flow.push(row = []); used = -gap; } row.push([a, b, q]); used += gap + q; }
    const bh = head + d.rows.length * step + 6; this.box(x, y, w, Math.max(8 + bh + (flow.length ? 20 + flow.length * 48 : 8), least), C.slate, null, 0, 10); y += 8; if (now >= 0) { this.box(col(now), y, cw, bh, 'rgba(255,208,97,.15)', C.sun, 3, 9); this.box(col(now), y, cw, head - 4, C.sun, null, 0, 9); } if (next >= 0) this.box(col(next), y, cw, bh, 'rgba(127,232,220,.10)', C.aqua, 3, 9);
    { const q = this.txt('Level', x + 20, y + 37, Z, C.dust, M); if (d.level && d.from > 1) this.txt('next at ' + d.from, x + 31 + q, y + 37, Z, C.aqua, M); } for (let i = 0; i < n; i++) this.txt(String(i + 1), col(i) + cw / 2, y + 37, Z + 2, i === now ? C.ink : i === next ? C.aqua : C.dust, B, 'center'); if (now >= 0 && next >= 0) { this.disc(col(next), y + 24, 18, C.ink); this.arrow(col(next), y + 24, 21, C.aqua); } y += head;
    for (const r of d.rows) { let p = r.plus ? this.wide(r.plus, Z) + 11 : 0; if (this.wide(r.name, Z, M) + p > L - x - 28) p = 0; /* no room for what your things add: it is in the numbers anyway */ const q = this.txt(r.name, x + 20, y + 39, Z, C.pale, M, 'left', L - x - 28); if (p) this.txt(r.plus, x + 31 + q, y + 39, Z, C.green); r.v.forEach((v, i) => { const big = i === now || i === next; this.txt(v, col(i) + cw / 2, y + (big ? 42 : 39), big ? BIG : Z, i === now ? C.gold : i === next ? C.aqua : d.level || d.can ? C.dust : C.pale, big ? B : M, 'center', cw - 10); }); y += step; }
    y += 6; if (!flow.length) return Math.max(y + 8, y0 + least); y += 14; if (this.on) { g.strokeStyle = LINE; g.lineWidth = 2; g.beginPath(); g.moveTo(x + 20, y); g.lineTo(R, y); g.stroke(); } for (const f of flow) { let X = x + 20; for (const [a, b, q] of f) { this.txt(a, X, y + 40, Z, C.dust, M); this.txt(b, X + q - this.wide(b, Z), y + 40, Z, C.pale); X += q + gap; } y += 48; } return Math.max(y + 6, y0 + least);
  }
  /** what it cost, what it sells for, and whether a second one is worth having */
  thing(d, o, x, y, w) {
    const s = 116, X = x + s + 22, [say, c] = { full: ['A second one counts in full', C.green], less: ['A second one counts a little less', C.green], part: ['A second one counts in part', C.sun], none: ['A second one does nothing', WARN] }[d.twice[0]]; this.good(d.icon, o.what, x, y, s); if (d.have > 1) { this.box(x + s - 44, y + s - 42, 58, 52, C.green, C.ink, 4, 10); this.txt('×' + d.have, x + s - 15, y + s - 3, Z, C.ink, B, 'center'); }
    this.name(d.name, X, y + 46, w - s - 22); this.disc(X + 14, y + 90, 14, '#f0c04c'); this.disc(X + 14, y + 90, 14 * .62, '#ffe08a'); let a = X + 38; a += this.txt(d.cost.toLocaleString('en-US'), a, y + 103, Z + 2, C.gold); this.txt(`sells for ${d.sell.toLocaleString('en-US')}`, a + 16, y + 103, Z, C.dust, M, 'left', x + w - a - 16);
    y += s + 26; const L = this.lines(d.twice[1], w - 36), h = 62 + L.length * LH; this.box(x, y, w, h, C.slate2, null, 0, 10); this.box(x, y, 8, h, c, null, 0, 4); this.txt(say, x + 24, y + 42, Z, c, B, 'left', w - 36); L.forEach((l, i) => this.txt(l, x + 24, y + 86 + i * LH, Z, C.pale, M)); return y + h;
  }
  gives(d, x, y, w, least) {
    const y0 = y, X = x + 20, V = w - 40, n = d.gives.length, t = this.lines(d.does ? d.does[2] : d.hint, V), bare = !d.does && !t.length, step = bare ? clamp((least - 20) / n, 52, 72) : 52, h = 20 + n * step + (d.does ? 60 : 0) + (t.length ? t.length * LH + 10 : 0); this.box(x, y, w, Math.max(h, least), C.slate, null, 0, 10); y += 10 + (bare ? Math.max(0, least - h) / 2 : 0); /* nothing else to say: in the middle */
    for (const [a, b, c] of d.gives) { const l = y + step / 2 + 14, q = this.txt(a, X, l, BIG, C.gold), e = this.txt(b, X + q + 12, l, Z + 2, C.pale, M); if (c) this.txt(c, X + V, l, Z, C.dust, M, 'right', V - q - e - 40); y += step; } y += 10;
    if (d.does) { this.box(x + 8, y, w - 16, 52, '#3a3454'); this.txt(d.does[0], X, y + 38, Z, C.aqua); if (d.does[1]) this.txt(d.does[1], X + V, y + 38, Z, C.pale, M, 'right'); y += 60; } for (const l of t) { this.txt(l, X, y + 34, Z, d.does ? C.pale : C.dust, M); y += LH; } return Math.max(y + (t.length ? 10 : 0), y0 + least);
  }
}

/** Seconds, in a headset and on a flat screen. first: how long you rest on a picture until its card comes, next: until it changes to the neighbour's, gone: until it goes once you point elsewhere, fade: how long it takes to come and go. still: and for that long the ray has kept within so many points, or every sweep across the bar would bring one. least: so long a card stands before the next one takes its place, or a hand that trembles between two powers would change them more than three times a second */
const XR = { first: .2, next: .12, gone: .12, fade: .1, still: 60, least: .34 }, FLAT = { first: .1, next: 0, gone: .1, fade: 0, still: 0, least: 0 }, HOLD = .35, LIVE = /^(play|pause)$/, READ = { shop: /^(buy|sell):/ }, reads = (n, hot) => (READ[n] || /^(cast|item|use):/).test(hot);
/** Where it hangs in a headset, as a child of the panel you point at: w wide, its middle at, leaning towards you by tilt, turned to you by turn. from, to: the part of the panel it is as wide as, in points of the panel, if its tongue is to show what you point at. large: a page where the powers stand one under the other. shop: to the right of it, as high as what you point at. wares: the same at the war table, to the left, clear of the fight */
const SEAT = { belt: { w: 1.2151, at: [.0334, .3569, .0725], tilt: 12, from: 300, to: 1354 }, console: { w: 1.84, at: [0, .88, .2046], tilt: 18 }, pick: { w: 1.44, at: [0, .2261, .04], tilt: 0, from: 30, to: 1470 }, large: { w: .7632, at: [-.3956, .231, .04], tilt: 0, tall: true }, shop: { w: .44, at: [.612, 0, .125], tilt: 0, turn: -34, tall: true }, wares: { w: .62, at: [-.71, 0, .16], tilt: 0, turn: 28, tall: true } };
const inv = new THREE.Matrix4(), clamp = (v, a, b) => Math.max(a, Math.min(b, v)), el = (tag, cls) => { const e = document.createElement(tag); e.className = cls; e.hidden = true; document.body.append(e); return e; };
/** The one card there is, wherever you play: what you point at, when its card comes and goes, and where it stands. Pointing never casts, buys, sells or picks */
export class Cards {
  /** S, P, D: the state of the game, its panels and its pictures. me, con, inFP, reading, locked, coarse: your hero, the bar in use, and whether you are out on the field, have a page open, the game holds your mouse, and you play with your fingers */
  constructor(o) {
    Object.assign(this, o); this.card = new Card(o.D, false, .7); const c = this.card.c, t = this.t = new THREE.CanvasTexture(c); c.className = 'card'; c.hidden = true; document.body.append(c); this.dot = el('i', 'dot'); t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter;
    const q = this.q = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, toneMapped: false })); q.renderOrder = 30.5; /* over the line of the pointer, under its dot */ q.visible = false; this.P.belt.q.add(q);
    Object.assign(this, { up: null, id: '', drawn: '', json: '', t0: 0, kept: 0, off: 0, a: 0, ask: 0, last: ['cast', 0], x: false, now: false, li: null, finger: null, mouse: false, ax: 0, ay: 0, sent: 0, late: 0, most: {}, part: {} }); this.page();
  }
  /** the start page: a mouse over one of the four powers, or a finger that has touched it. The next touch puts it away, and one on the card does nothing else: what lies behind it must not be picked */
  page() {
    const ul = document.getElementById('skills'), li = e => e.target.closest('#skills li'), off = () => { this.li = null; }, c = this.card.c; for (const n of ['pointerover', 'pointerdown']) document.addEventListener(n, e => { const t = e.pointerType === 'touch', l = li(e); if (e.target === c) return; if (n === 'pointerover' ? !t : t) this.li = t && l === this.li ? null : l; }, true);
    ul.addEventListener('pointercancel', off); for (const n of ['pointerup', 'pointercancel']) c.addEventListener(n, off); document.getElementById('menu').addEventListener('scroll', off, { passive: true }); for (const n of ['pointermove', 'pointerdown']) addEventListener(n, e => { this.mouse = e.pointerType !== 'touch'; }, true);
  }
  /** what you point at, or null. id says when it is something else, u and i whose power or which place in the bag, on: the panel, x: the middle of the picture there */
  pointed() {
    const { S, P } = this, u = this.me(); if (S.set) return null;
    if (S.state === 'menu') { const h = S.hero, m = S.xr && P.pick.p.visible ? /^show:(\d)/.exec(P.pick.p.hot) : null, i = m ? +m[1] : !S.xr && this.li && this.li.isConnected ? [...this.li.parentNode.children].indexOf(this.li) : -1; return i < 0 ? null : { id: `power ${i} of ${h}`, u: h, i, h, on: m ? 'pick' : '', x: m ? this.mid('pick', 'show', i, 50) : 0 }; }
    if (!LIVE.test(S.state) || !u || S.aim >= 0) return null; const n = this.con(), p = P[n].p, own = S.xr || this.mouse && !this.locked(), f = this.finger, at = (q, hot) => f ? f.up && f.n === q ? f.hot : '' : own ? hot : ''; let m = /^(cast|rank|item|use):(\d+)/.exec(!p.visible ? '' : n === 'belt' ? p.open && S.open === 1 && S.low && !S.firing ? S.restOn : '' : this.x ? p.hot : at(n, p.hot));
    if (m) { const i = +m[2], bag = /item|use/.test(m[1]), item = bag ? u.items[i] : undefined; if (bag && item === undefined) return null; return { id: bag ? `thing ${item} at ${i}` : `power ${i}`, u, i, h: u.hero, bag, item, place: i, on: n, x: this.mid(n, bag ? 'item' : 'cast', i) }; }
    if (S.state !== 'play') return null; m = this.wares && P.shop.p.visible && /^(buy|sell):(\d+)/.exec(at('shop', P.shop.p.hot)); if (m) { const i = +m[2], mine = m[1] === 'sell', item = mine ? u.items[i] : i; return item === undefined ? null : { id: `${m[0]}, thing ${item}`, u, i, h: u.hero, bag: true, item, place: mine ? i : -1, zone: m[1], on: 'shop', x: 0 }; }
    m = own && !f && P.score.p.visible && P.score.p.pick && /^rank:(\d)/.exec(P.score.p.hot); return m ? { id: 'row ' + m[1], u, i: +m[1], h: u.hero, row: true, on: 'score' } : null;
  }
  /** a page that tells about its things itself needs no card */
  get wares() { return !this.P.shop.p.tale; }
  /** where a picture is on a panel. On the bar in a headset a power turns from cast to rank while a level-up waits, elsewhere rank is the + under it. A thing one can use has a zone called use */
  zone(n, id, i) { const Q = this.P[n].p.zones, q = id => Q.find(z => z[4] === id && z[5] === i); return q(id) || q(id === 'item' ? 'use' : 'rank'); }
  mid(n, id, i, at) { const z = this.zone(n, id, i); return z ? z[0] + (at ?? z[2] / 2) : 0; }
  /** where the ray itself meets the bar, before a button pulls it to itself. A picture that took long says nothing about the hand: none counts for more than a twentieth of a second of rest */
  ray(x, y, dt) { if (Math.hypot(x - this.ax, y - this.ay) > XR.still) { this.ax = x; this.ay = y; this.kept = 0; } else this.kept += Math.min(dt, .05); }
  /** once a frame. A card must never stop the match: should something go wrong here, it stays away */
  tick(dt) { try { this.turn(dt); } catch (e) { if (!this.told) console.error('no card', this.told = e); this.up = null; this.S.card = false; this.P.score.p.more = ''; this.gone(); this.card.c.hidden = true; } }
  turn(dt) {
    const { S, P } = this, R = S.xr ? XR : FLAT, f = this.finger; if (this.x && (S.state !== 'play' || S.aim >= 0 || !this.inFP() || this.reading())) this.read(false); if (f && !f.up && S.time - f.t >= HOLD && LIVE.test(S.state)) f.up = this.now = true;
    if (this.up && this.over()) this.gone(); const w = this.pointed(), first = !this.up, rest = this.now ? 0 : first ? R.first : R.next; let v = 0; if (S.xr) for (const n in P) v += P[n].t.version; const busy = v !== this.sent, free = () => !busy || ++this.late > 3; this.sent = v;          // in a headset every picture that is sent costs time: never the card and a panel in the same frame, unless a panel is sent all the time
    if (!w) { this.id = ''; this.t0 = this.kept = 0; this.now &&= !!this.x || !!f; if (this.up && (this.off += dt) >= R.gone) this.down(); }
    else {
      this.off = 0; if (w.id !== this.id) { this.id = w.id; this.t0 = 0; } else this.t0 += dt; if (S.xr && w.on !== 'belt') this.ray(P[w.on].p.cx, P[w.on].p.cy, dt);
      const fit = this.ready(w); if (this.drawn !== w.id && fit && this.t0 >= rest / 2) this.draw(w); if ((!this.up || this.up.id !== w.id) && this.drawn === w.id && this.t0 >= rest && (first ? !R.still || this.kept >= rest : S.time - this.since >= R.least) && free()) this.show(w);
    }
    if (w && this.up && this.up.id === w.id && this.drawn === w.id && (this.ask -= dt) <= 0 && free()) { this.ask = .25; const d = this.say(w); if (JSON.stringify(d) !== this.json || this.moved(w, d)) { this.draw(w); this.show(w); } }
    if (!S.xr) return; this.a = !this.up && (S.firing || S.aim >= 0 || this.q.parent === P.belt.q && !P.belt.p.open) ? 0 : clamp(this.a + (this.up && !this.up.row ? dt : -dt) / R.fade, 0, 1); this.q.visible = this.a > 0; this.q.material.opacity = this.a;
  }
  /** the ring on the ground while the card of a power stands: how far it reaches, in paces, and how strongly it is drawn. The board draws it (told in board.js) */
  get ring() { const { S, up } = this, r = up && !up.row && !up.bag && S.state === 'play' && up.u.alive ? facts.reach(up.u, up.i) : 0; return r ? [r, S.xr ? this.a : 1] : null; }
  /** nothing may be in the way any more: in this very frame it is gone, and does not fade */
  over() { const { S, P, up } = this; return S.set || up.u !== (S.state === 'menu' ? S.hero : LIVE.test(S.state) ? this.me() : null) || S.aim >= 0 || !!up.on && !P[up.on].p.visible || up.on === 'shop' && S.state !== 'play' || up.on === 'belt' && (S.firing || !P.belt.p.open || S.barD > .1); }
  gone() { if (this.up) this.down(); this.id = ''; this.t0 = this.kept = this.a = 0; this.q.visible = false; }
  /** the next one is drawn afresh, even if it is the same: it may belong to another panel by then */
  down() { const { P, S } = this; if (this.up.row) { P.score.p.more = ''; P.score.p.dirty = true; } this.up = null; this.drawn = ''; this.off = 0; S.card = false; this.card.c.hidden = true; }
  /** what facts say about it. A card must never stop the match */
  say(w) { try { return w.bag ? facts.thing(w.u, w.item, w.place, this.S.sim) : facts.power(w.u, w.i); } catch (e) { if (!this.told) console.error('no facts for ' + w.id, this.told = e); return null; } }
  key(w, d) { const { S, P } = this, p = w.on ? P[w.on].p : P.console.p, n = w.on === 'pick' || w.on === 'belt' ? 0 : w.on ? p.keys : this.coarse() ? 3 : 1; return p.keyOf(w.h, w.i, n, S.state === 'menu' || this.inFP(), d.can); }
  /** all four powers of a hero get the height of the tallest, so that nothing jumps from one to the next. A thing gets what it needs */
  high(w, d, tall) { if (w.bag) return this.card.size(d, {}, tall); const id = [w.h, tall, w.u.tal].join(); this.most[id] ??= Math.max(LOW, ...[0, 1, 2, 3].map(i => { const d = this.say({ ...w, i }); return d ? this.card.size(d, { key: 'A' }, tall) : 0; })); return this.most[id] = Math.max(this.most[id], this.card.size(d, { key: this.key(w, d) }, tall)); }
  /** in a headset one of the four is measured in a frame, while you are still coming to rest: all at once would cost a picture. True once they are known */
  ready(w) {
    if (!this.S.xr || w.bag || w.row) return true; const tall = !!this.seatOf(w).tall, id = [w.h, tall, w.u.tal].join(), p = this.part.id === id ? this.part : this.part = { id, i: 0, h: LOW }; if (this.most[id]) return true;
    const d = this.say({ ...w, i: p.i }); this.card.seen.clear(); if (d) p.h = Math.max(p.h, this.card.size(d, { key: 'A' }, tall)); if (++p.i < 4) return false; this.most[id] = p.h; return true;
  }
  /** the page where you choose is larger once there are more heroes */
  seatOf(w) { return SEAT[w.on === 'pick' && this.P.pick.p.W > 1500 ? 'large' : w.on === 'shop' && !this.inFP() ? 'wares' : w.on]; }
  /** beside the shop: its middle as high as what you point at, but no edge of it beyond the page's own */
  beside(w, s) { const { p, q } = this.P.shop, k = this.card, z = p.zones.find(z => z[4] === w.zone && z[5] === w.i), u = q.userData.w / p.W, v = s.w / k.W, e = Math.max(0, (p.H * u - k.h * v) / 2), y = z ? (p.H / 2 - z[1] - z[3] / 2) * u : 0; return [s.at[0], clamp(y, -e, e) + (k.H - k.h) / 2 * v, s.at[2]]; }
  draw(w) {
    const { S, P } = this, d = this.say(w); this.drawn = w.id; this.json = JSON.stringify(d); this.card.seen.clear(); if (!d) return; if (w.row) { this.line = change(d, this.card); return; } const k = this.card, key = w.bag ? '' : this.key(w, d), what = w.item;
    if (S.xr) { const q = this.seatOf(w); if (k.fit(!!q.tall, .7)) this.t.dispose(); k.draw(d, { key: q.tall ? '' : key, at: q.to && (w.x - q.from) * WIDE[0] / (q.to - q.from), least: w.bag ? 0 : this.high(w, d, !!q.tall), what }); this.seat = w.on === 'shop' ? { ...q, at: this.beside(w, q) } : q; return; }
    const L = this.lay(w, d); this.seat = L; k.fit(L.tall, Math.min(1.5, L.s * devicePixelRatio)); k.draw(d, { key, at: L.at, under: L.under, least: L.h, what });
  }
  /** has the bar another place on a flat screen now? The window has changed, or you have stepped up to the war table */
  moved(w, d) { const L = this.seat; if (this.S.xr || w.row || !d) return false; const q = this.lay(w, d); return q.x !== L.x || q.y !== L.y || q.s !== L.s; }
  /** On a flat screen: as large as fits, on the bar or, where that hangs at the top or a power stands high up on the page, under it. A narrow window gets the narrow form. In the field it stays below the cross if its letters keep 16 pixels, and a thing gets the scale of the powers. On the start page of a small phone it may lie over the power itself: the next touch puts it away */
  lay(w, d) {
    if (w.on === 'shop') return this.aside(w, d); const W = innerWidth, H = innerHeight, c = w.on ? this.P[w.on].p : null, r = (c ? c.c : this.li).getBoundingClientRect(), X = c ? r.left + w.x * r.width / c.W : r.left + 26, bar = w.on === 'console', low = bar && this.S.state === 'play' && this.inFP() && !this.reading() && w.u.alive, q = { ...w, bag: false, i: 0 }, fit = [];
    for (const tall of [false, true]) { const h = this.high(w, d, tall), cw = tall ? TALL[0] : WIDE[0], big = !bar ? .6 : clamp(Math.min(r.width / WIDE[0], low ? (r.top - H / 2 - 12) / (TIP + (w.bag ? this.high(q, this.say(q), tall) : h)) : 1), .445, .64); for (const under of [false, true]) fit.push({ tall, under, h, s: Math.min((W - 16) / cw, (under ? H - r.bottom - 11 : r.top - 6) / (h + TIP), big) }); }
    const best = f => f.reduce((a, b) => b.s > a.s * 1.12 ? b : a); let L = best(fit); const over = !c && !this.mouse && L.s * Z < 16; if (over) L = best(fit.filter(f => !f.under).map(f => ({ ...f, s: Math.min((W - 16) / (f.tall ? TALL : WIDE)[0], (H - 16) / f.h, .6) }))); const [cw, ch] = L.tall ? TALL : WIDE, l = cw * L.s, x = Math.round(clamp(!c ? X - l / 2 : bar ? clamp(r.left + (r.width - l) / 2, X - l + 40 * L.s, X - 40 * L.s) : L.under ? 8 : (W - l) / 2, 8, W - 8 - l)); return { ...L, x, y: Math.round(over ? clamp(r.top - 2, 8 + L.h * L.s, H - 8) - ch * L.s : L.under ? r.bottom + 3 : r.top + 2 - ch * L.s), at: over ? undefined : (X - x) / L.s };
  }
  /** The shop on a flat screen: beside its page, over or under it, as large as there is room. Where there is none, on a phone, it lies over the page, clear of what you point at: over, under or beside that */
  aside(w, d) {
    const W = innerWidth, H = innerHeight, p = this.P.shop.p, r = p.c.getBoundingClientRect(), k = r.width / p.W, z = p.zones.find(z => z[4] === w.zone && z[5] === w.i) || [0, 0, p.W, p.H], top = r.top + z[1] * k, foot = top + z[3] * k, G = 8, fit = [];
    const add = (x, y, w0, h0, how) => { for (const tall of [false, true]) { const cw = (tall ? TALL : WIDE)[0], h = this.high(w, d, tall); fit.push({ tall, h, how, x, y, w0, h0, s: Math.min(w0 / cw, h0 / h, .6) }); } }, best = () => fit.reduce((a, b) => b.s > a.s * 1.05 ? b : a);
    add(r.right + G, G, W - r.right - 2 * G, H - 2 * G, 'right'); add(G, G, r.left - 2 * G, H - 2 * G, 'left'); add(G, r.bottom + G, W - 2 * G, H - r.bottom - 2 * G, 'under'); add(G, G, W - 2 * G, r.top - 2 * G, 'over'); if (best().s * Z < 16) { const a = r.left + z[0] * k, b = a + z[2] * k; fit.length = 0; add(G, foot + G, W - 2 * G, H - foot - 2 * G, 'under'); add(G, G, W - 2 * G, top - 2 * G, 'over'); add(b + G, G, W - b - 2 * G, H - 2 * G, 'right'); add(G, G, a - 2 * G, H - 2 * G, 'left'); }
    const L = best(), l = (L.tall ? TALL : WIDE)[0] * L.s, h = L.h * L.s, x = L.how === 'left' ? L.x + L.w0 - l : L.how === 'right' ? L.x : clamp(r.left + (r.width - l) / 2, G, W - G - l), y = L.how === 'over' ? L.y + L.h0 - h : L.how === 'under' ? L.y : clamp((top + foot - h) / 2, G, Math.max(G, Math.min(H - G, r.bottom) - h)); return { tall: L.tall, h: L.h, s: L.s, x: Math.round(x), y: Math.round(y - ((L.tall ? TALL : WIDE)[1] - L.h) * L.s) };
  }
  show(w) {
    const { S, P } = this; if (this.up && !this.up.row !== !w.row) { this.down(); this.drawn = w.id; } if (!this.json || this.json === 'null') return; if (!this.up || this.up.id !== w.id) this.since = S.time; this.up = w; this.off = this.late = 0; this.now = false; this.ask = .25; if (w.row) S.learnt.row = 1; else if (S.state !== 'menu' && w.on !== 'shop') S.learnt.card = 1;
    if (w.row) { P.score.p.more = this.line; P.score.p.dirty = true; return; } S.card = true; if (w.on !== 'shop') this.last = [w.bag ? 'item' : 'cast', w.i]; const q = this.q, L = this.seat, c = this.card; if (!S.xr) { c.c.hidden = false; c.c.style.cssText = `left:${L.x}px;top:${L.y}px;width:${c.W * L.s}px;pointer-events:${w.on || this.mouse ? 'none' : 'auto'}`; return; }
    const on = P[w.on].q; if (q.parent !== on) on.add(q); q.position.set(...L.at); q.rotation.set(L.tilt * Math.PI / 180, (L.turn || 0) * Math.PI / 180, 0); q.scale.set(L.w, L.w * c.H / c.W, 1); q.material.depthTest = on.material.depthTest; this.t.needsUpdate = true;
  }
  /** does this hand point through the card? Whatever lies behind it takes no press: the ray has only just left the bar */
  covers({ o, d }) { if (!this.up || this.up.row || !this.S.xr) return false; inv.copy(this.q.matrixWorld).invert(); const a = o.clone().applyMatrix4(inv), b = o.clone().add(d).applyMatrix4(inv).sub(a), t = -a.z / b.z, y = (.5 - a.y - b.y * t) * this.card.H; return b.z < -1e-4 && t > 0 && Math.abs(a.x + b.x * t) < .5 && y > this.card.top && y < this.card.top + this.card.h; }
  /** a press on a panel of a flat screen that is not for the panel: the card lies over it, or a finger has only just come down on a picture */
  takes(e, n) { return this.hides(e.clientX, e.clientY) || this.press(e, n); }
  hides(x, y) { if (!this.up || this.up.row || this.S.xr) return false; const L = this.seat, c = this.card, X = (x - L.x) / L.s, Y = (y - L.y) / L.s; return X > 0 && X < c.W && Y > c.top && Y < c.top + c.h; }

  // ---------------------------------------------------------------- a mouse the game holds: X
  /** X is held: you look ahead as before, and the mouse moves a pointer over your bar instead. It begins at the picture you read last */
  read(on) { const { S } = this; if (on === this.x || on && (S.state !== 'play' || S.aim >= 0 || !this.inFP() || this.reading())) return; this.x = on; const e = this.P[this.con()]; if (on) this.jump(...this.last); else { this.dot.hidden = true; if (this.locked()) { e.p.point(-9, -9); e.p.update(e.p.key); } } }
  jump(id, i) { const n = this.con(), z = this.zone(n, id, i) || this.zone(n, 'cast', 0); if (!z) return; this.now = true; this.point(z[0] + z[2] / 2, z[1] + z[3] / 2); }
  drift(dx, dy) { const e = this.P[this.con()]; this.point(e.p.cx + dx / e.s, e.p.cy + dy / e.s); }
  point(x, y) { const e = this.P[this.con()], p = e.p, d = this.dot; p.point(clamp(x, 6, p.W - 6), clamp(y, 6, p.H - 6)); if (p.dirty) p.update(p.key); const r = p.c.getBoundingClientRect(); d.hidden = !this.locked(); d.style.transform = `translate(${r.left + p.cx * e.s}px,${r.top + p.cy * e.s}px)`; }

  // ---------------------------------------------------------------- a finger
  /** a finger has come down on a power or a thing, on the bar or in the shop: what a tap does waits until it is lifted, held longer it reads. True: it is taken */
  press(e, n) { const p = this.P[n].p; if (e.pointerType !== 'touch' || this.finger || n === 'shop' && !this.wares) return false; const hot = reads(n, p.hot) ? p.hot : p.hot ? '' : this.near(n); if (!hot) return false; this.finger = { id: e.pointerId, n, hot, t: this.S.time, up: false }; return true; }
  /** The small bar of a phone has small pictures, and a finger is broad: one that rests right beside a picture reads it as well. A tap there still does nothing */
  near(n) { const p = this.P[n].p; let hot = '', most = n === 'mini' ? 30 : 0; for (const z of p.zones) { const s = z[4] + ':' + z[5], d = Math.hypot(Math.max(z[0] - p.cx, p.cx - z[0] - z[2], 0), Math.max(z[1] - p.cy, p.cy - z[1] - z[3], 0)); if (d < most && reads(n, s)) { most = d; hot = s; } } return hot; }
  /** it slides on. at: tells the panels where it is */
  slide(e, at) { const f = this.finger; if (!f || f.id !== e.pointerId) return false; at(e.clientX, e.clientY); const h = this.P[f.n].p.hot; if (f.up && reads(f.n, h) && h !== f.hot) { f.hot = h; this.now = true; } return true; }
  lift(e, at) { const f = this.finger; if (!f || f.id !== e.pointerId) return; at(e.clientX, e.clientY); this.finger = null; const p = this.P[f.n].p; if (!f.up && e.type === 'pointerup' && p.hot === f.hot && this.S.state === 'play') p.press(); else p.point(-9, -9); if (this.up) this.down(); this.now = false; p.update(p.key); }
}
