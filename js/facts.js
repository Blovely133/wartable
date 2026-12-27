// What is true about every power and everything you can buy, ready to read. The cards (cards.js) show it.
// Nothing is typed in here that the rules know: the numbers come out of data.js, abilities.js and sim.js. tests/cards.mjs casts every power, wears every thing and holds each number against what happens. A new hero needs one entry in POWERS
import { K, HEROES, ITEMS, AIM, PACE, TICK, GOLD, CRIT, BLESS, SOFT, SAME, SOONEST, TALENTS, LATE, MAX_LEVEL, rankCap, FIST, SURGE, CLAP, WINDS } from './data.js';
import { Unit, Sim } from './sim.js';
import { worth } from './sheet.js';
import * as Ab from './abilities.js';

// ---------------------------------------------------------------- how it is written
const comma = s => s.replace(/\B(?=(\d{3})+$)/g, ','), whole = x => comma(String(Math.round(x))), one = x => String(Math.round(x * 10 + 1e-6) / 10), tenth = x => (Math.round(x * 10 + 1e-6) / 10).toFixed(1), num = x => Number.isInteger(x) ? whole(x) : one(x);
const sec = x => one(x) + ' s', pc = x => Math.round(x * 100) + '%', thin = x => tenth(x * 100) + '%', far = x => whole(x * PACE), more = f => x => '+' + f(x);
const signed = (f, x) => { const s = f(Math.abs(x)); return (x < 0 ? '\u2212' : s[0] === '+' ? '' : '+') + s; }, list = L => L.length < 2 ? L.join('') : L.slice(0, -1).join(', ') + ' and ' + L.at(-1), COUNT = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten'], word = n => COUNT[n] ?? String(n), Word = n => word(n)[0].toUpperCase() + word(n).slice(1);

// ---------------------------------------------------------------- what the rules make of their numbers
/** how often something on the ground strikes until it is gone, counted just as the rules count */
const strikes = ({ first, every, life }) => { let t = 0, next = first, n = 0; do { t += TICK; next -= TICK; if (next <= 0) { next += every; n++; } } while (t < life); return n; };
/** and how often a beam does */
const rays = life => { let next = SAME.flare.every, n = 0; do { life -= TICK; next -= TICK; if (next <= 1e-6) { next += SAME.flare.every; n++; } } while (life > 1e-6); return n; };
/** how far somebody flies who is hurled */
const thrown = ({ hurl, hurlT }) => { let d = 0; for (let t = hurlT; t > 0; t -= TICK) d += hurl * TICK; return d; };
const slow = ({ slow, slowT }) => `${pc(slow)} for ${sec(slowT)}`;

