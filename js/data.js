// Every number a designer would want to tune lives here. How big everything is stands in sizes.js.
import SIZES from './sizes.js';
export const K = { HERO: 0, MELEE: 1, RANGED: 2, SIEGE: 3, BOAR: 4, BRUTE: 5, BOSS: 6, TOWER: 7, RAX: 8, CORE: 9, FOUNTAIN: 10 };
/** MAP: any spot on the whole map */
export const AIM = { DIR: 0, POINT: 1, SELF: 2, ENEMY: 3, ALLY: 4, PASSIVE: 5, MAP: 6 };
export const TEAM_NAME = ['Sunreach', 'Duskmere', 'The Wilds'];
export const TEAM_COL = ['#f0b23e', '#8d6cf0', '#a8b86a'];
const { DIR, POINT, SELF, ENEMY, ALLY, PASSIVE, MAP } = AIM;

// ability: aim, range (one number, or one for every rank), r (radius, or half of how wide), run (how far a wave runs out after its range, r if nothing is said), mana, cd per rank, v main value, v2 secondary
// through: so many paces a charge goes on behind the enemy it is aimed at
// main: the attribute that adds to their damage ('all': each of them, but less). at: strength, agility and intelligence at level 1, up: what every level adds. dmg, arm: before attributes. ps: how fast a throw flies, 0 for a blade
// might, much: what one hero's damage is multiplied with, and which values of his powers are damage. alone: no bot is dealt this one
// skills: which power a bot takes with each of its 15 points. tal: the two talents at each level of TALENTS, the left one and the right one: what it says, and what it adds to the hero (as in ITEMS) or to power s
export const HEROES = [
  { key: 'garrun', name: 'Garrun', title: 'the Stone Warden', role: 'Tank · Initiator', blurb: 'Charges in, stuns everyone, refuses to fall over.', lane: 'side', color: [1.2, .9, .5],
    main: 'str', at: [26, 18, 15], up: [3.8, 1.5, 1.7], dmg: 34, arm: 1.5, rng: 2.5, ms: 5.7, ps: 0, build: [0, 2, 15, 8, 11, 19, 17], skills: [0, 1, 0, 2, 0, 3, 0, 1, 1, 1, 2, 3, 2, 2, 3],
    tal: [[['+200 health', { hp: 200 }], ['+45 Shockwave damage', { s: 0, v: 45 }]], [['+6 armour', { arm: 6 }], ['+12 strength', { str: 12 }]], [['+200 Stoneskin shield', { s: 2, v: 200 }], ['-4 s Bull Rush cooldown', { s: 1, cd: -4 }]], [['+150 Worldbreaker radius', { s: 3, r: 2.5 }], ['-25 s Worldbreaker cooldown', { s: 3, cd: -25 }]]],
    ab: [
      { name: 'Shockwave', point: 0.35, aim: DIR, range: 12, r: 2.5, run: 1.7, mana: [80, 90, 100, 110], cd: [11, 10, 9, 8], v: [100, 175, 250, 325], desc: 'A ridge of stone tears forward, damaging and slowing everything in line.' },
      { name: 'Bull Rush', point: 0.3, aim: DIR, range: [12, 14, 16, 18], r: 1.8, through: 4, mana: [90, 95, 100, 105], cd: [17, 15.5, 14, 12.5], v: [70, 130, 190, 250], v2: [1, 1.2, 1.4, 1.6], desc: 'Charge to where you point, farther with every rank, and stun enemies you crash through.' },
      { name: 'Stoneskin', point: 0.1, aim: SELF, range: 0, r: 0, mana: [70, 75, 80, 85], cd: [18, 16, 14, 12], v: [160, 260, 360, 460], desc: 'A shell of rock absorbs damage for 6 seconds.' },
      { name: 'Worldbreaker', point: 0.45, aim: SELF, range: 0, r: 7.5, mana: [150, 200, 250], cd: [90, 75, 60], v: [220, 360, 500], v2: [1.6, 2.1, 2.6], desc: 'Shatter the ground around you, stunning every enemy nearby.' }] },
  { key: 'wrenna', name: 'Wrenna', title: 'the Longshot', role: 'Carry · Ranged', blurb: 'Fragile early, terrifying late. Stay at the edge of the fight.', lane: 'side', color: [.8, 1.3, .5],
    main: 'agi', at: [19, 22, 15], up: [2, 3.1, 1.7], dmg: 27, arm: -1.5, rng: 10.5, ms: 5.7, ps: 28, build: [0, 1, 5, 13, 9, 20, 6], skills: [0, 2, 0, 1, 0, 3, 0, 2, 2, 2, 1, 3, 1, 1, 3],
    tal: [[['+20 damage', { dmg: 20 }], ['+180 health', { hp: 180 }]], [['+25% attack speed', { as: .25 }], ['-2 s Tumble cooldown', { s: 1, cd: -2 }]], [['+90 attack range', { rng: 1.5 }], ['+100 Piercing Shot damage', { s: 0, v: 100 }]], [['+20% lifesteal', { ls: .2 }], ['+40 Rain of Arrows damage', { s: 3, v: 40 }]]],
    ab: [
      { name: 'Piercing Shot', point: 0.35, aim: DIR, range: 19, r: 2.1, run: 1, mana: [70, 80, 90, 100], cd: [10, 9, 8, 7], v: [90, 150, 210, 270], desc: 'One arrow through everything in its path.' },
      { name: 'Tumble', point: 0.05, aim: DIR, range: [8, 9.7, 11.3, 13], r: 0, mana: [40, 40, 40, 40], cd: [10, 8.5, 7, 5.5], v: [30, 60, 90, 120], desc: 'Roll away, farther with every rank. Your next attack hits harder.' },
      { name: 'Quickdraw', point: 0.05, aim: SELF, range: 0, r: 0, mana: [60, 70, 80, 90], cd: [18, 16, 14, 12], v: [.6, .9, 1.2, 1.5], desc: 'Greatly increased attack speed for 5 seconds.' },
      { name: 'Rain of Arrows', point: 0.35, aim: POINT, range: 18, r: 5.5, mana: [150, 200, 250], cd: [80, 65, 50], v: [65, 105, 145], desc: 'Five volleys hammer an area and slow anyone inside.' }] },
  { key: 'cindra', name: 'Cindra', title: 'the Ashcaller', role: 'Mage · Burst', blurb: 'Aim well and entire teams vanish. Miss and you run.', lane: 'mid', color: [1.6, .6, .2],
    main: 'int', at: [18, 14, 23], up: [2.2, 1.5, 3], dmg: 23, arm: -.5, rng: 11, ms: 5.6, ps: 22, build: [0, 3, 16, 14, 7, 2, 18], skills: [0, 1, 0, 2, 0, 3, 0, 1, 1, 1, 2, 3, 2, 2, 3],
    tal: [[['+250 mana', { mp: 250 }], ['+8% spell power', { amp: .08 }]], [['-1.5 s Fireball cooldown', { s: 0, cd: -1.5 }], ['+180 health', { hp: 180 }]], [['+90 Fireball damage', { s: 0, v: 90 }], ['+0.7 s Cinder Pillar stun', { s: 1, v2: .7 }]], [['+200 Starfall damage', { s: 3, v: 200 }], ['-30 s Starfall cooldown', { s: 3, cd: -30 }]]],
    ab: [
      { name: 'Fireball', point: 0.25, aim: DIR, range: 15, r: 3.6, mana: [90, 100, 110, 120], cd: [9, 8.5, 8, 7.5], v: [85, 155, 225, 295], desc: 'Explodes on the first enemy it touches.' },
      { name: 'Cinder Pillar', point: 0.35, aim: POINT, range: 13, r: 3.8, mana: [95, 105, 115, 125], cd: [13, 12, 11, 10], v: [75, 135, 195, 255], v2: [1.2, 1.5, 1.8, 2.1], desc: 'After a short delay a pillar of fire erupts and stuns.' },
      { name: 'Flicker', point: 0.2, aim: DIR, range: [11, 13.3, 15.7, 18], r: 2.6, mana: [70, 65, 60, 55], cd: [17, 14, 11, 8], v: [30, 45, 60, 75], desc: 'Blink away, farther with every rank, and leave burning ground behind.' },
      { name: 'Starfall', point: 0.3, aim: POINT, range: 24, r: 6, mana: [200, 280, 360], cd: [95, 80, 65], v: [320, 490, 660], desc: 'Call down a meteor. It is slow, large and final.' }] },
  { key: 'maelis', name: 'Maelis', title: 'the Tidemender', role: 'Support · Healer', blurb: 'Keeps the team standing and holds enemies still.', lane: 'side', color: [.3, 1.3, 1.3],
    main: 'int', at: [21, 14, 23], up: [2.8, 1.6, 2.8], dmg: 26, arm: 1, rng: 10, ms: 5.6, ps: 20, build: [0, 3, 20, 4, 23, 21, 2], skills: [0, 1, 0, 2, 0, 3, 0, 1, 1, 1, 2, 3, 2, 2, 3],
    tal: [[['+200 health', { hp: 200 }], ['+60 Mending Tide healing', { s: 0, v: 60 }]], [['+25 movement speed', { ms: .42 }], ['+150 Bubble Ward shield', { s: 2, v: 150 }]], [['+0.8 s Undertow hold', { s: 1, v2: .8 }], ['-3 s Mending Tide cooldown', { s: 0, cd: -3 }]], [['+35 Monsoon healing and damage', { s: 3, v: 35 }], ['-30 s Monsoon cooldown', { s: 3, cd: -30 }]]],
    ab: [
      { name: 'Mending Tide', point: 0.2, aim: POINT, range: 12, r: 5, mana: [90, 105, 120, 135], cd: [11, 10, 9, 8], v: [110, 185, 260, 335], desc: 'A wave of water heals allies where it lands.' },
      { name: 'Undertow', point: 0.3, aim: DIR, range: 14, r: 2, run: 1.4, mana: [90, 95, 100, 105], cd: [13, 12, 11, 10], v: [80, 140, 200, 260], v2: [1.4, 1.8, 2.2, 2.6], desc: 'Roots the first enemy caught in the current.' },
      { name: 'Bubble Ward', point: 0.2, aim: ALLY, range: 12, r: 0, mana: [80, 90, 100, 110], cd: [14, 12.5, 11, 9.5], v: [110, 190, 270, 350], desc: 'Shield an ally and speed them up for 5 seconds.' },
      { name: 'Monsoon', point: 0.3, aim: SELF, range: 0, r: 8.5, mana: [180, 240, 300], cd: [95, 80, 65], v: [45, 65, 85], desc: 'A storm follows you for 6 seconds, healing allies and drowning enemies.' }] },
  { key: 'sable', name: 'Sable', title: 'the Nightblade', role: 'Assassin · Melee', blurb: 'Finds the weakest hero, ends the argument, disappears.', lane: 'side', color: [1, .6, 1.5],
    main: 'agi', at: [21, 24, 16], up: [2.2, 2.45, 1.5], dmg: 28, arm: -1, rng: 2.5, ms: 6.1, ps: 0, build: [0, 1, 6, 9, 5, 2, 15], skills: [0, 1, 0, 2, 1, 3, 1, 1, 0, 0, 2, 3, 2, 2, 3],
    tal: [[['+10 agility', { agi: 10 }], ['+180 health', { hp: 180 }]], [['-2 s Shadowstep cooldown', { s: 0, cd: -2 }], ['+60 Shadowstep damage', { s: 0, v: 60 }]], [['+20% damage from behind', { s: 1, v: .2 }], ['+1 s Smoke Bomb', { s: 2, v2: 1 }]], [['-15 s Final Cut cooldown', { s: 3, cd: -15 }], ['+150 Final Cut damage', { s: 3, v: 150 }]]],
    ab: [
      { name: 'Shadowstep', point: 0.25, aim: ENEMY, range: [11, 13, 15, 17], r: 0, mana: [70, 75, 80, 85], cd: [12, 10.5, 9, 7.5], v: [70, 125, 180, 235], desc: 'Appear behind an enemy and strike, from farther away with every rank.' },
      { name: 'Nightcloak', aim: PASSIVE, range: 0, r: 0, mana: [0, 0, 0, 0], cd: [0, 0, 0, 0], v: [.2, .28, .36, .45], v2: [5, 4, 3, 2], v3: [.005, .008, .011, .014], desc: 'Always on. Do nothing for a moment and nobody sees you. Blows from behind hit harder.' },
      { name: 'Smoke Bomb', point: 0.2, aim: SELF, range: 0, r: 5, mana: [75, 85, 95, 105], cd: [18, 17, 16, 15], v: [45, 85, 125, 165], v2: [4, 4.5, 5, 5.5], v3: [.15, .2, .25, .3], desc: 'Knives, then smoke all round you. Enemies in it cannot use powers. You vanish in it.' },
      { name: 'Final Cut', point: 0.2, aim: ENEMY, range: 4.5, r: 0, mana: [110, 150, 190], cd: [70, 55, 40], v: [180, 280, 380], v2: [.25, .33, .41], desc: "Damage grows with the target's missing health. Resets if it kills." }] },
  { key: 'solenne', name: 'Solenne', title: 'the Midnight Aria', role: 'Assassin · Caster', blurb: 'Blink in, scream, blink out. One perfect note clears a lane.', lane: 'mid', color: [1.6, .35, .85],
    main: 'int', at: [20, 18, 22], up: [2.5, 2, 2.8], dmg: 27, arm: 0, rng: 9.2, ms: 5.9, ps: 24, build: [0, 3, 23, 16, 11, 7, 2], skills: [2, 1, 2, 0, 2, 3, 2, 0, 0, 0, 1, 3, 1, 1, 3],
    tal: [[['+60 Thorn Note damage', { s: 0, v: 60 }], ['+25 movement speed', { ms: .42 }]], [['+180 Stage Exit range', { s: 1, range: 3 }], ['+200 health', { hp: 200 }]], [['+80 High C damage', { s: 2, v: 80 }], ['-2 s High C cooldown', { s: 2, cd: -2 }]], [['+220 Crescendo damage', { s: 3, v: 220 }], ['-35 s Crescendo cooldown', { s: 3, cd: -35 }]]],
    ab: [
      { name: 'Thorn Note', point: 0.25, aim: ENEMY, range: 10.5, r: 0, mana: [80, 90, 100, 110], cd: [12, 10, 8, 6], v: [50, 80, 110, 140], v2: [25, 40, 55, 70], desc: 'A barbed note that slows, then stings for 6 seconds.' },
      { name: 'Stage Exit', point: 0.2, aim: DIR, range: [16, 18, 20, 22], r: 0, mana: [60, 55, 50, 45], cd: [12, 10, 8, 6], v: [1, 1, 1, 1], desc: 'Vanish and reappear where you point. Every rank takes you farther.' },
      { name: 'High C', point: 0.1, aim: SELF, range: 0, r: 6.4, mana: [100, 110, 120, 130], cd: [7.5, 7, 6.5, 6], v: [90, 170, 250, 330], desc: 'A piercing scream hits every enemy around you.' },
      { name: 'Crescendo', point: 0.45, aim: DIR, range: 15, r: 3.4, mana: [200, 300, 400], cd: [100, 85, 70], v: [290, 430, 580], desc: 'A widening wall of sound that hurls enemies back.' }] },
  { key: 'tamaya', name: 'Tamaya', title: 'the Firework Witch', role: 'Mage · Finisher', blurb: 'Cast fast, attack faster, then point at someone and end the show.', lane: 'mid', color: [1.5, .5, .8],
    main: 'int', at: [17, 14, 22], up: [1.9, 1.4, 2.6], dmg: 21, arm: -.5, rng: 8.5, ms: 5.6, ps: 23, build: [0, 3, 7, 18, 10, 14, 16], skills: [0, 1, 0, 2, 0, 3, 0, 1, 1, 1, 2, 3, 2, 2, 3],
    tal: [[['+250 mana', { mp: 250 }], ['+20 damage', { dmg: 20 }]], [['+90 attack range', { rng: 1.5 }], ['+180 health', { hp: 180 }]], [['+0.6 s Ground Shell stun', { s: 1, v2: .6 }], ['+80 Sparkler Line damage', { s: 0, v: 80 }]], [['+250 Grand Finale damage', { s: 3, v: 250 }], ['+20% Festival Fever speed', { s: 2, v: .2 }]]],
    ab: [
      { name: 'Sparkler Line', point: 0.35, aim: DIR, range: 14, r: 2.5, run: 2.1, mana: [90, 100, 110, 120], cd: [10, 9.5, 9, 8.5], v: [80, 150, 220, 290], desc: 'A rolling line of sparks burns everything in front of you.' },
      { name: 'Ground Shell', point: 0.35, aim: POINT, range: 12.5, r: 3.6, mana: [90, 100, 110, 120], cd: [8.5, 8.5, 8.5, 8.5], v: [75, 130, 185, 240], v2: [1.3, 1.6, 1.9, 2.2], desc: 'A buried firework goes off after a beat and stuns.' },
      { name: 'Festival Fever', aim: PASSIVE, range: 0, r: 0, mana: [0, 0, 0, 0], cd: [0, 0, 0, 0], v: [.25, .4, .55, .7], v2: [.05, .06, .07, .08], desc: 'Always on. Each spell you cast makes you attack and move faster, up to three times.' },
      { name: 'Grand Finale', point: 0.3, aim: ENEMY, range: 11, r: 0, mana: [250, 380, 510], cd: [80, 65, 50], v: [430, 620, 820], desc: 'One rocket, one target, enormous damage.' }] },
  { key: 'zeus', name: 'Zeus', title: 'the Sky Father', role: 'Mage · Burst', blurb: 'Nobody on the map can hide from him. Keep your distance.', lane: 'mid', color: [.55, .95, 1.7],
    main: 'int', at: [20, 14, 23], up: [2.7, 1.5, 2.9], dmg: 28, arm: 0, rng: 7, ms: 5.6, ps: 26, build: [0, 3, 14, 10, 7, 11, 2], skills: [0, 1, 0, 2, 0, 3, 0, 1, 1, 1, 2, 3, 2, 2, 3],
    tal: [[['+200 health', { hp: 200 }], ['+25 movement speed', { ms: .42 }]], [['+30 Sky Chain damage', { s: 0, v: 30 }], ['+90 attack range', { rng: 1.5 }]], [['+0.4 s Thunderbolt stun', { s: 1, v2: .4 }], ["-3 s Eagle's Leap cooldown", { s: 2, cd: -3 }]], [['+150 Storm of Olympus damage', { s: 3, v: 150 }], ['-35 s Storm of Olympus cooldown', { s: 3, cd: -35 }]]],
    ab: [
      { name: 'Sky Chain', point: 0.2, aim: ENEMY, range: 11, r: 6, mana: [65, 70, 75, 80], cd: [4, 3.4, 2.8, 2.2], v: [95, 135, 175, 210], v2: [4, 5, 6, 7], desc: 'Quick lightning that jumps between up to seven enemies.' },
      { name: 'Thunderbolt', point: 0.25, aim: ENEMY, range: 12.5, r: 1.4, mana: [105, 115, 125, 135], cd: [8, 7.5, 7, 6.5], v: [130, 210, 290, 370], v2: [.3, .3, .3, .3], desc: 'A heavy strike from above. Stuns briefly and lights up the spot.' },
      { name: "Eagle's Leap", point: 0.1, aim: DIR, range: [10, 12, 14, 16], r: 3.5, mana: [60, 65, 70, 75], cd: [15, 13, 11, 9], v: [50, 90, 130, 170], v2: [1.4, 1.7, 2, 2.3], desc: 'Leap over their heads, farther with every rank. Landing shocks and slows everyone close.' },
      { name: 'Storm of Olympus', point: 0.45, aim: SELF, range: 0, r: 0, mana: [200, 300, 400], cd: [100, 85, 70], v: [250, 375, 500], desc: 'Lightning strikes every enemy hero, wherever they are on the map.' }] },
  { key: 'claudia', name: 'Claudia', title: 'the Kindled Heart', role: 'Mage · Support', blurb: 'Warm to her friends, a furnace to everyone else. Hold the flare steady.', lane: 'side', color: [1.6, .85, .45],
    main: 'int', at: [21, 17, 22], up: [2.7, 1.8, 2.9], dmg: 25, arm: 0, rng: 10, ms: 5.8, ps: 24, build: [0, 3, 21, 11, 19, 20, 14], skills: [0, 1, 0, 2, 0, 3, 0, 1, 1, 1, 2, 3, 2, 2, 3],
    tal: [[['+50 Ember Wave healing', { s: 0, v2: 50 }], ['+50 Ember Wave damage', { s: 0, v: 50 }]], [['+200 health', { hp: 200 }], ['+10% spell power', { amp: .1 }]], [['+20 Hearth healing a second', { s: 1, v2: 20 }], ['+70 Firefly damage', { s: 2, v: 70 }]], [['+1 s Solar Flare', { s: 3, v2: 1 }], ['-30 s Solar Flare cooldown', { s: 3, cd: -30 }]]],
    ab: [
      { name: 'Ember Wave', point: 0.35, aim: DIR, range: 13, r: 2.5, run: 1.9, mana: [85, 95, 105, 115], cd: [9, 8.5, 8, 7.5], v: [90, 165, 240, 315], v2: [50, 85, 120, 155], desc: 'A rolling wave of embers burns enemies and warms every friend it passes.' },
      { name: 'Hearth', point: 0.25, aim: POINT, range: 10, r: 4.2, mana: [90, 100, 110, 120], cd: [16, 15, 14, 13], v: [28, 44, 60, 76], v2: [18, 28, 38, 48], desc: 'Light a campfire for 6 seconds. It burns enemies and heals friends around it.' },
      { name: 'Firefly', point: 0.2, aim: DIR, range: [11, 13.3, 15.7, 18], r: 1.7, through: 4, mana: [60, 60, 60, 60], cd: [14, 12, 10, 8], v: [70, 120, 170, 220], desc: 'Dart to where you point as a spark, farther with every rank, and singe everyone on the way.' },
      { name: 'Solar Flare', point: 0.25, aim: DIR, range: 17, r: 1.7, mana: [180, 260, 340], cd: [95, 80, 65], v: [160, 240, 320], v2: [2.6, 2.6, 2.6], desc: 'Sunlight pours from your hand for 2.6 seconds. Sweep it across them.' }] },
  { key: 'marina', name: 'Marina', title: 'the Whalesinger', role: 'Mage · Catcher', blurb: 'Pull one of them out of line, then drop a whale on the rest.', lane: 'side', color: [.25, .7, 1.7],
    main: 'str', at: [23, 14, 21], up: [3.4, 1.6, 2.5], dmg: 35, arm: 2.5, rng: 7.5, ms: 5.6, ps: 22, build: [0, 2, 22, 17, 11, 4, 20], skills: [0, 1, 0, 1, 0, 3, 0, 1, 1, 2, 2, 3, 2, 2, 3],
    tal: [[['+200 health', { hp: 200 }], ['+60 Riptide damage', { s: 0, v: 60 }]], [['+180 Riptide range', { s: 0, range: 3 }], ['+100 Pod shield', { s: 1, v2: 100 }]], [['-4 s Deep Song cooldown', { s: 2, cd: -4 }], ['+20 Pod damage', { s: 1, v: 20 }]], [['+0.7 s Leviathan stun', { s: 3, v2: .7 }], ['+200 Leviathan damage', { s: 3, v: 200 }]]],
    ab: [
      { name: 'Riptide', point: 0.3, aim: DIR, range: 13, r: 1.7, run: 1.1, mana: [90, 95, 100, 105], cd: [14, 13, 12, 11], v: [110, 180, 250, 320], desc: 'A rope of water drags the first enemy it catches to your feet.' },
      { name: 'Pod', point: 0.2, aim: SELF, range: 0, r: 3.6, mana: [80, 90, 100, 110], cd: [15, 14, 13, 12], v: [24, 38, 52, 66], v2: [80, 140, 200, 260], desc: 'Three small whales circle you for 7 seconds. They shield you and batter whoever comes close.' },
      { name: 'Deep Song', point: 0.45, aim: SELF, range: 0, r: 9, mana: [90, 105, 120, 135], cd: [14, 13, 12, 11], v: [70, 120, 170, 220], v2: [1.6, 2, 2.4, 2.8], desc: 'A song from the deep heals friends, slows enemies and uncovers anyone in hiding.' },
      { name: 'Leviathan', point: 0.4, aim: POINT, range: 17, r: 6, mana: [200, 280, 360], cd: [100, 85, 70], v: [320, 460, 600], v2: [1.1, 1.4, 1.7], desc: 'A great whale leaps over your head and comes down where you point, stunning everyone under it.' }] },
  { key: 'gigi', name: 'Gigi', title: 'the Page Turner', role: 'Support · Trickster', blurb: 'She has read how this ends, and she is crossing it out.', lane: 'mid', color: [.35, 1.4, .7],
    main: 'all', at: [19, 17, 23], up: [2.3, 1.8, 2.7], dmg: 24, arm: .5, rng: 10, ms: 5.7, ps: 24, build: [0, 3, 18, 10, 11, 7, 23], skills: [0, 1, 0, 2, 0, 3, 0, 1, 1, 1, 2, 3, 2, 2, 3],
    tal: [[['+250 mana', { mp: 250 }], ['+60 Foretell damage', { s: 0, v: 60 }]], [['+120 Revision range', { s: 2, range: 2 }], ['+180 health', { hp: 180 }]], [['+20% Echoes damage', { s: 1, v: .2 }], ['-3 s Foretell cooldown', { s: 0, cd: -3 }]], [['+1.5 s Not the Ending', { s: 3, v2: 1.5 }], ['-35 s Not the Ending cooldown', { s: 3, cd: -35 }]]],
    ab: [
      { name: 'Foretell', point: 0.2, aim: ENEMY, range: 11, r: 0, mana: [80, 90, 100, 110], cd: [10, 9, 8, 7], v: [80, 140, 200, 260], v2: [.2, .26, .32, .38], desc: 'Mark an enemy. Three seconds later their fate arrives, the worse for every wound since.' },
      { name: 'Echoes', point: 0.3, aim: SELF, range: 0, r: 0, mana: [90, 100, 110, 120], cd: [19, 18, 17, 16], v: [.4, .5, .6, .7], desc: 'Two echoes of you step off the page and fight at your side for 8 seconds.' },
      { name: 'Revision', point: 0.2, aim: DIR, range: [11, 13.3, 15.7, 18], r: 3.4, mana: [70, 65, 60, 55], cd: [16, 14, 12, 10], v: [70, 125, 180, 235], v2: [1.5, 1.5, 1.5, 1.5], desc: 'Blink away, farther with every rank. The you that stayed behind bursts a moment later and slows.' },
      { name: 'Not the Ending', point: 0.3, aim: SELF, range: 0, r: 10, mana: [180, 240, 300], cd: [110, 95, 80], v: [150, 250, 350], v2: [3, 4, 5], desc: 'For a few seconds no hero near you can fall. Then all of them are healed.' }] },
  { key: 'rowan', name: 'Rowan', title: 'the Grove Shepherd', role: 'Summoner · Traveller', blurb: 'Wherever a root grows he can be there. He never comes alone.', lane: 'side', color: [1.15, 1.2, .35],
    main: 'all', at: [19, 18, 21], up: [2.3, 2, 2.5], dmg: 24, arm: 0, rng: 10, ms: 5.9, ps: 24, build: [0, 1, 12, 5, 13, 22, 2], skills: [2, 1, 2, 0, 2, 3, 2, 0, 0, 0, 1, 3, 1, 1, 3],
    tal: [[['+20 damage', { dmg: 20 }], ['+200 health', { hp: 200 }]], [['+0.8 s Bramble Ring', { s: 0, v2: .8 }], ['+25% attack speed', { as: .25 }]], [['+150 Treeling health', { s: 2, v3: 150 }], ['-8 s Rootwalk cooldown', { s: 1, cd: -8 }]], [['+10 Treeling damage', { s: 2, v2: 10 }], ['+5 White Stag leaps', { s: 3, v2: 5 }]]],
    ab: [
      { name: 'Bramble Ring', point: 0.3, aim: POINT, range: 11, r: 3, mana: [85, 95, 105, 115], cd: [13, 12, 11, 10], v: [60, 110, 160, 210], v2: [2, 2.5, 3, 3.5], desc: 'Thorns shoot up in a ring. Enemies inside are caught and cannot walk out.' },
      { name: 'Rootwalk', point: 0.2, aim: MAP, range: 0, r: 0, mana: [50, 50, 50, 50], cd: [50, 40, 30, 20], v: [3, 3, 3, 3], desc: 'Point anywhere on the map. Three seconds later you are there, and so are the trees beside you.' },
      { name: 'Wake the Grove', point: 0.4, aim: SELF, range: 0, r: 0, mana: [90, 100, 110, 120], cd: [42, 38, 34, 30], v: [2, 3, 4, 5], v2: [15, 19, 23, 27], v3: [260, 330, 400, 470], desc: 'Young trees wake and fight at your side for 40 seconds. Leave them, and they march down the lane.' },
      { name: 'White Stag', point: 0.4, aim: SELF, range: 0, r: 0, mana: [175, 235, 295], cd: [90, 75, 60], v: [115, 160, 205], v2: [10, 13, 16], desc: 'A shining stag leaps from enemy to enemy across the whole map and strikes harder each time.' }] },
  // alone: no bot is ever dealt him. might: the one number for how much he hurts, by his powers and by what his bolts add. His healing, the hold of the stone hands and the life of the whirlwind do not follow it
  { key: 'bones', name: 'Bonaventure', title: 'the Fourfold Hand', role: 'Mage · Elements', blurb: 'Four elements burned him to the bone. So he had better gloves made.', lane: 'mid', alone: true, might: .8, color: [1.25, 1.05, .75],
    main: 'int', at: [20, 16, 24], up: [2.6, 1.7, 3.1], dmg: 25, arm: 1, rng: 11, ms: 5.8, ps: 26, build: [0, 3, 7, 10, 11, 19, 18], skills: [0, 2, 0, 1, 0, 3, 0, 2, 2, 2, 1, 3, 1, 1, 3],
    tal: [[['+200 health', { hp: 200 }], ['+20 damage', { dmg: 20 }]], [['+60 Furnace Fist damage', { s: 0, v: 60 }], ['-3 s High Water cooldown', { s: 1, cd: -3 }]], [['+0.5 s Slow Clap stun', { s: 2, v2: .5 }], ['+90 attack range', { rng: 1.5 }]], [['+2 s Four Winds', { s: 3, v2: 2 }], ['-25 s Four Winds cooldown', { s: 3, cd: -25 }]]],
    ab: [
      { name: 'Furnace Fist', aim: DIR, range: 20, r: 2, mana: [90, 100, 110, 120], cd: [9, 8.5, 8, 7.5], v: [68, 118, 168, 218], v2: [11, 17, 23, 29], much: ['v', 'v2'], point: .3, desc: 'A burning fist of rock flies through soldiers, bursts on the first hero and leaves a trail of fire.' },
      { name: 'High Water', aim: DIR, range: 10.6, r: 2, mana: [80, 80, 80, 80], cd: [16, 15, 14, 13], v: [40, 70, 100, 130], v2: [63, 101, 139, 176], much: ['v'], point: .15, desc: 'Become a wave. Nothing can hurt you, enemies are swept along, you and your friends are healed.' },
      { name: 'Slow Clap', aim: POINT, range: 15, r: 4, mana: [100, 110, 120, 130], cd: [15, 14, 13, 12], v: [57, 100, 143, 186], v2: [1.1, 1.3, 1.5, 1.7], much: ['v'], point: .25, desc: 'Two hands of stone rise from the ground and clap. Everyone between them is crushed together and stunned.' },
      { name: 'Four Winds', aim: POINT, range: 24, r: 7, mana: [200, 275, 350], cd: [90, 80, 70], v: [28, 43, 57], v2: [7, 7, 7], v3: [100, 157, 214], much: ['v', 'v3'], point: .35, desc: 'A whirlwind follows your hand and hurls enemies about. Feed it your fire, your water and your stone.' }] },
];

