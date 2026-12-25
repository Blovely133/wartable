// What the thirteenth hero sounds like: which sound belongs to what. How loud each of them is stands in sfx.js, what it is made from in tools/sounds/prompts.mjs.
// Whatever a bolt carries is heard in its throw, its flight's end and over his palm, so those have four names each, in the order of `elem`: fire, water, earth, air.
import { WINDS } from '../data.js';
const ME = 12;
export const sound = {
  lets: ['coal_shot', 'drop_shot', 'rock_shot', 'gust_shot'], lands: ['coal_hit', 'drop_hit', 'rock_hit', 'gust_hit'],
  // how a power begins, loudest as it leaves him. The clap is heard from the ground it comes out of, the whirlwind from where it will come down
  cast: ['furnace_breath', 'bones_apart', '', ''], zone: { clap: ['stone_hands', ME, 0, 1, true] },
  fx: { furnace: ['furnace_burst', ME], clap: ['slow_clap', ME, 0, 1, 'crumble'], washed: ['sea_hit', ME, -5], smoulder: ['coal_up', ME], lifted: ['winds_lift', ME], dropped: ['winds_drop', ME], stormfire: ['storm_fire', ME], stormwater: ['storm_water', ME], stormstone: ['storm_stone', ME],
    launch: ['furnace', ME], crest: ['wave_break', ME], knit: ['bones_click', ME], come: ['winds_come', ME], lull: ['winds_end', ME], boulder: ['rock_hit', ME, 3], leap: ['gust_hit', ME, -7] },          // these seven the rules do not report as such: hears() finds the moment
  // what sounds for as long as it goes on, and the next element coming to his palm
  lasts: { fist: ['furnace_fly', ME], scorch: ['scorch', ME], surge: ['high_water', ME], winds: ['winds', ME], fire: ['winds_fire', ME], water: ['winds_water', ME], stone: ['winds_stone', ME], up0: ['coal_up', ME], up1: ['drop_up', ME], up2: ['rock_up', ME], up3: ['gust_up', ME] },
  // what he says with each power, and once all of them are in one storm
  says: ['fire', 'water', 'earth', 'air', 'all'],
};
/** CRASH, KNIT: seconds from the end of the wave until its hand has closed, and until his bones are together again. NEXT: after a throw the next element begins to gather, and is whole; faster when he throws faster than every .75 s. TURN: seconds for one round of the storm, the same as in tools/sounds/picks.json */
const CRASH = .1, KNIT = .35, NEXT = [.15, .45], TURN = 1.25, { fx: FX, lasts: LASTS } = sound, UP = [0, 1, 2, 3].map(i => LASTS['up' + i][0]);
/** What a table cannot say. vfx.js calls event() for all that the rules report (true: that was all there is to hear), frame() once a picture, clear() when a new match begins.
    put, to, close, says: how vfx.js plays, places and speaks. inside(): do you look out of your own eyes */