// ---------------------------------------------------------------- the powers
const LINE = 'In a direction \u00b7 everyone in line', FIRST = 'In a direction \u00b7 the first enemy', SPOT = 'On a spot \u00b7 everyone there', AROUND = 'Around you', N = Ab.NIGHT, G = Ab.GROVE;
/** one row that grows. name, how it is written, where it stands in the power (or a function of the power and the rank, from 0), how much of your spell power counts for it. A sum goes without the green mark that says what your things add: the line above it has one */
const Damage = ['Damage', whole, 'v', 1], Heal = (k = 'v') => ['Healing', whole, k, 1], Stun = ['Stun', sec, 'v2'], all = f => ['In all', whole, (a, i) => a.v[i] * (typeof f === 'function' ? f(a, i) : f), 1], volleys = strikes(SAME.arrows);
/** The same at every rank; a reach that grows becomes a row by itself (power, below). Reach is what stands in the rules: whatever flies or carries somebody goes on until its tick is over, so it may come a little further, never less far */
const Reach = a => ['Reach', far(a.range)], Radius = a => ['Radius', far(a.r)], Width = a => ['Width', far(2 * a.r)], dashing = () => ['Width', far(2 * SAME.dash.r)], after = z => ['Delay', sec(z.first)], lasts = z => ['Lasts', sec(z.life)];
/** Slot by slot. kind: how you aim it and whom it meets. sort: what weakens its harm: 'magic' (magic resistance) or 'physical' (armour). text: what it does, 105 letters at most. rows: what grows. same: what does not */
const POWERS = {
  garrun: [
    { kind: LINE, sort: 'magic', text: 'A ridge of stone tears forward. It hurts and slows every enemy in its way.', rows: [Damage], same: a => [['Slow', slow(SAME.shockwave)], Reach(a), Width(a)] },
    { kind: LINE, sort: 'magic', text: 'Charge to where you point and stun every enemy on the way. You slip past a tree, but walls stop you.', rows: [Damage, Stun], same: a => [Reach(a), dashing()] },
    { kind: 'On yourself', text: 'A shell of rock takes all damage for you until it breaks or its time is up.', rows: [['Shield', whole, 'v']], same: () => [lasts(SAME.stoneskin)] },
    { kind: AROUND, sort: 'magic', text: 'Shatter the ground around you. It hurts and stuns every enemy close by.', rows: [Damage, Stun], same: a => [Radius(a)] }],
  wrenna: [
    { kind: LINE, sort: 'magic', text: 'One arrow that nobody stops. It goes through everything in its path and hurts every enemy.', rows: [Damage], same: a => [Reach(a), Width(a)] },
    { kind: 'In a direction', sort: 'physical', text: 'Roll out of the way. Your next arrow hits harder. You slip past a tree, but walls stop you.', rows: [['Next arrow', more(whole), 'v']], same: a => [Reach(a)] },
    { kind: 'On yourself', text: 'Your hands fly. For a few seconds you shoot much faster.', rows: [['Attack speed', more(pc), 'v']], same: () => [lasts(SAME.quickdraw)] },
    { kind: SPOT, sort: 'magic', text: `${Word(volleys)} volleys fall on the spot, one after the other. Each one slows.`, rows: [['Each volley', whole, 'v', 1], all(volleys)], same: a => [['Slow', slow(SAME.arrows)], lasts(SAME.arrows), Reach(a), Radius(a)] }],
  cindra: [
    { kind: FIRST, sort: 'magic', text: 'Bursts on the first enemy it touches, or where it ends, and burns everyone close by.', rows: [Damage], same: a => [Reach(a), Radius(a)] },
    { kind: SPOT, sort: 'magic', text: 'The ground glows. A moment later a pillar of fire breaks out of it and stuns everyone there.', rows: [Damage, Stun], same: a => [after(SAME.pillar), Reach(a), Radius(a)] },
    { kind: 'In a direction', sort: 'magic', text: 'Blink away, through walls too, and leave burning ground behind. It hurts whoever stays on it.', rows: [['Each ' + sec(SAME.burn.every), whole, 'v', 1], all(strikes(SAME.burn))], same: a => [lasts(SAME.burn), Reach(a), Radius(a)] },
    { kind: SPOT, sort: 'magic', text: 'Call down a meteor. It takes its time, so hit those who cannot run or did not look up.', rows: [Damage], same: a => [['Stun', sec(SAME.starfall.stun)], after(SAME.starfall), Reach(a), Radius(a)] }],
  maelis: [
    { kind: 'On a spot \u00b7 every friend there', text: 'A wave breaks on the spot and heals every friend it reaches, creeps and yourself too.', rows: [Heal()], same: a => [Reach(a), Radius(a)] },
    { kind: FIRST, sort: 'magic', text: 'A current that roots the first enemy it meets. They cannot walk, but can attack, cast and blink.', rows: [Damage, ['Root', sec, 'v2']], same: a => [Reach(a), Width(a)] },
    { kind: 'At a friend, or yourself', text: 'A bubble takes all damage for a friend until it breaks, and makes them walk faster.', rows: [['Shield', whole, 'v', SAME.bubble.spell]], same: a => [lasts(SAME.bubble), ['Movement speed', '+' + pc(SAME.bubble.haste)], Reach(a)] },
    { kind: AROUND, sort: 'magic', text: 'A storm goes where you go. It hurts and slows enemies, and heals you and your friends by just as much.', rows: [['Each second', whole, 'v', 1], all(strikes(SAME.monsoon) * SAME.monsoon.every)], same: a => [['Slow', pc(SAME.monsoon.slow)], Radius(a), lasts(SAME.monsoon)] }],
  sable: [
    { kind: 'At an enemy', sort: 'magic', text: 'Appear behind an enemy and slow them. One blow of your blade comes on top of this damage.', rows: [Damage], same: a => [['Slow', slow(SAME.shadowstep)], Reach(a)] },
    { kind: 'Always on', text: 'Strike nobody and use no power: you turn invisible and heal. Blows from behind hit harder.', rows: [['Blows from behind', more(pc), 'v'], ['Invisible after', sec, 'v2'], ['Heals you/s', x => '+' + thin(x), 'v3']], same: () => [['Speed while invisible', '+' + pc(N.ms)], ['Towers see you within', far(N.see)], ['Being hit', 'does not end it']] },
    { kind: AROUND, sort: 'magic', text: 'Knives, then smoke all round you. Enemies in it are slow and cannot use powers. You are invisible in it.', rows: [Damage, ['Lasts', sec, 'v2'], ['Slow', pc, 'v3']], same: a => [Radius(a)] },
    { kind: 'At an enemy', sort: 'magic', text: 'The less health they have left, the deeper it cuts. Kill a hero with it and it is ready again.', rows: [Damage, ['Of missing health', more(pc), 'v2', 1]], same: a => [Reach(a), ['After a kill', 'ready in ' + sec(SAME.finalcut.again)]] }],
  solenne: [
    { kind: 'At an enemy', sort: 'magic', text: `A barbed note that slows, then stings ${word(SAME.thorn.stings)} times, once a second.`, rows: [['At once', whole, 'v', 1], ['Each sting', whole, 'v2', 1], ['In all', whole, (a, i) => a.v[i] + a.v2[i] * SAME.thorn.stings, 1]], same: a => [['Slow', slow(SAME.thorn)], Reach(a)] },
    { kind: 'In a direction', text: 'Vanish, and step out of the air where you point. Walls and trees do not stop you.', rows: [], same: a => [Reach(a)] },
    { kind: AROUND, sort: 'magic', text: 'A piercing scream. It hurts every enemy around you at once.', rows: [Damage], same: a => [Radius(a)] },
    { kind: LINE, sort: 'magic', text: 'A wall of sound that grows wider as it goes and hurls every enemy back.', rows: [Damage], same: a => [Reach(a), ['Width', `${far(2 * SAME.crescendo.from)} to ${far(2 * a.r)}`], ['Hurls back', far(thrown(SAME.crescendo))]] }],
  tamaya: [
    { kind: LINE, sort: 'magic', text: 'A rolling line of sparks burns every enemy in front of you.', rows: [Damage], same: a => [Reach(a), Width(a)] },
    { kind: SPOT, sort: 'magic', text: 'A buried firework. It goes off after a beat and stuns whoever stands there.', rows: [Damage, Stun], same: a => [after(SAME.shell), Reach(a), Radius(a)] },
    { kind: 'Always on', text: 'Every power you use makes you attack and walk faster for a while, and that stacks.', rows: [['Attack speed', more(pc), 'v'], ['Movement speed', more(pc), 'v2']], same: () => [['Stacks up to', SAME.fever.most + ' times'], lasts(SAME.fever)] },
    { kind: 'At an enemy', sort: 'magic', text: 'One rocket for one enemy. It never misses, and it hits very hard.', rows: [Damage], same: a => [Reach(a)] }],
  zeus: [
    { kind: 'At an enemy \u00b7 leaps on', sort: 'magic', text: 'Lightning leaps from enemy to enemy, a little weaker each time.', rows: [Damage, ['Enemies', num, 'v2']], same: a => [Reach(a), ['Leaps up to', far(a.r)], ['Each leap', pc(1 - Ab.ARC.weaker) + ' weaker']] },
    { kind: 'At an enemy', sort: 'magic', text: 'A bolt out of the sky. It stuns for a moment and lights up the place, even in the fog.', rows: [Damage], same: a => [['Stun', sec(a.v2[0])], Reach(a), ['Lights up', 'for ' + sec(SAME.thunderbolt.seeT)]] },
    { kind: 'In a direction', sort: 'magic', text: 'Leap over their heads, but not over walls. Where you land you hurt and slow every enemy close by.', rows: [Damage, ['Slowed for', sec, 'v2']], same: a => [['Slow', pc(SAME.leap.slow)], Reach(a), Radius(a)] },
    { kind: 'Every enemy hero, anywhere', sort: 'magic', text: 'Lightning comes down on every enemy hero, wherever they hide.', rows: [Damage], same: () => [after(SAME.storm)] }],
  claudia: [
    { kind: LINE, sort: 'magic', text: 'A rolling wave of embers. It burns enemies and heals every friend it passes.', rows: [Damage, Heal('v2')], same: a => [Reach(a), Width(a)] },
    { kind: SPOT, sort: 'magic', text: 'Light a campfire. Every second it burns the enemies around it and heals you and your friends.', rows: [['Damage/s', whole, 'v', 1], all(strikes(SAME.hearth) * SAME.hearth.every), ['Healing/s', whole, 'v2', 1]], same: a => [lasts(SAME.hearth), Reach(a), Radius(a)] },
    { kind: LINE, sort: 'magic', text: 'Dart to where you point and singe every enemy on the way. You slip past a tree, but walls stop you.', rows: [Damage], same: a => [Reach(a), dashing()] },
    { kind: LINE, sort: 'magic', text: 'Sunlight pours from your hand. Sweep it across them. A stun ends it.', rows: [['Each second', whole, 'v', 1], all((a, i) => rays(a.v2[i]) * SAME.flare.every)], same: a => [['Lasts', sec(a.v2[0])], Reach(a), Width(a)] }],
  marina: [
    { kind: FIRST, sort: 'magic', text: 'A rope of water catches the first enemy in its way and drags them to your feet.', rows: [Damage], same: a => [['Slow', slow(SAME.riptide)], Reach(a), Width(a)] },
    { kind: AROUND, sort: 'magic', text: 'Three small whales circle you. They shield you and batter every enemy who comes close.', rows: [['Shield', whole, 'v2'], ['Each hit', whole, 'v', 1], all(strikes(SAME.pod))], same: a => [['Hits', String(strikes(SAME.pod))], lasts(SAME.pod), ['Slow', slow(SAME.pod)], Radius(a)] },
    { kind: AROUND, text: 'A song from the deep. It heals you and your friends, slows enemies and shows the invisible ones.', rows: [Heal(), ['Slowed for', sec, 'v2']], same: a => [['Slow', pc(SAME.song.slow)], Radius(a)] },
    { kind: SPOT, sort: 'magic', text: 'A great whale leaps over you and comes down on the spot. It stuns everyone under it.', rows: [Damage, Stun], same: a => [after(SAME.leviathan), Reach(a), Radius(a)] }],
  gigi: [
    { kind: 'At an enemy', sort: 'magic', text: 'Mark an enemy. When the delay is over it strikes, harder for all damage they took until then.', rows: [Damage, ['Of damage taken', more(pc), 'v2']], same: a => [after(SAME.foretell), Reach(a)] },
    { kind: AROUND, sort: 'physical', text: `${Word(SAME.echoes.sides.length)} echoes of you step off the page and shoot beside you.`, rows: [['Of your damage', pc, 'v']], same: () => [lasts(SAME.echoes), ['Health', pc(SAME.echoes.hp) + ' of yours']] },
    { kind: 'In a direction', sort: 'magic', text: 'Blink away, through walls too. What stays behind bursts a moment later, hurts and slows.', rows: [Damage], same: a => [after(SAME.afterimage), ['Slow', slow({ slow: SAME.afterimage.slow, slowT: a.v2[0] })], Reach(a), Radius(a)] },
    { kind: AROUND, text: 'For a few seconds neither you nor any hero of your side near you can die. Then all of you are healed.', rows: [['Lasts', sec, 'v2'], Heal()], same: a => [Radius(a)] }],
  rowan: [
    { kind: SPOT, sort: 'magic', text: 'Thorns shoot up in a ring. Enemies inside cannot walk out, and other enemies cannot walk in.', rows: [Damage, ['Lasts', sec, 'v2']], same: a => [Reach(a), Radius(a)] },
    { kind: 'Anywhere on the map', text: 'Stand still, and the roots carry you anywhere, with the trees beside you. A stun ends it.', rows: [], same: () => [['Stand still', sec(G.walk)], ['Reach', 'the whole map']] },
    { kind: AROUND, sort: 'physical', text: 'Young trees wake and fight at your side. Leave them, and they march down the lane.', rows: [['Trees', num, 'v'], ['Each hit', whole, 'v2'], ['Health of each', whole, 'v3']], same: () => [['Lasts', sec(G.life)], ['One hit every', sec(G.bat)], ['Against heroes', pc(SOFT[K.MELEE])]] },
    { kind: 'By itself \u00b7 the nearest first', sort: 'magic', text: 'A shining stag leaps to the nearest enemy your side sees, then on and on. Each one is hit once.', rows: [Damage, ['Enemies', num, 'v2']], same: () => [['Each leap', pc(G.grow - 1) + ' harder'], ['Reach', 'all your side sees']] }],
  bones: [
    { kind: 'In a direction \u00b7 the first hero', sort: 'magic', text: 'A fist of fire flies through soldiers and bursts on a hero. The ground behind it burns.', rows: [Damage, ['Trail/s', whole, 'v2', 1]], same: a => [['The trail lasts', sec(FIST.burn)], Reach(a), Width(a), ['Radius', far(FIST.burst)]] },
    { kind: LINE, sort: 'magic', text: 'Become a wave that nothing can hurt. It sweeps enemies along and heals you and your friends.', rows: [Damage, Heal('v2')], same: a => [['Slow', slow(SURGE)], Reach(a), Width(a)] },
    { kind: SPOT, sort: 'magic', text: 'Two hands of stone rise and clap. Everyone between them is pushed together and stunned.', rows: [Damage, Stun], same: a => [after({ first: CLAP.up }), Reach(a), Radius(a)] },
    { kind: SPOT, sort: 'magic', text: 'A whirlwind follows your hand and hurls enemies about. Feed it your fire, water and stone.', rows: [['Each second', whole, 'v', 1], ['The fall', whole, 'v3', 1]], same: a => [['Lasts', sec(a.v2[0])], Reach(a), Radius(a), ['Fire', '+' + pc(WINDS.fire - 1)], ['Water', WINDS.water === 1 ? 'heals as much' : 'heals ' + pc(WINDS.water)], ['Stone', 'stuns ' + sec(WINDS.stone)]] }],
};
const PLAIN = { [AIM.DIR]: 'In a direction', [AIM.POINT]: 'On a spot', [AIM.SELF]: 'On yourself', [AIM.ENEMY]: 'At an enemy', [AIM.ALLY]: 'At a friend, or yourself', [AIM.PASSIVE]: 'Always on', [AIM.MAP]: 'Anywhere on the map' };

