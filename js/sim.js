// The whole match as plain data: no rendering, fixed 20 ticks a second, all input arrives as commands.
import { K, CAST, HEROES, ITEMS, DO, CRIT, BLESS, MAX_LEVEL, TICK as DT, rankCap, xpNeed, xpAll, POINTS, TALENTS, EVEN, LATE, PER, BASE, SAME, SOONEST, SHARE, GOLD, COLD, RUN, WALLS, AWAY, SOFT, WALL, STRONG, WAVE, BEASTS, CAMPS, WAKE, GROWL, SOLDIERS, WILD, CLOCK, grow, TEAM_NAME, U, tall, girth, meets, SWATH, shell, SLAM, ROAR, SWING, HEFT, HOP, WINDS } from './data.js';
import * as Ab from './abilities.js';
import * as Bots from './bots.js';
import SIZES from './sizes.js';
export const O = { IDLE: 0, MOVE: 1, ATTACK: 2, AMOVE: 3, CAST: 4, CHANNEL: 5 };
/** each side's fountain, and how far its water reaches. Everybody starts in it, comes back in it, and heals as long as they stand in it. Where they stand says the map, see lay() */
export const HOME = [{ x: -55, y: 55 }, { x: 55, y: -55 }], SPRING = 7.3, START = 30;
/** so many paces somebody may lean, sway or step about in their own room while they wait for a way home or through the roots. Further off they have gone away, and it is over */
export const LEFT = 1.5;
/** how far along the road from their own heart the soldiers set out, on both sides alike: beside their barracks. And how many paces they march in a second */
export const MUSTER = 24, MARCH = 5.2;
/** Eyes of a person: peek: so many paces away a gap between trunks is enough, body: if more than this share of the lines to somebody's body gets through (an arm and a hammer reach further than the lines do, so it is far less than the third that has to show), eye: metres above the ground, lean: paces the head may move aside, stay: seconds for which somebody stays seen.
    Further away, far: this share of the lines has to get through, and wood: so many half paces of closed wood may lie on the way to somebody who comes into sight. Whoever is in sight already stays so for as long as more than the share keep shows */
export const EYES = { peek: 12, body: .1, eye: 1.6, lean: .35, stay: .5, far: .3, wood: 8, keep: .2 };
/** what stands in the way between two people: how far along (0 to 1), how far beside the line, how wide, how high its widest place is and how far it is from there to its top */
const INWAY = new Float64Array(5 * 400);
/** What can be seen from the middle of each patch of fog, for each map and each reach of sight: it hangs on nothing that changes in a match, so all matches on a map share it. A view: at[k]: how many of the patches in i are met within k steps of STEP paces */
const VIEWS = new WeakMap(), STEP = .75, RAYS = 144, LINES = Uint8Array.from({ length: RAYS }, (_, i) => i), COS = Float64Array.from({ length: RAYS }, (_, i) => Math.cos(i / RAYS * 2 * Math.PI)), SIN = Float64Array.from({ length: RAYS }, (_, i) => Math.sin(i / RAYS * 2 * Math.PI));
/** Ways out of the fight. home: seconds one stands still for the way into the fountain. tower: the same for the way to a tower, and what it takes when one, two, three or four friends have just gone to the same one (within `with` seconds). pause: seconds until the next way to a tower */
export const WAY = { home: 3.5, tower: [3, 5, 5.5, 6, 6.5], with: 25, pause: 80 };
/** from sizes.js, in paces: how much room everybody takes up, and from how high a tower and a fountain shoot */
const ROOM = SIZES.circle, SHOT = { [K.TOWER]: SIZES.shot.tower, [K.FOUNTAIN]: SIZES.shot.fountain };
const CELL = 4, PI = Math.PI, NONE = new Set();          // NONE: what somebody's things do who carries nothing that does anything
/** How big the field is: N squares of one pace a side, H paces from the middle to the edge, GN cells of CELL paces, FN patches of fog. All of it follows from half in assets/map.json, and nothing else knows it */
export const F = { N: 120, H: 60, GN: 30, FN: 64 };
/** measures the field. Every match does it by itself; a page that wants to know before the first match may call it too */
export function lay(map) { const N = F.N = map.half ? 2 * map.half : map.blocked.length; F.H = N / 2; F.GN = Math.ceil(N / CELL); F.FN = 2 * Math.round(N * .27); for (const b of map.buildings) if (b.kind === 'fountain') { HOME[b.team].x = b.x; HOME[b.team].y = b.z; } return F; }
export const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
/** how long an arrow is, x to the right and y up. Math.hypot takes many times as long */
export const hyp = (x, y) => Math.sqrt(x * x + y * y);
export const dist = (a, b) => hyp(a.x - b.x, a.y - b.y);
/** what a hero's own shot looks like: a number for the drawing. 10 to 28 are creeps, towers and abilities */
const look = h => h < 8 ? 1 + h : 30 + h;
/** how far a hand-aimed throw flies before it drops out of the air: as far as the hero reaches, which is measured to the body of whoever is struck */
export const carry = u => u.rng + .8;
/** The circle on the ground round a hero: whoever's body touches it can be hit, by a blade as by a throw, and nobody else */
export const edge = u => u.rng + .5;
/** How much further a throw flies that set off x, y away from the hero's middle, along dx, dy (length 1), until it is r away from it. It counts from where the hero stands, or somebody with a long arm would reach further */
export const flight = (x, y, dx, dy, r) => { const b = x * dx + y * dy; return Math.sqrt(Math.max(0, r * r - x * x - y * y + b * b)) - b; };
const PASS = { k: 0, h: 0, gap: 0 };
/** Where a straight line comes closest to somebody who stands there. w: from their feet to the start of the line, d: the way it goes (length 1), H: how tall they are.
    k: how far along the line that is, h: how high up on them, gap: how far apart the two are. The ring asks this and so does the throw, so what is marked is what gets hit.
    roof: for a building, how wide it is. It ends at its tip: what flies over that is as far from it as it is above it. A head you still meet from a little above */
export function pass(wx, wy, wz, dx, dy, dz, H, roof = 0) {
  const dw = dx * wx + dy * wy + dz * wz, q = 1 - dy * dy, k = Math.max(0, clamp(q > 1e-4 ? (wy - dy * dw) / q : H / 2, H * .08, H * .94) * dy - dw), h = clamp(wy + k * dy, H * .08, H * .94); PASS.k = k; PASS.h = h; PASS.gap = Math.hypot(wx + dx * k, wy + dy * k - h, wz + dz * k); if (roof) PASS.gap = Math.max(PASS.gap, roof + wy + dy * k - H); return PASS;
}
/** where his trees walk, seen from where he looks: two before him on either side, two beside him, one behind */
const BESIDE = [.85, -.85, 1.75, -1.75, PI];
/** Which numbers of an order are places. An order may come from far away: one without them, or for a power there is none of, is nobody's order */
const PLACES = new Map([['move', [1, 2]], ['amove', [1, 2]], ['sweep', [1, 2]], ['steer', [1, 2]], ['cast', [2, 3]], ['tower', [1, 2]], ['fp', [2, 3, 4, 5, 6, 7, 8]]]), sane = c => (PLACES.get(c[0]) || []).every(k => Number.isFinite(c[k]) || c[0] === 'fp' && c.length < 9 || c[0] === 'tower' && c.length < 2) && (c[0] !== 'cast' && c[0] !== 'rank' || [0, 1, 2, 3].includes(c[1]));
const angDiff = (a, b) => { let d = (b - a) % (2 * PI); if (d > PI) d -= 2 * PI; if (d < -PI) d += 2 * PI; return d; };

export class Unit {
  constructor() {
    // One by one, and never with Object.assign: beyond 128 fields that would leave a dictionary, slow to read and full of garbage. A field that a unit gets later in its life belongs in here too, so that all of them keep one shape
    this.id = 0; this.kind = 0; this.team = 0; this.model = 0; this.name = ''; this.x = 0; this.y = 0; this.px = 0; this.py = 0; this.vx = 0; this.vy = 0; this.face = 0; this.pface = 0; this.radius = .6; this.hp = 1; this.maxhp = 1; this.mp = 0; this.maxmp = 0; this.hpr = 0; this.mpr = 0; this.armor = 0; this.mres = 0; this.dmg = 0;
      this.rng = 2; this.bat = 1; this.ps = 0; this.ms = 0; this.vision = 12; this.alive = true; this.goldB = 0; this.lastB = 0; this.xpB = 0; this.lane = -1; this.prog = 0; this.tier = 0; this.arm = 0; this.invuln = false; this.order = 0; this.ox = 0; this.oy = 0; this.target = null; this.cslot = -1; this.cx = 0; this.cy = 0;
      this.ct = null; this.path = null; this.pathI = 0; this.repath = 0; this.think = 0; this.cd = 0; this.wind = -1; this.act = -1; this.actLen = .6; this.castt = -1; this.phase = 0; this.pphase = 0; this.amp = 0; this.flash = 0; this.stun = 0; this.root = 0; this.slowT = 0; this.slowP = 0; this.shield = 0; this.shieldT = 0;
      this.invis = 0; this.quiet = 0; this.haze = 0; this.hush = 0; this.bare = false; this.nextBonus = 0; this.hasteT = 0; this.haste = 0; this.asT = 0; this.asB = 0; this.rageT = 0; this.regenT = 0; this.blessT = 0; this.dashT = 0; this.dvx = 0; this.dvy = 0; this.dashHit = null; this.dashDmg = 0; this.dashStun = 0;
      this.dashFx = 'slamhit'; this.leap = null; this.beam = null; this.fate = null; this.graceT = 0; this.graceV = 0; this.echo = null; this.pet = null; this.side = 0; this.life = 0; this.chanTo = null; this.offX = 0; this.offY = 0; this.chanT = 0; this.to = null; this.outAt = 0; this.leapAt = -9; this.knockT = 0; this.dots = null; this.fever = 0; this.feverT = 0;
      this.hx = 0; this.hy = 0; this.camp = -1; this.pack = 0; this.size = 1; this.stir = 0; this.lastHurt = -99; this.lastHurtHero = -99; this.lastAttacker = null; this.deadT = 0; this.hero = -1; this.player = false; this.level = 1; this.xp = 0; this.points = 1; this.gold = 0; this.worth = 0; this.kills = 0; this.deaths = 0;
      this.assists = 0; this.cs = 0; this.streak = 0; this.respawn = 0; this.str = 0; this.agi = 0; this.int = 0; this.aspd = 0; this.ls = 0; this.crit = 0; this.spell = 0; this.cdr = 0; this.chan = 0; this.bot = false; this.slip = 0; this.slipX = 0; this.slipY = 0; this.backAt = 0; this.blane = 1; this.foe = null; this.madT = 0;
      this.madAt = 0; this.retreat = false; this.twiceT = 0; this.rise = null; this.bthink = 0; this.an = 0; this.cn = 0; this.cs2 = 0; this.sn = 0; this.slam = 0; this.slamT = 0; this.roar = 0; this.peace = 0; this.duck = 0; this.gvx = 0; this.gvy = 0; this.fp = false; this.fpT = null; this.fpAt = -9; this.fpP = null; this.fpO = null;
      this.fpW = .32; this.fpR = 1; this.free = false; this.bath = false; this.slot = 0; this.back = false; this.hope = 0; this.lost = 0; this.mate = null; this.leapT = 1; this.elem = 0; this.wave = 0; this.storm = null; this.gale = null; this.aloft = 0; this.spin = 0; this.high = 0; this.phigh = 0; this.calm = 0; this.stray = false; this.tow = 0; this.wary = null; this.wit = 1;          // elem: what his next bolt is made of. wave: seconds he is still water. gale: the whirlwind that carries somebody, aloft: for how long, spin: where on its circle, high: how high, calm: when it may lift them again. stray: carried off his road by wind or water, so he has to look for a way back. tow: how far the wave has taken him by now. wary, wit: what a bot has seen coming, and how well it minds it
    // what their things do: the names of it (see DO), the times when each is ready again, bolts loaded and until when, links of the chain, blows counted, who calls the banner near and until when, seconds of chill left, the last moment they fought
    this.does = NONE; this.frogAt = 0; this.idolAt = 0; this.idolBy = null; this.candleAt = 0; this.bellAt = 0; this.sparks = 0; this.sparkT = 0; this.links = 0; this.nth = 0; this.banT = 0; this.frostT = 0; this.coldAt = 0; this.thornAt = 0; this.mends = false; this.mendAt = 0; this.foughtAt = -99; this.bought = null; this.given = null; this.list = null;
    this.ranks = [0, 0, 0, 0]; this.tal = [-1, -1, -1, -1]; this.ab = null; this.cds = [0, 0, 0, 0]; this.items = []; this.next = []; this.hurtBy = new Map(); this.open = [0, 0];
  }
  get isBuilding() { return this.kind >= K.TOWER; }
  get isCreep() { return this.kind >= K.MELEE && this.kind <= K.SIEGE && !this.echo; }
  get hpf() { return this.hp / this.maxhp; }
  /** seconds from one attack to the next. A person who aims by hand gets a fifth off: the trigger should answer */
  attackTime() { return (this.fp ? .8 : 1) * this.bat / (1 + this.aspd + (this.asT > 0 ? this.asB : 0) + (this.fever ? this.fever * Ab.val(this, 2) : 0)); }
  speed() { let s = this.ms; if (this.hero === 4 && this.ranks[1] > 0 && Ab.unseen(this)) s *= 1 + Ab.NIGHT.ms; if (this.slowT > 0) s *= 1 - this.slowP; if (this.hasteT > 0) s *= 1 + this.haste; if (this.fever) s *= 1 + this.fever * Ab.val(this, 2, 'v2'); return s; }
  /** how much faster than barefoot, as a share: what boots give, and nothing that lasts only a moment */
  get brisk() { return this.kind === K.HERO ? this.ms / HEROES[this.hero].ms - 1 : 0; }
  canAct() { return this.alive && this.stun <= 0 && this.dashT <= 0 && this.knockT <= 0 && this.aloft <= 0; }
}