/** the names of the shelves in the shop, see row */
export const SHELVES = ['Beginnings', 'Blows', 'Powers', 'Staying alive', 'Team and hunt'];
/** how much harder a critical blow is */
export const CRIT = 1.8;
/** and all harm done by those whom Old Fenmaw's fall has blessed */
export const BLESS = 1.15;
const pc = v => Math.round(v * 100) + '%', far = v => Math.round(v * PACE);
/** What you can buy. row: its shelf, s: what it adds to a hero, p: what it does by itself, and e the numbers of that, see DO. d: all of it in one line, one or by: what its card says below the numbers, one line, or what it does, how often, and how. The texts take their numbers from s and e, see the end of this file; tells(u, how) is the same for one hero, in the numbers it has with them. how: what sets it off on the machine they play on.
    Two of a kind add up, but spell power, faster cooldowns and whatever a thing does by itself count once for each kind, and a second pair of boots does nothing. There is little spell power: powers grow with their ranks, blows with levels and with what you carry, so spells lead early and blades and bows late */
export const ITEMS = [
  { name: 'Swift Boots', cost: 500, row: 0, s: { ms: 1.1 }, one: 'One pair is all you can wear.' },
  { name: 'Iron Blade', cost: 450, row: 0, s: { dmg: 13 }, one: 'For whoever fights with blows. A second one counts in full.' },
  { name: 'Vital Stone', cost: 550, row: 0, s: { hp: 230, hpr: 2 }, one: 'Stay in the lane for longer. A second one counts in full.' },
  { name: "Scholar's Ring", cost: 450, row: 0, s: { mp: 200, mpr: 2 }, one: 'More powers before you run dry. A second one counts in full.' },
  { name: 'Warplate', cost: 1200, row: 0, s: { arm: 7, hp: 160 }, one: 'Against heroes who fight with blows. A second one counts in full.' },
  { name: 'Gale Gauntlet', cost: 1300, row: 1, s: { agi: 15, as: .25 }, one: 'You strike far more often. Agility is armour, too. A second one counts in full.' },
  { name: 'Bloodletter', cost: 1900, row: 1, s: { dmg: 28, ls: .3 }, by: (e, s) => ['Bloodthirst', 'every blow', `${pc(s.ls)} of what your blows take from somebody is yours, as health. Walls do not bleed.`] },
  { name: 'Ember Focus', cost: 1700, row: 2, s: { int: 16, mpr: 1.5, amp: .08 }, one: 'Every power hits harder. A second one adds no spell power.', again: s => `a second one: +${s.int} intelligence, +${s.mpr} mana a second` },
  { name: "Giant's Heart", cost: 2900, row: 3, s: { str: 30, hpr: 10 }, d: 'heals the unhurt', p: 'heart', e: { calm: 5, part: .03 }, by: e => ['Giant sleep', `after ${e.calm} s`, `Unhurt for ${e.calm} seconds, you get back ${pc(e.part)} of your health every second.`] },
  { name: 'Kingsmaul', cost: 3200, row: 1, s: { dmg: 68, crit: .25 }, d: 'shakes the ground', p: 'quake', e: { r: 3.5, part: .6 }, by: (e, s) => ['Heavy blow', `${pc(s.crit)} of blows`, `Hits for ${pc(CRIT)} and shakes the ground: every enemy within ${far(e.r)} takes ${pc(e.part)} of it.`] },
  { name: 'Archmage Crown', cost: 2900, row: 2, s: { int: 25, amp: .12, cdr: .2 }, p: 'crown', e: { back: 10 }, by: e => ['Triumph', 'every victory', `When a hero you hurt falls, all your powers are ready ${e.back} seconds sooner.`], again: s => `a second one: +${s.int} intelligence` },
  { name: 'Nullstone', cost: 1700, row: 3, s: { mr: .25, hp: 250 }, one: 'Against heroes who fight with powers. A second one counts a little less.' },
  { name: "Winter's Tooth", cost: 2400, row: 1, s: { dmg: 22, hp: 220 }, d: 'blows that chill', p: 'frost', e: { slow: .2, t: 1.5 }, by: e => ['Cold bite', 'every blow', `Whoever you strike walks ${pc(e.slow)} slower for ${e.t} seconds.`] },
  { name: 'Storm Cord', cost: 2600, row: 1, s: { dmg: 20, as: .25 }, d: 'blows that leap on', p: 'storm', e: { every: 3, n: 4, gap: 6, dmg: 45, lvl: 5 }, by: (e, s, u) => ['Leaping spark', `every ${e.every}rd blow`, `It leaps on as lightning, ${e.n} enemies at most, the one you strike included: ${u ? `${e.dmg + e.lvl * u.level} damage at your level.` : `${e.dmg} damage, and ${e.lvl} more for each of your levels.`}`] },
  { name: 'Spellflint', cost: 2100, row: 2, s: { int: 14, hp: 200 }, d: 'powers load your next blow', p: 'flint', e: { dmg: 50, int: .5, t: 6, most: 3 }, by: (e, s, u) => ['Struck spark', `${e.most} at most`, `Every power loads a bolt for your next blow: ${u ? `${Math.round(e.dmg + e.int * (u.int + (u.does.has('flint') ? 0 : s.int)))} damage with your intelligence.` : `${e.dmg} damage, and ${pc(e.int)} of your intelligence.`} It keeps for ${e.t} seconds.`] },
  { name: 'Wind-Up Frog', cost: 2200, row: 4, s: { hp: 200, ms: .25 }, d: 'jumps with you', p: 'frog', e: { far: 20, pause: 15, hurt: 3 }, by: (e, s, u, how) => ['Leap', `every ${e.pause} s`, `${how || 'Press it'}, and you are ${far(e.far)} further on. Not within ${e.hurt} seconds of being hurt by a hero.`] },
  { name: 'Scorched Tome', cost: 2600, row: 2, s: { int: 16, hp: 250 }, d: 'powers that burn on', p: 'burn', e: { part: .02, t: 4, most: 100 }, by: e => ['Slow fire', 'every power', `Whoever your powers hurt burns on for ${e.t} seconds: ${+(e.part * 100).toFixed(1)}% of their health in each, ${e.most} at most.`] },
  { name: 'Urchin Shell', cost: 2100, row: 3, s: { arm: 7, hp: 300 }, d: 'thorns', p: 'thorns', e: { part: .25 }, by: e => ['Thorns', 'always', `Whoever hurts you feels ${pc(e.part)} of it. So do beasts and creeps.`] },
  { name: 'Stoic Idol', cost: 2100, row: 3, s: { hp: 350, mr: .15 }, d: 'swallows a power', p: 'idol', e: { pause: 18 }, by: e => ['Unmoved', `every ${e.pause} s`, 'Swallows the next power an enemy hero strikes you with, all of it: damage, stun and slow.'] },
  { name: 'Stubborn Candle', cost: 2600, row: 3, s: { hp: 350, hpr: 3 }, d: 'one death does not count', p: 'candle', e: { t: 2.5, part: .1, pause: 165 }, by: e => ['Last flicker', `every ${e.pause} s`, `The blow that should fell you does not. Nothing can for ${e.t} seconds, and then you get back ${pc(e.part)} of your health.`] },
  { name: 'Owl Lantern', cost: 1000, row: 4, s: { hp: 150, mpr: 1 }, d: 'shows the invisible', p: 'owl', e: { r: 12, gold: 60 }, by: e => ['Owl eyes', 'always', `Your side sees the invisible within ${far(e.r)} of you, but not through a wood. ${e.gold} gold for every hero you help to fell.`] },
  { name: 'Lifeboat Bell', cost: 1800, row: 4, s: { arm: 3, hpr: 3, mpr: 1.5 }, d: 'heals friends', p: 'bell', e: { under: .35, r: 14, heal: 120, lvl: 8, pause: 40 }, by: (e, s, u) => ['Mercy', `every ${e.pause} s`, `When you or a friend within ${far(e.r)} is hurt below ${pc(e.under)}, all of you there get ${u ? `${e.heal + e.lvl * u.level} health at your level.` : `${e.heal} health, and ${e.lvl} more for each of your levels.`}`] },
  { name: "Captain's Banner", cost: 2200, row: 4, s: { str: 8, hp: 200, arm: 3 }, d: 'your side hits harder', p: 'banner', e: { r: 14, hero: .08, soldier: .2, wall: .35 }, by: e => ['To me!', 'always', `Your side hits harder within ${far(e.r)} of you: heroes by ${pc(e.hero)}, creeps by ${pc(e.soldier)}, and creeps at walls by ${pc(e.wall)}.`] },
  { name: "Braggart's Chain", cost: 2400, row: 4, s: { str: 10, agi: 10, int: 10 }, d: 'grows', p: 'chain', e: { all: 2, most: 5, pay: 40 }, by: e => ['One more link', `${e.most} at most`, `Every hero you help to fell adds ${e.all} to each of them. Fall, and half of it breaks: ${e.pay} gold a link for whoever did it.`] },
];
/** What a level adds, against what stands with each hero as `up`: a quarter more, so that every single one is felt. The yardstick's own heroes get a fifteenth more than ours had */
export const GROW = 1.25; for (const h of HEROES) h.up = h.up.map(v => Math.round(v * GROW * 100) / 100);
/** the numbers of whatever a thing does, by the name of that: DO.frog.far. What it means stands in sim.js, look for the name */
export const DO = Object.fromEntries(ITEMS.filter(i => i.p).map(i => [i.p, i.e]));
/** The place in ITEMS of the next thing on a hero's list that is not in the bag yet, or -1. Into a full bag goes only what is dearer than the cheapest thing in it, which has to make room, see Sim.swap */
export const wants = u => {
  const B = u.items, L = u.list || HEROES[u.hero].build; let low = 0; if (B.length > 5) { low = Infinity; for (const i of B) if (i && ITEMS[i].cost < low) low = ITEMS[i].cost; }
  for (let k = 0; k < L.length; k++) { const i = L[k]; if (ITEMS[i].cost <= low) continue; let n = 1; for (let q = 0; q < k; q++) if (L[q] === i) n++; for (const j of B) if (j === i) n--; if (n > 0) return i; } return -1;
};
export const TICK = .05;
/** how much experience it takes to get from each level to the next one, 1 to 30 */
const XP = [250, 400, 550, 800, 850, 925, 1050, 1150, 1225, 1300, 1375, 1450, 1525, 1600, 1675, 1750, 1825, 1900, 2000, 2200, 2400, 2600, 2800, 3000, 4000, 5000, 6000, 7000, 8000], SUM = XP.reduce((a, x) => [...a, a.at(-1) + x], [0]);
export const MAX_LEVEL = XP.length + 1, xpNeed = level => XP[level - 1] ?? Infinity, xpAll = u => SUM[u.level - 1] + u.xp;
/** What a level brings, besides the attributes: a point for a power at each of POINTS, and two points more in every attribute at each of EVEN. TALENTS: the levels at which one chooses one of two talents (HEROES, tal), and from level LATE on the ones that were left out come by themselves, one a level. The first version goes without them, to keep it simple: [10, 15, 20, 25] brings them back, in the rules, on every page and in the tests */
export const POINTS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 18], TALENTS = [], EVEN = [15, 16, 17, 19, 20, 21, 22], LATE = 27;
/** how high a power can be raised at a level: the first three at 1, 3, 5 and 7, the last one at 6, 12 and 18 */
export const rankCap = (slot, level) => slot === 3 ? Math.min(3, level / 6 | 0) : Math.min(4, (level + 1) >> 1);
/** what one point of an attribute is worth: strength is health, agility armour and attack speed, intelligence mana and some protection from powers. all: what each point of any of them adds to the damage of a hero without a main one */
export const PER = { hp: 20, hpr: .1, arm: 1 / 6, as: .01, mp: 12, mpr: .05, mr: .00125, all: .45 };
/** what every hero has before that. bat: seconds from one attack to the next at no attack speed at all */
export const BASE = { hp: 200, hpr: .25, mp: 75, mpr: .8, mr: .25, bat: 1.7 };
/** faster cooldowns never take more than this part off a cooldown */
export const SOONEST = .35;
/** What is the same at every rank of a power, by the name of what it does. The rules use it, and the cards (facts.js) say it. Seconds, paces, shares.
    slow, slowT: by how much, and for how long. stun: for how long. life: how long it stays. first, every: when something on the ground strikes, and how long until the next time; what strikes once has no every, and is gone a moment later.
    dash.r: how near whoever charges has to pass somebody. bubble: haste: how much faster, spell: how much of the spell power counts. thorn.stings: one a second. crescendo: from: half as wide as it begins, hurl: paces a second, for hurlT. fever.most: so many add up. thunderbolt: see: how far around it lights up, for seeT. echoes: sides: one each, hp: that much of her health. finalcut.again: ready so soon if a hero fell to it */