export function hears({ S, sfx, board, put, to, close, says, inside }) {
  const fists = new Set(), waves = new Map(), storms = new Map(), rounds = new Map(); let elem = -1, due = 0, quick = 1;
  const own = u => u === S.sim.player, ear = u => own(u) && inside(), at = (o, h) => { const k = board.alpha, x = o.px ?? o.x, y = o.py ?? o.y; return to(x + (o.x - x) * k, y + (o.y - y) * k, h); };          // where it is in this very picture
  /** One of the things that go round with the storm s. It begins to sound as it comes past you, so that it is loudest whenever it is on your side */
  const ring = (key, n, s, db) => { const c = at(s, 2.2), e = sfx.ear; let r = rounds.get(key); if (!r || !sfx.held.has(key)) rounds.set(key, r = { t: board.t, a: Math.atan2(e.z - c.z, e.x - c.x) }); const a = r.a + (board.t - r.t) / TURN * 6.2832, d = to(s.x + 1.7, s.y, 2.2).distanceTo(to(s.x, s.y, 2.2)); c.x += Math.cos(a) * d; c.z += Math.sin(a) * d; sfx.hold(key, n, db, c, TURN); };
  return {
    clear() { fists.clear(); waves.clear(); storms.clear(); rounds.clear(); elem = -1; },
    event(e) {
      const [n, a] = e; if (n === 'surge') { const u = S.sim.byId(a); if (u) waves.set(u, 0); return true; }
      if (n === 'windsend') { const o = S.sim.byId(a); put(FX.lull[0], e[2], e[3], 0, !!o && own(o)); return true; }
      if (n === 'castfx' && e[3] === ME && e[4] === 3 && e[8] !== undefined) put(FX.come[0], e[8], e[9], 0, e[5], { land: (e[7] || .35) + WINDS.first });          // it drops out of the sky for as long as he reaches up, and a little longer
      if (n === 'fx' && a === 'dropped' && e[6] === 1) { const r = FX.boulder; put(r[0], e[2], e[3], r[2], false, { rate: .8 }); }          // he comes down among the stones
      if (n === 'fx' && a === 'boltair' && e[6] !== undefined) { const r = FX.leap; put(r[0], e[2], e[3], r[2]); }          // the wind leaps on to the next one
      return false;
    },
    frame(run) {
      const sim = S.sim, me = sim.player, t = sim.time;
      // the burning fist: the blow that sends it off, then its rushing, which flies along
      for (const p of sim.projs) if (p.eff === 'furnace' && !p.dead) { if (!fists.has(p)) { fists.add(p); put(FX.launch[0], p.src.x, p.src.y, 0, own(p.src)); } if (run) sfx.hold(p, LASTS.fist[0], own(p.src) ? 2 : 0, at(p, 1.2)); }
      for (const p of fists) if (p.dead || !sim.projs.includes(p)) { fists.delete(p); sfx.release(p, .1); } else if (!run) sfx.release(p, .1);
      // the strip it burnt: heard from where it is nearest to you
      let near = null, d = 1e9; for (const z of sim.zones) if (z.eff === 'scorch' && !z.dead) { const p = to(z.x, z.y, .3), q = p.distanceTo(sfx.ear); if (q < d) { d = q; near = p; } } if (run && near && d < 40) sfx.hold('scorch', LASTS.scorch[0], 0, near); else sfx.release('scorch', .5);
      // he runs as a wave: the rush goes with him, breaks where he stops, and while his bones fly together they click
      for (const [u, k] of waves) {
        const key = 'surge' + u.id, w = u.wave || 0; if (!k) { if (run) sfx.hold(key, LASTS.surge[0], own(u) ? 4 : 0, ear(u) ? null : at(u, .8)); if (w <= .15) { put(FX.crest[0], u.x, u.y, 0, own(u), { land: w + CRASH }); waves.set(u, t + w); } }
        else { sfx.release(key, .3); if (t >= k) { waves.delete(u); if (u.alive) put(FX.knit[0], u.x, u.y, 0, own(u), { land: Math.max(.02, k + KNIT - t) }); } }
      }
      // the whirlwind, and all it has taken in
      for (const u of sim.heroes) {
        const s = run && u.storm, key = 'storm' + u.id, o = storms.get(u);          // until it stands on the ground one hears it coming
        if (s && s.age > WINDS.first * .7 && (own(u) || close(s.x, s.y, 60))) {
          const db = own(u) ? 2 : 0, all = !!(s.fire && s.water && s.stone); ring(key, LASTS.winds[0], s, db); for (const n of ['fire', 'water', 'stone']) if (s[n]) ring(key + n, LASTS[n][0], s, db);
          if (all && own(u) && !(o && o.all)) says('all', { must: true, first: true, late: 2 }); storms.set(u, { all });
        } else if (o) { storms.delete(u); for (const n of ['', 'fire', 'water', 'stone']) { sfx.release(key + n, .9); rounds.delete(key + n); } }
      }
      // the next element comes to your own palm. Nobody else hears that
      if (run && me && me.hero === ME && me.alive && me.elem !== undefined && inside()) { if (me.elem !== elem) { quick = Math.min(1, (me.attackTime ? me.attackTime() : 1) / .75); due = elem < 0 ? 0 : t + NEXT[0] * quick; elem = me.elem; } else if (due && t >= due) { due = 0; sfx.play(UP[elem], 0, null, { land: (NEXT[1] - NEXT[0]) * quick }); } }
    },
  };
}
