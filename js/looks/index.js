// The looks of the powers, one file for each hero. A new look goes into the hero's own file and nowhere else. What a file does not do itself is still done the old way (vfx.js, board.js).
import { Strikes as Kit } from './strike.js';
import { Kit as Plain } from './kit.js';
import { HEROES, K } from '../data.js';
import * as garrun from './garrun.js'; import * as wrenna from './wrenna.js'; import * as cindra from './cindra.js'; import * as maelis from './maelis.js'; import * as sable from './sable.js'; import * as solenne from './solenne.js';
import * as tamaya from './tamaya.js'; import * as zeus from './zeus.js'; import * as claudia from './claudia.js'; import * as marina from './marina.js'; import * as gigi from './gigi.js'; import * as rowan from './rowan.js'; import * as bones from './bones.js';
const FILES = [garrun, wrenna, cindra, maelis, sable, solenne, tamaya, zeus, claudia, marina, gigi, rowan, bones];          // in the order of HEROES
/** What each hero's powers sound like, [number of the hero, { cast: [four names], fx: {}, zone: {}, lasts: {} }], in the same form as the tables in vfx.js, and how the hands move on a flat screen, four for each hero: { at: when it lets go, k: keys as in fps.js }. hands.hit: two lists of such keys for the ordinary attack, which let go at .32 */
export const SOUND = FILES.map((f, i) => [i, f.sound || {}]), HANDS = FILES.map(f => f.hands || []);
/** The skeleton mage is drawn as he always has been. What the kit does more gently now is for the others: thinner clouds near your eyes (more.js), less light in your own hands, nothing on whoever is out of sight (plain, in kit.js) */
const asHeWas = kit => {
  const f = { dust: Plain.prototype.dust.bind(kit) }, had = new Map(); for (const k of ['charge', 'burn', 'drip']) f[k] = (u, o) => kit[k](u, { ...o, plain: true });
  return new Proxy(kit, { get(t, k) { if (Object.hasOwn(f, k)) return f[k]; const v = t[k]; if (typeof v !== 'function') return v; let g = had.get(k); if (!g || g.of !== v) { g = v.bind(t); g.of = v; had.set(k, g); } return g; }, set(t, k, v) { t[k] = v; return true; } });
};
export class Looks {
  constructor(board) {
    this.kit = new Kit(board); this.drawn = false; this.all = FILES.map(f => f.look ? f.look(f === bones ? asHeWas(this.kit) : this.kit) : {}); this.fx = {}; this.zones = {}; this.shots = {}; this.on = {};
    for (const L of this.all) { Object.assign(this.fx, L.fx); Object.assign(this.zones, L.zone); Object.assign(this.shots, L.shot); Object.assign(this.on, L.on); }
  }
  /** env: { S, hook, buzz, feel }, given once by vfx.js */
  bind(env) { Object.assign(this.kit, env); }
  /** One thing the rules report. True: it has been drawn, and nothing of the old look is wanted */
  event(e) {
    const b = this.kit.board, sim = this.kit.S.sim, me = sim.player, who = id => id === undefined || id < 0 ? null : sim.byId(id); let f, u;
    switch (e[0]) {
      case 'castfx': u = who(e[6]); if (!u) return false; if (me && u.team !== me.team && !sim.seen(u, me.team)) return true;          // whoever you cannot see gives nothing away
        this.kit.tally(u); f = this.all[e[3]].cast; f = f && f[e[4]]; if (!f) return false; f({ u, slot: e[4], x: e[1], y: e[2], mine: e[5], sec: e[7], ax: e[8], ay: e[9], at: who(e[10]) }); return true;
      case 'zone': f = this.zones[e[1]]; if (!f) return false; f({ x: e[2], y: e[3], r: e[4], first: e[5], life: e[6], on: who(e[7]), team: e[8], mine: e[9], cx: e[10], cy: e[11], u: who(e[12]) }); return true;
      case 'fx': f = this.fx[e[1]]; if (!f) return false; f({ x: e[2], y: e[3], r: e[4], a: e[5], b: e[6], u: who(e[7]) }); return true;
      case 'blink': u = who(e[3]); f = u && this.all[u.hero].blink; if (!f) return false; f({ u, x: e[1], y: e[2], back: !!e[4] }); return true;
      case 'swing': f = e[3] === K.HERO && this.all[e[4]].swing; u = f && who(e[6]); if (u && this.kit.sees(u) && b.inView(b.at(u.x, u.y), 0)) f({ u, sec: e[7], own: this.kit.own(u) }); return false;
      case 'struck': this.kit.landed(e[7], e[8], e[2], HEROES[e[3]]?.key === 'bones' ? 2 : 1); return this.blow(e, false); case 'graze': return this.blow(e, true);
      case 'cleave': u = who(e[1]); if (!u) return true; f = this.all[u.hero].cleave; if (f && (!me || u.team === me.team || sim.seen(u, me.team)) && b.inView(b.at(u.x, u.y), 0)) f({ u, x: e[2], z: e[3], dx: e[4], dz: e[5], far: e[6], e: who(e[8]), ids: e[9].map(i => this.body(i)).filter(Boolean), own: this.kit.own(u) }); return true;
      case 'stick': this.kit.told.push([e[1], e[2]]); f = this.all[e[4]].stick; if (!f) return false; f({ x: e[1], y: e[3], z: e[2], dx: e[5], dy: e[7], dz: e[6] }); return true;
      case 'clink': this.kit.told.push([e[1], e[2]]); return false;
      default: f = this.on[e[0]]; if (!f) return false; f(e); return true;
    }
  }
  /** somebody by their number, also if they have just fallen */
  body(id) { const S = this.kit.S.sim; return S.byId(id) || S.corpses.find(c => c.id === id) || null; }
  /** An ordinary blow has landed. The hero's file gets
      { e: who is struck, u: who struck, x, y, z: where on them, dx, dy, dz: which way the blow came, crit, vis: what flew, or -1 for a blade, own: it is you who is struck, mine: the blow was yours, k: how much of a blow it was, 1, or .55 for whoever a blade only grazed }
      drawn: that was so, and nothing of the old sparks is wanted (vfx.js) */
  blow(E, graze) {
    const L = this.kit, b = L.board, sim = L.S.sim, me = sim.player, [tid, uid, h, crit, mine, vis, X, Z, H, dx, dz, dy] = graze ? [E[7], E[8], E[3], false, E[4], -1, E[1], E[2], -99, 0, 0, 0] : E.slice(1), all = this.all[h], f = graze ? all.graze || all.struck : all.struck; if (!graze) { L.told.push([X, Z]); this.drawn = !!f; } if (!f) return true;
    const e = this.body(tid), u = sim.byId(uid); if (!e || !b.inView(b.at(X, Z), 0) || me && e.team !== me.team && !e.isBuilding && !sim.seen(e, me.team)) return true; const late = graze && L.late.get(tid), a = b.fp && !L.own(e) && b.live.get(e.id); if (a) a.pale = graze ? .2 : crit ? .45 : .28;          // the blow itself is drawn, so the flash of the one who is struck stays faint
    const go = () => {
      let x = dx, y = dy, z = dz; if (graze) { x = X - (u ? u.x : X - 1); z = Z - (u ? u.y : Z); const l = Math.hypot(x, z) || 1; x /= l; z /= l; } const own = L.own(e), p = b.pos.get(e.id), g = b.hAt(X, Z), tall = b.fp ? b.tall(e) : 2.4, r = e.isBuilding ? 0 : Math.min(.45, e.radius * .6), px = (e.isBuilding || !p ? X : p.x) - x * r, pz = (e.isBuilding || !p ? Z : p.z) - z * r, py = e.isBuilding ? H : H < -90 ? g + tall * .60 : Math.min(g + tall * .88, Math.max(g + tall * .30, H)), k = graze ? .55 : 1;
      if (a && e.alive) a.jolt(x, z, (crit ? .26 : .17) * k); f({ e, u, x: px, y: py, z: pz, dx: x, dy: y, dz: z, crit, vis, own, mine, k });
    }; if (late && L.now - late[0] < .3 && late[1] > .01) L.later(late[1], go); else go(); return true;
  }
  /** a missile in flight, at (x, y, z) in this frame. True: drawn. A look that answers false only adds to what is there already: the weapon itself, that turns in the air (thrown.js) */
  shot(q, x, y, z, dt) { const f = this.shots[q.vis]; return !!f && f(q, x, y, z, dt) !== false; }
  frame(dt, sim, fp, inside) {
    const S = this.kit.S, me = sim.player; if (S && me && me.alive && fp && S.state === 'play') { const c = S.cmds.find(c => c[0] === 'cast'), i = c ? c[1] : S.aim; if (i >= 0) this.kit.ready(me, c ? .6 : .35, (this.all[me.hero].tone || [])[i] || HEROES[me.hero].color, S.aimHand === 'left' ? [1, .2, .2] : [.2, 1, 1]); }          // the button is down, or has just been let go
    this.kit.frame(dt, sim, fp, inside); for (const L of this.all) if (L.frame) L.frame(dt, sim, fp, inside); this.kit.done(dt);
  }
  clear() { this.kit.clear(); for (const L of this.all) if (L.clear) L.clear(); }
}