export const SAME = {
  shockwave: { slow: .35, slowT: 2 }, dash: { r: 1.7 }, stoneskin: { life: 6 },
  quickdraw: { life: 5 }, arrows: { first: .35, every: .5, life: 2.5, slow: .3, slowT: .7 },
  pillar: { first: .6, life: .65 }, burn: { first: .2, every: .5, life: 2.6 }, starfall: { first: 1.25, life: 1.3, stun: .4 },
  bubble: { life: 5, haste: .18, spell: .5 }, monsoon: { first: 0, every: .5, life: 6, slow: .35, slowT: .7 },
  shadowstep: { slow: .35, slowT: 1.2 }, finalcut: { again: 1 },
  thorn: { slow: .4, slowT: 3, stings: 6 }, crescendo: { from: 1.6, hurl: 13, hurlT: .35 },
  shell: { first: .55, life: .6 }, fever: { most: 3, life: 9 },
  thunderbolt: { see: 6, seeT: 3 }, leap: { slow: .35 }, storm: { first: .3, life: .38 },
  hearth: { first: .3, every: .5, life: 6 }, flare: { every: .2 },
  riptide: { slow: .3, slowT: 1.2 }, pod: { first: .35, every: .7, life: 7, slow: .25, slowT: .8 }, song: { slow: .35 }, leviathan: { first: 1.35, life: 1.4 },
  foretell: { first: 3, life: 3.1 }, echoes: { sides: [-1, 1], life: 8, hp: .34 }, afterimage: { first: 1.1, life: 1.15, slow: .35 },
};
/** The soldiers: health, damage, gold for whoever strikes last and experience for those who stand near, each at the start of a match and how much more with every minute */
export const SOLDIERS = { [K.MELEE]: { hp: [450, 9], dmg: [20, .7], gold: [36, .3], xp: [57, 1] }, [K.RANGED]: { hp: [290, 7], dmg: [24, .9], gold: [48, .3], xp: [69, 1] }, [K.SIEGE]: { hp: [780, 8], dmg: [42, 1], gold: [66, 0], xp: [88, 0] } };
/** The beasts of the woods, written the same way. all: the gold and the experience everybody on the side that fells Old Fenmaw gets besides */
export const WILD = { [K.BOAR]: { hp: [330, 8], dmg: [18, .6], gold: [29, .5], xp: [51, 2] }, [K.BRUTE]: { hp: [920, 19], dmg: [42, 1], gold: [78, 1], xp: [123, 4.5] }, [K.BOSS]: { hp: [3600, 100], dmg: [105, 2.5], gold: [256, 0], xp: [770, 0], all: [150, 400] } };
/** what one of them is, m minutes into a match */
export const grow = (t, m) => ({ maxhp: t.hp[0] + t.hp[1] * m, dmg: t.dmg[0] + t.dmg[1] * m, goldB: t.gold[0] + t.gold[1] * m, xpB: t.xp[0] + t.xp[1] * m });
/** what a wave is worth m minutes into a match, three who strike and one who throws: gold for the last blows, and experience */
export const WAVE = m => { const a = grow(SOLDIERS[K.MELEE], m), b = grow(SOLDIERS[K.RANGED], m); return [3 * a.goldB + b.goldB, 3 * a.xpB + b.xpB]; };
/** The clock of a match, in seconds. wave: from one wave of soldiers to the next, and a catapult comes with every siege-th. camp: until the woods fill again. boss, again: when Old Fenmaw wakes for the first time, and how long after his fall. away: the part of TIMES the fallen are away.
    What the bots go by: until lane they stay in their lanes, from push on they go for the walls when they are as many as the others, from all on in any case, from hunt on for Old Fenmaw, and from spoils on they take what a won fight has left open */