/** a hero nobody plays yet */
const fresh = h => { const u = new Unit(); u.hero = h; Sim.prototype.recalc.call(null, u); return u; };
/** a power as you would have it at a rank. u itself stays as it is */
const at = (u, s, rank) => { const v = Object.create(u); v.ranks = u.ranks.map((r, i) => i === s ? rank : r); Ab.powers(v); return v.ab[s]; };
/** talents for this power that can still be had */
const later = (u, s, name) => TALENTS.flatMap((l, i) => HEROES[u.hero].tal[i].flatMap(([t, add], k) => add.s !== s || u.tal[i] === k || u.tal[i] === 2 ? [] : [{ at: u.tal[i] < 0 ? l : LATE + i, text: t.replace(new RegExp(` ${name}(?=.)`), '').replace(/^-/, '\u2212') }]));

/** how far a power reaches on the ground, in paces, or 0: the ring one sees while one aims */
export const reach = (u, s) => { const a = Ab.info(u, s); return a.range || a.r || 0; };
/** The card of a power. u: whose, a unit or the number of a hero nobody plays yet, s: the slot. As long as Old Fenmaw's fall blesses somebody all harm of their powers is higher, and the green mark counts that in */
export function power(u, s) {
  const who = typeof u === 'number' ? fresh(u) : u, d = HEROES[who.hero], a = Ab.info(who, s), on = a.aim !== AIM.PASSIVE, f = POWERS[d.key]?.[s] || { kind: PLAIN[a.aim], text: a.desc, rows: [], same: () => [] }, top = a.mana.length, R = Array.from({ length: top }, (_, i) => at(who, s, i + 1)), rank = who.ranks[s], T = Ab.talents(who).filter(t => t.s === s), n = who.hero * 4 + s;
  const row = ([name, how, k, spell = 0]) => { const by = (1 + who.spell * spell) * (spell === 1 && who.blessT > 0 && !name.startsWith('Heal') ? BLESS : 1) - 1, t = T.reduce((x, q) => x + (q[k] || 0), 0); return { name, v: R.map((p, i) => how((typeof k === 'function' ? k(p, i) : k === 'range' ? p.range : p[k][i]) * (1 + by))), plus: name === 'In all' ? '' : [t && signed(how, t), by && '+' + pc(by)].filter(Boolean).join(' ') }; };
  const grows = R.some(p => p.range !== R[0].range), rows = [...f.rows, ...(grows ? [['Reach', far, 'range']] : [])].map(row); if (on) { const t = T.reduce((x, q) => x + (q.cd || 0), 0); rows.push({ name: 'Cooldown', v: a.cd.map(c => sec(c * (1 - who.cdr))), plus: [t && signed(sec, t), who.cdr && '\u2212' + pc(who.cdr)].filter(Boolean).join(' ') }, row(['Mana', whole, 'mana'])); }
  let from = 0; if (rank < top && (who !== u || rank >= rankCap(s, who.level))) for (from = 1; from < MAX_LEVEL && rankCap(s, from) <= rank;) from++;
  return { icon: (who.hero < 7 ? 0 : 12) + n /* as ICON in hud.js */, name: a.name, slot: s, level: who === u ? rank : null, top, can: who === u && who.points > 0 && rank < rankCap(s, who.level), from, always: !on, kind: f.kind, sort: f.sort || '', text: f.text, rows, same: f.same(a).filter(q => !grows || q[0] !== 'Reach'), later: later(who, s, a.name) };
}

