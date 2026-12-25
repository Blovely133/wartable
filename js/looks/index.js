// The looks of the powers, one file for each hero. A new look goes into the hero's own file and nowhere else. What a file does not do itself is still done the old way (vfx.js, board.js).
import { Kit } from './kit.js';
import { HEROES } from '../data.js';
import * as garrun from './garrun.js'; import * as wrenna from './wrenna.js'; import * as cindra from './cindra.js'; import * as maelis from './maelis.js'; import * as sable from './sable.js'; import * as solenne from './solenne.js';
import * as tamaya from './tamaya.js'; import * as zeus from './zeus.js'; import * as claudia from './claudia.js'; import * as marina from './marina.js'; import * as gigi from './gigi.js'; import * as rowan from './rowan.js'; import * as bones from './bones.js';
const FILES = [garrun, wrenna, cindra, maelis, sable, solenne, tamaya, zeus, claudia, marina, gigi, rowan, bones];          // in the order of HEROES
/** What each hero's powers sound like, [number of the hero, { cast: [four names], fx: {}, zone: {}, lasts: {} }], in the same form as the tables in vfx.js, and how the hands move on a flat screen, four for each hero: { at: when it lets go, k: keys as in fps.js } */
export const SOUND = FILES.map((f, i) => [i, f.sound || {}]), HANDS = FILES.map(f => f.hands || []);
export class Looks {
  constructor(board) {
    this.kit = new Kit(board); this.all = FILES.map(f => f.look ? f.look(this.kit) : {}); this.fx = {}; this.zones = {}; this.shots = {}; this.on = {};
    for (const L of this.all) { Object.assign(this.fx, L.fx); Object.assign(this.zones, L.zone); Object.assign(this.shots, L.shot); Object.assign(this.on, L.on); }
  }
  /** env: { S, hook, buzz, feel }, given once by vfx.js */
  bind(env) { Object.assign(this.kit, env); }
  /** One thing the rules report. True: it has been drawn, and nothing of the old look is wanted */
  event(e) {
    const sim = this.kit.S.sim, me = sim.player, who = id => id === undefined || id < 0 ? null : sim.byId(id); let f, u;
    switch (e[0]) {
      case 'castfx': u = who(e[6]); if (!u) return false; if (me && u.team !== me.team && !sim.seen(u, me.team)) return true;          // whoever you cannot see gives nothing away
        f = this.all[e[3]].cast; f = f && f[e[4]]; if (!f) return false; f({ u, slot: e[4], x: e[1], y: e[2], mine: e[5], sec: e[7], ax: e[8], ay: e[9], at: who(e[10]) }); return true;
      case 'zone': f = this.zones[e[1]]; if (!f) return false; f({ x: e[2], y: e[3], r: e[4], first: e[5], life: e[6], on: who(e[7]), team: e[8], mine: e[9], cx: e[10], cy: e[11], u: who(e[12]) }); return true;
      case 'fx': f = this.fx[e[1]]; if (!f) return false; f({ x: e[2], y: e[3], r: e[4], a: e[5], b: e[6], u: who(e[7]) }); return true;
      case 'blink': u = who(e[3]); f = u && this.all[u.hero].blink; if (!f) return false; f({ u, x: e[1], y: e[2], back: !!e[4] }); return true;
      default: f = this.on[e[0]]; if (!f) return false; f(e); return true;
    }
  }
  /** a missile in flight, at (x, y, z) in this frame. True: drawn */
  shot(q, x, y, z, dt) { const f = this.shots[q.vis]; if (!f) return false; f(q, x, y, z, dt); return true; }
  frame(dt, sim, fp, inside) {
    const S = this.kit.S, me = sim.player; if (S && me && me.alive && fp && S.state === 'play') { const c = S.cmds.find(c => c[0] === 'cast'), i = c ? c[1] : S.aim; if (i >= 0) this.kit.ready(me, c ? .6 : .35, (this.all[me.hero].tone || [])[i] || HEROES[me.hero].color, S.aimHand === 'left' ? [1, .2, .2] : [.2, 1, 1]); }          // the button is down, or has just been let go
    this.kit.frame(dt, sim, fp, inside); for (const L of this.all) if (L.frame) L.frame(dt, sim, fp, inside);
  }
  clear() { this.kit.clear(); for (const L of this.all) if (L.clear) L.clear(); }
}