export const CLOCK = { wave: 30, siege: 5, camp: 60, boss: 240, again: 330, away: .7, spoils: 190, lane: 360, hunt: 600, push: 780, all: 1620 };
/** How far experience is shared, in paces, and what beating a hero is worth: a little for anybody, and a part of all they have learnt. drip: what everybody learns every second, once the first soldiers march, even while they are away */
export const SHARE = { r: 25, base: 80, part: .1, drip: 1 };
/** Gold. Whoever strikes last is always paid in full. near: this part of a creep's price is split, on top, between all other heroes of the same side within SHARE.r. fall: what the last blow on a hero pays, and more per level of theirs, and for the first one of a match. each, split, worth: what everybody gets who hurt them or stands near, whoever struck last too: a little each, and a fixed sum and a part of all the fallen own, split between them. So a kill costs a side nearly the same however many share it, and those who own much are worth much. start: what everybody has at the beginning. lose: the part of all they own that a death costs somebody, if they carry that much. drip: every second, for everybody. sell: the part of its price a thing brings when you sell it, undo: for so many seconds it brings all of it, if nobody has fought since, and if that is longer ago than again for a thing of the same kind */
export const GOLD = { start: 625, near: 1 / 3, fall: 100, level: 10, first: 135, each: 15, split: 50, worth: .037, lose: 1 / 40, drip: 1.5, sell: .6, undo: 10, again: 60 };
/** What rests between two uses is not at once ready if you buy it in the middle of a fight: when a hero has hurt you within so many seconds, it takes so many until it works. */
export const COLD = { hurt: 5, wait: 10 };
/** what ending a run of n kills brings on top, from three on: gold for the last blow, and experience to share for each level of the fallen */
export const RUN = n => { const k = Math.min(n, 10); return n < 3 ? [0, 0] : [5 * k * (k + 1), 1.25 * k * k - 2.5 * k + 10]; };
/** The buildings: health, damage, how deep in they stand (tier), armour, and the gold for everybody on the side that takes one and on top for the last blow. tower4: the two at the heart. sword and bow: the two barracks of a lane, each makes the enemy's soldiers of its own kind stronger when it falls */
export const WALLS = { tower1: [1800, 90, 1, 12, 95, 130], tower2: [2500, 172, 2, 16, 130, 160], tower3: [2500, 172, 3, 16, 160, 190], tower4: [2600, 172, 4, 21, 190, 220], sword: [2200, 0, 3, 15, 165, 130], bow: [1300, 0, 3, 9, 125, 125], core: [4500, 0, 4, 23, 0, 0], fountain: [9999, 700, 0, 10, 0, 0] };
/** how many seconds the fallen are away, by their level. It jumps where the last power grows, and late in a match it is long enough to lose a tower or two */
const TIMES = [12, 15, 18, 21, 24, 26, 28, 30, 32, 34, 36, 44, 46, 48, 50, 52, 54, 65, 70, 75, 80, 85, 90, 95, 100];
export const AWAY = level => CLOCK.away * TIMES[Math.min(level, TIMES.length) - 1];
/** Soldiers once the enemy has lost the barracks of their kind in that lane, and once he has lost all six: so many times the health, so many times the blow, more armour, and the part of their gold and of their experience that is left */
export const STRONG = { [K.MELEE]: [[1.3, 1.9, 1, .6, .45], [2.1, 3.9, 1, .55, .45]], [K.RANGED]: [[1.6, 1.8, 1, .5, .35], [2.8, 4, 1, .5, .35]] };
/** What is left of a blow when it meets a building: catapults are made for it, soldiers who throw are not. powers: what is left of a hero's powers there */
export const WALL = { [K.HERO]: .5, [K.MELEE]: .7, [K.RANGED]: .35, [K.SIEGE]: 2.5, powers: .3 };
/** What is left of a soldier's blow when it meets a hero: least of all from those who throw, all of it from a catapult */
export const SOFT = { [K.MELEE]: .75, [K.RANGED]: .5, [K.SIEGE]: 1 };
/** the panels count ranges and speeds in these: so many to a pace */
export const PACE = 60;
/** the power that moves each hero: a charge, a roll, a blink, a leap or the way through the roots. -1: this one walks */
export const DASH = [1, 1, 2, -1, 0, 1, -1, 2, 2, -1, 2, 1, 1];
/** RUSH: how many paces a second those go who charge, roll or dart along the ground, by the number of the hero. LEAP: the same for a leap, and how many seconds it takes at least */
export const RUSH = { 0: 24, 1: 20, 8: 26 }, LEAP = { speed: 24, least: .45 };