// ---------------------------------------------------------------- what you can buy
/** What a thing can add: its name in a hero, how it is called, how the thing says it, and how the hero says what they have of it. Speeds are rounded down to fives, as in the shop */
const GIVES = {
  ms: ['ms', 'movement speed', more(far), far], dmg: ['dmg', 'damage', more(num), whole], hp: ['maxhp', 'health', more(num), whole], hpr: ['hpr', 'health a second', more(num), tenth], mp: ['maxmp', 'mana', more(num), whole], mpr: ['mpr', 'mana a second', more(num), tenth],
  arm: ['armor', 'armour', more(num), tenth], str: ['str', 'strength', more(num)], agi: ['agi', 'agility', more(num)], int: ['int', 'intelligence', more(num)], as: ['aspd', 'attack speed', more(pc), x => pc(1 + x)], rng: ['rng', 'attack range', more(far), far], amp: ['spell', 'spell power', more(pc), pc],
  cdr: ['cdr', 'faster cooldowns', pc, x => `${pc(x)}, at most ${pc(SOONEST)}`], mr: ['mres', 'magic resistance', more(pc), pc], ls: ['ls', 'lifesteal', pc, pc], crit: ['crit', 'critical blows', more(pc), x => `${pc(x)}, for ${pc(CRIT)} damage`],
};
/** what n points of an attribute bring this hero: the two that matter most to them, in the words of the stats page */
const brings = (u, k, n) => { const L = worth(k, n, HEROES[u.hero].main), last = L.at(-1); return [L[0], last[0] === 'Damage' ? last : L[1]].map(([name, much, sign]) => `${much}${sign} ${name.toLowerCase()}`).join(', '); };
/** What a second one would do, found by trying it on. Critical blows and magic resistance take their part of what is left, so a second one is worth a little less: they say where it would bring you. it.p: it also does something by itself, and that counts once */
function twice(u, i) {
  const it = ITEMS[i], bag = u.items.filter(t => t !== i), wear = n => { const v = Object.create(u); v.items = [...bag, ...Array(n).fill(i)]; Sim.prototype.recalc.call(null, v); return v; }, a = wear(1), b = wear(2), K = Object.keys(it.s), also = it.p ? ' What it does counts once.' : '', adds = k => b[GIVES[k][0]] - a[GIVES[k][0]] > 1e-9, yes = K.filter(adds), no = K.filter(k => !adds(k)), say = (k, n) => GIVES[k][2](it.s[k] * n) + ' ' + GIVES[k][1];
  if (!yes.length) return ['none', i ? 'It adds nothing to the first one.' : 'One pair is all you can wear.']; if (no.length) return ['part', `${list(yes.map(k => say(k, 1)))}. ${no.map((k, j) => (j ? 'no ' : 'No ') + (k === 'amp' ? 'more ' : '') + GIVES[k][1]).join(', ')}.${also}`];
  const mult = yes.filter(k => k === 'mr' || k === 'crit'), sum = yes.filter(k => !mult.includes(k)), L = mult.map(k => { const [q, name] = GIVES[k]; return `${name[0].toUpperCase()}${name.slice(1)} ${k === 'crit' ? 'go' : 'goes'} from ${pc(a[q])} to ${pc(b[q])}.`; }); if (sum.length) L.unshift(`Two give ${list(sum.map(k => say(k, 2)))}.`); return [it.p ? 'part' : mult.length ? 'less' : 'full', L.join(' ') + also];
}
/** The card of thing number i of ITEMS for a hero. k: its place in the bag, sim: the match, which knows what it brings now */
export function thing(u, i, k = -1, sim = null) {
  const it = ITEMS[i], two = twice(u, i), hint = (it.one || '').replace(/ ?A second one[^.]*\./, '');
  return { name: it.name, cost: it.cost, have: u.items.filter(t => t === i).length, sell: Math.round(sim && sim.brings && u.items[k] === i ? sim.brings(u, k) : it.cost * GOLD.sell),
    gives: Object.entries(it.s).map(([q, x]) => { const [key, name, how, mine] = GIVES[q]; return [how(x), name, mine ? 'yours: ' + mine(u[key]) : brings(u, q, x)]; }), does: (typeof it.by === 'function' ? it.by(it.e, it.s) : it.by) || null, hint: hint === two[1] ? '' : hint, twice: two };
}