/** how deep in a wall its surface lies, and the weights that smooth the squares of the map: how much each of four neighbours in a row counts for a spot between the middle two, and how fast that changes */
const SKIN = .34, WX = [0, 0, 0, 0], WY = [0, 0, 0, 0], DX = [0, 0, 0, 0], DY = [0, 0, 0, 0];
const soft = (t, W, D) => { const s = 1 - t; W[0] = s * s * s / 6; W[1] = (3 * t * t * t - 6 * t * t + 4) / 6; W[2] = (3 * s * s * s - 6 * s * s + 4) / 6; W[3] = t * t * t / 6; D[0] = -s * s / 2; D[1] = (3 * t * t - 4 * t) / 2; D[2] = (4 * s - 3 * s * s) / 2; D[3] = t * t / 2; };
/** so many squares are looked at for a way round enemy towers, then the plain one will do */
const SHY = 2000;
export class Sim {
  constructor(map, { pick = -1, diff = 1, seed = 1, allBots = false, teams = null, sight = 1 } = {}) {
    const { N, GN, FN } = lay(map); this.map = map; this.diff = diff; this.sight = sight; this.s = seed >>> 0 || 1;
    Object.assign(this, { time: 0, tick: 0, units: [], heroes: [], builds: [], projs: [], zones: [], stags: [], arcs: [], soon: [], by: null, lit: [], corpses: [], events: [], cmds: [], nextId: 1, waveT: START, wave: 0, camps: [], bossT: CLOCK.boss + START, boss: null, runeT: START, runeN: 0, winner: -1, score: [0, 0], player: null, me: 0, planT: 3, blood: false, ways: [], pow: null });
    this.plan = [{ mode: 'lane', lane: 1 }, { mode: 'lane', lane: 1 }]; this.core = [null, null]; this.raxDown = [[0, 0, 0], [0, 0, 0]];
    this.lanes = map.lanes.map(l => l.map(p => ({ x: p[0], y: p[1] })));
    this.laneLen = this.lanes.map(l => { const d = [0]; for (let i = 1; i < l.length; i++) d.push(d[i - 1] + dist(l[i], l[i - 1])); return d; });
    this.heights = Float32Array.from(map.height); this.blocked = new Uint8Array(N * N);
    for (let z = 0; z < N; z++) for (let x = 0; x < N; x++) this.blocked[z * N + x] = +map.blocked[z][x] ? 1 : 0;
    { const B = this.blocked, S = new Uint8Array(N * N), q = [Math.trunc(HOME[0].y + F.H) * N + Math.trunc(HOME[0].x + F.H)]; S[q[0]] = 1; for (const c of q) for (const d of [-1, 1, -N, N]) { const n = c + d; if (n >= 0 && n < N * N && !S[n] && !B[n]) { S[n] = 1; q.push(n); } } for (let i = 0; i < N * N; i++) if (!S[i]) B[i] = 1; }          // a gap among the rocks that no way leads to is closed, or a jump could end in there
    this.cells = new Array(GN * GN).fill(null); this.full = new Int32Array(GN * GN); this.fulls = 0; this.vis = [new Uint8Array(FN * FN), new Uint8Array(FN * FN)]; this.fog = new Uint8Array(FN * FN).fill(70);
    this.gs = new Float32Array(N * N); this.came = new Int32Array(N * N); this.stamp = new Int32Array(N * N); this.closed = new Int32Array(N * N); this.pid = 0; this.shyT = -1; this.hf = new Float32Array(N * N * 2.8); this.hi = new Int32Array(N * N * 2.8);
    this.trunks = Array.from({ length: GN * GN }, () => []); for (const t of map.trees) this.cellAt(t[0], t[1], this.trunks).push({ x: t[0], y: t[1], r: SIZES.trunk * t[3] });
    this.tall = null; if (map.cover) { const N = Math.sqrt(this.blocked.length), h = this.heights; this.hedges = Array.from({ length: GN * GN }, () => []); for (const [x, y, t] of map.hedges || []) this.cellAt(x, y, this.hedges).push({ x, y, r: t * .45, h: this.hAt(x, y) + t / U * .405, up: t / U * .45 }); /* nine tenths of the drawn bush: its outermost twigs hide nobody (tests/hide.mjs) */ this.glanced = new Int32Array(FN * FN); this.round = 0; this.tall = new Uint8Array(N * N); for (let z = 0; z < N; z++) for (let x = 0; x < N; x++) if (+map.blocked[z][x]) { const k = z * (N + 1) + x, a = h[k], b = h[k + 1], c = h[k + N + 1], d = h[k + N + 2]; this.tall[z * N + x] = Math.max(a, b, c, d) - Math.min(a, b, c, d) > 1.2 ? 2 : 1; } this.views = this.lookout(map); }          // 1 wood, 2 cliff
    for (const b of map.buildings) this.building(b);
    this.refreshInvuln();
    // t: seconds until the next full minute of the clock everybody reads, live: beasts that are alive, packs: the same for each of the two crews there can be, crew: which one came last, ox, oy: the way out through the mouth, saw: what each side has seen there since the last full minute (-1 nothing, 0 nobody there, 1 beasts)
    map.camps.forEach(c => { const m = c.mouth || [0, 0], l = dist({ x: c.x, y: c.z }, { x: m[0], y: m[1] }) || 1; this.camps.push({ x: c.x, y: c.z, big: +c.big, level: CAMPS[c.level] ? c.level : +c.big ? 'large' : 'small', t: START, live: 0, packs: [0, 0], crew: -1, leash: +c.leash || 11, ox: (m[0] - c.x) / l, oy: (m[1] - c.z) / l, saw: [-1, -1] }); });
    // dens: the caves that take turns, and where Old Fenmaw stands in each: 1.5 paces further in than the middle of its hall, for both open towards the middle of the field. den: the one he lives in, or comes back to next
    this.dens = (map.caves || [map.boss]).map(([x, y]) => { const l = Math.hypot(x, y) || 1; return { x: x + x / l * 1.5, y: y + y / l * 1.5 }; }); this.den = this.rnd() * this.dens.length | 0;
    // 0 haste, 1 fury, 2 renewal, 3 gold for everybody on the side of whoever takes it, -1 nothing there
    this.runes = map.runes.map(r => ({ x: r[0], y: r[1], kind: -1, gold: r[2] === 'gold', v: 0 }));          // gold: a place where only gold lies, v: how much of it for each
    const T = teams || [this.draft(pick), this.draft(-1)];
    for (let t = 0; t < 2; t++) {
      const lanes = this.assign(T[t], t);
      const seat = lanes.map((l, i) => [0, 2, 3][l] + lanes.slice(0, i).filter(x => x === l).length); T[t].forEach((h, i) => { const u = this.hero(h, t, seat[i]); u.blane = lanes[i]; u.bot = true; if (t === 0 && h === pick) { this.player = u; u.player = true; u.bot = allBots; } });
    }
    for (const u of this.heroes) u.gold = GOLD.start;
    this.vision();
  }
  rnd() { let t = this.s = (this.s + 0x6D2B79F5) | 0; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; }
  rr(a, b) { return a + (b - a) * this.rnd(); }
  /** Five different heroes, always with a front-liner, a side-lane shooter or healer, and somebody for the middle. */
  draft(pick) {
    const pool = HEROES.map((_, i) => i).filter(i => i !== pick && !HEROES[i].soon && !HEROES[i].alone); for (let i = pool.length - 1; i > 0; i--) { const j = Math.floor(this.rnd() * (i + 1)); [pool[i], pool[j]] = [pool[j], pool[i]]; }
    const t = pick >= 0 ? [pick] : []; const need = f => { if (!t.some(f)) { const k = pool.findIndex(f); t.push(pool.splice(k, 1)[0]); } };
    need(h => h === 0 || h === 4); need(h => h === 1 || h === 3 || h === 8 || h === 9 || h === 11); need(h => HEROES[h].lane === 'mid'); while (t.length < 5) t.push(pool.shift());
    return t;
  }
  assign(team, t) {
    const out = Array(5).fill(-1); const mid = team.findIndex(h => HEROES[h].lane === 'mid'); out[mid < 0 ? 0 : mid] = 1;
    const melee = [], far = []; team.forEach((h, i) => { if (out[i] < 0) (HEROES[h].ps ? far : melee).push(i); });
    let k = 0; for (const i of [...melee, ...far.reverse()]) out[i] = [0, 2, 2, 0][k++]; if (t) for (let i = 0; i < 5; i++) if (out[i] !== 1) out[i] = 2 - out[i];
    return out;
  }
  // ---------------------------------------------------------------- spawning
  make(kind, team, x, y) {
    const u = new Unit(); u.id = this.nextId++; u.kind = kind; u.team = team; u.x = u.px = u.hx = x; u.y = u.py = u.hy = y; u.face = u.pface = team === 0 ? 2.356 : -.785; u.think = this.rnd() * .3; u.bthink = this.rnd() * .3; this.units.push(u); return u;
  }
  building(b) {
    const kd = { tower1: K.TOWER, tower2: K.TOWER, tower3: K.TOWER, tower4: K.TOWER, rax: K.RAX, core: K.CORE, fountain: K.FOUNTAIN }[b.kind], u = this.make(kd, b.team, b.x, b.z);
    u.lane = b.lane; u.mres = .6; u.vision = 14; [u.maxhp, u.dmg, u.tier, u.armor, u.goldB, u.lastB] = WALLS[kd === K.RAX ? b.arm || 'sword' : b.kind]; if (kd === K.RAX) u.arm = b.arm === 'bow' ? 2 : b.arm ? 1 : 3; u.hp = u.maxhp; if (kd === K.CORE) this.core[u.team] = u; if (kd === K.FOUNTAIN) u.invuln = true;
    const n = { [K.TOWER]: 'tower', [K.RAX]: 'rax', [K.CORE]: 'core', [K.FOUNTAIN]: 'fountain' }[kd], { N, H } = F, l = Math.hypot(u.x, u.y) || 1, X = u.x / l, Y = u.y / l, back = SIZES.behind[n] || 0, [by, w] = SIZES.beside[n] || [0, 0], round = [[u.x + X * back, u.y + Y * back, SIZES.blocked[n]], [u.x - Y * by, u.y + X * by, w], [u.x + Y * by, u.y - X * by, w]]; u.radius = ROOM[n]; for (let z = u.y + H - 9 | 0; z < u.y + H + 9; z++) for (let x = u.x + H - 9 | 0; x < u.x + H + 9; x++) if (x >= 0 && z >= 0 && x < N && z < N && round.some(([a, b, r]) => Math.hypot(x - H + .5 - a, z - H + .5 - b) < r)) this.blocked[z * N + x] = 2; u.rng = kd === K.TOWER ? 12 : 10.5; u.bat = kd === K.FOUNTAIN ? .35 : .82; u.ps = 30; u.model = { [K.TOWER]: 13, [K.RAX]: 15, [K.CORE]: 17, [K.FOUNTAIN]: 19 }[kd] + u.team;
    u.name = { [K.TOWER]: b.lane < 0 ? 'Heart Tower' : 'Tower', [K.RAX]: ['', 'Sword Barracks', 'Bow Barracks', 'Barracks'][u.arm], [K.CORE]: 'Heart of ' + TEAM_NAME[u.team], [K.FOUNTAIN]: 'Fountain' }[kd]; u.face = u.pface = 0; this.builds.push(u);
  }
  /** how high a leap has carried someone, from 0 up to 1 and back to 0, or how high the wind holds them, in the same measure: times HOP it is paces. a: how far we are from the tick before to the latest one */
  lift(u, a = 1) { if (u.high || u.phigh) return (u.phigh + (u.high - u.phigh) * a) / HOP; const k = (this.time - DT * (1 - a) - u.leapAt) / u.leapT; return k > 0 && k < 1 && this.winner < 0 ? 4 * k * (1 - k) : 0; }
  /** heroes 0 to 6 are models 0 to 6. Creeps, buildings and beasts own 7 to 23, so hero 7 is model 24 */
  hero(h, team, i) { const p = this.spawnPos(team, i), u = this.make(K.HERO, team, p.x, p.y); u.hero = h; u.slot = i; u.face = u.pface = team ? -.785 : 2.356; u.model = h < 7 ? h : h + 17; u.radius = ROOM.hero; u.vision = 18; u.name = HEROES[h].name; u.bought = []; u.given = []; this.recalc(u); u.hp = u.maxhp; u.mp = u.maxmp; this.heroes.push(u); return u; }
  /** the five places in the water: on the left those who go up, in the middle the one of the middle road, on the right those who go down. on: towards the Heart, a: along the shore */
  spawnPos(team, i) { const s = team === 0 ? 1 : -1, [a, on] = [[-2.7, 3.3], [-5.1, 1.5], [0, 4.1], [2.7, 3.3], [5.1, 1.5]][i], side = a * s, q = Math.SQRT1_2 * s; return { x: HOME[team].x + (on + side) * q, y: HOME[team].y + (side - on) * q }; }
  /** how strong the soldiers of a side set out in a lane: 0 plain, 1 once the enemy has lost the barracks of their kind there, 2 once he has none left at all */
  might(team, lane, kind) { const D = this.raxDown[1 - team], own = kind === K.MELEE ? 1 : kind === K.RANGED ? 2 : 0; return !own ? 0 : D.every(v => v === 3) ? 2 : D[lane] & own ? 1 : 0; }
  creep(kind, team, lane, dx, dy) {
    const p = this.lanePos(lane, team, MUSTER), u = this.make(kind, team, p.x + dx, p.y + dy), m = this.time / 60; u.lane = lane; u.prog = MUSTER;
    if (kind === K.MELEE) Object.assign(u, { ...grow(SOLDIERS[kind], m), rng: 2.1, bat: 1, armor: 2, model: 7 + team * 2, name: team ? 'Husk' : 'Footman' });
    else if (kind === K.RANGED) Object.assign(u, { ...grow(SOLDIERS[kind], m), rng: 8.3, bat: 1.05, ps: 16, model: 8 + team * 2, name: team ? 'Wisp Priest' : 'Acolyte' });
    else Object.assign(u, { ...grow(SOLDIERS[kind], m), rng: 11.5, bat: 2.4, ps: 15, mres: .8, model: 11 + team, name: 'Catapult' });
    u.tier = this.might(team, lane, kind); if (u.tier) { const [hp, dmg, arm, g, x] = STRONG[kind][u.tier - 1]; u.maxhp *= hp; u.dmg *= dmg; u.armor += arm; u.goldB *= g; u.xpB *= x; }
    u.hp = u.maxhp; u.ms = MARCH; u.radius = kind === K.SIEGE ? ROOM.catapult : ROOM.soldier; u.vision = 11;
  }
  /** A likeness of a hero that fights at her side for a while: share of her damage, a third of her health. What it does counts as hers, and nobody is paid for it */
  echo(u, side, share, life) {
    const a = PI / 2 - u.face - side * .9, p = this.openNear(u.x + Math.cos(a) * 1.8, u.y + Math.sin(a) * 1.8), e = this.make(K.RANGED, u.team, p.x, p.y);
    Object.assign(e, { echo: u, side, life, model: u.model, name: u.name, maxhp: u.maxhp * SAME.echoes.hp, dmg: u.dmg * share, rng: u.rng - .5, bat: u.bat, aspd: u.aspd, ps: u.ps, ms: u.ms + .6, armor: u.armor, mres: u.mres, radius: ROOM.echo, vision: 9, face: u.face, pface: u.face, think: 0 }); e.hp = e.maxhp; this.fx('echo', p.x, p.y, 1.2); return e;
  }
  /** A young tree that woke for u and walks with them: a creep of their side for towers and for everybody who meets it. What it strikes and fells is theirs. side: its place beside them, 0 to 4 */
  sprout(u, side, dmg, hp) {
    const a = PI / 2 - u.face - BESIDE[side], p = this.openNear(u.x + Math.cos(a) * 2.4, u.y + Math.sin(a) * 2.4), e = this.make(K.MELEE, u.team, p.x, p.y);
    Object.assign(e, { pet: u, side, life: Ab.GROVE.life, model: 60, name: 'Treeling', maxhp: hp, hp, dmg, rng: 2.1, bat: Ab.GROVE.bat, ms: 5.6, armor: 1, radius: ROOM.treeling, vision: 10, goldB: 18, xpB: 45, face: u.face, pface: u.face, think: 0, stun: .35 }); this.fx('sprout', p.x, p.y, 1, e.id); return e;
  }
  /** The white stag. It begins at u and goes for one enemy after the other, n of them at most, a little harder each time */
  stag(u, dmg, n) { const g = { id: this.nextId++, src: u, team: u.team, x: u.x, y: u.y, px: u.x, py: u.y, k: 0, pk: 0, wait: Ab.GROVE.rear, n, dmg, hit: new Set(), dead: false }; if (!this.quarry(g)) return null; this.stags.push(g); this.ev('stag', g.id, u.x, u.y, u.team, u.player); return g; }
  /** its next leap, from where it is. A long one takes longer, but it is never far away for long */
  quarry(g) { const t = Ab.quarry(this, g.src, g.x, g.y, g.hit); if (!t) return false; const d = Math.hypot(t.x - g.x, t.y - g.y); Object.assign(g, { t, fx: g.x, fy: g.y, k: 0, pk: 0, T: Math.max(.4, d / Ab.GROVE.stag), far: d }); return true; }
  hunt() {
    for (const g of this.stags) {
      if (g.wait > 0) { g.wait -= DT; if (g.wait <= 1e-6) { g.wait = 0; this.quarry(g); } continue; }          // it takes shape and rears up. Whom it goes for is settled when it leaps
      const t = g.t; g.px = g.x; g.py = g.y; g.pk = g.k; g.k = Math.min(1, g.k + DT / g.T); g.x = g.fx + (t.x - g.fx) * g.k; g.y = g.fy + (t.y - g.fy) * g.k; if (g.k < 1 - 1e-6) continue; g.hit.add(t.id);
      if (t.alive) { this.reveal(g.team, t.x, t.y, 5, 2); this.fx('stag', t.x, t.y, 1.6, t.id, +!!g.src.player); if (!this.spared(g.src, t)) this.damage(g.src, t, g.dmg, 1); g.dmg *= Ab.GROVE.grow; g.n--; } if (this.winner >= 0 || g.n <= 0 || !this.quarry(g)) { g.dead = true; this.fx('stagend', g.x, g.y, 1.4, g.id); } else g.pk = 0;
    } if (this.stags.length) this.stags = this.stags.filter(g => !g.dead);
  }
  /** Does f() in `sec` seconds, in whole steps and at least one, on behalf of u: for harm that arrives later than the event that tells of it, such as a ring that hurts as it passes, or a beam seen a moment before it burns. f has to ask again whether whoever it is meant for still stands */
  wait(u, sec, f) { this.soon.push({ at: this.tick + Math.max(1, Math.round(sec / DT)), u, f }); }
  due() { if (!this.soon.some(q => q.at <= this.tick)) return; const go = this.soon.filter(q => q.at <= this.tick); this.soon = this.soon.filter(q => q.at > this.tick); for (const q of go) { this.by = q.u; q.f(); } this.by = null; }
  /** Light that jumps from one enemy to the next, n of them at most. Each is hurt when it gets there: the event tells beforehand from where to whom and how long, so picture and harm arrive together. Once on its way it finds its mark, hidden or not; from somebody who fell meanwhile it jumps on */
  arc(u, t, n, gap, dmg) { const g = { id: this.nextId++, src: u, x: u.x, y: u.y, from: u.id, n, i: 0, gap, dmg, hit: new Set(), dead: false }; this.arcs.push(g); this.leg(g, t, Ab.ARC.first); return g; }
  leg(g, t, sec) { const k = Math.max(1, Math.round(sec / DT)); g.t = t; g.at = this.tick + k; g.hit.add(t.id); this.ev('arc', g.id, g.i, g.from, t.id, g.x, g.y, t.x, t.y, k * DT, g.src.id, g.src.player); }
  hops() {
    for (const g of this.arcs) {
      if (this.tick < g.at) continue; const t = g.t; g.x = t.x; g.y = t.y; g.from = t.id; g.i++; this.ev('fx', 'arc', t.x, t.y, 1, t.id, g.i, g.src.id); if (t.alive && !this.spared(g.src, t, g)) this.damage(g.src, t, g.dmg, 1); g.dmg *= Ab.ARC.weaker; let next = null, bd = 1e9;
      if (g.hit.size < g.n && this.winner < 0) for (const e of this.near(t.x, t.y, g.gap)) { if (e.team === g.src.team || e.isBuilding || g.hit.has(e.id) || !this.canHit(g.src, e)) continue; const d = Math.hypot(e.x - t.x, e.y - t.y); if (d < bd) { bd = d; next = e; } } if (next) this.leg(g, next, Ab.ARC.hop); else g.dead = true;
    } if (this.arcs.length) this.arcs = this.arcs.filter(g => !g.dead);
  }
  neutral(kind, x, y, camp) {
    const u = this.make(kind, 2, x, y), m = this.time / 60; u.camp = camp; u.back = false; u.vision = 0; u.ms = 5.2; u.face = u.pface = this.rnd() * 6.283;
    if (kind === K.BOAR) Object.assign(u, { ...grow(WILD[kind], m), rng: 2, bat: 1.2, model: 21, radius: ROOM.boar, name: 'Thicket Boar' });
    else if (kind === K.BRUTE) Object.assign(u, { ...grow(WILD[kind], m), rng: 2.6, bat: 1.6, armor: 4, model: 22, radius: ROOM.brute, name: 'Mossback' });
    else Object.assign(u, { ...grow(WILD[kind], m), rng: 4.2, bat: 1.7, armor: 8, mres: .35, model: 23, radius: ROOM.fenmaw, hpr: 12, name: 'Old Fenmaw', face: .6, pface: .6, roar: ROAR });
    u.hp = u.maxhp; return u;
  }
  /** one beast of camp i (see BEASTS). pack: which of the two crews that can be there it belongs to */
  beast(who, x, y, i, pack) {
    const b = BEASTS[who], u = this.neutral(b.kind, x, y, i), m = this.time / 60, [gold, xp] = WAVE(m); Object.assign(u, { pack, model: b.model, size: b.size, radius: ROOM[CAST[b.model]] * b.size, name: b.name, maxhp: b.hp[0] + b.hp[1] * m, dmg: b.dmg[0] + b.dmg[1] * m, bat: b.bat, armor: b.armor, mres: b.mres, goldB: gold * b.worth[0], xpB: xp * b.worth[1] }); u.hp = u.maxhp; return u;
  }
  /** Once a second for every camp. Beasts come on every full minute, the first ones with the first soldiers, unless anybody at all stands in their clearing just then. A crew that was led out leaves it empty, so there can be two of them, but never three */
  wild(c, i) {
    for (let t = 0; t < 2; t++) if (this.seen(c, t)) c.saw[t] = +(c.live > 0); if (--c.t > 0) return; c.t = 60 - Math.round(this.time - START) % 60; const { box, crews } = CAMPS[c.level], k = c.packs.indexOf(0), n = crews.length; if (k < 0 || this.near(c.x, c.y, box).some(u => !u.isBuilding && dist(u, c) <= box)) return;
    c.crew = c.crew < 0 || n < 2 ? this.rnd() * n | 0 : (c.crew + 1 + (this.rnd() * (n - 1) | 0)) % n; c.saw[0] = c.saw[1] = -1;
    for (const [who, on, by] of crews[c.crew]) { const far = on + 3.6 * k, p = this.openNear(c.x + c.ox * far - c.oy * by, c.y + c.oy * far + c.ox * by), u = this.beast(who, p.x, p.y, i, k); /* the second crew stands before the first and not in it */ u.face = u.pface = Math.atan2(c.ox, c.oy); c.packs[k]++; c.live++; }
  }
  // ---------------------------------------------------------------- geometry
  hAt(X, Y) { const { N, H } = F, x = clamp(X + H, 0, N - .01), z = clamp(Y + H, 0, N - .01), i = x | 0, j = z | 0, fx = x - i, fz = z - j, k = j * (N + 1) + i, h = this.heights; return (h[k] * (1 - fx) + h[k + 1] * fx) * (1 - fz) + (h[k + N + 1] * (1 - fx) + h[k + N + 2] * fx) * fz; }
  solid(X, Y) { const { N, H } = F, x = Math.trunc(X + H), z = Math.trunc(Y + H); return x < 0 || z < 0 || x > N - 1 || z > N - 1 || this.blocked[z * N + x] > 0; }
  clearLine(ax, ay, bx, by) {
    const d = hyp(bx - ax, by - ay); if (d < .01) return true; const n = (d / .45 | 0) + 1, sx = (bx - ax) / n, sy = (by - ay) / n, l = d / n, ex = -sy / l * .35, ey = sx / l * .35;
    for (let i = 0, x = ax, y = ay; i < n; i++) { x += sx; y += sy; if (this.solid(x + ex, y + ey) || this.solid(x - ex, y - ey)) return false; } return true;
  }
  openNear(x, y) { const E = F.H - 3.6; x = clamp(x, -E, E); y = clamp(y, -E, E); if (!this.solid(x, y)) return { x, y }; for (let r = 1; r < 24; r++) for (let a = 0; a < 12; a++) { const q = a * PI / 6, X = x + Math.cos(q) * r * .6, Y = y + Math.sin(q) * r * .6; if (!this.solid(X, Y)) return { x: X, y: Y }; } return { x, y }; }
  /** A* over the squares of the field, then pulled tight. */
  /** shy: the squares somebody would rather not cross (peril). First the plain way, and only if that leads through five or more of them another, greedier search, one in a step of the match, which gives up after SHY looks: no single step may be dear */
  findPath(ax, ay, bx, by, shy = null) {
    let easy = null, left = SHY; if (shy) { easy = this.findPath(ax, ay, bx, by); let q = { x: ax, y: ay }, k = 0; for (const p of easy) { k += this.under(shy, q.x, q.y, p.x, p.y); q = p; } if (k < 5 || this.tick === this.shyT) return easy; this.shyT = this.tick; }
    const { N, H: M } = F, b = this.openNear(bx, by); if (!shy && this.clearLine(ax, ay, b.x, b.y)) return [b];
    let s = this.solid(ax, ay) ? this.openNear(ax, ay) : { x: ax, y: ay }; const si = Math.trunc(s.y + M) * N + Math.trunc(s.x + M), ti = Math.trunc(b.y + M) * N + Math.trunc(b.x + M), tx = ti % N, ty = ti / N | 0, id = ++this.pid, { gs, came, stamp, closed, blocked } = this;
    // binary heap on flat arrays, and a slightly greedy estimate, so long paths never cost a frame
    const hf = this.hf, hi = this.hi; let hn = 0; const H = i => { const dx = Math.abs(i % N - tx), dy = Math.abs((i / N | 0) - ty); return ((dx + dy) - .586 * Math.min(dx, dy)) * (easy ? 2.5 : 1.25); };
    const push = (f, i) => { if (hn >= hf.length) return; let c = hn++; while (c) { const p = (c - 1) >> 1; if (hf[p] <= f) break; hf[c] = hf[p]; hi[c] = hi[p]; c = p; } hf[c] = f; hi[c] = i; };
    const pop = () => { const r = hi[0], f = hf[--hn], i = hi[hn]; let c = 0; for (;;) { let m = 2 * c + 1; if (m >= hn) break; if (m + 1 < hn && hf[m + 1] < hf[m]) m++; if (f <= hf[m]) break; hf[c] = hf[m]; hi[c] = hi[m]; c = m; } hf[c] = f; hi[c] = i; return r; };
    gs[si] = 0; stamp[si] = id; came[si] = -1; push(H(si), si); let best = si, bh = H(si);
    while (hn) {
      const c = pop(); if (closed[c] === id) continue; closed[c] = id; if (easy && !left--) return easy; if (c === ti) { best = c; break; } const h = H(c); if (h < bh) { bh = h; best = c; }
      const cx = c % N, cy = c / N | 0;
      for (let dy = -1; dy < 2; dy++) for (let dx = -1; dx < 2; dx++) {
        if (!dx && !dy) continue; const nx = cx + dx, ny = cy + dy; if (nx < 0 || ny < 0 || nx > N - 1 || ny > N - 1) continue; const n = ny * N + nx; if (blocked[n] || closed[n] === id) continue; if (dx && dy && (blocked[cy * N + nx] || blocked[ny * N + cx])) continue;
        const g = gs[c] + (dx && dy ? 1.414 : 1) + (shy && shy[n] ? 6 : 0); if (stamp[n] !== id || g < gs[n]) { stamp[n] = id; gs[n] = g; came[n] = c; push(g + H(n), n); }
      }
    }
    const raw = []; for (let c = best; c >= 0; c = came[c]) raw.push({ x: c % N - M + .5, y: (c / N | 0) - M + .5 }); raw.reverse(); if (raw.length < 2) return [b];
    if (shy) { let n = 0; for (const q of raw) q.n = n += shy[(q.y + M | 0) * N + (q.x + M | 0)]; } const out = []; let cx = ax, cy = ay, i = 0; while (i < raw.length - 1) { let j = Math.min(i + 14, raw.length - 1); while (j > i + 1 && !(this.clearLine(cx, cy, raw[j].x, raw[j].y) && !(shy && this.under(shy, cx, cy, raw[j].x, raw[j].y) > raw[j].n - raw[i].n + 1))) j--; out.push(raw[j]); cx = raw[j].x; cy = raw[j].y; i = j; } if (best === ti) out.push(b); return easy && this.toll(shy, ax, ay, out) >= this.toll(shy, ax, ay, easy) ? easy : out;
  }
  /** how many of the paces from a to b lie under the towers of the other side. shy: peril of one side */
  under(shy, ax, ay, bx, by) { const { N, H } = F, n = hyp(bx - ax, by - ay) | 0; let k = 0; for (let i = 1; i < n; i++) k += shy[(ay + (by - ay) * i / n + H | 0) * N + (ax + (bx - ax) * i / n + H | 0)]; return k; }
  /** what a way costs somebody who minds those towers: its length, and seven times as much under them */
  toll(shy, x, y, P) { let c = 0; for (const p of P) { c += hyp(p.x - x, p.y - y) + 6 * this.under(shy, x, y, p.x, p.y); x = p.x; y = p.y; } return c; }
  laneAt(l, d) { const L = this.laneLen[l], P = this.lanes[l]; d = clamp(d, 0, L.at(-1)); for (let i = 1; i < L.length; i++) if (d <= L[i]) { const t = (d - L[i - 1]) / Math.max(L[i] - L[i - 1], .001); return { x: P[i - 1].x + (P[i].x - P[i - 1].x) * t, y: P[i - 1].y + (P[i].y - P[i - 1].y) * t }; } return P.at(-1); }
  laneProg(l, team, x, y) {
    const L = this.laneLen[l], P = this.lanes[l]; let best = 1e9, out = 0; for (let i = 1; i < P.length; i++) { const ax = P[i - 1].x, ay = P[i - 1].y, dx = P[i].x - ax, dy = P[i].y - ay, q = dx * dx + dy * dy, t = clamp(((x - ax) * dx + (y - ay) * dy) / q, 0, 1), d = (x - ax - dx * t) ** 2 + (y - ay - dy * t) ** 2; if (d < best) { best = d; out = L[i - 1] + Math.sqrt(q) * t; } } return team === 0 ? out : L.at(-1) - out;
  }
  lanePos(l, team, d) { return this.laneAt(l, team === 0 ? d : this.laneLen[l].at(-1) - d); }
  /** Within 12 paces of a living tower, of the fountain and of whoever carries an owl nobody of theirs is invisible to that side. Woods hide them all the same */
  watched(u) { for (const b of this.builds) if (b.alive && b.team !== u.team && (b.kind === K.TOWER || b.kind === K.FOUNTAIN) && dist(b, u) < Ab.NIGHT.see) return true; for (const h of this.heroes) if (h.team !== u.team && h.alive && h.does.has('owl') && dist(h, u) < DO.owl.r) return true; return false; }
  seen(u, team) { if (u.team === team || u.isBuilding) return true; if (u.invis > 0 && !u.bare) return false; return this.plain(u, team) || u.open !== undefined && u.open[team] > this.time; }
  /** does the patch of ground somebody stands on lie in sight of that side? */
  plain(u, team) { const { N, H, FN } = F; return this.vis[team][clamp((u.y + H) / N * FN | 0, 0, FN - 1) * FN + clamp((u.x + H) / N * FN | 0, 0, FN - 1)] > 0; }
  /** Woods hide people, but never from somebody's own eyes: whoever a living person sees stays seen, for their whole side */
  eyes() { for (const p of this.heroes) if (!p.bot && p.alive) { const r = p.vision * this.sight; for (const e of this.near(p.x, p.y, r)) if (e.team !== p.team && !e.isBuilding) { const d = dist(p, e); if (d < r && (this.plain(e, p.team) || this.clear(p, e, d) || (d < EYES.peek ? this.shows(p, e, d, EYES.body) > EYES.body : e.open[p.team] > this.time ? this.shows(p, e, d, EYES.keep) > EYES.keep : this.clear(p, e, d, EYES.wood) && this.shows(p, e, d, EYES.far) > EYES.far))) e.open[p.team] = this.time + EYES.stay; } } }
  /** does the straight line between two people, d paces long, cross no closed wood, and no cliff for whoever stands below it? most: so many half paces of it do not matter */
  clear(p, e, d, most = 0) { const { N, H } = F, T = this.tall, n = Math.ceil(d * 2), dx = (e.x - p.x) / n, dy = (e.y - p.y) / n, down = this.hAt(p.x, p.y) - this.hAt(e.x, e.y) > 1.5; for (let i = 1; i < n; i++) { const v = T[(p.y + dy * i + H | 0) * N + (p.x + dx * i + H | 0)]; if (v && !(down && v > 1) && most-- < 1) return false; } return true; }
  /** how much of somebody d paces away a person sees between trunks and tall bushes and over the ground, 0 to 1: seven lines across the body and six above each other, from the eye and from both sides of it, and the best place counts. A trunk hides half as wide as it stops you, a bush is a dome. enough: it stops counting once more than this shows */
  shows(p, e, d, enough = 1) {
    if (d < 1) return 1; const ux = (e.x - p.x) / d, uy = (e.y - p.y) / d, w = girth(e), h0 = this.hAt(p.x, p.y) + EYES.eye / U, he = this.hAt(e.x, e.y) - h0, t = tall(e) / U, n = Math.ceil(d), o = INWAY; let c5 = 0, low = -1e9; for (let i = 1; i < n; i++) low = Math.max(low, (this.hAt(p.x + ux * d * i / n, p.y + uy * d * i / n) - h0) * n / i);          // low: the ground hides whatever is lower than this, seen from the eye
    const m = w + EYES.lean + 1.2, at = v => clamp((v + F.H) / CELL | 0, 0, F.GN - 1), x0 = at(Math.min(p.x, e.x) - m), x1 = at(Math.max(p.x, e.x) + m), y1 = at(Math.max(p.y, e.y) + m); for (let y = at(Math.min(p.y, e.y) - m); y <= y1; y++) for (let x = x0; x <= x1; x++) for (let G = 0; G < 2; G++) for (const q of (G ? this.hedges : this.trunks)[y * F.GN + x]) { const k = ((q.x - p.x) * ux + (q.y - p.y) * uy) / d, c = (q.y - p.y) * ux - (q.x - p.x) * uy; if (k > .02 && k < 1 && Math.abs(c) < q.r + w + EYES.lean && c5 < 1996) { o[c5] = k; o[c5 + 1] = c; o[c5 + 2] = G ? q.r : q.r * .5; o[c5 + 3] = G ? q.h - h0 : 1e9; o[c5 + 4] = G ? q.up : 0; c5 += 5; } }
    let best = 0; for (let l = 0; l < 3; l++) { const a = l === 0 ? 0 : l === 1 ? -EYES.lean : EYES.lean; let f = 0; for (let i = -3; i < 4; i++) { const b = w * i / 3.5; let top = low; for (let q = 0; q < c5 && top < 1e8; q += 5) { const r = o[q + 2], c = a + (b - a) * o[q] - o[q + 1], z = r * r - c * c; if (z > 0) top = Math.max(top, (o[q + 3] + o[q + 4] * Math.sqrt(z) / r) / o[q]); } f += clamp(6 - Math.ceil((top - he) / t * 6 - .5), 0, 6); } if (f > best) best = f; if (best > enough * 42) break; } return best / 42;          // top: the highest thing in the way of this line, as high as it looks beside the body
  }
  vision() {
    this.round++;
    if (this.lit.length) this.lit = this.lit.filter(q => q.until > this.time); for (let t = 0; t < 2; t++) { const g = this.vis[t]; g.fill(0); for (const u of this.units) if (u.team === t && u.alive) this[this.tall ? 'glance' : 'light'](g, u.x, u.y, u.vision, t); for (const u of this.heroes) if (u.storm && u.team === t) this.light(g, u.storm.x, u.storm.y, WINDS.see); for (const q of this.lit) if (q.team === t) this.light(g, q.x, q.y, q.r); }
  }
  /** the same as light, but a closed wood ends the sight, and a cliff for whoever stands below it. side: soldiers who stand together look only once */
  glance(g, x, y, r, side) { const { N, H, FN } = F, s = FN / N, c = clamp((y + H) * s | 0, 0, FN - 1) * FN + clamp((x + H) * s | 0, 0, FN - 1), k = Math.max(1, (r * this.sight - .5) / STEP | 0), key = (this.round * 2 + side) * 1024 + k; if (this.glanced[c] >= key) return; this.glanced[c] = key; const V = this.views[c] || this.look(c), n = V.at[Math.min(k, V.at.length - 1)]; for (let i = 0; i < n; i++) g[V.i[i]] = 255; }
  /** the views of this map (VIEWS), and in list the patches to be worked out ahead of time: along the roads first, then all the others one can stand on. twin: one half of the field is the image of the other, so one view gives two */
  lookout(map) {
    const by = VIEWS.get(map) || VIEWS.set(map, {}).get(map); if (by[this.sight]) return by[this.sight]; const { N, H, FN } = F, s = FN / N, L = new Set(), T = this.tall, h = this.heights, twin = T.every((v, i) => v === T[T.length - 1 - i]) && h.every((v, i) => Math.abs(v - h[h.length - 1 - i]) < .05), put = (x, y) => { const a = (x + H) * s | 0, b = (y + H) * s | 0; if (a >= 0 && b >= 0 && a < FN && b < FN && !this.tall[clamp(y + H | 0, 0, N - 1) * N + clamp(x + H | 0, 0, N - 1)] && !(twin && L.has(FN * FN - 1 - b * FN - a))) L.add(b * FN + a); };
    for (let l = 0; l < 3; l++) for (let d = 0; d < this.laneLen[l].at(-1); d += 1.5) { const p = this.laneAt(l, d); for (let y = -6; y < 7; y += 2) for (let x = -6; x < 7; x += 2) put(p.x + x, p.y + y); } for (let b = 0; b < FN; b++) for (let a = 0; a < FN; a++) put((a + .5) / s - H, (b + .5) / s - H); const V = by[this.sight] = []; V.list = Uint16Array.from(L); V.next = 0; V.twin = twin; return V;
  }
  /** what can be seen from the middle of patch c. on: the m lines that have not ended yet, met: which patches this look has met already, out: the same in their order, n of them */
  look(c) {
    if (this.views.twin && 2 * c >= F.FN * F.FN) { this.look(F.FN * F.FN - 1 - c); return this.views[c]; }          // always from the same one of the two, or a match would depend on who has stood here in the one before
    const { N, H, FN } = F, s = FN / N, T = this.tall, R = Math.ceil(18 * this.sight / STEP), at = new Uint16Array(R + 1), end = new Float32Array(RAYS).fill(1e9), lip = new Float32Array(RAYS), on = LINES.slice(), W = this.looked ||= { n: 0, at: new Int32Array(FN * FN), out: new Uint16Array(FN * FN) }, met = W.at, out = W.out, key = ++W.n, shut = (x, y) => T[clamp(y + H | 0, 0, N - 1) * N + clamp(x + H | 0, 0, N - 1)];
    let X = (c % FN + .5) / s - H, Y = ((c / FN | 0) + .5) / s - H; if (shut(X, Y)) for (let k = 0; k < 16; k++) { const a = k * PI / 4, d = k < 8 ? .8 : 1.6, x = X + Math.cos(a) * d, y = Y + Math.sin(a) * d; if (!shut(x, y)) { X = x; Y = y; break; } } const h = this.hAt(X, Y);
    let n = 0; for (let k = 0, m = RAYS; k <= R; k++) { const t = k * STEP; for (let j = 0; j < m; j++) {
      const i = on[j]; if (t > end[i]) { on[j--] = on[--m]; continue; } const x = X + COS[i] * t + H, y = Y + SIN[i] * t + H; if (x < 0 || y < 0 || x >= N || y >= N) { end[i] = 0; continue; } const v = t > 1.2 ? T[(y | 0) * N + (x | 0)] : 0;
      if (v === 1) end[i] = Math.min(end[i], (lip[i] || t) + 1.7); else if (v === 2) { if (!lip[i]) lip[i] = t; } else if (lip[i]) { if (h - this.hAt(x - H, y - H) > 1.5) lip[i] = 0; else end[i] = Math.min(end[i], lip[i] + 1.7); } if (t > end[i] || lip[i] && t > lip[i] + 1.7) continue; const a = x * s, b = y * s, A = a | 0, B = b | 0, q = B * FN + A; if (met[q] === key || k > 1 && (a - A < .17 || a - A > .83 || b - B < .17 || b - B > .83)) continue; met[q] = key; out[n++] = q;          // only where a line comes near the middle of a patch, or a corner would open all of it
    } at[k] = n; } const i = out.slice(0, n), last = FN * FN - 1; if (this.views.twin) this.views[last - c] = { at, i: i.map(q => last - q) }; return this.views[c] = { at, i };
  }
  /** marks everything within r of a spot as seen */
  light(g, x, y, r) { const { N, H, FN } = F, s = FN / N, cx = (x + H) * s, cz = (y + H) * s; r = r * s * this.sight; const z1 = Math.min(FN - 1, cz + r | 0); for (let z = Math.max(0, cz - r | 0); z <= z1; z++) { const dz = z + .5 - cz; let w = r * r - dz * dz; if (w <= 0) continue; w = Math.sqrt(w); const a = Math.max(0, cx - w + .5 | 0), b = Math.min(FN - 1, cx + w - .5 | 0); if (b >= a) g.fill(255, z * FN + a, z * FN + b + 1); } }
  /** opens a patch of fog for one team, from this moment on, for t seconds */
  reveal(team, x, y, r, t) { this.lit.push({ team, x, y, r, until: this.time + t }); this.light(this.vis[team], x, y, r); }
  /** the fog over the war table and the maps follows what my side sees, softly. Four patches are looked at in one go (70 is 0x46, 255 is 0x46 + 0xB9), and only where something still changes one by one */
  fogStep() {
    const g = this.vis[this.me], f = this.fog, four = (f.length | f.byteOffset | g.byteOffset) & 3 ? null : new Int32Array(f.buffer, f.byteOffset, f.length >> 2), G = four && new Int32Array(g.buffer, g.byteOffset, f.length >> 2);
    for (let j = 0; j < f.length; j += 4) { if (four && four[j >> 2] === ((G[j >> 2] & 0xB9B9B9B9) + 0x46464646 | 0)) continue; for (let i = j; i < j + 4 && i < f.length; i++) { const a = f[i], b = g[i] ? 255 : 70; if (a !== b) f[i] = clamp(a + clamp(b - a, -28, 46), 0, 255); } }
  }
  near(x, y, r) {
    const { H, GN } = F, out = [], q = r + 2, x0 = clamp((x - q + H) / CELL | 0, 0, GN - 1), x1 = clamp((x + q + H) / CELL | 0, 0, GN - 1), z0 = clamp((y - q + H) / CELL | 0, 0, GN - 1), z1 = clamp((y + q + H) / CELL | 0, 0, GN - 1);
    for (let z = z0; z <= z1; z++) for (let c = x0; c <= x1; c++) for (let u = this.cells[z * GN + c]; u; u = u.mate) { const dx = u.x - x, dy = u.y - y, m = r + u.radius; if (u.alive && dx * dx + dy * dy <= m * m) out.push(u); } return out;
  }
  /** the helper grid, new for every tick: who stands in which cell. cells holds the first one of each cell or null, the others hang behind by mate. full: the numbers of the cells with somebody in them, fulls of them */
  gather(who = this.units) { const { H, GN } = F, C = this.cells, full = this.full; for (let i = 0; i < this.fulls; i++) C[full[i]] = null; this.fulls = 0; for (let i = who.length - 1; i >= 0; i--) { const u = who[i]; u.mate = null; if (!u.alive) continue; const k = clamp((u.y + H) / CELL | 0, 0, GN - 1) * GN + clamp((u.x + H) / CELL | 0, 0, GN - 1); if (C[k]) u.mate = C[k]; else full[this.fulls++] = k; C[k] = u; } }
  cellAt(x, y, grid = this.cells) { const { H, GN } = F; return grid[clamp((y + H) / CELL | 0, 0, GN - 1) * GN + clamp((x + H) / CELL | 0, 0, GN - 1)]; }
  cellOf(u) { return this.cellAt(u.x, u.y); }
  /** how far along a level line the first tree trunk stands, or Infinity */
  trunkOn(x, y, dx, dy, len) {
    let best = Infinity; for (let s = 0; s < len + CELL; s += CELL) { const cx = x + dx * Math.min(s, len), cy = y + dy * Math.min(s, len); for (let b = -1; b < 2; b++) for (let a = -1; a < 2; a++) for (const t of this.cellAt(cx + a * CELL, cy + b * CELL, this.trunks)) { const ex = t.x - x, ey = t.y - y, al = ex * dx + ey * dy, q = ex * ex + ey * ey - al * al; if (al < 0 || q > t.r * t.r) continue; const f = al - Math.sqrt(t.r * t.r - q) * .8; if (f >= 0 && f <= len && f < best) best = f; } } return best;
  }
  // ---------------------------------------------------------------- stats
  recalc(u) {
    const d = HEROES[u.hero], l = u.level - 1, hf = u.maxhp > 1 ? u.hp / u.maxhp : 1, mf = u.maxmp > 1 ? u.mp / u.maxmp : 1, [str, agi, int] = d.at.map((v, i) => v + d.up[i] * l + 2 * EVEN.filter(e => e <= u.level).length);
    const q = { str, agi, int, hp: 0, mp: 0, hpr: 0, mpr: 0, dmg: 0, arm: 0, as: 0, ls: 0, amp: 0, cdr: 0, ms: 0, rng: 0 }; let miss = 1, soft = 1 - BASE.mr; const once = new Set();          // miss: how often a blow is no critical one, soft: what gets through of a power
    const add = s => { for (const k in s) if (k === 'crit') miss *= 1 - s[k]; else if (k === 'mr') soft *= 1 - s[k]; else q[k] += s[k]; }; for (const i of u.items) { const { amp = 0, cdr = 0, ...s } = ITEMS[i].s; if (once.has(i)) { if (i) add(s); continue; } once.add(i); add({ ...s, amp, cdr }); } for (const t of Ab.talents(u)) if (t.s === undefined) add(t);          // a second pair of boots does nothing, and of a second focus or crown everything counts but spell power and faster cooldowns
    let does = NONE; for (const i of u.items) { const p = ITEMS[i].p; if (p) (does === NONE ? does = new Set() : does).add(p); } u.does = does; if (does.has('chain')) { const v = DO.chain.all * u.links; add({ str: v, agi: v, int: v }); }
    Object.assign(u, { str: q.str, agi: q.agi, int: q.int, maxhp: BASE.hp + PER.hp * q.str + q.hp, maxmp: BASE.mp + PER.mp * q.int + q.mp, hpr: BASE.hpr + PER.hpr * q.str + q.hpr, mpr: BASE.mpr + PER.mpr * q.int + q.mpr, armor: d.arm + PER.arm * q.agi + q.arm, aspd: PER.as * q.agi + q.as, dmg: d.dmg + (d.main === 'all' ? (q.str + q.agi + q.int) * PER.all : q[d.main]) + q.dmg, mres: 1 - soft * (1 - PER.mr * q.int), rng: d.rng + q.rng, ms: d.ms + q.ms, bat: BASE.bat, ps: d.ps, ls: q.ls, crit: 1 - miss, spell: q.amp, cdr: Math.min(SOONEST, q.cdr) });
    u.hp = hf * u.maxhp; u.mp = mf * u.maxmp; Ab.powers(u);
  }
  /** Which place of a full bag would go for thing i: the cheapest, if i is dearer. Never the boots. -1: there is room, or nothing would go */
  swap(u, i) { let s = -1; if (u.items.length > 5) u.items.forEach((q, k) => { if (q && ITEMS[q].cost < ITEMS[s < 0 ? i : u.items[s]].cost) s = k; }); return s; }
  /** what a place of the bag brings now: the whole price if it was bought a moment ago and nobody has fought since, else a part of it */
  brings(u, k) { const t = u.bought[k] ?? -99, c = ITEMS[u.items[k]].cost; return this.time - t <= GOLD.undo && Math.max(u.lastHurt, u.foughtAt) < t ? c : c * GOLD.sell; }
  /** with a full bag the place at swap() is traded in, if that is enough */
  /** What rests between two uses is not ready at once if you buy it in the middle of a fight, see COLD, and a heart that is new waits before it mends. All of the price comes back once in a while for each kind, see GOLD.again: given is when it last did */
  buy(u, i) {
    if (!Number.isInteger(i) || !ITEMS[i] || i === 0 && u.items.includes(0)) return false; const c = ITEMS[i].cost, k = this.swap(u, i); if (k < 0 ? u.items.length > 5 || u.gold < c : u.gold + this.brings(u, k) < c) return false; if (k >= 0) this.sell(u, k);
    const at = ITEMS[i].p + 'At'; if (at in u && this.time - u.lastHurtHero < COLD.hurt) u[at] = Math.max(u[at], this.time + COLD.wait); if (ITEMS[i].p === 'heart' && !u.does.has('heart')) u.mendAt = this.time + DO.heart.calm;
    u.gold -= c; u.items.push(i); u.bought[u.items.length - 1] = this.time - (u.given[i] ?? -99) < GOLD.again ? -99 : this.time; this.recalc(u); return true;
  }
  /** what it costs the dead to be back at once: 200 and a thirteenth of all they own */
  backCost(u) { return Math.round(200 + this.owns(u) / 13); }
  /** may they? 0 is yes, more is the seconds until they may again, -1 is too little gold */
  backNo(u) { const s = Math.ceil(u.backAt - this.time); return s > 0 ? s : u.gold < this.backCost(u) ? -1 : 0; }
  /** Once in five minutes. A press in the very moment you fall was meant for something else */
  buyback(u) { if (u.deadT < 1 || u.rise) return; const c = this.backCost(u), no = this.backNo(u); if (no) { this.ev('back_no', u.id, no, c); return; } u.gold -= c; u.respawn = 0; u.backAt = this.time + 300; this.ev('back', u.id, c); }
  /** Place k of the bag, and the thing you mean there: if something else lies in that place by now, nothing is sold. With the last chain its links are gone, and with the last flint the bolts. When something is ready again belongs to the hero: selling it and buying a new one is no way round that */
  sell(u, k, i = u.items[k]) { if (!Number.isInteger(k) || k < 0 || k >= u.items.length || u.items[k] !== i) return false; const v = this.brings(u, k); if (v === ITEMS[i].cost) u.given[i] = this.time; u.gold += v; u.items.splice(k, 1); u.bought.splice(k, 1); this.recalc(u); if (!u.does.has('chain')) u.links = 0; if (!u.does.has('flint')) u.sparks = 0; if (!u.does.has('heart')) u.mends = false; return true; }
  rankUp(u, s) { if (u.points <= 0 || u.ranks[s] >= rankCap(s, u.level)) return false; u.points--; u.ranks[s]++; return true; }
  /** near: you only stood close by, somebody else struck last */
  giveGold(u, g, at, near = false) { u.gold += g; u.worth += g; if (u.player && at && g >= 1) this.ev('gold', at.x, at.y, g | 0, near); }
  /** the heroes of a side who are close enough to learn something from a death at t, and to be paid for it. Whoever struck last always is */
  around(t, side, last) { return this.heroes.filter(h => h.alive && h.team === side && (h === last || dist(h, t) < SHARE.r)); }
  /** all somebody owns: their gold, and what their items cost */
  owns(u) { return u.items.reduce((a, i) => a + ITEMS[i].cost, u.gold); }
  giveXp(u, x, at) { if (u.level >= MAX_LEVEL) return; if (u.player && at && x >= 1) this.ev('xp', at.x, at.y, x | 0); u.xp += x; while (u.xp >= xpNeed(u.level)) { u.xp -= xpNeed(u.level); this.rise(u); } if (u.level >= MAX_LEVEL) u.xp = 0; }
  /** One level more. Whatever it adds to health and mana is there at once */
  rise(u) {
    const h = u.maxhp - u.hp, m = u.maxmp - u.mp, hp = u.maxhp, dmg = u.dmg, as = u.aspd; u.level++; if (POINTS.includes(u.level)) u.points++; if (u.level >= LATE && TALENTS.length) u.tal[u.level - LATE] = 2; this.recalc(u); if (u.alive) { u.hp = u.maxhp - h; u.mp = u.maxmp - m; } this.ev('level', u.x, u.y, u.id, u.player, u.maxhp - hp, u.dmg - dmg, u.aspd - as);
  }
  /** Chooses one of the two talents that wait, 0 the left one, 1 the right one. The lowest level comes first */
  gift(u, side) { const i = Ab.waiting(u); if (i < 0) return false; u.tal[i] = side ? 1 : 0; this.recalc(u); return true; }
  ev(...a) { this.events.push(a); }
  fx(n, x, y, r = 1, a = 0, b = 0) { this.ev('fx', n, x, y, r, a, b, this.by ? this.by.id : -1); }
  // ---------------------------------------------------------------- damage
  /** src: whoever does it. What an echo does is hers, but thorns find the one that struck. by: which thing did it, if it was not a blow or a power itself. What a thing does sets off nothing else, so nothing ever runs in a circle */
  damage(src, t, amt, typ, isAttack = false, by = '') {
    if (!t.alive || t.invuln || t.wave > 0 || this.winner >= 0) return; const raw = amt, hand = src; if (src && src.echo) src = src.echo;
    if (typ === 0) amt *= 1 - .06 * t.armor / (1 + .06 * Math.abs(t.armor)); else if (typ === 1) amt *= 1 - t.mres;
    if (src) {
      if (src.blessT > 0) amt *= BLESS; if (src.banT > this.time) amt *= 1 + DO.banner[src.kind === K.HERO ? 'hero' : t.isBuilding ? 'wall' : 'soldier']; if (src.team === 1 && (src.kind === K.HERO || src.pet)) amt *= [.8, 1, 1.1][this.diff];
      if (t.isBuilding) { if (src.pet) amt *= .7; else if (src.isCreep) amt *= WALL[src.kind] ?? .7; else if (src.kind === K.HERO) amt *= isAttack ? WALL[K.HERO] : WALL.powers; if (t.tier > 1 && !this.creepsNear(t.x, t.y, src.team, 15)) { amt *= .3; if (src.player && isAttack) this.ev('scratch'); } } else if (t.kind === K.HERO && src.isCreep) amt *= SOFT[src.kind];
    }
    if (t.shield > 0) { const a = Math.min(t.shield, amt); t.shield -= a; amt -= a; }
    if (amt >= t.hp && t.graceT <= 0 && t.does.has('candle') && this.time >= t.candleAt) { const C = DO.candle; t.candleAt = this.time + C.pause; this.hold(t, C.t, t.maxhp * C.part); this.did('candle', t, src, C.t); }
    if (t.graceT > 0) amt = Math.min(amt, Math.max(0, t.hp - 1));          // it is not their ending yet
    if (t.fate && src && src.team === t.fate.src.team) t.fate.taken += Math.min(amt, t.hp);
    t.hp -= amt; t.lastHurt = this.time; if (t.flash === 0) t.flash = 1;
    if (src) {
      if (src.pet && t.kind === K.HERO) { t.hurtBy.set(src.pet.id, this.time); t.lastHurtHero = this.time; } t.lastAttacker = src.pet || src;
      if (src.kind === K.HERO) {
        src.foughtAt = this.time; if (t.kind === K.HERO && isAttack) this.madden(src, t);
        if (t.kind === K.HERO) { t.hurtBy.set(src.id, this.time); t.lastHurtHero = this.time; if (isAttack) for (const b of this.builds) if (b.kind === K.TOWER && b.alive && b.team === t.team && dist(b, src) < b.rng + 1 && dist(t, b) < b.rng + 4) b.target = src; }
        if (src.player && !this.dark || t.player) this.ev('num', t.x, t.y, amt | 0, t.player ? 2 : typ);
      } else if (t.player) this.ev('num', t.x, t.y, amt | 0, 2);
      if (t.team === 2 && !t.target && t.camp >= 0 && !t.back && t.hp > 0) this.ev('growl', t.x, t.y, t.kind, t.id, 1);          // struck from afar: he says so, but there is no time to rear up
      if (t.team === 2 && !t.target) for (const u of this.near(t.x, t.y, 8)) if (u.team === 2 && u.camp === t.camp && !u.target) { u.target = src; if (u !== t) { const r = this.rnd(); u.cd = Math.max(u.cd, .15 + r * .5); if (u.camp >= 0 && !u.back) u.stir = Math.max(u.stir, .05 + r * .25); } }          // the rest of the pack wakes, each a moment later than the other, and they do not strike as one
    }
    if (t.kind === K.HERO && t.hp > 0 && t.hpf < DO.bell.under) this.ring(t);
    if (!by && src) { if (typ === 1 && src.does.has('burn') && t.hp > 0 && !t.isBuilding && t.team !== src.team) this.scorch(src, t); if (t.does.has('thorns') && hand.alive && !hand.isBuilding && hand.team !== t.team) { const v = raw * DO.thorns.part; if (this.time >= t.thornAt) { t.thornAt = this.time + .5; this.did('thorns', t, hand, v, hand); } this.damage(t, hand, v, typ, false, 'thorns'); } }
    if (t.hp <= 0) this.kill(src && src.pet || src, t);          // what his trees fell is his
  }
  // ---------------------------------------------------------------- what the things do
  /** Tells whoever draws it. u: who carries the thing, o: who else it concerns, n: how much, at: where it happens. A thing that has done something does not bring its whole price any more */
  did(p, u, o = null, n = 0, at = u) { u.foughtAt = this.time; this.ev('item', p, at.x, at.y, u.id, o ? o.id : -1, n); }
  /** what the things of a hero add to a blow that has just struck somebody */
  extra(u, t, d, crit) {
    const w = u.does; if (u.sparks && t.alive) { const v = u.sparks * (DO.flint.dmg + DO.flint.int * u.int); u.sparks = 0; this.did('flint', u, t, v, t); this.damage(u, t, v, 1, false, 'flint'); }
    if (t.alive && w.has('frost')) { if (t.slowT <= 0 || t.slowP <= DO.frost.slow) this.slowUnit(t, DO.frost.slow, DO.frost.t); t.frostT = DO.frost.t; if (this.time >= t.coldAt) { t.coldAt = this.time + 1; this.did('frost', u, t, DO.frost.t, t); } }
    if (w.has('storm') && ++u.nth % DO.storm.every === 0) { const v = DO.storm.dmg + DO.storm.lvl * u.level; this.did('storm', u, t, v, t); Ab.chain(this, u, t, DO.storm.n, DO.storm.gap, v, 'storm'); }
    if (crit && w.has('quake')) { const v = d * DO.quake.part; this.did('quake', u, t, v, t); for (const e of this.near(t.x, t.y, DO.quake.r)) if (e !== t && e.team !== u.team && !e.isBuilding) this.damage(u, e, v, 0, false, 'quake'); }
  }
  /** Whoever the powers of u hurt burns on. Hurt again, they burn for longer, not harder */
  scorch(u, t) { const E = DO.burn, dmg = Math.min(E.most, t.maxhp * E.part); for (const d of t.dots ||= []) if (d.by === 'burn' && d.src === u) { d.t = E.t + .05; d.dmg = dmg; return; } t.dots.push({ t: E.t + .05, next: 1, dmg, src: u, by: 'burn' }); this.did('burn', u, t, dmg, t); }
  /** Does the idol of e swallow this power of u? A whole one, once in a while. what: the zone or beam it comes from, so that all the rest of it is gone as well */
  spared(u, e, what = this.pow) { if (e.kind !== K.HERO || !e.does.has('idol') || e.team === u.team) return false; if (what && e.idolBy === what) return true; if (this.time < e.idolAt) return false; e.idolAt = this.time + DO.idol.pause; e.idolBy = what; this.did('idol', e, u); return true; }
  /** t cannot fall for so many seconds and is healed by v after that. Two of these at once: the better of each */
  hold(t, sec, v) { t.graceV = t.graceT > 0 ? Math.max(t.graceV, v) : v; t.graceT = Math.max(t.graceT, sec); }
  /** a hero is close to falling: the first friend near them whose bell is ready rings it for everybody around */
  ring(t) { const B = DO.bell; for (const h of this.heroes) { if (h.team !== t.team || !h.alive || !h.does.has('bell') || this.time < h.bellAt || dist(h, t) > B.r) continue; const v = B.heal + B.lvl * h.level; h.bellAt = this.time + B.pause; this.did('bell', h, t, v); for (const e of this.heroes) if (e.alive && e.team === h.team && dist(e, h) <= B.r) { this.heal(e, v); this.ev('heal', e.x, e.y, v); } return; } }
  /** May the frog jump? 0 is yes, more is the seconds until it is wound up again, -1: a hero has just hurt you, -2: you cannot move, or are in the middle of something */
  frogNo(u) { return this.time < u.frogAt ? Math.ceil(u.frogAt - this.time) : !u.canAct() || u.root > 0 || u.castt >= 0 ? -2 : this.time - u.lastHurtHero < DO.frog.hurt ? -1 : 0; }
  /** towards a spot, as far as it goes. A blow that has not come down yet is not held against you */
  jump(u, x, y) {
    const dx = x - u.x, dy = y - u.y, L = Math.hypot(dx, dy); if (!(L > .5 && L < 1e4) || !u.does.has('frog') || this.frogNo(u)) return false; let k = Math.min(1, DO.frog.far / L); while (k * L > 1 && dist(u, this.openNear(u.x + dx * k, u.y + dy * k)) > DO.frog.far + .3) k -= .5 / L; if (u.chan > 0) this.stay(u); if (u.beam) this.unbeam(u); if (u.wind >= 0) { u.wind = u.act = -1; u.cd = 0; }
    u.frogAt = this.time + DO.frog.pause; u.foughtAt = this.time; u.path = null; if (u.order === O.MOVE) u.order = O.IDLE; Ab.blink(this, u, u.x + dx * k, u.y + dy * k); this.did('frog', u, null, L * k); return true;
  }
  /** a thing in the bag that does something when it is pressed */
  use(u, k, x, y, i = u.items[k]) { if (u.items[k] !== i || (ITEMS[i] || {}).p !== 'frog') return; const no = this.frogNo(u); if (no) this.ev('frog_no', u.id, no); else this.jump(u, x, y); }
  /** The creeps around a hero who strikes one of theirs turn on him for a moment, only catapults do not bother. Against beginners only the creeps of the player's own side do it */
  madden(src, t) {
    if (this.time < src.madAt || !this.diff && src.team === 0) return; let n = 0; for (const c of this.near(src.x, src.y, 8)) if (c.isCreep && !c.pet && c.kind !== K.SIEGE && c.team === t.team) { c.foe = src; c.madT = this.time + 1.5; n++; }
    if (n) { src.madAt = this.time + 3; this.ev('mad', src.id, t.id); }
  }
  heal(t, v) { if (t.alive) t.hp = Math.min(t.maxhp, t.hp + v); }
  creepsNear(x, y, team, r) { for (const u of this.near(x, y, r)) if (u.team === team && u.isCreep) return true; return false; }          // echoes do not count: a tower is not fooled
  /** an echo goes back into the book, a tree falls asleep again: no body, no gold, nobody's kill */
  fade(e) { e.alive = false; e.hp = 0; this.fx(e.pet ? 'wither' : 'echoend', e.x, e.y, 1.2, e.id); }
  kill(src, t) {
    if (t.echo) { this.fade(t); return; } const twice = t.twiceT > 0, back = twice && (t.aloft > 0 ? Ab.ground(this, t.x, t.y) : this.openNear(t.x, t.y));
    if (t.to) this.ways = this.ways.filter(w => w.who !== t.id); Object.assign(t, { alive: false, hp: 0, deadT: 0, target: null, order: 0, wind: -1, castt: -1, chan: 0, chanTo: null, to: null, dashT: 0, leap: null, beam: null, fate: null, graceT: 0, sparks: 0, frostT: 0, banT: 0, mends: false, knockT: 0, dots: null, ct: null, slam: 0, roar: 0, aloft: 0, gale: null }); t.next.length = 0; const foe = t.team < 2 ? 1 - t.team : src ? src.team : 0; if (t.kind !== K.HERO) this.corpses.push(t);
    if (twice) {          // it counts for nothing and nobody is paid
      Object.assign(t, { twiceT: 0, respawn: 5, rise: back, invis: 0, shield: 0, stun: 0, root: 0, rageT: 0, blessT: 0, fever: 0, feverT: 0 }); t.hurtBy.clear(); this.reveal(t.team, t.x, t.y, 12, 5); this.ev('twice', t.x, t.y, t.id);
    } else if (t.kind === K.HERO) {
      t.deaths++; this.score[foe]++; t.respawn = AWAY(t.level); const hurt = h => this.time - (t.hurtBy.get(h.id) ?? -99); let killer = src && src.kind === K.HERO ? src : null; const help = [], own = this.owns(t), [run, taught] = RUN(t.streak);
      const all = this.heroes.filter(h => h.team === foe && hurt(h) < 12); if (!killer) for (const h of all) if (!killer || hurt(h) < hurt(killer)) killer = h;          // a tower ended it: whoever hurt them last has slain them
      help.push(...all.filter(h => h !== killer));
      const one = !!killer && !this.blood, sh = this.around(t, foe, killer), by = [...help, ...sh.filter(h => h !== killer && !help.includes(h))], n = by.length + (killer ? 1 : 0), part = GOLD.each + (GOLD.split + GOLD.worth * own) / n; if (one) this.blood = true;
      if (killer) { killer.kills++; killer.streak++; this.giveGold(killer, GOLD.fall + GOLD.level * t.level + run + (one ? GOLD.first : 0) + part, t); } for (const h of help) h.assists++; for (const h of by) this.giveGold(h, part, t, true);
      for (const h of killer ? [killer, ...help] : help) {
        const w = h.does; if (w.has('crown')) { h.cds.forEach((c, i) => { h.cds[i] = Math.max(0, c - DO.crown.back); }); this.did('crown', h, t, DO.crown.back); }
        if (w.has('chain') && h.links < DO.chain.most) { h.links++; this.recalc(h); this.did('link', h, t, h.links); } if (w.has('owl')) { this.giveGold(h, DO.owl.gold, t, true); this.did('owl', h, t, DO.owl.gold); }
      }
      if (t.links) { const n = t.links - (t.links >> 1); t.links -= n; this.recalc(t); this.did('broke', t, killer, n); if (killer) this.giveGold(killer, n * DO.chain.pay, t); }
      t.lost = Math.min(t.gold, own * GOLD.lose); t.gold -= t.lost; t.worth -= t.lost; for (const h of sh) this.giveXp(h, (SHARE.base + SHARE.part * xpAll(t) + taught * t.level) / sh.length, t);
      t.streak = 0; t.hurtBy.clear(); Object.assign(t, { invis: 0, quiet: 0, haze: 0, hush: 0, bare: false, shield: 0, stun: 0, root: 0, rageT: 0, blessT: 0, fever: 0, feverT: 0 }); this.ev('hero_death', t.x, t.y, t.id, killer ? killer.id : -1, foe, src ? src.id : -1, one, t.lost | 0);
    } else if (t.isBuilding) {
      this.ev('fall', t.x, t.y, t.kind, t.team, t.lane, t.goldB, t.tier, t.arm); if (t.kind === K.RAX) { this.raxDown[t.team][t.lane] |= t.arm; if (this.raxDown[t.team].every(v => v === 3)) this.ev('bare', t.team); } if (t.kind === K.CORE) { this.winner = foe; this.ev('win', foe); }
      for (const h of this.heroes) if (h.team === foe) this.giveGold(h, t.goldB + (h === src ? t.lastB : 0), t); this.unblock(t); this.refreshInvuln();
    } else {
      const deny = !!src && src.team === t.team, own = !deny && src && src.kind === K.HERO ? src : null, sh = this.around(t, foe, own); if (own) { own.cs++; this.giveGold(own, t.goldB, t); } if (deny && src.kind === K.HERO) this.ev('deny', t.x, t.y);
      if (!deny && !t.pet && t.kind !== K.BOSS) { const by = sh.filter(h => h !== own); for (const h of by) this.giveGold(h, t.goldB * GOLD.near / by.length, t, true); }
      for (const h of sh) this.giveXp(h, t.xpB * (deny ? .5 : 1) / sh.length, t);
      if (t.kind === K.BOSS) { this.boss = null; this.bossT = CLOCK.again; this.den = (this.den + 1) % this.dens.length; const w = this.heir(src, t, foe); if (w) w.twiceT = 300; for (const h of this.heroes) if (h.team === foe) { this.giveGold(h, WILD[t.kind].all[0], t); h.blessT = 120; this.giveXp(h, WILD[t.kind].all[1], t); } this.ev('boss', t.x, t.y, foe, w ? w.id : -1); }
      else if (t.camp >= 0) { const c = this.camps[t.camp]; c.live = Math.max(0, c.live - 1); c.packs[t.pack] = Math.max(0, c.packs[t.pack] - 1); }
      this.ev('die', t.x, t.y, t.kind, t.team, t.model, t.id);
    }
  }
  /** who gets the second life from Old Fenmaw: the player if he stands close by, or else whoever struck last, or else the nearest of that side */
  heir(src, t, foe) { const near = this.heroes.filter(h => h.alive && h.team === foe && dist(h, t) < 13).sort((a, b) => dist(a, t) - dist(b, t)); return near.find(h => h.player) || (src && src.kind === K.HERO && src.alive ? src : near[0]); }
  unblock(b) { const { N, H } = F; for (let z = b.y + H - 4 | 0; z < b.y + H + 5; z++) for (let x = b.x + H - 4 | 0; x < b.x + H + 5; x++) if (x > 2 && z > 2 && x < N - 3 && z < N - 3 && Math.hypot(x - H + .5 - b.x, z - H + .5 - b.y) < Math.max(b.radius + .6, b.kind === K.RAX ? SIZES.blocked.rax + .01 : 0)) this.blocked[z * N + x] = 0; }
  /** peril: for each side the squares that a standing tower or the fountain of the other side reaches. Bots walk round them */
  shun() { const { N, H } = F; this.peril = [new Uint8Array(N * N), new Uint8Array(N * N)]; for (const b of this.builds) if (b.alive && (b.kind === K.TOWER || b.kind === K.FOUNTAIN)) { const g = this.peril[1 - b.team], r = b.rng + 3, X = b.x + H, Y = b.y + H; for (let y = Math.max(0, Y - r | 0); y < Math.min(N, Y + r + 1); y++) for (let x = Math.max(0, X - r | 0); x < Math.min(N, X + r + 1); x++) if (hyp(x + .5 - X, y + .5 - Y) < r) g[y * N + x] = 1; } }
  /** Which buildings can be hurt: a tower once the one before it in its lane is gone, barracks once all towers of their lane are, the towers at the heart once both barracks of any lane are, and the heart itself last of all */
  refreshInvuln() {
    this.shun();
    for (let t = 0; t < 2; t++) { const B = this.builds.filter(b => b.team === t && b.alive), up = (k, l, deep = 9) => B.some(b => b.kind === k && b.lane === l && b.tier < deep), open = [0, 1, 2].some(l => !up(K.RAX, l)), guard = up(K.TOWER, -1);          // guard: one of the two at the heart
      for (const b of B) { if (b.kind === K.TOWER) b.invuln = b.lane < 0 ? !open : up(K.TOWER, b.lane, b.tier); else if (b.kind === K.RAX) b.invuln = up(K.TOWER, b.lane); else if (b.kind === K.CORE) b.invuln = guard || !open; } }
  }
  // ---------------------------------------------------------------- the tick
  step() {
    this.tick++; if (this.winner < 0) this.time += DT;
    for (const u of this.units) { u.px = u.x; u.py = u.y; u.pface = u.face; u.pphase = u.phase; u.phigh = u.high; } this.gather();
    /* taken out one by one: what fails is not asked again in the next step */ while (this.cmds.length) this.command(this.cmds.shift());
    if (this.winner < 0) { this.spawns(); if (this.planT <= 0) { Bots.strategy(this); this.planT = 2.5; } this.planT -= DT; }
    if (this.tall && this.tick % 5) for (let i = 0, V = this.views; i < 2 && V.next < V.list.length; V.next++) if (!V[V.list[V.next]]) { this.look(V.list[V.next]); i++; } if (this.tick % 5 === 0) this.vision(); if (this.tick % 2 === 0) { this.fogStep(); if (this.tall) this.eyes(); } for (const u of this.heroes) if (u.storm) Ab.blow(this, u);
    for (const u of this.heroes) if (u.fp && u.alive) this.aside(u);
    for (let j = 0, n = this.units.length; j < n; j++) { const u = this.units[this.tick & 1 ? n - 1 - j : j]; if (u.alive) this.unit(u); else if (u.kind === K.HERO) this.deadHero(u); }
    this.projectiles(); this.zoneTick(); this.hunt(); this.hops(); this.due(); if (this.units.some(u => !u.alive && u.kind !== K.HERO && !u.isBuilding)) this.units = this.units.filter(u => u.alive || u.kind === K.HERO || u.isBuilding);
    for (const c of this.corpses) { if (c.deadT > 0) { c.px = c.x; c.py = c.y; c.pface = c.face; } /* he has gone his last step and lies still from now on: the beginning of a step sees to the living alone */ c.deadT += DT; if (c.flash > 0) c.flash = Math.max(0, c.flash - DT * 6); /* the last blow lights up once */ if (c.high || c.phigh) Ab.sink(this, c); } this.corpses = this.corpses.filter(c => c.deadT <= (c.isBuilding ? 2.2 : .9));
  }
  deadHero(u) { u.deadT += DT; if (u.flash > 0) u.flash = Math.max(0, u.flash - DT * 6); if (u.high) Ab.sink(this, u); if (this.winner < 0) u.respawn -= DT; if (u.bot && this.tick % 20 === 0) Bots.shop(this, u); if (u.respawn <= 0 && this.winner < 0) { const p = u.rise || this.spawnPos(u.team, u.slot), up = !!u.rise; u.rise = null; if (!up) u.face = u.pface = Math.atan2(-p.x, -p.y); Object.assign(u, { alive: true, x: p.x, y: p.y, px: p.x, py: p.y, hp: u.maxhp, mp: u.maxmp, retreat: false, path: null, act: -1, slowT: 0, high: 0, phigh: 0 }); this.ev('respawn', u.x, u.y, u.id, up); } }
  spawns() {
    this.waveT -= DT; if (this.waveT <= 0) { this.waveT += CLOCK.wave; this.wave++; for (let t = 0; t < 2; t++) for (let l = 0; l < 3; l++) { for (let i = 0; i < 3; i++) this.creep(K.MELEE, t, l, this.rr(-1.4, 1.4), this.rr(-1.4, 1.4)); this.creep(K.RANGED, t, l, this.rr(-1, 1), this.rr(-1, 1)); if (this.wave % CLOCK.siege === 0) this.creep(K.SIEGE, t, l, 0, 0); } this.ev('wave', this.wave); }
    if (this.tick % 20) return; if (this.time > START) for (const h of this.heroes) this.giveXp(h, SHARE.drip); for (const h of this.heroes) h.gold += h.team === 0 ? GOLD.drip : GOLD.drip + [-.5, 0, .7][this.diff];
    this.camps.forEach((c, i) => this.wild(c, i));
    if (!this.boss) { this.bossT--; if (this.bossT <= 0) { const d = this.dens[this.den], b = this.boss = this.neutral(K.BOSS, d.x, d.y, -2); b.face = b.pface = Math.atan2(-d.x, -d.y); this.ev('boss_up', d.x, d.y); } }
    this.runeT--; if (this.runeT <= 0) this.strew();
  }
  /** New runes: gold when the battle begins and then every fourth minute, the river's every second one. The first two times there is a renewal on both places of the river, later one rune by chance on one of them */
  strew() {
    const n = this.runeN++, gold = n % 2 === 0, river = n > 0, R = this.runes.filter(r => !r.gold), w = this.rnd() * R.length | 0, k = this.rnd() * 3 | 0; this.runeT = 120 - Math.round(this.time - START) % 120;
    if (gold) for (const r of this.runes) if (r.gold) { r.kind = 3; r.v = 40 + 3 * n; } if (river) R.forEach((r, i) => { r.kind = n < 3 ? 2 : i === w ? k : -1; }); this.ev('runes', n, +gold, +river);
  }
  unit(u) {
    u.cd = u.cd > 0 ? Math.round((u.cd - DT) * 1e6) / 1e6 : 0; /* below zero for the one tick in which it runs out: that much comes off the next wait, or small gains of speed would be lost to whole ticks */ u.stun = Math.max(0, u.stun - DT); u.root = Math.max(0, u.root - DT); u.slowT = Math.max(0, u.slowT - DT); if (u.frostT > 0) u.frostT = Math.max(0, u.frostT - DT);
    if (u.flash > 0) { u.flash -= DT * 6; if (u.flash <= 0) u.flash = -2.4; } else u.flash = Math.min(0, u.flash + DT * 6);
    if (u.act >= 0) { u.act += DT; if (u.act > u.actLen) u.act = -1; } u.vx = u.vy = 0;
    if (u.isBuilding) { if (u.kind === K.TOWER || u.kind === K.FOUNTAIN) this.tower(u); if (u.kind === K.CORE && this.time - u.lastHurt > 8) u.hp = Math.min(u.maxhp, u.hp + 6 * DT); return; }
    if (u.echo || u.pet) { u.life -= DT; if (u.life <= 0 || u.echo && !u.echo.alive) { this.fade(u); return; } }
    u.hp = Math.min(u.maxhp, u.hp + u.hpr * DT);
    if (u.dots) { for (const d of u.dots) { d.t -= DT; d.next -= DT; if (d.next <= 0) { d.next += 1; this.damage(d.src, u, d.dmg, 1, false, d.by); this.by = d.src; if (d.fx) this.fx(d.fx, u.x, u.y, 1, u.id); else if (!d.by) this.fx('sting', u.x, u.y, 1, u.id, +(d.t < .5 || !u.alive)); this.by = null; if (!u.alive) return; } } if (u.dots && u.dots.some(d => d.t <= 0)) { u.dots = u.dots.filter(d => d.t > 0); if (!u.dots.length) u.dots = null; } }
    if (u.kind === K.HERO) this.heroTick(u); if (u.beam && !u.canAct()) this.unbeam(u);
    if (u.aloft > 0) Ab.whirl(this, u);
    else if (u.knockT > 0) { u.knockT -= DT; const nx = u.x + u.dvx * DT, ny = u.y + u.dvy * DT; if (!this.solid(nx, ny)) { u.x = nx; u.y = ny; } u.path = null; }
    else if (u.dashT > 0) this.dash(u);
    else if (u.canAct()) {
      if (u.beam) this.sweep(u);
      else if (u.castt >= 0) { Ab.lastSeen(u); u.castt -= DT; if (u.castt < 0) { Ab.fire(this, u, u.cslot, u.cx, u.cy, u.ct); if (u.order === O.CAST) u.order = O.IDLE; u.cslot = -1; } }
      else if (u.wind >= 0) this.windup(u);
      else if (u.kind === K.HERO) {
        if (u.next.length && u.order !== O.CAST) Ab.begin(u, u.next.shift()); if (u.bot && this.winner < 0) { u.bthink -= DT; if (u.bthink <= 0) { u.bthink = .22; Bots.think(this, u); } }
        if (u.chan > 0 && u.order !== O.CHANNEL) this.stay(u); this.orders(u);          // whatever else he turned to, the way home is off
      }
      else if (u.team === 2) this.neutralAi(u); else if (u.echo) this.echoAi(u); else if (u.pet) this.petAi(u); else this.creepAi(u);
    } else u.wind = -1;
    const sp = hyp(u.vx, u.vy), mv = Math.min(1, sp / Math.max(u.ms, .1)), d = DT * 6; u.amp += clamp(mv - u.amp, -d, d); u.phase += sp * DT * (u.kind === K.BOSS ? 1 : 2.1);
  }
  heroTick(u) {
    for (let i = 0; i < 4; i++) u.cds[i] = Math.max(0, u.cds[i] - DT); u.mp = Math.min(u.maxmp, u.mp + u.mpr * DT); u.shieldT -= DT; if (u.shieldT <= 0) u.shield = 0;
    for (const k of ['invis', 'haze', 'hush', 'hasteT', 'asT', 'rageT', 'blessT', 'feverT']) if (u[k] > 0) u[k] = Math.max(0, u[k] - DT); if (u.feverT <= 0) u.fever = 0; if (u.hero === 4) Ab.cloak(this, u); else u.bare = u.invis > 0 && this.watched(u); if (u.twiceT > 0) { u.twiceT -= DT; if (u.twiceT <= 0) { u.twiceT = 0; this.ev('twice_end', u.id); } }
    if (u.does.size) {
      const w = u.does; if (u.sparks && this.time > u.sparkT) u.sparks = 0; if (w.has('heart')) { const on = u.hp < u.maxhp - 1 && this.time >= u.mendAt && this.time - u.lastHurt > DO.heart.calm; if (on && !u.mends) this.did('heart', u); if (on) u.hp = Math.min(u.maxhp, u.hp + u.maxhp * DO.heart.part * DT); u.mends = on; }
      if (w.has('banner') && this.tick % 10 === 0) for (const e of this.near(u.x, u.y, DO.banner.r)) if (e.team === u.team && !e.isBuilding) { e.banT = this.time + .55; if (e !== u && (e.wind >= 0 || this.time - e.foughtAt < 1)) u.foughtAt = this.time; }
    }
    if (u.graceT > 0) { u.graceT -= DT; if (u.graceT <= 0) { u.graceT = 0; this.heal(u, u.graceV); this.ev('heal', u.x, u.y, u.graceV | 0); this.fx('graceend', u.x, u.y, 1.6); } }
    if (u.regenT > 0) { u.regenT -= DT; u.hp = Math.min(u.maxhp, u.hp + u.maxhp * .05 * DT); u.mp = Math.min(u.maxmp, u.mp + u.maxmp * .05 * DT); }
    u.bath = dist(u, HOME[u.team]) < SPRING + .5; if (u.bath) { u.hp = Math.min(u.maxhp, u.hp + u.maxhp * .14 * DT); u.mp = Math.min(u.maxmp, u.mp + u.maxmp * .16 * DT); }
    for (const r of this.runes) if (r.kind >= 0 && dist(u, r) < 1.8) { if (r.kind === 0) { u.hasteT = 14; u.haste = .55; } else if (r.kind === 1) u.rageT = 16; else if (r.kind === 2) u.regenT = 14; this.ev('rune', u.x, u.y, r.kind, u.player, u.id, r.v); if (r.kind === 3) for (const h of this.heroes) if (h.team === u.team) this.giveGold(h, r.v, u); r.kind = -1; }
  }
  dash(u) {
    this.by = u; u.dashT -= DT; const nx = u.x + u.dvx * DT, ny = u.y + u.dvy * DT; if (this.solid(nx, ny) || this.solid((u.x + nx) / 2, (u.y + ny) / 2)) u.dashT = 0; else { u.x = nx; u.y = ny; } u.vx = u.dvx * .4; u.vy = u.dvy * .4;
    if (u.dashDmg > 0) for (const e of this.near(u.x, u.y, SAME.dash.r)) if (e.team !== u.team && !e.isBuilding && !u.dashHit.has(e.id)) { u.dashHit.add(e.id); if (this.spared(u, e)) continue; this.damage(u, e, u.dashDmg, 1); if (u.dashStun > 0) this.stunUnit(e, u.dashStun); this.fx(u.dashFx, e.x, e.y, 1.6); }
    if (u.wave > 0) Ab.wash(this, u); if (u.dashT <= 0) { u.dashDmg = 0; if (u.leap) Ab.land(this, u); } this.by = null;          // an order given on the way still stands
  }
  /** A beam that pours from a hand. It turns after the spot it is held on (b.x, b.y), quickly for a person, heavily for a bot, who holds it on whichever hero is nearest to its line. Every .2 s it burns all it lies on */
  sweep(u) {
    const b = u.beam; b.pa = b.a; b.t -= DT; b.next -= DT; if (u.bot) { let t = null, bd = 1e9; for (const h of this.heroes) { if (h.team === u.team || !h.alive || !this.canHit(u, h) || dist(h, u) > b.len + 1) continue; const q = Math.abs(angDiff(b.a, Math.atan2(h.y - u.y, h.x - u.x))) + dist(h, u) * .03; if (q < bd) { bd = q; t = h; } } if (t) { b.x = t.x; b.y = t.y; } }
    const m = (u.bot ? 1.1 : 4.5) * DT; if (Math.hypot(b.x - u.x, b.y - u.y) > .3) b.a += clamp(angDiff(b.a, Math.atan2(b.y - u.y, b.x - u.x)), -m, m); if (!u.fp) u.face = PI / 2 - b.a; const c = Math.cos(b.a), s = Math.sin(b.a);
    if (b.next <= 1e-6) { b.next += SAME.flare.every; for (const e of this.near(u.x + c * b.len / 2, u.y + s * b.len / 2, b.len / 2 + 1)) { const x = e.x - u.x, y = e.y - u.y, k = x * c + y * s; if (e.team === u.team || e.isBuilding || k < 0 || k > b.len + e.radius || Math.abs(y * c - x * s) > b.r + e.radius * .6 || this.spared(u, e, b)) continue; this.damage(u, e, b.v, 1); this.fx('sunhit', e.x, e.y, 1); } } if (b.t <= 1e-6) this.unbeam(u);
  }
  unbeam(u) { u.beam = null; this.ev('beamend', u.id); }
  /** An echo shoots at whatever she shoots at, or else at the nearest enemy, and otherwise walks at her side */
  echoAi(u) {
    const o = u.echo; u.think -= DT; if (u.think <= 0) { u.think = .25; const w = o.fp && this.tick - o.fpAt < 10 ? o.fpT : o.target; u.target = w && w.team !== u.team && this.canHit(u, w) && dist(w, u) < u.rng + 5 ? w : this.acquire(u, u.rng + 1); }
    if (u.target && this.canHit(u, u.target) && dist(u, o) < 14) { this.attack(u, u.target); return; } const a = PI / 2 - o.face - u.side * 2, x = o.x + Math.cos(a) * 2, y = o.y + Math.sin(a) * 2; if (Math.hypot(u.x - x, u.y - y) > .8) this.walkTo(u, x, y, .5);
  }
  /** A tree goes for whatever he goes for, or else for whoever comes close, and otherwise walks at his side. Once he is far away or has fallen it marches down the nearest lane like any creep, until he comes near again */
  petAi(u) {
    const o = u.pet, d = o.alive ? dist(u, o) : 1e9, by = d < (u.lane < 0 ? Ab.GROVE.stray : Ab.GROVE.stray * .6); if (by) u.lane = -1; else if (u.lane < 0) { let bd = 1e9; for (let l = 0; l < 3; l++) { const q = dist(u, this.lanePos(l, u.team, this.laneProg(l, u.team, u.x, u.y))); if (q < bd) { bd = q; u.lane = l; } } u.think = 0; }
    u.think -= DT; if (u.think <= 0) {
      u.think = .25; const w = by ? o.fp && this.tick - o.fpAt < 10 && o.fpT || o.target : null, ok = e => this.canHit(u, e) && e.team !== u.team && (!by || dist(e, o) < 13); u.target = w && ok(w) && dist(w, u) < 12 ? w : ok(u.target) && u.target.team !== 2 && dist(u, u.target) < 8 && this.inRange(u, u.target) ? u.target : this.acquire(u, 7); if (u.target && !ok(u.target)) u.target = null; u.ms = by && !u.target ? Math.max(5.6, o.speed() + 1.3) : by ? 5.6 : 5; if (!by) u.prog = this.laneProg(u.lane, u.team, u.x, u.y);
    }
    if (u.target && this.canHit(u, u.target)) { this.attack(u, u.target); return; } if (!by) { const L = this.laneLen[u.lane].at(-1), p = this.lanePos(u.lane, u.team, Math.min(L, u.prog + 4)); if (dist(u, p) > 7) this.walkTo(u, p.x, p.y, .5); else this.moveDir(u, p.x, p.y, .5); u.prog = Math.min(L, Math.max(u.prog, this.laneProg(u.lane, u.team, u.x, u.y))); return; }
    const a = PI / 2 - o.face - BESIDE[u.side], x = o.x + Math.cos(a) * 2.6, y = o.y + Math.sin(a) * 2.6; if (Math.hypot(u.x - x, u.y - y) > .9) this.walkTo(u, x, y, .5);
  }
  /** The thorns of a ring stand between whoever is inside and whoever is outside, for the other side only: nobody walks through them. Blinks, leaps and shoves go over them. P: a spot u is about to stand on, and where the thorns leave them instead */
  fence(u, P) {
    for (const z of this.zones) {
      if (!z.held || z.dead || z.src.team === u.team || u.kind === K.BOSS || u.idolBy === z) continue; const dx = P.x - z.x, dy = P.y - z.y, d = Math.hypot(dx, dy) || .01, inside = z.held.has(u.id); if (inside ? d <= z.r - .4 : d >= z.r + .5) continue; const k = (inside ? z.r - .4 : z.r + .5) / d, x = z.x + dx * k, y = z.y + dy * k; if (!this.solid(x, y)) { P.x = x; P.y = y; }
    } return P;
  }
  /** Once a tick for every ring: whoever was carried over the thorns belongs on the other side from now on, everybody else is held. Nobody can walk so far in one tick that it looks like a blink */
  thorns(z) { for (const e of this.near(z.x, z.y, z.r + 1)) { if (e.team === z.src.team || e.isBuilding || e.kind === K.BOSS || e.idolBy === z) continue; const d = dist(e, z), fly = e.dashT > 0 || e.knockT > 0 || e.aloft > 0, was = z.held.has(e.id), now = fly ? d <= z.r : was ? d < z.r + .4 : d < z.r - .3; if (now && !was) z.held.add(e.id); else if (was && !now) z.held.delete(e.id); if (!fly) this.fence(e, e); } for (const id of z.held) { const e = this.byId(id); if (!e || !e.alive || dist(e, z) > z.r + .4) z.held.delete(id); } }
  /** breaks off a recall, or the way through the roots */
  stay(u, why = 0) { if (u.to) this.ways = this.ways.filter(w => w.who !== u.id); u.chan = 0; u.chanTo = u.to = null; if (u.order === O.CHANNEL) u.order = O.IDLE; this.ev('recall_stop', u.id, why); }
  stunUnit(e, t) { if (e.isBuilding || e.wave > 0) return; if (e.kind === K.BOSS) t *= .4; e.stun = Math.max(e.stun, t); e.wind = -1; e.castt = -1; e.roar = 0; if (e.slam > 0) e.slam = e.slamT = 0; if (e.chan > 0) this.stay(e, 1); }          // stunned under the ring, he strikes nobody and has to lift his fists anew
  slowUnit(e, p, t) { if (e.isBuilding || e.wave > 0) return; if (e.slowT <= 0 || p >= e.slowP) e.slowP = p; e.slowT = Math.max(e.slowT, t); }
  // ---------------------------------------------------------------- movement and attacks
  turn(u, a) { const d = angDiff(u.face, PI / 2 - a), m = DT * 13; u.face += clamp(d, -m, m); }
  moveDir(u, tx, ty, stop = .12) {
    const dx = tx - u.x, dy = ty - u.y, L = hyp(dx, dy); if (L <= stop) return true; const a = Math.atan2(dy, dx); if (u.root > 0) { this.turn(u, a); return false; }
    const sp = u.speed(), ux = dx / L, uy = dy / L; let px = 0, py = 0;
    for (let o = this.cellOf(u); o; o = o.mate) { if (o === u || !o.alive || o.isBuilding || o.pet === u) continue; const vx = u.x - o.x, vy = u.y - o.y, m = u.radius + o.radius, q = hyp(vx, vy); if (q < m && q > .001) { const s = -uy * vx + ux * vy >= 0 ? .55 : -.55, k = o.vx === 0 && o.vy === 0 ? 1 : .2, f = (m - q) / m * 1.3 / q; px += vx * f - uy * s * k; py += vy * f + ux * s * k; } }
    let vx = ux + px, vy = uy + py; const vl = hyp(vx, vy); if (vl > 1) { vx /= vl; vy /= vl; } vx *= sp * DT; vy *= sp * DT; if (hyp(vx, vy) > L) { vx = dx; vy = dy; } let nx = u.x + vx, ny = u.y + vy;
    if (this.solid(nx, ny) && !this.solid(u.x, u.y)) { if (!this.solid(nx, u.y)) ny = u.y; else if (!this.solid(u.x, ny)) nx = u.x; else { nx = u.x; ny = u.y; } }
    u.vx = (nx - u.x) / DT; u.vy = (ny - u.y) / DT; u.x = nx; u.y = ny; this.turn(u, a); return hyp(nx - tx, ny - ty) <= stop;
  }
  walkTo(u, x, y, stop = .3) {
    u.repath -= DT; const e = u.path && u.path.at(-1), b = u.bot && e && e.gx !== undefined; if (!e || u.repath <= 0 && hyp((b ? e.gx : e.x) - x, (b ? e.gy : e.y) - y) > 1 || u.repath <= -1.5) { const P = this.findPath(u.x, u.y, x, y, u.bot ? this.peril[u.team] : null); if (!b || !this.onward(u, P)) { u.path = P; u.pathI = 0; } if (u.bot) { const q = u.path.at(-1); q.gx = x; q.gy = y; } u.repath = .35; }
    const P = u.path; while (u.pathI < P.length - 1) { const d = dist(u, P[u.pathI]), q = P[u.pathI + 1]; if (d > .15 && (d > .7 || !this.clearLine(u.x, u.y, q.x, q.y))) break; u.pathI++; } const last = u.pathI >= P.length - 1, q = P[Math.min(u.pathI, P.length - 1)], ok = this.moveDir(u, q.x, q.y, last ? stop : .1); if (ok && last) { u.path = null; return true; } return false;
  }
  /** a bot on its way whose new way P begins the other way round goes on as before, unless P is a good deal shorter: between two ways of about the same length nobody turns round again and again */
  onward(u, P) { const O = u.path, i = u.pathI, a = O.at(-1), b = P.at(-1), q = O[i], p = P[0], g = this.peril[u.team]; return P.length > 1 && i < O.length && hyp(a.x - b.x, a.y - b.y) < 1.5 && (q.x - u.x) * (p.x - u.x) + (q.y - u.y) * (p.y - u.y) < 0 && this.clearLine(u.x, u.y, q.x, q.y) && this.toll(g, u.x, u.y, O.slice(i)) < 1.25 * this.toll(g, u.x, u.y, P); }
  /** near enough for an attack. Whoever reaches further than a tower still has to come as near as it can answer, see beyond() */
  inRange(u, t, e = 0) { return dist(u, t) <= u.rng + t.radius + e && !(u.kind === K.HERO && this.beyond(u, t)); }
  canHit(u, t) { return !!t && t.alive && !t.invuln && t.wave <= 0 && (u.kind === K.FOUNTAIN || (u.team < 2 ? this.seen(t, u.team) : t.invis <= 0)); }
  attack(u, t, chase = true) {
    if (this.inRange(u, t)) { this.turn(u, Math.atan2(t.y - u.y, t.x - u.x)); if (u.cd <= 0) { const at = u.attackTime(); u.target = t; u.wind = (HEFT[u.kind] || SWING) * Math.min(1, at); u.an++; u.act = 0; u.actLen = clamp(at * .85, .3, .75); u.cd = at + Math.min(0, u.cd); if (!u.ps) this.ev('swing', u.x, u.y, u.kind, u.pet ? 60 : u.hero, u.player, u.id, u.wind); } }
    else if (chase) { if (u.kind === K.HERO || u.echo || u.pet || u.team === 2) this.walkTo(u, t.x, t.y); else this.moveDir(u, t.x, t.y); }
  }
  windup(u) {
    u.wind -= DT; let t = u.target; if (!t || !t.alive) { if (u.fp && (!u.ps || u.fpP)) { u.free = true; t = u.target = null; } else { u.wind = -1; return; } } if (!u.fp) this.turn(u, Math.atan2(t.y - u.y, t.x - u.x)); if (u.wind >= 0) return; u.wind = -1;
    if (u.fp && !u.ps) { if (!t || !this.canHit(u, t) || !this.inRange(u, t, 1.5)) t = this.meant(u) || Ab.brush(this, u); u.target = t; u.free = !t; if (!t) { if (!(u.invis > 0) && this.cleave(u, null, u.dmg * (u.rageT > 0 ? 2 : 1) * SWATH.part)) { u.free = false; Ab.uncover(u); } return; } }          // a blade strikes whoever is there when it comes down. Out of a cloak a swing at nobody grazes nobody, or it would open by itself beside every soldier
    let d = u.dmg * this.rr(.93, 1.07), crit = false; const round = u.kind === K.HERO && !u.ps ? d * (u.rageT > 0 ? 2 : 1) * SWATH.part : 0;
    if (u.kind === K.HERO) { if (u.rageT > 0) d *= 2; Ab.uncover(u); if (u.hero === 4) d *= Ab.stab(this, u, t); d += u.nextBonus; u.nextBonus = 0; if (u.crit > 0 && this.rnd() < u.crit) { d *= CRIT; crit = true; } }
    if (u.ps > 0 && u.fp && u.fpO) { this.hurl(u, t, d, crit); return; }
    if (u.ps > 0) {
      const a = u.fp ? Math.atan2(t.y - u.y, t.x - u.x) : PI / 2 - u.face, x = u.x + Math.cos(a) * .9, y = u.y + Math.sin(a) * .9, h = this.hAt(u.x, u.y) + (SHOT[u.kind] || 1.7);
      const vis = u.kind === K.HERO ? look(u.hero) : u.echo ? look(u.echo.hero) : u.kind === K.RANGED ? 10 + u.team : u.kind === K.SIEGE ? 12 + u.team : 14 + u.team; this.projs.push({ x, y, px: x, py: y, h, ph: h, tgt: t, src: u, team: u.team, speed: u.ps, dmg: d, crit, attack: true, vis, dead: false }); if (!Ab.charge(this, u, u.x, u.y)) this.ev('shot', u.x, u.y, u.kind, u.hero);
    } else { this.strike(u, t, d, crit); if (round) this.cleave(u, t, round); }
  }
  /** A hero's blade does not stop at the one it was meant for: everybody else who stands in its way round feels d, a part of the plain blow (SWATH). Nothing of what belongs to that one alone goes with it, no critical strike, no stab from behind and no stolen health. Walls feel nothing, and no beasts wake that were left alone.
      t: who was struck, or null if it went through the air, then it goes round where the hand points. Gives how many felt it. dark: without a number (damage), for soldiers and for whoever is out of sight */
  cleave(u, t, d) {
    const P = u.fp && this.tick - u.fpAt <= 1 && u.fpP, x = t ? t.x - u.x : P ? P[0] - u.x : Math.sin(u.face), y = t ? t.y - u.y : P ? P[1] - u.y : Math.cos(u.face), l = Math.hypot(x, y) || 1, far = edge(u) + SWATH.deep, all = [];
    for (const e of this.near(u.x, u.y, far)) {
      if (e === t || e.team === u.team || e.team === 2 && !(t && t.team === 2) || e.isBuilding || e.invuln || e.wave > 0) continue; const X = e.x - u.x, Y = e.y - u.y, L = Math.hypot(X, Y);
      if (Math.acos(clamp((X * x + Y * y) / (L * l || 1), -1, 1)) - Math.atan2(e.radius, Math.max(L, .5)) <= SWATH.arc) all.push(e);
    }
    this.ev('cleave', u.id, u.x, u.y, x / l, y / l, far, u.player, t ? t.id : -1, all.map(e => e.id)); for (const e of all) { this.dark = e.kind !== K.HERO || !this.seen(e, u.team); this.damage(u, e, d, 0); this.dark = false; this.ev('graze', e.x, e.y, u.hero, u.player, e.kind, e.player, e.id, u.id, e.team, e.kind === K.HERO ? e.hero : -1); } return all.length;
  }
  /** From the real hand (or the point level with the hero on the line somebody looks down) towards the real aim. With a target it bends the last little way, without one it flies dead straight. Either way it knows where it is going and how far it still carries */
  hurl(u, t, d, crit) {
    const o = u.fpO, P = u.fpP, far = Math.hypot(o[0] - u.x, o[1] - u.y), k = far > 2.4 ? 2.4 / far : 1, x = u.x + (o[0] - u.x) * k, y = u.y + (o[1] - u.y) * k, g = this.hAt(u.x, u.y), h = clamp(o[2], g + .3, g + 5), q = { x, y, px: x, py: y, h, ph: h, tgt: t, src: u, team: u.team, speed: u.ps, dmg: d, crit, attack: true, own: true, vis: look(u.hero), free: !t, from: { x: u.x, y: u.y, radius: u.radius }, edge: edge(u), tx: t ? t.x : 0, ty: t ? t.y : 0, left: 0, dead: false };
    if (t) q.up = clamp(P[2] - this.hAt(t.x, t.y), .3, tall(t) / U * .94);          // how high on them you pointed: there it goes
    let dx = (t ? t.x : P[0]) - x, dy = (t ? t.y : P[1]) - y, L = Math.hypot(dx, dy); if (L < .05) { L = .05; dx = Math.sin(u.face) * L; dy = Math.cos(u.face) * L; } q.dx = dx / L; q.dy = dy / L; q.dh = clamp(((t ? this.hAt(t.x, t.y) + q.up + t.high : P[2]) - h) / L, -20, 20); q.left = flight(x - u.x, y - u.y, q.dx, q.dy, carry(u)) * Math.min(1.3, Math.hypot(1, q.dh)); this.projs.push(q); if (!Ab.charge(this, u, x, y)) this.ev('shot', x, y, u.kind, u.hero, u.player);
  }
  /** is a throw under the ground f paces further on? */
  low(p, f) { return p.h + p.dh * f <= this.hAt(p.x + p.dx * f, p.y + p.dy * f); }
  /** is this further away than the tower can answer? Then a throw does nothing to it either. u: who throws, and from where */
  beyond(u, t) { return t.kind === K.TOWER && dist(u, t) > t.rng + u.radius; }
  /** One step of a straight throw: the first body, wall, tree or patch of ground it meets. Bodies outside the circle it passes by. The last step reaches out a little further, for big ones only just touch the circle and their middle is further off (L) */
  fly(p) {
    const l = Math.sqrt(1 + p.dh * p.dh), s = Math.min(p.left, p.speed * DT) / l, L = p.left <= p.speed * DT ? s + 2 : s; let best = null, bf = Infinity, gf = Infinity;          // l: how much longer the way through the air is than the way over the ground
    for (const e of this.near(p.x + p.dx * L / 2, p.y + p.dy * L / 2, L / 2 + 3.4)) { if (e.team === p.team || !e.alive || e.kind === K.FOUNTAIN || e.wave > 0 || dist(p.from, e) - e.radius > p.edge) continue; const R = meets(e), c = pass(p.x - e.x, p.h - this.hAt(e.x, e.y) - e.high, p.y - e.y, p.dx / l, p.dh / l, p.dy / l, tall(e) / U, e.isBuilding && R), f = Math.max(0, (c.k - R * .7) / l); if (c.gap <= R && f <= L && f < bf) { bf = f; best = e; } }
    for (let i = 1; i < 5; i++) if (this.low(p, L * i / 4)) { let a = L * (i - 1) / 4; gf = L * i / 4; for (let j = 0; j < 5; j++) { const m = (a + gf) / 2; if (this.low(p, m)) gf = m; else a = m; } break; }
    gf = Math.min(gf, this.trunkOn(p.x, p.y, p.dx, p.dy, L)); const f = best && bf <= gf ? bf : Math.min(s, gf); p.x += p.dx * f; p.y += p.dy * f; p.h += p.dh * f; p.left -= s * l;
    if (best && bf <= gf) { p.dead = true; if (best.invuln || this.beyond(p.from, best)) this.ev('clink', p.x, p.y, p.h, !best.invuln); else this.strike(p.src, best, p.dmg, p.crit, p.elem, p); } else if (gf <= s) { p.dead = true; this.ev('stick', p.x, p.y, p.h, p.src.hero, p.dx, p.dy, p.dh); if (p.elem >= 0) this.events.at(-1).push(p.elem); } else if (p.left <= 1e-6) p.dead = true;
  }
  /** Where a blow meets the wall of a building, and how high above the ground: in the middle of the stone nobody would see the sparks. a: whoever struck, or what they threw */
  met(t, a) { const dx = a.x - t.x, dy = a.y - t.y, k = shell(t) / (Math.hypot(dx, dy) || 1); return [t.x + dx * k, t.y + dy * k, clamp(a.h === undefined ? 1.7 : a.h - this.hAt(t.x, t.y), .3, tall(t) / U)]; }
  /** For the eyes only: a hero (or the likeness of one) has struck t. The place and the height, -99 for a blade, and which way the blow came. By now t may be gone from the list of the living, so it says what they were */
  told(u, t, crit, p) {
    const h = u.kind === K.HERO ? u.hero : u.echo ? u.echo.hero : -1; if (h < 0) return; const fly = p !== u, m = t.isBuilding ? this.met(t, p) : null; let x = p.dx, y = p.dy, z = p.dh || 0; if (x === undefined) { const a = Math.hypot(t.x - p.x, t.y - p.y) > .4 ? p : u; x = t.x - a.x; y = t.y - a.y; z = 0; } const l = Math.hypot(x, y, z) || 1;
    this.ev('struck', t.id, u.id, h, crit, u.player, fly ? p.vis : -1, m ? m[0] : t.x, m ? m[1] : t.y, m ? m[2] + this.hAt(t.x, t.y) : fly ? p.h : -99, x / l, y / l, z / l, t.kind, t.team, t.kind === K.HERO ? t.hero : -1, t.player);
  }
  /** p: what flew, if it was not a blade */
  strike(u, t, d, crit = false, elem = -1, p = u) { if (!t.alive || t.wave > 0) return; if (crit && t.isBuilding) { d /= CRIT; crit = false; } /* a wall has no weak spot */ this.told(u, t, crit, p); const was = t.hp; this.damage(u, t, d, 0, true); if (u.ls > 0 && !t.isBuilding) this.heal(u, (was - Math.max(0, t.hp)) * u.ls); if (u.does.size && !t.isBuilding && t.team !== u.team) this.extra(u, t, d, crit); this.ev('hit', t.x, t.y, u.kind === K.HERO, crit, u.player, u.kind, u.team === 2 ? u.model : u.hero, t.kind, t.player, elem, ...(t.isBuilding ? this.met(t, p) : [])); if (elem >= 0) Ab.touch(this, u, t, d, elem); }
  /** who the person inside this hero means right now, if they can be struck from here */
  meant(u) { const t = u.fpT; return t && this.tick - u.fpAt <= 1 && this.canHit(u, t) && (t.team !== u.team || t.hpf <= .5 && !t.pet && t.kind !== K.HERO) && this.inRange(u, t, .5) ? t : null; }
  /** Attacks for a hero someone is standing inside: whenever the trigger asks, whether anybody is there or not. Throwers let fly at the one they point at, or straight down the line of the hand. A blade swings at whoever stands before it, or through the air, and a swing at nobody never costs a real one. */
  hands(u) {
    if (u.order === O.CAST) { Ab.approach(this, u); return; } const asked = !!u.fpR && this.tick - u.fpAt <= 1; if (u.order === O.CHANNEL) { if (!asked) return false; this.stay(u); } u.order = O.IDLE; if (!asked) return true; const thr = u.ps > 0, t = this.meant(u); if (u.cd > 0 && !(t && u.free && !thr) || !t && thr && !u.fpP) return true;
    const at = u.attackTime(); u.target = t; u.free = !t; u.wind = u.fpW * Math.min(1, at); u.an++; u.act = 0; u.actLen = clamp(at * .85, .3, .75); u.cd = at + Math.min(0, u.cd); if (!u.ps) this.ev('swing', u.x, u.y, u.kind, u.hero, u.player, u.id, u.wind); if (u.wind < DT) this.windup(u); return true;
  }
  /** How deep a spot lies in what nobody can walk through: next to nothing in the open, SKIN on its surface, 1 inside. The map knows only squares. Here they are smoothed into round woods and straight walls, so whoever walks along them glides on and never catches on a corner. Buildings (2) count for more, or your eyes would get into their walls. G: the depth, and the way further in */
  wall(x, y, G) {
    const { N, H } = F, X = x + (H - .5), Y = y + (H - .5), i = Math.floor(X), j = Math.floor(Y), B = this.blocked; soft(X - i, WX, DX); soft(Y - j, WY, DY); G[0] = G[1] = G[2] = 0;
    for (let b = 0; b < 4; b++) for (let a = 0; a < 4; a++) { const p = i + a - 1, q = j + b - 1, v = p < 0 || q < 0 || p > N - 1 || q > N - 1 ? 1 : B[q * N + p]; if (!v) continue; const w = v > 1 ? 1.5 : 1; G[0] += w * WX[a] * WY[b]; G[1] += w * DX[a] * WY[b]; G[2] += w * WX[a] * DY[b]; } return G[0];
  }
  /** back to the surface of whatever P has got into. false: too deep to find the way out in one go */
  surface(P, G, n) { for (let i = 0; i < n; i++) { if (this.wall(P.x, P.y, G) <= SKIN) return true; const g = Math.hypot(G[1], G[2]); if (g < .02) return false; const k = Math.min((G[0] - SKIN) / g + .002, .3) / g; P.x -= G[1] * k; P.y -= G[2] * k; } return this.wall(P.x, P.y, G) <= SKIN + .02; }
  /** Your own side makes way for a hero someone is standing inside: you cannot see who is behind you, and nobody there should hold you up. Everybody steps to the side they are nearer to, in time and no further than they have to */
  aside(u) {
    const v = Math.hypot(u.gvx, u.gvy); if (v < .6) return; const dx = u.gvx / v, dy = u.gvy / v;
    for (const o of this.near(u.x + dx * 2.4, u.y + dy * 2.4, 3.2)) {
      if (o === u || o.fp || o.team !== u.team || o.isBuilding || o.dashT > 0 || o.knockT > 0) continue; const X = o.x - u.x, Y = o.y - u.y, a = X * dx + Y * dy, b = Y * dx - X * dy, gap = .55 + o.radius * .8 - Math.abs(b), w = Math.max(v * .5, v - o.vx * dx - o.vy * dy); if (gap <= 0 || a < -.4 || a > .4 + w * .55) continue;          // w: how fast the two of you come together
      let s = Math.abs(b) > .02 ? Math.sign(b) : o.id & 1 ? 1 : -1; const k = Math.min(gap, Math.min(6, gap * w / Math.max(.25, a - .4)) * DT), go = q => { const x = o.x - dy * q * k, y = o.y + dx * q * k; if (this.solid(x, y)) return false; o.x = x; o.y = y; return true; }; if (!go(s) && Math.abs(b) < .3) go(-s);
    }
  }
  /** Somebody walks into a wood or a wall. P: where its surface leaves them. At a slant they keep most of their speed along it. Straight against a tree and no more than a tree they go round it, on the side where there is a way, and stay with that side. In a corner they stand still: whoever has changed sides once does not change again until they let go or want to go somewhere else */
  along(u, P, G, vx, vy, dt) {
    const V = Math.hypot(vx, vy), fx = vx / V, fy = vy / V, g = Math.hypot(G[1], G[2]) || 1, tx = -G[2] / g, ty = G[1] / g, s = fx * tx + fy * ty, a = Math.abs(s), e = s < 0 ? -1 : 1; if (fx * u.slipX + fy * u.slipY < .97) { u.slip = 0; u.slipX = fx; u.slipY = fy; }
    const was = Math.sign(u.slip), done = Math.abs(u.slip) > 1; let side = 0, want = 0; const free = q => this.wall(P.x + tx * q * .8 - fx * .15, P.y + ty * q * .8 - fy * .15, G) <= SKIN && this.wall(P.x + tx * q * 1.6 + fx * .9, P.y + ty * q * 1.6 + fy * .9, G) <= SKIN;
    if (a > .38) { side = e; want = Math.min(1, 1.7 * a); } else { const far = q => this.wall(P.x + tx * q * .8 - fx * .15, P.y + ty * q * .8 - fy * .15, G) <= SKIN && this.wall(P.x + tx * q * 1.6 - fx * .15, P.y + ty * q * 1.6 - fy * .15, G) <= SKIN && this.wall(P.x + tx * q * 2.7 + fx * .9, P.y + ty * q * 2.7 + fy * .9, G) <= SKIN, T = !was ? [e, -e] : done ? [was] : [was, -was]; for (const q of T) if (free(q)) { side = q; want = .65; break; } if (!side) for (const q of T) if (far(q)) { side = q; want = .65; break; } }
    if (!side) { side = e; want = 1.7 * a; } if (was && side !== was) { if (done) { P.x = u.x; P.y = u.y; return; } u.slip = 2 * side; } else if (!was) u.slip = side;
    const w = want * V * dt - ((P.x - u.x) * tx + (P.y - u.y) * ty) * side; if (w <= 0) return; const Q = { x: P.x + tx * side * w, y: P.y + ty * side * w }; if (!this.surface(Q, G, 4)) return; const X = Q.x - u.x, Y = Q.y - u.y, k = Math.min(1, V * dt / (Math.hypot(X, Y) || 1)); P.x = u.x + X * k; P.y = u.y + Y * k;
  }
  /** Moves that hero every frame, sliding round trees, walls and enemies. Speeds in board units a second. Whoever walks into a wood at a slant keeps most of their speed along it: you often walk backwards here, and see nothing of what is behind you */
  glide(u, vx, vy, dt, push = 1, own = Math.hypot(vx, vy), hx = 0, hy = 0) {
    const far = Math.hypot(vx, vy) * dt; if (far > .35) { const n = Math.ceil(far / .3); for (let i = 0; i < n; i++) this.glide(u, vx, vy, dt / n, push, own, hx, hy); return; }          // a long picture is walked in short steps, or somebody leaning on a thin wall would come out behind it
    if (!u.alive || !u.canAct() || u.root > 0) { u.gvx = u.gvy = 0; return; } const L = Math.hypot(vx, vy), busy = u.wind >= 0 || u.castt >= 0 || u.beam, cap = u.speed() * (busy ? .6 : 1); if (L > cap && push === 1) { vx *= cap / L; vy *= cap / L; } if (u.chan <= 0) u.offX = u.offY = 0; else { u.offX += vx * dt; u.offY += vy * dt; if (own > .6 || Math.hypot(u.offX, u.offY) > LEFT) this.stay(u); }          // own: how much of it is walking. In a headset you may look round, lean and take a small step while you wait. off: how far your own steps have taken you since it began. Whoever is pushed or shoved has not gone away
    /* A beast you look at stops you a small step inside the place from which it strikes you, for its blows were made to be seen from there, and not from within it. This is a brake on the step towards it and nothing else: it never pushes you, a blade still reaches it, back and to the sides nothing holds you, and it is a brake on the stick alone: where your real head goes the view goes, forward and back, whatever the stick does (hx, hy: its part of the way, in paces a second). It is a soft one, for beasts take their steps twenty times a second and stand among trees: a hard stop let go and caught again from one picture to the next, and the view jerked. wild: which way the beast is, and how fast you may come nearer */
    const N = this.near(u.x, u.y, 3.4), wild = [], wx = vx, wy = vy; for (const o of N) { if (o.team !== 2 || o.isBuilding || Ab.unseen(o)) continue; const X = o.x - u.x, Y = o.y - u.y, d = Math.hypot(X, Y) || 1, c = (X * Math.sin(u.face) + Y * Math.cos(u.face)) / d, far = d - Math.min(o.rng + u.radius - .35, u.rng + o.radius - .3); if (c > .5) wild.push([X / d, Y / d, Math.max(0, far) * (1 - Math.exp(-8 * dt)) / (dt || 1) + Math.max(0, .7 + clamp(-.8 * far, 0, .2) - c) * 40]); }
    for (let n = wild.length > 1 ? 3 : wild.length; n--;) for (const [X, Y, most] of wild) { const to = (vx - hx) * X + (vy - hy) * Y - most; if (to > 0) { vx -= X * to; vy -= Y * to; } }
    let x = u.x + vx * dt, y = u.y + vy * dt; for (const o of N) { if (o.team === u.team || o.isBuilding || Ab.unseen(o)) continue; const dx = x - o.x, dy = y - o.y, m = (u.radius + o.radius) * 1.05, q = Math.hypot(dx, dy); if (q < m && q > .001) { const k = Math.min(m - q, 3.4 * dt) / q; x += dx * k; y += dy * k; } }
    const E = F.H - 3.1; x = clamp(x, -E, E); y = clamp(y, -E, E); const G = [0, 0, 0]; if (this.wall(x, y, G) <= SKIN) u.slip = 0; else {
      const P = { x, y }, was = this.wall(u.x, u.y, [0, 0, 0]), out = this.surface(P, G, 5); if (out) { if (own > .6 && was <= SKIN + .02) { this.along(u, P, G, wx, wy, dt); /* it remembers which way the stick points, or it would change sides with every push of the brake. Where the trunk leads towards a beast the brake holds you on that way, the less the more your stick points away from it: whoever backs off at a slant must not hang between the two */ const X = P.x - u.x, Y = P.y - u.y, L = Math.hypot(X, Y); let k = 1; for (const [a, b, m] of wild) { const most = m + Math.max(0, hx * a + hy * b) + Math.max(0, -wx * a - wy * b) * 2, to = X * a + Y * b; if (to > most * dt + 1e-6) k = Math.min(k, Math.max(most * dt / to, clamp((.5 - to / L) / .3, 0, 1))); } P.x = u.x + X * k; P.y = u.y + Y * k; } }
      else if (this.wall(P.x, P.y, G) >= was) { const o = was <= SKIN + .02 ? u : this.openNear(u.x, u.y), q = Math.hypot(o.x - u.x, o.y - u.y) || 1, k = Math.min(1, 6 * dt / q); P.x = u.x + (o.x - u.x) * k; P.y = u.y + (o.y - u.y) * k; } x = P.x; y = P.y;
    }
    if (this.zones.length) ({ x, y } = this.fence(u, { x, y })); x = clamp(x, -E, E); y = clamp(y, -E, E); const k = 1 / Math.max(dt, .001); u.gvx = (x - u.x) * k; u.gvy = (y - u.y) * k; u.x = x; u.y = y;
  }
  orders(u) {
    if (u.fp && this.hands(u) !== false) return;
    switch (u.order) {
      case O.MOVE: if (this.walkTo(u, u.ox, u.oy)) u.order = O.IDLE; break;
      case O.ATTACK: if (!this.canHit(u, u.target) || u.target.team === u.team && (u.target.hpf > .5 || u.target.pet || u.target.kind === K.HERO)) { u.order = O.IDLE; u.target = null; } else this.attack(u, u.target); break;
      case O.AMOVE: u.think -= DT; if (u.think <= 0) { u.think = .25; u.target = this.acquire(u, u.rng + 2.5); } if (u.target && this.canHit(u, u.target)) this.attack(u, u.target); else if (this.walkTo(u, u.ox, u.oy)) u.order = O.IDLE; break;
      case O.CAST: Ab.approach(this, u); break;
      case O.CHANNEL: { const b = u.to && this.byId(u.to.id); if (u.chan > 0 && !u.chanTo && (u.root > 0 || b && !b.alive)) this.stay(u, u.root > 0 ? 1 : 2); if (u.chan <= 0) { u.order = O.IDLE; break; } u.chan -= DT; if (u.chan <= 0 && u.chanTo) { const w = u.chanTo; u.chanTo = null; u.chan = 0; u.order = O.IDLE; Ab.arrive(this, u, w); break; } if (u.chan <= 0) { const p = u.to || this.spawnPos(u.team, u.slot); if (b) u.outAt = this.time + WAY.pause; u.face = u.pface = b ? p.face : Math.atan2(-p.x, -p.y); this.ev('blink', u.x, u.y); u.x = u.px = p.x; u.y = u.py = p.y; this.ev('blink', u.x, u.y); u.chan = 0; u.to = null; u.order = O.IDLE; this.ev('recalled', u.id, b ? b.lane : -1, b ? b.id : -1); } break; }
      default: u.think -= DT; if (u.think <= 0 && u.invis <= 0 && !u.bot) { u.think = .3; u.target = this.acquire(u, u.rng); } if (u.target && u.invis <= 0 && this.canHit(u, u.target) && u.target.team !== u.team && this.inRange(u, u.target)) this.attack(u, u.target, false);
    }
  }
  acquire(u, r) { let best = null, bs = 1e9; for (const e of this.near(u.x, u.y, r)) { if (e.team === u.team || e.kind === K.FOUNTAIN || !this.canHit(u, e) || e.team === 2 && (u.echo || u.pet || u.isCreep && (e.kind === K.BOSS || hyp(e.x - e.hx, e.y - e.hy) < 5))) continue; let s = dist(e, u) - e.radius; if (e.team === 2 && !u.isCreep) s += 6; if (e.isBuilding) s += 3; else if (e.kind === K.HERO) s += u.isCreep ? 2 : -2; if (s < bs) { bs = s; best = e; } } return best; }
  creepAi(u) {
    if (u.foe) { if (this.time < u.madT && this.canHit(u, u.foe)) { this.attack(u, u.foe); return; } u.foe = u.target = null; u.think = 0; }
    u.think -= DT; if (u.think <= 0) { u.think = .3; if (!this.canHit(u, u.target) || dist(u, u.target) > 9 || !this.inRange(u, u.target)) u.target = this.acquire(u, Math.max(7, u.rng)); u.prog = this.laneProg(u.lane, u.team, u.x, u.y); }
    if (u.target && this.canHit(u, u.target)) { this.attack(u, u.target); return; } const L = this.laneLen[u.lane].at(-1), p = this.lanePos(u.lane, u.team, Math.min(L, u.prog + 4)); if (u.stray && dist(u, p) > 7) this.walkTo(u, p.x, p.y, .5); else this.moveDir(u, p.x, p.y, .5); u.prog = Math.min(L, u.prog + u.speed() * DT);
  }
  neutralAi(u) {
    if (u.kind === K.BOSS && this.fenmaw(u)) return; if (u.stir > 0) { u.stir -= DT; if (u.target) { this.turn(u, Math.atan2(u.target.y - u.y, u.target.x - u.x)); return; } }
    if (!u.target && !u.back && u.camp >= 0 && (this.tick + u.id) % 5 === 0) for (const h of this.heroes) if (h.alive && dist(h, u) < WAKE && this.canHit(u, h)) { for (const o of this.near(u.x, u.y, 8)) if (o.team === 2 && o.camp === u.camp && !o.target && !o.back) { o.target = h; o.stir = GROWL + (o === u ? 0 : this.rnd() * .4); } this.ev('growl', u.x, u.y, u.kind, u.id); return; }          // somebody walks in on them
    const far = hyp(u.x - u.hx, u.y - u.hy), c = this.camps[u.camp], leash = u.kind === K.BOSS ? 8 : c ? c.leash : 11; if (u.back) { if (far <= .6) u.back = false; else u.target = null; }
    if (u.target) { if (!this.canHit(u, u.target) || far > (u.kind !== K.BOSS && hyp(u.target.x - u.hx, u.target.y - u.hy) < 14.5 ? Math.max(leash, 16) : leash)) {          /* whoever shoots at them from between the trees round their clearing is reached */ u.target = u.kind === K.BOSS ? this.prey(u, leash) : null; u.back = !u.target && u.kind !== K.BOSS; } else { if (leash > 11 && (this.tick + u.id) % 10 === 0) { let s = dist(u, u.target) - .5; for (const e of this.near(u.x, u.y, 5)) if (e.team < 2 && !e.isBuilding && this.canHit(u, e) && dist(u, e) < s) { s = dist(u, e); u.target = e; } } if (u.wind < 0 && c) this.part(u); this.attack(u, u.target); return; } }
    if (far > .6) { this.walkTo(u, u.hx, u.hy, .5); u.hp = Math.min(u.maxhp, u.hp + u.maxhp * .25 * DT); }
  }
  /** Two beasts of a camp who have come to stand in each other part again: at a walk, on the circle round whom they are after, and never in the middle of a blow. They stay within reach all the while, so nobody strikes less often for it. A great one needs more room: his head hangs far before him */
  part(u) {
    const t = u.target; if (u.root > 0 || !this.inRange(u, t)) return; const X = u.x - t.x, Y = u.y - t.y, r = hyp(X, Y); if (r < .1) return; const tx = -Y / r, ty = X / r; let w = 0;
    for (const o of this.near(u.x, u.y, 3.2)) { if (o === u || o.team !== 2 || o.camp !== u.camp || !o.alive) continue; const vx = u.x - o.x, vy = u.y - o.y, m = (u.radius + o.radius) * (u.radius > 1.2 || o.radius > 1.2 ? 1.1 : .85), q = hyp(vx, vy); if (q >= m) continue; const s = vx * tx + vy * ty; w += (Math.abs(s) > .05 ? Math.sign(s) : u.id > o.id ? 1 : -1) * (m - q) / m; }
    if (Math.abs(w) < .02) return; const v = Math.sign(w) * u.speed() * clamp(Math.abs(w) * 2.5, .35, .8) * DT, x = u.x + tx * v, y = u.y + ty * v; if (this.solid(x, y)) return; u.vx = tx * v / DT; u.vy = ty * v / DT; u.x = x; u.y = y;
  }
  /** Whom he was after has got away or fallen: the nearest one he can still reach without leaving his hall, or null */
  prey(u, leash) { let best = null, bd = 1e9; for (const e of this.near(u.hx, u.hy, leash + u.rng)) { const d = dist(e, u); if (e.team === 2 || e.isBuilding || d >= bd || e === u.target && dist(u, { x: u.hx, y: u.hy }) > leash || !this.canHit(u, e) || !this.clearLine(u.x, u.y, e.x, e.y)) continue; bd = d; best = e; } return best; }
  /** What only Old Fenmaw does: he stands and roars when he comes up and when somebody breaks his peace, and between two blows he lifts both fists over his head. From then on everybody sees the ring they will come down on, and whoever is out of it in time is spared. True while he is busy with either */
  fenmaw(u) {
    if (u.slam > 0) { if ((u.slam -= DT) > 1e-6) return true; u.slam = 0; this.fx('slam', u.x, u.y, SLAM.r); for (const e of this.slamAt(u)) { this.damage(u, e, SLAM.dmg + this.time * SLAM.more, 1); this.stunUnit(e, SLAM.stun); } return true; }
    if (u.roar > 0 || !u.target) { u.slamT = this.time + SLAM.first; if (u.roar > 0) { u.roar -= DT; return true; } u.peace += DT; return false; }
    const calm = u.peace > 5; u.peace = 0; if (calm) { u.roar = ROAR; this.ev('roar', u.x, u.y); return true; }
    if (this.time < u.slamT || u.cd < SLAM.warn && this.inRange(u, u.target) || !this.slamAt(u).length) return false;
    u.slamT = Math.max(u.slamT, this.time - 1.7) + SLAM.every; u.slam = SLAM.warn; u.sn++; this.ev('zone', 'slam', u.x, u.y, SLAM.r, SLAM.warn, SLAM.warn, u.id, u.team, false, u.x, u.y); return true;
  }
  /** everybody a slam would strike right now. It goes through the ground: somebody in the middle of a leap feels nothing */
  slamAt(u) { return this.near(u.x, u.y, SLAM.r).filter(e => e.team !== u.team && !e.isBuilding && !e.leap && dist(e, u) <= SLAM.r); }
  tower(u) {
    if (u.wind >= 0) { this.windup(u); return; } u.think -= DT; const t = u.target; if (t && (!t.alive || !this.inRange(u, t) || !this.canHit(u, t))) u.target = null;
    if (u.think <= 0 && !u.target) { u.think = .15; let bs = 1e9; for (const e of this.near(u.x, u.y, u.rng)) { if (e.team === u.team || e.team === 2 || !this.canHit(u, e)) continue; const s = dist(e, u) + (e.kind === K.HERO ? 20 : 0); if (s < bs) { bs = s; u.target = e; } } }
    if (u.target && u.cd <= 0 && this.inRange(u, u.target)) { u.cd = u.bat; u.wind = .12; u.an++; u.act = 0; }
  }
  projectiles() {
    for (const p of this.projs) {
      p.px = p.x; p.py = p.y; p.ph = p.h; if (p.free) { this.fly(p); continue; }
      if (p.tgt) { const t = p.tgt, W = p.own && t.isBuilding ? shell(t) : 0, ty = this.hAt(t.x, t.y) + (p.up ?? (t.isBuilding ? 2.4 : 1.2)) + t.high, dx = t.x - p.x, dy = t.y - p.y, L = Math.hypot(dx, dy), s = p.speed * DT;
        if (p.own) { if (!t.alive || Math.hypot(t.x - p.tx, t.y - p.ty) > 1.5) { p.tgt = null; p.free = true; this.fly(p); continue; } p.tx = t.x; p.ty = t.y; p.dx = dx / L; p.dy = dy / L; p.dh = (ty - p.h) / Math.max(L - W, .5); p.left = Math.max(0, p.left - s); }          // Whoever it was meant for has fallen, or is suddenly somewhere else: it flies on the way it was going. Nobody walks away from it
        if (L <= s + (W || t.radius * .5)) { p.dead = true; if (W) { const k = Math.max(0, 1 - W / L); p.x += dx * k; p.y += dy * k; p.h = ty; } if (p.attack) this.strike(p.src, t, p.dmg, p.crit, p.elem, p); else if (t.alive && t.wave <= 0) Ab.projHit(this, p, t); } else { p.h += (ty - p.h) * s / (L - W); p.x += dx / L * s; p.y += dy / L * s; } if (!t.alive) p.dead = true; continue; }
      p.x += p.dx * p.speed * DT; p.y += p.dy * p.speed * DT; p.left -= p.speed * DT; if (p.end && p.left < p.end) p.r = p.wide * Math.sqrt(Math.max(0, p.left * (2 * p.end - p.left))) / p.end; else if (p.grow) p.r += p.grow * p.speed * DT; p.h = this.hAt(p.x, p.y) + 1.1; if (p.left <= 0) p.dead = true; if (p.lit >= 0) Ab.trail(this, p);
      // The front is a line across its way, r to each side: picture and harm come to somebody together. What stops at the first one it meets is as wide as that only for heroes: soldiers and beasts catch it where it runs (p.end), so nobody hides behind a soldier who stands beside the line
      const step = p.speed * DT, back = p.round ? 0 : step + (p.back || 0); p.back = 0; for (const e of this.near(p.x, p.y, p.r + back)) { const X = e.x - p.x, Y = e.y - p.y, f = X * p.dx + Y * p.dy; if (!p.round && (f > e.radius * .5 || f < -back - e.radius * .5 || Math.abs(X * p.dy - Y * p.dx) > (p.pierce || !p.end || e.kind === K.HERO ? p.r : Math.min(p.r, p.end)) + e.radius)) continue; if (e.team === p.team && (!p.both || e === p.src) || e.isBuilding || p.hit.has(e.id) || p.dead && !p.pierce || e.wave > 0) continue; p.hit.add(e.id); Ab.projHit(this, p, e); if (!p.pierce) { p.dead = true; break; } }
      if (p.dead && (p.eff === 'fireball' && !p.hit.size || p.lit >= 0)) Ab.projHit(this, p, null);
    }
    if (this.projs.some(p => p.dead)) this.projs = this.projs.filter(p => !p.dead);
  }
  zoneTick() { for (const z of this.zones) { if (z.held) this.thorns(z); if (z.follow) { z.x = z.follow.x; z.y = z.follow.y; if (!z.follow.alive && (z.follow === z.src || z.eff === 'foretell')) { z.dead = true; continue; } } z.t += DT; z.next -= DT; if (z.next <= 0) { z.next += z.every; this.pow = z; Ab.zoneHit(this, z); this.pow = null; } if (z.t >= z.life) z.dead = true; } this.zones = this.zones.filter(z => !z.dead); }
  // ---------------------------------------------------------------- player commands
  command(c) {
    const u = this.player; if (!u || this.winner >= 0 || !sane(c)) return; if (c[0] === 'buy') this.ev('ui', this.buy(u, c[1]) ? 'buy' : 'error', c[1]); else if (c[0] === 'sell') this.ev('ui', this.sell(u, c[1], c[2]) ? 'gold' : 'error'); else if (c[0] === 'rank') this.ev('ui', this.rankUp(u, c[1]) ? 'level' : 'error'); else if (c[0] === 'gift') this.ev('ui', this.gift(u, c[1]) ? 'level' : 'error');
    if (!u.alive) { if (c[0] === 'recall') this.buyback(u); return; } if (['move', 'attack', 'amove', 'stop', 'recall', 'tower'].includes(c[0])) { u.next.length = 0; if (u.chan > 0 && c[0] !== 'recall' && c[0] !== 'tower') this.stay(u); }          // a new order replaces what was still waiting. An ability only does once it is accepted
    if (c[0] === 'fp') { u.fpT = this.byId(c[1]); u.fpAt = this.tick; u.fpR = c.length > 9 ? c[9] : 1; if (c.length > 8) { u.fpP = [c[2], c[3], c[4]]; u.fpO = [c[5], c[6], c[7]]; u.fpW = c[8]; } } else if (c[0] === 'move') this.setMove(u, c[1], c[2]); else if (c[0] === 'amove') { const p = this.openNear(c[1], c[2]); Object.assign(u, { order: O.AMOVE, ox: p.x, oy: p.y, path: null, wind: -1 }); } else if (c[0] === 'attack') { const t = this.byId(c[1]); if (t) Object.assign(u, { order: O.ATTACK, target: t, path: null }); } else if (c[0] === 'stop') Object.assign(u, { order: 0, target: null, wind: -1 }); else if (c[0] === 'cast') this.ev('cast_try', c[1], Ab.request(this, u, c[1], c[2], c[3], this.byId(c[4]))); else if (c[0] === 'recall') this.startRecall(u); else if (c[0] === 'tower') this.toTower(u, c[1], c[2]); else if (c[0] === 'use') this.use(u, c[1], c[2], c[3], c[4]); else if (c[0] === 'sweep' && u.beam) { u.beam.x = c[1]; u.beam.y = c[2]; } else if (c[0] === 'steer' && u.storm && isFinite(c[1] + c[2])) { u.storm.tx = c[1]; u.storm.ty = c[2]; }
  }
  setMove(u, x, y) { const p = this.openNear(x, y); Object.assign(u, { order: O.MOVE, ox: p.x, oy: p.y, path: null, repath: 0, target: null }); if (u.wind >= 0) { u.wind = -1; u.cd = 0; u.act = -1; } }
  /** the tower furthest out on a hero's own road, on another road once those have fallen, and at last one at the Heart */
  front(u) { let b = null, s = 99; for (const t of this.builds) { const k = (t.lane < 0 ? 20 : t.lane === u.blane ? 0 : 10) + t.tier; if (t.kind === K.TOWER && t.alive && t.team === u.team && k < s) { s = k; b = t; } } return b; }
  /** On the field: home into the fountain, from anywhere and as often as you like. In the fountain: out to your front tower. A second press while you wait changes nothing */
  startRecall(u) { if (dist(u, HOME[u.team]) < SPRING + .5) this.toTower(u); else if (!(u.order === O.CHANNEL && u.chan > 0 && !u.chanTo && !u.to)) this.stand(u, WAY.home, null); }
  /** To the one of your own standing towers that is nearest to x, y, or without a spot to the front one of your own road. false: there is none left, or the last time was too short ago */
  toTower(u, x, y) {
    let t = null, bd = 1e9; if (x === undefined) t = this.front(u); else for (const b of this.builds) { const d = Math.hypot(b.x - x, b.y - y); if (b.kind === K.TOWER && b.alive && b.team === u.team && d < bd) { bd = d; t = b; } }
    const no = !t ? -1 : Math.max(0, Math.ceil(u.outAt - this.time)); if (no) { this.ev('out_no', u.id, no); return false; } if (u.order === O.CHANNEL && u.chan > 0 && u.to && u.to.id === t.id) return true;
    this.ways = this.ways.filter(w => w.who !== u.id && this.time - w.at < WAY.with); const n = this.ways.filter(w => w.id === t.id).length; this.stand(u, WAY.tower[Math.min(n, 4)], this.behind(t, u.slot)); this.ways.push({ who: u.id, id: t.id, at: this.time }); return true;
  }
  /** stands still for T seconds. to: where a way to a tower lets out, null for the fountain */
  stand(u, T, to) { if (u.beam) this.unbeam(u); if (u.to) this.stay(u); Object.assign(u, { order: O.CHANNEL, chan: T, chanT: T, chanTo: null, offX: 0, offY: 0, to, target: null, wind: -1, fpAt: -9 }); this.ev('recall', u.x, u.y, u.id, T, to ? to.x : null, to ? to.y : null); }
  /** where whoever goes to a tower comes out: on the road, 5 paces nearer to home than it stands, up to five side by side (i), looking towards the enemy. Behind a tower at the heart it is away from the middle of the field */
  behind(t, i) {
    let x, y, dx, dy; if (t.lane < 0) { const l = Math.hypot(t.x, t.y); dx = -t.x / l; dy = -t.y / l; x = t.x - dx * 5; y = t.y - dy * 5; } else { const d = this.laneProg(t.lane, t.team, t.x, t.y), p = this.lanePos(t.lane, t.team, d - 5), q = this.lanePos(t.lane, t.team, d + 5), l = dist(p, q) || 1; dx = (q.x - p.x) / l; dy = (q.y - p.y) / l; x = p.x; y = p.y; }
    const s = [0, 1.8, -1.8, 3.4, -3.4][i % 5], p = this.openNear(x - dy * s, y + dx * s); return { x: p.x, y: p.y, id: t.id, face: Math.atan2(dx, dy) };
  }
  byId(i) { return i < 0 ? null : this.units.find(u => u.id === i) || null; }
}