/** The beasts of the woods. kind: what they are to the rules. model, size: whose figure they wear, and so many times as big (room and height go with it). hp, dmg: at the start, and more with every minute. worth: the part of a wave's gold and of its experience that each of them brings, see WAVE. Every crew of a level of camps is worth about the same and as hard as the others there: the new ones have the mean of what stood there before them, and the giants the numbers of the Elder Mossback, whose place they take */
export const BEASTS = {
  young: { kind: K.BOAR, model: 21, size: .8, name: 'Young Boar', hp: [330, 12], dmg: [18, 1], bat: 1.2, armor: 0, mres: 0, worth: [.117, .123] },
  boar: { kind: K.BOAR, model: 21, size: 1.1, name: 'Thicket Boar', hp: [480, 16], dmg: [22, 1], bat: 1.2, armor: 1, mres: 0, worth: [.157, .177] },
  mossback: { kind: K.BRUTE, model: 22, size: .9, name: 'Mossback', hp: [920, 30], dmg: [46, 1.7], bat: 1.6, armor: 4, mres: 0, worth: [.3, .36] },
  elder: { kind: K.BRUTE, model: 22, size: 1.12, name: 'Elder Mossback', hp: [1700, 64], dmg: [62, 2.6], bat: 1.6, armor: 6, mres: .3, worth: [.656, .946] },
  cairnling: { kind: K.BOAR, model: 63, size: 1, name: 'Cairnling', hp: [248, 9], dmg: [13.5, .75], bat: 1.2, armor: 4, mres: .2, worth: [.0878, .0923] },
  bramblehare: { kind: K.BOAR, model: 64, size: 1, name: 'Bramblehare', hp: [485, 16.7], dmg: [23.7, 1.17], bat: 1.2, armor: 0, mres: 0, worth: [.1632, .1795] },
  ramlet: { kind: K.BOAR, model: 62, size: 1, name: 'Ramlet', hp: [330, 12], dmg: [18, 1], bat: 1.2, armor: 0, mres: 0, worth: [.117, .123] },
  barkram: { kind: K.BRUTE, model: 61, size: 1, name: 'Barkram', hp: [1050, 33], dmg: [45, 1.22], bat: 1.6, armor: 6, mres: 0, worth: [.333, .417] },
  gloamcap: { kind: K.BRUTE, model: 65, size: 1, name: 'Gloamcap', hp: [1700, 64], dmg: [62, 2.6], bat: 1.6, armor: 7.5, mres: .3, worth: [.656, .946] },
  hummock: { kind: K.BRUTE, model: 66, size: 1, name: 'Hummock', hp: [1700, 64], dmg: [62, 2.6], bat: 1.6, armor: 7.5, mres: .3, worth: [.656, .946] },
};
/** The four levels of camps, by the word the map gives them. box: paces from where the beasts stand; as long as anybody is in there no new crew comes. crews: one of them comes at a time, never the same twice running. Each beast with its place: paces towards the mouth of the clearing, paces to the side */
export const CAMPS = {
  small: { box: 6, crews: [[['young', -.9, 0], ['young', .7, 1.3], ['young', .7, -1.3]], [['cairnling', -1.6, .9], ['cairnling', -.7, -1.7], ['cairnling', 1, 2], ['cairnling', 1.7, -.7]]] },
  medium: { box: 6, crews: [[['boar', -1, 0], ['boar', .8, 1.6], ['boar', .8, -1.6]], [['boar', 1, 0], ['young', -.2, 1.8], ['young', -.2, -1.8], ['young', -1.4, 0]], [['bramblehare', -1.1, .1], ['bramblehare', .9, 1.7], ['bramblehare', .7, -1.8]]] },
  large: { box: 7, crews: [[['mossback', 0, 0], ['young', .9, 2.1], ['young', .9, -2.1]], [['mossback', 0, 1.4], ['mossback', 0, -1.4]], [['barkram', -.3, 0], ['ramlet', 1.5, 2.2], ['ramlet', 1.7, -2.1]]] },
  ancient: { box: 9, crews: [[['elder', 0, 0], ['boar', 1.1, 2.4], ['boar', 1.1, -2.4]], [['elder', 0, 1.2], ['mossback', .6, -1.8]], [['gloamcap', -.2, 0], ['boar', 1.3, 2.7], ['boar', 1.3, -2.7]], [['hummock', -.1, 1.6], ['mossback', .7, -2.5]]] },
};
/** how near a hero may come before the beasts of a camp wake by themselves, in paces, and how many seconds they growl before they come */
export const WAKE = 4, GROWL = .8;

