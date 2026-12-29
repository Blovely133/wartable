// The shop: one page with everything on it. Five shelves, your bag, and a card about the thing you point at.
// In the headset and on a computer the card stands to the right of the shelves. A phone gets the same parts one under the other (tall): there a tap chooses, and the bar under your thumb buys or sells.
// Every picture of a thing comes from goods() in hud.js. The one on top of the card becomes the thing itself as soon as that is there (js/goods.js, here model). shown: which thing (its place in ITEMS). stand: where its picture is [x, y, how wide, in points of the page]. pit: the part of the card behind it. glass: how far the window there is open on a flat screen, 0 to 1.
import { HEROES, ITEMS, SHELVES, AWAY, PACE, PER, COLD, wants } from './data.js';
import { C, B, M, G, Pane, mmss } from './hud.js';
import { START } from './sim.js';
import { worth } from './sheet.js';
import { BUTTONS, USE_KEY, useButton } from './settings.js';
const WARN = '#ff8a72', SOFT = '#4a4560', LINE = 'rgba(196,145,63,.3)', num = n => String(Math.floor(n)).replace(/\B(?=(...)+$)/g, ',');
/** what stands on a card for every number of a thing: its word, where your own hero has it, what one point of it is on the page, what stands behind it, and what everybody has of it anyway */
const WORDS = { dmg: ['damage', 'dmg'], hp: ['health', 'maxhp'], hpr: ['health a second', 'hpr'], mp: ['mana', 'maxmp'], mpr: ['mana a second', 'mpr'], arm: ['armour', 'armor'], str: ['strength', 'str'], agi: ['agility', 'agi'], int: ['intelligence', 'int'], as: ['attack speed', 'aspd', 100, '%', 1], amp: ['spell power', 'spell', 100, '%'], cdr: ['faster cooldowns', 'cdr', 100, '%'], mr: ['magic resistance', 'mres', 100, '%'], ms: ['movement speed', 'ms', PACE] };
const OWN = ['str', 'agi', 'int'], said = (v, k = 1, end = '') => { v *= k; return (Math.abs(v) < 20 && Math.abs(v - Math.round(v)) > .05 && !end ? v.toFixed(1) : num(v + .5)) + end; };
/** what so much of an attribute is good for, whoever has it: the first line of the stats page */
const GIVES = (k, n) => { const [[name, much, sign]] = worth(k, n); return `${much}${sign} ${name.toLowerCase()}`; };
/** The numbers of a thing, one to a line. What it does by itself stands in its own words below them. u: whoever would carry it, for what they have now, what they would have then, and whether that is less, because something else goes: worked out on a shadow of them, which nobody else ever sees. Beside an attribute stands what it gives. The one a hero lives by is damage as well: that line may be left out where the card is full (the sixth entry) */
export function lines(i, u, S) {
  const s = ITEMS[i].s, L = []; let v = null; if (u && S) { const out = S.swap(u, i); v = Object.create(u); v.items = u.items.filter((_, n) => n !== out).concat(i); S.recalc(v); }
  for (const k in s) { const w = WORDS[k]; if (!w || v && /amp|cdr/.test(k) && u.items.includes(i)) continue; const [name, at, f, end, all = 0] = w; if (OWN.includes(k)) { L.push(['+' + said(s[k]), name, undefined, GIVES(k, s[k])]); continue; } L.push([(k === 'cdr' ? '' : '+') + said(s[k], f, end), name, ...(v ? [said(u[at] + all, f, end), said(v[at] + all, f, end), v[at] < u[at]] : [])]); }
  const own = v && !s.dmg ? HEROES[u.hero].main : '', d = own === 'all' ? ((s.str || 0) + (s.agi || 0) + (s.int || 0)) * PER.all : s[own] || 0; if (d) L.splice(L.filter(q => q[2] === undefined).length, 0, ['+' + said(d), 'damage', said(u.dmg), said(v.dmg), v.dmg < u.dmg, true]); return L;
}
/** how many seconds a thing still rests until it works, or would rest if they bought it now, in the middle of a fight */
export const late = (S, u, it) => { const at = it.p + 'At'; return at in u ? Math.max(0, Math.ceil(Math.max(u[at] - S.time, !u.does.has(it.p) && S.time - u.lastHurtHero < COLD.hurt ? COLD.wait : 0))) : 0; };
const W0 = 1200, H0 = 980, SHELF = { x: 186, y: 110, w: 116, h: 148, s: 104, b: 36, name: 30, end: 754 }, BAG = [22, 852, 742, 104], CARD = [778, 96, 394, 860], STAGE = 262;
export class Shop extends Pane {
  constructor(D) { super(W0, H0, D); this.tall = false; this.model = null; this.glass = 0; this.pit = [CARD[0] + 3, CARD[1] + 3, CARD[2] - 6, STAGE]; this.keys = 0; this.shown = -1; this.stand = [0, 0, 0]; this.shut(); }
  /** at: the thing on the card. sel: the place in the bag that a finger has chosen, or -1. sure: what has been asked for once and wants a second pull. rest: until then the button under a finger does nothing more. shove: so long it says louder what is missing */
  shut() { this.at = this.sel = -1; this.sure = ''; this.until = this.rest = this.shove = 0; }
  /** what else changes the page than gold and the bag: how strong they are, how long the thing on the card still rests, and on a phone, where the page covers the fight, their health */
  get stamp() { const u = this.sim.player, it = ITEMS[this.shown]; return [u.level, u.int | 0, it && it.p ? late(this.sim, u, it) : '', this.tall && u.alive ? Math.ceil(u.hpf * 50) : ''].join(); }
  /** a finger does not hover: here a tap only chooses, and a button does it */
  get taps() { return this.tall || this.keys > 2; }
  /** as large as the screen of a phone, w by h, or the page everybody else gets */
  fit(w, h) { const t = !!w, side = t && w > h, W = !t ? W0 : side ? w * 2 : 720, H = !t ? H0 : side ? h * 2 : Math.round(720 * h / w); this.tall = t; if (W === this.W && H === this.H) return false; this.W = this.c.width = W; this.H = this.c.height = H; this.dirty = true; return true; }
  /** with a hand in the air what you point at stays yours until you have clearly left it */
  over(x, y) { const z = !this.keys && x >= 0 && y >= 0 && this.hot && this.zones.find(z => z[4] + ':' + z[5] === this.hot); return z && x > z[0] - 10 && y > z[1] - 10 && x < z[0] + z[2] + 10 && y < z[1] + z[3] + 10 ? this.hot : super.over(x, y); }
  update(key) {
    if (!this.visible) { this.shut(); return false; } if (this.shove && performance.now() > this.shove) { this.shove = 0; this.dirty = true; } if (this.sure && (performance.now() > this.until || this.hot !== this.sure)) { this.sure = ''; this.dirty = true; } return super.update(key);
  }
  /** Selling, and giving something away for something better, want a second pull within three seconds. Buying does not */
  press() {
    const S = this.sim, u = this.u = S && S.player; if (!u) return false; const taps = this.taps, q = this.hot || this.over(this.cx, this.cy); let [id, a] = q.split(':'); a = +a; this.dirty = true; if (id === 'sell' && a >= u.items.length) return false;
    if (taps && /^(buy|sell)$/.test(id)) { this.rest = 0; if (id === 'buy') { this.at = a; this.sel = -1; } else this.sel = a; return true; } if (/^(buy|sell)it$/.test(id)) { const t = performance.now(); if (t < this.rest) return true; this.rest = t + 600; if (id === 'buyit') { id = 'buy'; a = this.at; } else { id = 'sell'; a = this.sel; this.sel = -1; } }          // a finger that taps twice buys or sells once
    if (id !== 'buy' && id !== 'sell') return super.press(); const { k, no } = id === 'buy' ? this.deal(a) : { k: -1 }; if (no === 'poor') this.shove = performance.now() + 180; if (!taps && (id === 'sell' || k >= 0 && !no) && this.sure !== q) { this.sure = q; this.until = performance.now() + 3000; return true; }
    this.sure = ''; this.on(id, a); return true;
  }
  // ---------------------------------------------------------------- the small parts
  coin(x, y, r, c, i) { const g = this.x; g.fillStyle = c; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.fillStyle = i; g.beginPath(); g.arc(x, y, r * .64, 0, 7); g.fill(); }
  /** a sum of gold behind its coin. right: x is where it ends */
  sum(n, x, y, z, c, right) { const s = num(n), r = z * .3, w = this.wide(s, z), X = right ? x - w - r * 2 - z * .2 : x, on = c === C.gold; this.coin(X + r, y - z * .34, r, on ? '#f0c04c' : c, on ? '#ffe08a' : C.ink); this.txt(s, X + r * 2 + z * .2, y, z, c); return w + r * 2 + z * .2; }
  /** the picture of a thing with round corners. on: bright, else under a shade */
  pic(i, x, y, s, on = true, r = 10) { const g = this.x; g.save(); g.beginPath(); g.roundRect(x, y, s, s, r); g.clip(); this.goods(i, x, y, s); if (!on) { g.fillStyle = 'rgba(15,13,23,.56)'; g.fillRect(x, y, s, s); } g.restore(); }
  tick(x, y, r, n) { const g = this.x; g.fillStyle = C.ink; g.beginPath(); g.arc(x, y, r + 3, 0, 7); g.fill(); g.fillStyle = C.green; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); if (n > 1) { this.txt('×' + n, x, y + r * .5, r * 1.5, C.ink, B, 'center'); return; } g.strokeStyle = C.ink; g.lineWidth = r * .3; g.lineCap = g.lineJoin = 'round'; g.beginPath(); g.moveTo(x - r * .45, y + r * .02); g.lineTo(x - r * .1, y + r * .38); g.lineTo(x + r * .5, y - r * .36); g.stroke(); }
  /** a violet glow behind the thing on the card */
  glow(x, y, w, h, cx, cy, r, corners) { const g = this.x, l = g.createRadialGradient(cx, cy, 8, cx, cy, r); l.addColorStop(0, '#575077'); l.addColorStop(.55, '#2a2540'); l.addColorStop(1, '#14111e'); g.save(); g.beginPath(); g.roundRect(x, y, w, h, corners); g.clip(); g.fillStyle = l; g.fillRect(x, y, w, h); g.restore(); }
  /** the picture of the thing on the card. x, y: the middle */
  show(i, x, y, s) { this.shown = i; this.stand = [x, y, s]; const g = this.x; g.save(); g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 30; g.shadowOffsetY = 10; this.card(x - s / 2, y - s / 2, s, s, C.ink, null, 0, s * .1); g.restore(); this.pic(i, x - s / 2, y - s / 2, s, true, s * .1); }
  /** The top of the card. In the headset the thing itself hangs before it. On a flat screen it turns behind the page, and here is a window, until they point at something that is not there yet */
  stage(i) { const [x, y, w, h] = this.pit, X = x + w / 2, Y = y + h / 2; this.glow(x, y, w, h, X, Y, 230, [10, 10, 0, 0]); this.show(i, X, Y, 204); if (this.glass && !this.model.has(i)) this.glass = 0; if (this.glass) this.pane(this.glass); }
  /** opens the window as far as k, without drawing the page anew */
  clear(k) { this.pane(k < 1 ? 1 - (1 - k) / (1 - this.glass) : 1); this.glass = k; }
  pane(a) { const g = this.x; g.save(); g.globalCompositeOperation = 'destination-out'; g.globalAlpha = a; g.fillStyle = '#000'; g.beginPath(); g.roundRect(...this.pit, [10, 10, 0, 0]); g.fill(); g.restore(); }
  /** and shuts it, whoever sees it */
  mend() { this.glass = 0; this.dirty = true; if (!this.tall) this.stage(this.shown); }
  /** the same lines, without the one that may be left out if text s below them (w wide, letters of z, lh from line to line) would not end within so many points any more */
  room(L, step, s, w, z, lh, left) { let n = 0, l = ''; for (const q of s.split(' ')) { if (l && this.wide(l + q, z, M) > w) { n++; l = ''; } l += q + ' '; } return L.length * step + n * lh > left ? L.filter(q => !q[5]) : L; }
  /** its numbers, one under the other from X to R, and on the right what they have now and what they would have then, as long as there is room. Gives back where the next line goes */
  sums(L, X, R, Y, z, step) {
    const g = this.x, q = z * .875; for (const [a, b, now, then, less] of L) {
      const e = this.wide(a, z); this.txt(a, X, Y, z, C.gold); this.txt(b, X + e + 10, Y, z * .94, C.pale, M); if (now === undefined) { if (then && X + e + 20 + this.wide(b, z * .94, M) < R - this.wide(then, q, M)) this.txt(then, R, Y, q, C.dust, M, 'right'); } else if (now !== then) { const x = R - this.wide(then, q, M) - 7, c = less ? WARN : C.dust; if (X + e + 20 + this.wide(b, z * .94, M) < x - 22 - this.wide(now, q, M)) { this.txt(then, R, Y, q, c, M, 'right'); g.strokeStyle = c; g.lineWidth = 2.5; g.beginPath(); g.moveTo(x - 16, Y - 9); g.lineTo(x, Y - 9); g.moveTo(x - 7, Y - 15); g.lineTo(x, Y - 9); g.lineTo(x - 7, Y - 3); g.stroke(); this.txt(now, x - 22, Y, q, C.dust, M, 'right'); } } Y += step;
    } return Y;
  }
  count(i) { let n = 0; for (const k of this.u.items) n += k === i; return n; }
  /** they wear a pair already */
  worn(i) { return i === 0 && this.u.items.includes(0); }
  /** if they want thing i now: what is left of the gold, the place in the bag of what goes for it (-1: nothing has to), and why it cannot be: worn, full, poor, or '' */
  deal(i) { const u = this.u, k = this.sim.swap(u, i), left = u.gold - ITEMS[i].cost + (k < 0 ? 0 : this.sim.brings(u, k)); return { k, left, no: this.worn(i) ? 'worn' : left < 0 ? 'poor' : k < 0 && u.items.length > 5 ? 'full' : '' }; }
  /** what stands on the card before they have pointed at anything: the next thing on their list, and once that is done the dearest one they can have and have not got */
  best() { if (this.next >= 0) return this.next; const L = ITEMS.map((_, i) => i).filter(i => !this.count(i)), can = L.filter(i => !this.deal(i).no); return (can.length ? can : L).sort((a, b) => ITEMS[b].cost - ITEMS[a].cost)[0] ?? 0; }
  /** what a thing does by itself: a name for it, how often, how, and the colour of the second. In the numbers it has with this hero. k: the place in the bag, or -1 */
  does(i, k) { const u = this.u, it = ITEMS[i], b = useButton(), n = late(this.sim, u, it), [a, often, how] = it.tells(u, this.keys > 2 ? 'Tap it' : this.keys ? 'Press ' + USE_KEY.slice(3) : b && BUTTONS[b][2]); return [a, n ? `ready in ${n} s` : often, k < 0 && this.count(i) ? it.p ? 'You have this. A second one adds its numbers and nothing else.' : 'You have this. A second one counts in full.' : how, n ? C.sun : C.pale]; }
  /** what a thing is to your hero: a word and its colour */
  tag(i) { const n = this.count(i), good = this.plan.includes(i); return n ? [n > 1 ? 'You carry ' + n : 'You carry it', C.green] : i === this.next ? ['Next for you', C.aqua] : good ? ['Good for you', C.aqua] : [SHELVES[ITEMS[i].row], C.dust]; }
  /** one thing on a shelf: picture and price in one frame. s: the picture, b: the strip under it, z: its letters; zx, zy: how far beyond the frame you can press; h: chosen or pointed at */
  thing(i, x, y, s, b, z, zx, zy, h) {
    this.zone(x - zx, y - zy, s + zx * 2, s + b + zy * 2, 'buy', i); const g = this.x, it = ITEMS[i], n = this.count(i), { no } = this.deal(i), can = !no, rich = can || no === 'full', nx = i === this.next, p = h ? 5 : 0, X = x - p, Y = y - p, S = s + p * 2, H = S + b, low = can ? '#3b2d14' : '#1a1724';
    if (h) { g.save(); g.shadowColor = 'rgba(0,0,0,.85)'; g.shadowBlur = 24; this.card(X, Y, S, H, C.ink, null, 0, 11); g.restore(); } this.card(X, Y, S, H, low, null, 0, 11); this.pic(i, X, Y, S, rich || h, 11); g.fillStyle = low; g.fillRect(X, Y + S - 6, S, 12);
    this.card(X - 1, Y - 1, S + 2, H + 2, null, h ? C.pale : nx ? C.aqua : can ? '#d9b04e' : '#3f3a55', h || nx ? 5 : can ? 3 : 2, 11);
    if (nx && (!h || this.tall)) { const w = this.wide('Next', z) + z * .5, k = z * 1.1; this.card(X - 3, Y - 3, w, k, can ? C.aqua : C.ink, C.aqua, 3, 7); this.mid('Next', X - 3, Y - 3, w, k, z, can ? C.ink : C.aqua); } if (n) this.tick(X + S - z * .5, Y + z * .5, z * .62, n);
    const good = !n && !nx && this.plan.includes(i), r = z * .2, w = this.wide(num(it.cost), z), tight = w + z * .64 > S - 8, m = good && !tight ? z * .25 : 0, dot = (x, y, r, c) => { g.fillStyle = c; g.beginPath(); g.arc(x, y, Math.max(0, r), 0, 7); g.fill(); } /* in a small square window there is hardly any room for it, and a circle smaller than nothing would stop the whole page */; if (good && tight) { dot(X + r + 6, Y + r + 6, r + 3, C.ink); dot(X + r + 6, Y + r + 6, r, C.aqua); } else if (good) dot(X + S / 2 + m - w / 2 - r - z * .24, Y + S + b * .5 - 1, r, C.aqua);
    this.txt(num(it.cost), X + S / 2 + m, Y + S + b * .5 + z * .34 - 2, z, rich ? C.gold : C.dust, B, 'center');
  }
  /** a place in the bag. on: the one they are about to sell. Whatever would go for the thing on the card says so */
  held(k, x, y, s, on, z) {
    const i = this.u.items[k]; if (i === undefined) { this.card(x, y, s, s, '#15121f', '#3a3552', 2, 9); return; } const sure = this.sure === 'sell:' + k, out = k === this.out; z = Math.min(z, s * .5); this.pic(i, x, y, s, true, 9); this.card(x - 1, y - 1, s + 2, s + 2, null, on || out ? WARN : '#6b6488', on ? 5 : out ? 3 : 2, 9);
    if (sure || out) { const h = z * 1.25; this.card(x - 1, y + s - h + 1, s + 2, h, WARN, null, 0, 8); this.mid(sure ? 'Sell?' : 'goes', x, y + s - h + 1, s, h, z, C.ink); }
  }
  /** the name of a shelf, on two lines if it is long */
  shelf(r, x, y, z, w, lh) { const q = SHELVES[r].split(' '), two = q.length > 1 && this.wide(SHELVES[r], z) > w ? [q.slice(0, -1).join(' '), q.at(-1)] : [SHELVES[r]]; two.forEach((s, i) => this.txt(s, x, y - (two.length - 1) * lh / 2 + i * lh, z, C.dust, B, 'left', w)); }
  // ---------------------------------------------------------------- the page
  draw() {
    const S = this.sim, u = this.u = S && S.player; if (!u) return; this.plan = u.list || HEROES[u.hero].build; this.next = wants(u); this.rows = SHELVES.map((_, r) => ITEMS.map((_, i) => i).filter(i => ITEMS[i].row === r).sort((a, b) => ITEMS[a].cost - ITEMS[b].cost)); this.no = u.alive || u.rise ? 1 : S.backNo(u); this.out = -1;
    const [id, a] = this.taps ? ['', 0] : this.hot.split(':'); if (id === 'buy') { this.at = +a; this.had = u.items.length; } else if (this.at < 0 || !this.tall && this.had !== undefined && this.had !== u.items.length) { this.at = this.best(); this.had = u.items.length; }
    const k = this.taps ? this.sel < u.items.length ? this.sel : -1 : id === 'sell' && +a < u.items.length ? +a : -1, d = this.deal(this.at); if (k < 0 && (!d.no || d.no === 'poor')) this.out = d.k;
    if (this.tall) { this.phone(u, k); return; } this.card(0, 0, this.W, this.H, 'rgba(15,13,23,.97)', C.brass, 4, 16); this.head(u); this.shelves(); this.bag(u); this.tale(u, k);
  }
  head(u) {
    const S = this.sim; if (u.alive) this.txt('The Quartermaster', 32, 60, 50, C.pale, G); else { const c = u.rise ? C.moss : C.sun; this.txt((u.rise ? 'You rise in ' : 'Back in ') + Math.ceil(u.respawn), 32, 52, 46, c, G); this.card(32, 64, 206, 8, '#0b0912', null, 0, 4); this.card(32, 64, 206 * Math.max(.02, 1 - u.respawn / AWAY(u.level)), 8, c, null, 0, 4); if (!u.rise) this.again(258, 10, 300, 60, 32, [258, 0, 300, 78]); }
    this.sum(u.gold, 1030, 58, 48, C.gold, true); const k = this.zone(1056, 0, 116, 76, 'shop'); this.card(1056, 10, 116, 66, k ? C.brass : C.slate2, C.brass, 3, 9); this.mid('Close', 1056, 10, 116, 66, 35, k ? C.ink : C.pale);
  }
  /** Back now: what it costs, or how long until it works again. Dim, and not lit up under your hand, while you cannot have it */
  again(x, y, w, h, z, zone) { const no = this.no, k = this.zone(...zone, 'recall') && !no; this.card(x, y, w, h, k ? C.brass : no ? C.slate : C.slate2, no ? SOFT : C.brass, 3, 9); this.txt('Back now', x + 18, y + h / 2 + z * .34, z, k ? C.ink : no ? C.dust : C.pale); if (no > 0) this.txt('in ' + mmss(no + START), x + w - 16, y + h / 2 + z * .34, z, C.pale, B, 'right'); else this.sum(this.sim.backCost(this.u), x + w - 16, y + h / 2 + z * .34, z, k ? C.ink : no ? WARN : C.gold, true); }
  shelves() {
    const g = this.x, L = SHELF, zx = (L.w - L.s) / 2, zy = (L.h - L.s - L.b) / 2; let hot = null; this.rows.forEach((row, r) => { const y = L.y + r * L.h; this.shelf(r, L.name, y + L.s / 2 + 12, 34, 146, 38); if (r) { g.fillStyle = LINE; g.fillRect(L.name, y - 6, L.end - L.name, 2); } row.forEach((i, c) => { const x = L.x + c * L.w; if (this.taps ? this.sel < 0 && this.at === i : this.hot === 'buy:' + i) hot = [i, x, y]; else this.thing(i, x, y, L.s, L.b, 32, zx, zy, false); }); });
    if (!hot) return; const [i, x, y] = hot, s = ITEMS[i].name, w = this.wide(s, 31) + 25, X = Math.max(L.name - 6, Math.min(L.end + 8 - w, x + L.s / 2 - w / 2)); this.thing(i, x, y, L.s, L.b, 32, zx, zy, true); this.card(X, y + L.s - 34, w, 36, i === this.next ? C.aqua : C.pale, null, 0, 7); this.mid(s, X, y + L.s - 34, w, 36, 31, C.ink);
  }
  bag(u) { const [X, Y, W, H] = BAG, s = 84, p = (SHELF.end - SHELF.x - s) / 5, full = u.items.length > 5; this.card(X, Y, W, H, C.slate, null, 0, 12); this.txt('Your bag', SHELF.name, Y + 48, 34, C.pale); this.txt(full ? 'full' : u.items.length + ' of 6', SHELF.name, Y + 84, 32, full ? WARN : C.dust, M); for (let k = 0; k < 6; k++) { const x = SHELF.x + k * p, h = k < u.items.length && this.zone(x - (p - s) / 2, Y, p, H, 'sell', k); this.held(k, x, Y + 10, s, this.taps ? this.sel === k : h, 31); } }
  /** everything about one thing, always in the same place. k: the place in the bag it would be sold from, or -1 */
  tale(u, k) {
    const [x, y, w, h] = CARD, g = this.x, i = k < 0 ? this.at : u.items[k], it = ITEMS[i], X = x + 22, R = x + w - 22, V = w - 44; this.card(x, y, w, h, C.slate, C.brass, 3, 12); this.stage(i); g.fillStyle = C.brass; g.fillRect(x + 3, y + STAGE + 3, w - 6, 2);
    let Y = y + STAGE + 52; const [tag, c] = this.tag(i); this.txt(it.name, X, Y, 46, C.pale, G, 'left', V); this.txt(tag, X, Y + 38, 31, c); Y += 84;
    Y = this.sums(this.room(lines(i, k < 0 ? u : null, this.sim), 38, it.by ? this.does(i, k)[2] : it.one, V, 32, 37, y + h - 170 - Y - (it.by ? 64 : 8)), X, R, Y, 32, 38);
    if (it.by) { const [a, b, how, q] = this.does(i, k); Y -= 14; this.card(x + 14, Y, w - 28, 42, '#3a3454', null, 0, 7); this.txt(a, X, Y + 32, 32, C.aqua); this.txt(b, R, Y + 32, 31, q, M, 'right'); this.wrap(how, X, Y + 78, V, 32, 37, C.pale, 5); } else this.wrap(it.one, X, Y + 8, V, 32, 37, C.dust, 3);
    // the last word: what it costs you, and what to do
    const { k: out, left, no } = this.deal(i), S = this.sim, e = y + h - 108, way = ['Pull the trigger', 'Click', 'Click'][this.keys], sure = this.sure && (k < 0 ? 'buy:' + i : 'sell:' + k) === this.sure, say = (s, c) => this.txt(s, X, e + 92, 33, c, B, 'left', V); g.fillStyle = LINE; g.fillRect(x + 14, e, w - 28, 2);
    if (this.keys > 2) { this.act(i, k, x + 14, e + 14, w - 28, 80, 36, 14); return; }
    if (k >= 0) { const n = S.brings(u, k); this.sum(n, X, e + 50, 44, C.gold); this.txt(n < it.cost ? 'for selling it' : 'all of it back', R, e + 46, 32, C.dust, M, 'right'); say(way + (sure ? ' again to sell' : ' to sell'), sure ? WARN : C.aqua); return; }
    if (no === 'worn') { this.txt('You are wearing a pair', X, e + 62, 33, C.dust, B, 'left', V); return; }
    this.sum(it.cost, X, e + 50, 44, no ? C.dust : C.gold); this.txt(left < 0 ? num(Math.ceil(-left)) + ' missing' : num(left) + ' left', R, e + 48, left < 0 && this.shove ? 41 : 34, left < 0 && this.shove ? C.pale : C.dust, B, 'right');
    if (out >= 0 && (!no || no === 'poor')) { this.card(x + 14, e - 58, w - 28, 50, '#3a2a2c', null, 0, 8); this.pic(u.items[out], x + 18, e - 54, 42, true, 7); this.txt(ITEMS[u.items[out]].name + ' goes', x + 70, e - 22, 31, C.pale, B, 'left', 214); this.txt('+' + num(S.brings(u, out)), R - 4, e - 22, 31, C.gold, B, 'right'); }
    if (no === 'poor') { this.card(X, e + 72, V, 14, '#0b0912', null, 0, 7); this.card(X, e + 72, Math.max(14, V * Math.max(0, 1 + left / it.cost)), 14, C.brass, null, 0, 7); } else if (no) say('Your bag is full: sell one first', WARN);
    else if (out >= 0) say(way + (sure ? ' again to trade' : ' to trade'), sure ? WARN : C.aqua);
    else if (!this.no && left < S.backCost(u)) say('Too little left for Back now', WARN); else say(way + ' to buy', C.aqua);
  }
  /** the button of those who tap: what it does with the thing on the card, or why it cannot. k: the place in the bag it would be sold from, or -1. more: how far above it a finger still counts */
  act(i, k, x, y, w, h, z, more = 0) {
    const g = this.x, u = this.u, it = ITEMS[i], sell = k >= 0, { k: out, left, no } = this.deal(i), can = sell || !no, ink = sell || !no ? C.ink : no === 'full' ? WARN : no === 'worn' ? C.dust : C.pale; if (no === 'poor' && this.shove) z *= 1.2; const Y = y + h / 2 + z * .34, L = [];
    this.zone(x, y - more, w, h + more, sell ? 'sellit' : 'buyit'); this.card(x, y, w, h, sell ? WARN : can ? C.brass : C.slate, can ? null : SOFT, 3, 12); if (!sell && no === 'poor') { g.save(); g.beginPath(); g.roundRect(x + 3, y + 3, w - 6, h - 6, 10); g.clip(); g.fillStyle = '#4b3a1e'; g.fillRect(x + 3, y + 3, (w - 6) * Math.max(0, 1 + left / it.cost), h - 6); g.restore(); }
    if (sell) L.push('Sell for', this.sim.brings(u, k)); else if (no) L.push(no === 'worn' ? 'You are wearing a pair' : no === 'poor' ? num(Math.ceil(-left)) + ' missing' : 'Bag full: sell one first'); else if (out >= 0) L.push('Give', [u.items[out]], 'and', it.cost - this.sim.brings(u, out)); else L.push('Buy for', it.cost);
    const p = h - 24, gap = z * .4, W = q => Array.isArray(q) ? p : typeof q === 'number' ? this.wide(num(Math.abs(q)), z) + z * .8 : this.wide(q, z); let X = x + (w - L.reduce((a, q) => a + W(q) + gap, -gap)) / 2; for (const q of L) { if (Array.isArray(q)) this.pic(q[0], X, y + 12, p, true, 8); else if (typeof q === 'number') this.sum(Math.abs(q), X, Y, z, ink); else this.txt(q, X, Y, z, ink); X += W(q) + gap; }
  }
  // ---------------------------------------------------------------- the page of a phone, two points to a pixel. Upright everything stands in one column of 720; sideways the shelves and the bag stand to the left of it
  phone(u, k) {
    const g = this.x, W = this.W, H = this.H, side = W > H, O = side ? W - 720 : 0, E = O + 720; this.card(0, 0, W, H, 'rgba(15,13,23,.98)', C.brass, 4, 18);
    if (!u.alive) { const X = O + 262, r = 34, c = u.rise ? C.moss : C.sun; g.lineWidth = 7; g.strokeStyle = C.slate2; g.beginPath(); g.arc(X, 47, r, 0, 7); g.stroke(); g.strokeStyle = c; g.beginPath(); g.arc(X, 47, r, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * Math.min(1, u.respawn / AWAY(u.level))); g.stroke(); this.mid(String(Math.ceil(u.respawn)), X - r, 47 - r, r * 2, r * 2, 38, c); if (u.rise) this.txt('until you rise', X + 48, 58, 32, c); else this.again(O + 310, 12, 292, 70, 32, [O + 306, 0, 300, 94]); }
    else this.bar(O + 236, 28, 356, 38, u.hpf, u.hpf > .35 ? '#3f9a34' : '#b5382c', `${Math.ceil(u.hpf * 50) * 2}% health`, 28);
    this.sum(u.gold, O + 24, 62, 46, C.gold); this.zone(E - 108, 0, 108, 94, 'shop'); this.card(E - 90, 12, 76, 70, C.slate2, C.brass, 3, 10); this.mid('×', E - 90, 10, 76, 70, 54, C.pale);
    // what you chose
    const sell = k >= 0, i = sell ? u.items[k] : this.at, it = ITEMS[i], cy = 98, bar = H - 106, ch = side ? bar - cy - 12 : Math.max(262, Math.min(380, H - 1000 - cy)), full = side || ch > 370, py = side ? cy + 140 : cy + ch / 2 + 9, X = O + 236, V = E - (full ? 36 : 24) - X, [tag, c] = this.tag(i); this.card(O + 12, cy, 696, ch, C.slate, C.brass, 2, 12); this.glow(O + 14, cy + 2, 204, ch - 4, O + 116, py, 150, [10, 0, 0, 10]); this.show(i, O + 116, py, 168); this.txt(tag, O + 116, py - 100, 26, c, B, 'center', 196); this.txt(it.name, X, cy + 48, 44, C.pale, G, 'left', V);
    let x = X, Y = cy + 90; const A = lines(i, sell ? null : u, this.sim), L = full ? this.room(A, 38, it.by ? this.does(i, k)[2] : it.one || '', V, 28, 34, ch - (it.by ? 168 : 114)) : A.filter(q => !q[5]), R = X + V; if (full) { Y = this.sums(L, X, R, Y + 6, 32, 38) - 4; if (it.by) { const [a, b, how, q] = this.does(i, k); this.card(X - 10, Y - 14, V + 20, 42, '#3a3454', null, 0, 7); this.txt(a, X, Y + 16, 28, C.aqua); this.txt(b, R, Y + 16, 26, q, M, 'right'); this.wrap(how, X, Y + 62, V, 28, 34, C.pale, 4); } else this.wrap(it.one || '', X, Y + 8, V, 28, 34, C.dust, 3); }
    else { for (const [a, b] of L) { const s = b.replace(' a second', ' / s'), w = this.wide(a, 29) + 7 + this.wide(s, 29, M); if (x > X && x + w > R) { x = X; Y += 34; } this.txt(a, x, Y, 29, C.gold); this.txt(s, x + this.wide(a, 29) + 7, Y, 29, C.pale, M); x += w + 20; } Y += 40; if (it.by) { const [a, b, how, q] = this.does(i, k); this.txt(a, X, Y, 28, C.aqua); this.txt(b, R, Y, 26, q === C.pale ? C.dust : q, M, 'right'); this.wrap(how, X, Y + 34, V, 28, 32, C.pale, 4); } else this.wrap(it.one || '', X, Y, V, 28, 32, C.dust, 3); }
    // all there is. Where five rows with their names have no room: six in a row without
    const top = side ? 14 : cy + ch + 8, end = H - (side ? 120 : 224), right = side ? O : W - 12, named = (end - top) / this.rows.length >= 126; let rows = this.rows, x0 = 124, p = side ? Math.min(150, (right - 136) / 5) : 117.5; if (!named) { const all = rows.flat(); rows = []; while (all.length) rows.push(all.splice(0, 6)); p = Math.min(140, (right - 12) / 6); } const pit = (end - top) / rows.length, b = 30, s = Math.floor(Math.min(104, pit - b - 10, p - 10)), z = Math.min(26, s * .38); if (!named) x0 = 12 + (right - 12 - p * 6) / 2 + (p - s) / 2;
    rows.forEach((row, r) => { const y = top + r * pit + (pit - s - b) / 2; if (named) this.shelf(r, 14, y + s / 2 + 9, 25, 104, 28); if (r) { g.fillStyle = LINE; g.fillRect(12, top + r * pit - 1, right - 24, 2); } row.forEach((q, n) => this.thing(q, x0 + n * p, y, s, b, z, (p - s) / 2, (pit - s - b) / 2, !sell && q === i)); });
    const by = side ? H - 114 : H - 218, bx = right < 560 ? 18 : 120, bp = (right - 4 - bx) / 6, bs = Math.min(86, bp - 8), n = u.items.length; this.card(12, by, side ? right - 24 : W - 24, 102, C.slate, null, 0, 12); if (bx > 100) { this.txt('Bag', 26, by + 46, 28, C.pale); this.txt(n > 5 ? 'full' : n + ' of 6', 26, by + 78, 26, n > 5 ? WARN : C.dust, M); } for (let q = 0; q < 6; q++) { this.zone(bx + q * bp, by, bp, 102, 'sell', q); this.held(q, bx + q * bp + (bp - bs) / 2, by + (102 - bs) / 2, bs, q === k, 26); }
    this.act(i, k, O + 12, bar, 696, 94, 40);          // under your thumb
  }
}