/** Old Fenmaw's slam. r: how far it reaches from his middle, in paces: the ring on the ground is drawn just there. warn: seconds from the ring to the blow. first and every: seconds from waking up to his first ring, and from one ring to the next. dmg, and how much more of it with every second of the match. stun: seconds. ROAR: how long he stands and roars */
export const SLAM = { r: 6.3, warn: .9, first: .5, every: 5.4, dmg: 90, more: .08, stun: .5 }, ROAR = 1.2;
/** The mage of the four elements: whatever is the same at every rank. Paces, seconds, and shares of a blow.
    BOLT: burn: that much of the blow once more as fire, in sec seconds. drink: that much of it heals him. jolt: how long stone holds whoever it hits. leap: that much of it goes on to n more, hop from one to the next at most, at gust paces a second.
    FIST: how fast it flies, how wide it bursts, one patch of fire every gap paces, burning so long.  SURGE: how fast the wave runs, how long it lasts at least, how much and how long it slows, and how far it takes a person along at most: their whole world flies past them meanwhile.
    CLAP: how long the hands need until they meet, and in what time everybody between them is pushed to within left of the middle.
    WINDS: first: until it touches the ground. speed, haste: how fast it walks and gets going. leash: how far from him he can send it. shy: how far it keeps from their fountain. see: what it shows of the fog. draw: how fast it pulls at its rim, twice that in the middle. eye: how near the middle it lifts. ring, high, spin: the circle they fly, how high, and how much of it in a second. up, down: how long, and how long falling takes. far: how far out it throws. calm: that long nobody is lifted again. fire: its harm with fire in it. water: that much of its harm heals friends. stone: how long the fallen lie. hold: how much it slows a person whom it cannot pull */
export const BOLT = { burn: .3, sec: 2, drink: .28, jolt: .25, leap: .36, n: 2, hop: 6, gust: 30 }, FIST = { speed: 28, burst: 4, gap: 2.5, burn: 3 }, SURGE = { speed: 24, least: .25, slow: .4, slowT: 1.5, tow: 7.2 }, CLAP = { up: .55, shove: .2, left: .9 };
export const WINDS = { first: .4, speed: 9, haste: 30, leash: 30, shy: 11, see: 9, draw: 3, eye: 1.6, ring: 1.8, high: 3, spin: 7.5, up: 1.5, down: .35, far: 5, calm: 2, fire: 1.6, water: 1, stone: 1, hold: .35 };
/** how high the middle of a leap is, in paces */
export const HOP = 2.2;
/** seconds from the start of a swing to the blow. What is heavy takes longer; everybody else needs SWING */
export const SWING = .32, HEFT = { [K.BRUTE]: .42, [K.BOSS]: .5 };

/** Metres in one pace. The rules count in paces, everything you see is in metres */
export const U = .7;
/** which model number is whom (13 to 20 are buildings, 28 is Rowan, and 28 to 59 are kept for heroes: their number and 17) */
export const CAST = ['garrun', 'wrenna', 'cindra', 'maelis', 'sable', 'solenne', 'tamaya', 'footman', 'acolyte', 'husk', 'priest', 'siege_sun', 'siege_dusk', , , , , , , , , 'boar', 'brute', 'fenmaw', 'zeus', 'claudia', 'marina', 'gigi', 'rowan', 'bones']; CAST[60] = 'treeling'; CAST[61] = 'barkram'; CAST[66] = 'hummock'; CAST[63] = 'cairnling'; CAST[62] = 'ramlet'; CAST[64] = 'bramblehare'; CAST[65] = 'gloamcap';
/** buildings by their model number */
export const BUILD = { 13: 'tower_sun', 14: 'tower_dusk', 15: 'rax_sun', 16: 'rax_dusk', 17: 'core_sun', 18: 'core_dusk', 19: 'fountain_sun', 20: 'fountain_dusk' };
/** how tall they stand, in metres (see sizes.js). grown: strong soldiers are larger than the others, and beasts have a size of their own, to every eye and every throw */
export const TALL = SIZES.tall, grown = u => (u.size || 1) * (u.tier > 0 && u.isCreep ? u.tier > 1 ? SIZES.strongest : SIZES.strong : 1);
export const tall = u => (TALL[CAST[u.model] || BUILD[u.model]] || 2) * grown(u);
/** How wide somebody is to a throw, in paces from their middle. Slimmer than the room they take up among others: a throw hits the body you see, not the air beside it */
export const girth = u => u.radius * (u.isBuilding ? .95 : .68);
/** How roughly a normal attack may be aimed and still strike. One table for everybody, made after the widest of all: as far to either side of your line as half of one of the skeleton mage's giant hands, that is 1.2 paces at 4 paces, 1.6 at 7 and 1.9 at 10. The mark (fps.js), the throw and the blow (sim.js) all read it here, and tests/swath.mjs holds it.
 *    hand, eyes, thumb   so far beside somebody's outline a controller, the middle of a screen or a finger on glass may point, in radians, and the throw finds its way to them. Of several it is the one nearest to the line, heroes a little before the others
 *    held                whoever is marked already keeps the mark until you point so many times as far beside them
 *    body                half of how thick a flying thing is, in paces: whoever it brushes is struck
 *    arc, deep, part     a hero's blade goes round. Whoever stands so many radians to either side of the one it is meant for, up to `deep` paces outside of the circle, feels `part` of the plain blow. The one it is meant for feels all of it */
export const SWATH = { hand: .12, eyes: .09, thumb: .20, held: 1.3, body: .3, arc: 1.1, deep: 1, part: .4 };
/** how near a throw has to pass to somebody's middle to strike them. A wall ends where its stone ends */
export const meets = u => girth(u) + (u.isBuilding ? 0 : SWATH.body);
// what the shop says, put together from the numbers above
{ const SAY = { ms: ' movement speed', dmg: ' damage', hp: ' health', hpr: ' health a second', mp: ' mana', mpr: ' mana a second', arm: ' armour', str: ' strength', agi: ' agility', int: ' intelligence', as: '% attack speed', amp: '% spell power', mr: '% magic resistance', ls: '% lifesteal', cdr: '% faster cooldowns', crit: `% chance to hit for ${pc(CRIT)}` };
  for (const i of ITEMS) { const by = i.by; i.d = Object.entries(i.s).map(([k, v]) => (/^(ls|cdr|crit)$/.test(k) ? '' : '+') + (k === 'ms' ? far(v) : SAY[k][0] === '%' ? Math.round(v * 100) : v) + SAY[k]).concat(i.d || []).join(', '); if (by) { i.tells = (u, how) => by(i.e, i.s, u, how); i.by = i.tells(); } if (i.again) i.again = i.again(i.s); } }
/** how far the wall of a building stands from its middle, in paces */
export const shell = u => SIZES.wall[BUILD[u.model]] / U;
