// Every number a designer would want to tune lives here.
export const K = { HERO: 0, MELEE: 1, RANGED: 2, SIEGE: 3, BOAR: 4, BRUTE: 5, BOSS: 6, TOWER: 7, RAX: 8, CORE: 9, FOUNTAIN: 10 };
/** MAP: any spot on the whole map */
export const AIM = { DIR: 0, POINT: 1, SELF: 2, ENEMY: 3, ALLY: 4, PASSIVE: 5, MAP: 6 };
export const TEAM_NAME = ['Sunreach', 'Duskmere', 'The Wilds'];
export const TEAM_COL = ['#f0b23e', '#8d6cf0', '#a8b86a'];
const { DIR, POINT, SELF, ENEMY, ALLY, PASSIVE, MAP } = AIM;

// ability: aim, range, r (radius/width), mana, cd per rank, v main value, v2 secondary
export const HEROES = [
  { key: 'garrun', name: 'Garrun', title: 'the Stone Warden', role: 'Tank · Initiator', blurb: 'Charges in, stuns everyone, refuses to fall over.', lane: 'side', color: [1.2, .9, .5],
    hp: 690, hpl: 96, mp: 250, mpl: 26, dmg: 56, dl: 3.6, rng: 2.5, bat: 1.6, ms: 5.7, arm: 4, arl: .55, hpr: 2.6, ps: 0, asl: .015, build: [0, 2, 4, 11, 8, 4, 9], skills: [0, 1, 0, 2, 0, 3, 0, 1, 1, 3, 1, 2, 2, 3, 2],
    ab: [
      { name: 'Shockwave', aim: DIR, range: 12, r: 1.7, mana: [80, 90, 100, 110], cd: [10, 9, 8, 7], v: [85, 150, 215, 280], desc: 'A ridge of stone tears forward, damaging and slowing everything in line.' },
      { name: 'Bull Rush', aim: DIR, range: 10, r: 1.8, mana: [90, 95, 100, 105], cd: [15, 13.5, 12, 10.5], v: [60, 110, 160, 210], v2: [1, 1.2, 1.4, 1.6], desc: 'Charge in a straight line, stunning enemies you crash through.' },
      { name: 'Stoneskin', aim: SELF, range: 0, r: 0, mana: [70, 75, 80, 85], cd: [18, 16, 14, 12], v: [140, 230, 320, 410], desc: 'A shell of rock absorbs damage for 6 seconds.' },
      { name: 'Worldbreaker', aim: SELF, range: 0, r: 7.5, mana: [150, 200, 250], cd: [90, 75, 60], v: [200, 330, 460], v2: [1.6, 2.1, 2.6], desc: 'Shatter the ground around you, stunning every enemy nearby.' }] },
  { key: 'wrenna', name: 'Wrenna', title: 'the Longshot', role: 'Carry · Ranged', blurb: 'Fragile early, terrifying late. Stay at the edge of the fight.', lane: 'side', color: [.8, 1.3, .5],
    hp: 530, hpl: 68, mp: 260, mpl: 28, dmg: 50, dl: 4.4, rng: 10.5, bat: 1.5, ms: 5.7, arm: 2, arl: .42, hpr: 1.6, ps: 28, asl: .045, build: [0, 1, 5, 6, 9, 5, 9], skills: [0, 2, 0, 1, 0, 3, 0, 2, 2, 3, 2, 1, 1, 3, 1],
    ab: [
      { name: 'Piercing Shot', aim: DIR, range: 19, r: 1, mana: [70, 80, 90, 100], cd: [9, 8, 7, 6], v: [90, 160, 230, 300], desc: 'One arrow through everything in its path.' },
      { name: 'Tumble', aim: DIR, range: 6.5, r: 0, mana: [40, 40, 40, 40], cd: [10, 8.5, 7, 5.5], v: [30, 60, 90, 120], desc: 'Roll away. Your next attack hits harder.' },
      { name: 'Quickdraw', aim: SELF, range: 0, r: 0, mana: [60, 70, 80, 90], cd: [18, 16, 14, 12], v: [.6, .9, 1.2, 1.5], desc: 'Greatly increased attack speed for 5 seconds.' },
      { name: 'Rain of Arrows', aim: POINT, range: 18, r: 5.5, mana: [150, 200, 250], cd: [80, 65, 50], v: [65, 105, 145], desc: 'Five volleys hammer an area and slow anyone inside.' }] },
  { key: 'cindra', name: 'Cindra', title: 'the Ashcaller', role: 'Mage · Burst', blurb: 'Aim well and entire teams vanish. Miss and you run.', lane: 'mid', color: [1.6, .6, .2],
    hp: 510, hpl: 62, mp: 350, mpl: 44, dmg: 46, dl: 2.7, rng: 9.5, bat: 1.6, ms: 5.6, arm: 1.5, arl: .38, hpr: 1.5, ps: 22, asl: .015, build: [0, 3, 7, 10, 7, 2, 11], skills: [0, 1, 0, 2, 0, 3, 0, 1, 1, 3, 1, 2, 2, 3, 2],
    ab: [
      { name: 'Fireball', aim: DIR, range: 15, r: 3, mana: [85, 100, 115, 130], cd: [7.5, 7, 6.5, 6], v: [95, 170, 245, 320], desc: 'Explodes on the first enemy it touches.' },
      { name: 'Cinder Pillar', aim: POINT, range: 13, r: 3, mana: [95, 105, 115, 125], cd: [13, 12, 11, 10], v: [75, 135, 195, 255], v2: [1.2, 1.5, 1.8, 2.1], desc: 'After a short delay a pillar of fire erupts and stuns.' },
      { name: 'Flicker', aim: DIR, range: 9, r: 2.6, mana: [70, 65, 60, 55], cd: [17, 14, 11, 8], v: [30, 45, 60, 75], desc: 'Blink away and leave burning ground behind.' },
      { name: 'Starfall', aim: POINT, range: 24, r: 6, mana: [200, 280, 360], cd: [95, 80, 65], v: [320, 490, 660], desc: 'Call down a meteor. It is slow, large and final.' }] },
  { key: 'maelis', name: 'Maelis', title: 'the Tidemender', role: 'Support · Healer', blurb: 'Keeps the team standing and holds enemies still.', lane: 'side', color: [.3, 1.3, 1.3],
    hp: 550, hpl: 70, mp: 350, mpl: 42, dmg: 45, dl: 2.5, rng: 9, bat: 1.6, ms: 5.6, arm: 2, arl: .42, hpr: 2, ps: 20, asl: .015, build: [0, 3, 2, 7, 11, 10, 8], skills: [0, 1, 0, 2, 0, 3, 0, 1, 1, 3, 1, 2, 2, 3, 2],
    ab: [
      { name: 'Mending Tide', aim: POINT, range: 12, r: 5, mana: [90, 105, 120, 135], cd: [11, 10, 9, 8], v: [110, 185, 260, 335], desc: 'A wave of water heals allies where it lands.' },
      { name: 'Undertow', aim: DIR, range: 14, r: 1.4, mana: [90, 95, 100, 105], cd: [13, 12, 11, 10], v: [70, 125, 180, 235], v2: [1.4, 1.8, 2.2, 2.6], desc: 'Roots the first enemy caught in the current.' },
      { name: 'Bubble Ward', aim: ALLY, range: 12, r: 0, mana: [80, 90, 100, 110], cd: [14, 12.5, 11, 9.5], v: [110, 190, 270, 350], desc: 'Shield an ally and speed them up for 5 seconds.' },
      { name: 'Monsoon', aim: SELF, range: 0, r: 8.5, mana: [180, 240, 300], cd: [95, 80, 65], v: [45, 65, 85], desc: 'A storm follows you for 6 seconds, healing allies and drowning enemies.' }] },
  { key: 'sable', name: 'Sable', title: 'the Nightblade', role: 'Assassin · Melee', blurb: 'Finds the weakest hero, ends the argument, disappears.', lane: 'side', color: [1, .6, 1.5],
    hp: 580, hpl: 75, mp: 270, mpl: 27, dmg: 58, dl: 4.3, rng: 2.3, bat: 1.35, ms: 6.1, arm: 3, arl: .5, hpr: 2, ps: 0, asl: .03, build: [0, 1, 6, 5, 9, 9, 8], skills: [0, 1, 0, 2, 1, 3, 1, 1, 0, 3, 0, 2, 2, 3, 2],
    ab: [
      { name: 'Shadowstep', aim: ENEMY, range: 9.5, r: 0, mana: [70, 75, 80, 85], cd: [12, 10.5, 9, 7.5], v: [70, 125, 180, 235], desc: 'Appear behind an enemy and strike.' },
      { name: 'Nightcloak', aim: PASSIVE, range: 0, r: 0, mana: [0, 0, 0, 0], cd: [0, 0, 0, 0], v: [.25, .4, .55, .7], v2: [5, 4, 3, 2], v3: [.005, .008, .011, .014], desc: 'Always on. Do nothing for a moment and nobody sees you. Blows from behind hit harder.' },
      { name: 'Smoke Bomb', aim: POINT, range: 9, r: 3.6, mana: [75, 85, 95, 105], cd: [16, 15, 14, 13], v: [60, 110, 160, 210], v2: [3, 3.5, 4, 4.5], v3: [.15, .2, .25, .3], desc: 'Knives, then smoke. Enemies in it cannot use powers. You vanish in it.' },
      { name: 'Final Cut', aim: ENEMY, range: 4.5, r: 0, mana: [110, 150, 190], cd: [70, 55, 40], v: [180, 280, 380], v2: [.25, .33, .41], desc: "Damage grows with the target's missing health. Resets if it kills." }] },
  { key: 'solenne', name: 'Solenne', title: 'the Midnight Aria', role: 'Assassin · Caster', blurb: 'Blink in, scream, blink out. One perfect note clears a lane.', lane: 'mid', color: [1.6, .35, .85],
    hp: 540, hpl: 66, mp: 330, mpl: 40, dmg: 48, dl: 3.0, rng: 9, bat: 1.5, ms: 5.9, arm: 2, arl: .42, hpr: 1.7, ps: 24, asl: .02, build: [0, 3, 7, 2, 10, 11, 7], skills: [2, 1, 2, 0, 2, 3, 2, 0, 0, 3, 0, 1, 1, 3, 1],
    ab: [
      { name: 'Thorn Note', aim: ENEMY, range: 10.5, r: 0, mana: [80, 90, 100, 110], cd: [13, 11, 9, 7], v: [50, 80, 110, 140], v2: [22, 36, 50, 64], desc: 'A barbed note that slows, then stings for 6 seconds.' },
      { name: 'Stage Exit', aim: DIR, range: 12, r: 0, mana: [60, 55, 50, 45], cd: [13, 11, 9, 7], v: [1, 1, 1, 1], desc: 'Vanish and reappear up to 12 paces away.' },
      { name: 'High C', aim: SELF, range: 0, r: 6.4, mana: [100, 110, 120, 130], cd: [7.5, 7.5, 7.5, 7.5], v: [85, 160, 235, 310], desc: 'A piercing scream hits every enemy around you.' },
      { name: 'Crescendo', aim: DIR, range: 15, r: 3.4, mana: [200, 300, 400], cd: [100, 85, 70], v: [290, 430, 580], desc: 'A widening wall of sound that hurls enemies back.' }] },
  { key: 'tamaya', name: 'Tamaya', title: 'the Firework Witch', role: 'Mage · Finisher', blurb: 'Cast fast, attack faster, then point at someone and end the show.', lane: 'mid', color: [1.5, .5, .8],
    hp: 500, hpl: 61, mp: 340, mpl: 43, dmg: 47, dl: 2.9, rng: 10, bat: 1.6, ms: 5.6, arm: 1.5, arl: .38, hpr: 1.5, ps: 23, asl: .015, build: [0, 3, 7, 10, 2, 7, 11], skills: [0, 1, 0, 2, 0, 3, 0, 1, 1, 3, 1, 2, 2, 3, 2],
    ab: [
      { name: 'Sparkler Line', aim: DIR, range: 14, r: 2.1, mana: [90, 105, 120, 135], cd: [8.5, 8, 7.5, 7], v: [90, 165, 240, 315], desc: 'A rolling line of sparks burns everything in front of you.' },
      { name: 'Ground Shell', aim: POINT, range: 12.5, r: 2.8, mana: [90, 100, 110, 120], cd: [8.5, 8.5, 8.5, 8.5], v: [75, 130, 185, 240], v2: [1.3, 1.6, 1.9, 2.2], desc: 'A buried firework goes off after a beat and stuns.' },
      { name: 'Festival Fever', aim: PASSIVE, range: 0, r: 0, mana: [0, 0, 0, 0], cd: [0, 0, 0, 0], v: [.25, .4, .55, .7], v2: [.05, .06, .07, .08], desc: 'Always on. Each spell you cast makes you attack and move faster, up to three times.' },
      { name: 'Grand Finale', aim: ENEMY, range: 11, r: 0, mana: [250, 380, 510], cd: [80, 65, 50], v: [430, 620, 820], desc: 'One rocket, one target, enormous damage.' }] },
  { key: 'zeus', name: 'Zeus', title: 'the Sky Father', role: 'Mage · Burst', blurb: 'Nobody on the map can hide from him. Keep your distance.', lane: 'mid', color: [.55, .95, 1.7],
    hp: 520, hpl: 63, mp: 345, mpl: 43, dmg: 47, dl: 2.8, rng: 9.5, bat: 1.6, ms: 5.6, arm: 1.5, arl: .4, hpr: 1.6, ps: 26, asl: .015, build: [0, 3, 7, 10, 7, 2, 11], skills: [0, 1, 0, 2, 0, 3, 0, 1, 1, 3, 1, 2, 2, 3, 2],
    ab: [
      { name: 'Sky Chain', aim: ENEMY, range: 11, r: 6, mana: [60, 65, 70, 75], cd: [5, 4.5, 4, 3.5], v: [70, 110, 150, 190], v2: [4, 5, 6, 7], desc: 'Quick lightning that jumps between up to seven enemies.' },
      { name: 'Thunderbolt', aim: ENEMY, range: 12.5, r: 1.4, mana: [105, 115, 125, 135], cd: [9, 8.5, 8, 7.5], v: [110, 185, 260, 335], v2: [.3, .3, .3, .3], desc: 'A heavy strike from above. Stuns briefly and lights up the spot.' },
      { name: "Eagle's Leap", aim: DIR, range: 8, r: 3.5, mana: [60, 65, 70, 75], cd: [15, 13, 11, 9], v: [50, 90, 130, 170], v2: [1.4, 1.7, 2, 2.3], desc: 'Leap over their heads. Landing shocks and slows everyone close.' },
      { name: 'Storm of Olympus', aim: SELF, range: 0, r: 0, mana: [200, 300, 400], cd: [100, 85, 70], v: [220, 340, 460], desc: 'Lightning strikes every enemy hero, wherever they are on the map.' }] },
  { key: 'claudia', name: 'Claudia', title: 'the Kindled Heart', role: 'Mage · Support', blurb: 'Warm to her friends, a furnace to everyone else. Hold the flare steady.', lane: 'side', color: [1.6, .85, .45],
    hp: 540, hpl: 68, mp: 340, mpl: 42, dmg: 47, dl: 2.8, rng: 9, bat: 1.55, ms: 5.8, arm: 2, arl: .42, hpr: 1.9, ps: 24, asl: .018, build: [0, 3, 7, 10, 2, 11, 7], skills: [0, 1, 0, 2, 0, 3, 0, 1, 1, 3, 1, 2, 2, 3, 2],
    ab: [
      { name: 'Ember Wave', aim: DIR, range: 13, r: 1.9, mana: [85, 95, 105, 115], cd: [9, 8.5, 8, 7.5], v: [80, 145, 210, 275], v2: [50, 85, 120, 155], desc: 'A rolling wave of embers burns enemies and warms every friend it passes.' },
      { name: 'Hearth', aim: POINT, range: 10, r: 4.2, mana: [90, 100, 110, 120], cd: [16, 15, 14, 13], v: [28, 44, 60, 76], v2: [18, 28, 38, 48], desc: 'Light a campfire for 6 seconds. It burns enemies and heals friends around it.' },
      { name: 'Firefly', aim: DIR, range: 9, r: 1.7, mana: [60, 60, 60, 60], cd: [14, 12, 10, 8], v: [60, 105, 150, 195], desc: 'Dart forward as a spark and singe everyone you fly through.' },
      { name: 'Solar Flare', aim: DIR, range: 17, r: 1.1, mana: [180, 260, 340], cd: [95, 80, 65], v: [160, 240, 320], v2: [2.6, 2.6, 2.6], desc: 'Sunlight pours from your hand for 2.6 seconds. Sweep it across them.' }] },
  { key: 'marina', name: 'Marina', title: 'the Whalesinger', role: 'Mage · Catcher', blurb: 'Pull one of them out of line, then drop a whale on the rest.', lane: 'side', color: [.25, .7, 1.7],
    hp: 600, hpl: 78, mp: 330, mpl: 38, dmg: 48, dl: 2.7, rng: 8.5, bat: 1.6, ms: 5.6, arm: 3, arl: .5, hpr: 2.2, ps: 22, asl: .015, build: [0, 2, 4, 7, 8, 11, 10], skills: [0, 1, 0, 1, 0, 3, 0, 1, 1, 3, 2, 2, 2, 3, 2],
    ab: [
      { name: 'Riptide', aim: DIR, range: 13, r: 1.1, mana: [90, 95, 100, 105], cd: [14, 13, 12, 11], v: [80, 145, 210, 275], desc: 'A rope of water drags the first enemy it catches to your feet.' },
      { name: 'Pod', aim: SELF, range: 0, r: 3.6, mana: [80, 90, 100, 110], cd: [15, 14, 13, 12], v: [20, 32, 44, 56], v2: [80, 140, 200, 260], desc: 'Three small whales circle you for 7 seconds. They shield you and batter whoever comes close.' },
      { name: 'Deep Song', aim: SELF, range: 0, r: 9, mana: [90, 105, 120, 135], cd: [14, 13, 12, 11], v: [70, 120, 170, 220], v2: [1.6, 2, 2.4, 2.8], desc: 'A song from the deep heals friends, slows enemies and uncovers anyone in hiding.' },
      { name: 'Leviathan', aim: POINT, range: 17, r: 6, mana: [200, 280, 360], cd: [100, 85, 70], v: [290, 440, 590], v2: [1.1, 1.4, 1.7], desc: 'A great whale leaps over your head and comes down where you point, stunning everyone under it.' }] },
  { key: 'gigi', name: 'Gigi', title: 'the Page Turner', role: 'Support · Trickster', blurb: 'She has read how this ends, and she is crossing it out.', lane: 'mid', color: [.35, 1.4, .7],
    hp: 520, hpl: 65, mp: 350, mpl: 43, dmg: 46, dl: 2.8, rng: 9.5, bat: 1.55, ms: 5.7, arm: 2, arl: .4, hpr: 1.7, ps: 24, asl: .018, build: [0, 3, 7, 10, 2, 11, 7], skills: [0, 1, 0, 2, 0, 3, 0, 1, 1, 3, 1, 2, 2, 3, 2],
    ab: [
      { name: 'Foretell', aim: ENEMY, range: 11, r: 0, mana: [80, 90, 100, 110], cd: [10, 9, 8, 7], v: [80, 140, 200, 260], v2: [.2, .26, .32, .38], desc: 'Mark an enemy. Three seconds later their fate arrives, the worse for every wound since.' },
      { name: 'Echoes', aim: SELF, range: 0, r: 0, mana: [90, 100, 110, 120], cd: [19, 18, 17, 16], v: [.4, .5, .6, .7], desc: 'Two echoes of you step off the page and fight at your side for 8 seconds.' },
      { name: 'Revision', aim: DIR, range: 9, r: 3.4, mana: [70, 65, 60, 55], cd: [16, 14, 12, 10], v: [60, 105, 150, 195], v2: [1.5, 1.5, 1.5, 1.5], desc: 'Blink away. The you that stayed behind bursts a moment later and slows.' },
      { name: 'Not the Ending', aim: SELF, range: 0, r: 10, mana: [180, 240, 300], cd: [110, 95, 80], v: [150, 250, 350], v2: [3, 4, 5], desc: 'For a few seconds no hero near you can fall. Then all of them are healed.' }] },
  { key: 'rowan', soon: true, name: 'Rowan', title: 'the Grove Shepherd', role: 'Summoner · Traveller', blurb: 'Wherever a root grows he can be there. He never comes alone.', lane: 'side', color: [1.15, 1.2, .35],
    hp: 540, hpl: 68, mp: 330, mpl: 40, dmg: 49, dl: 3.6, rng: 9.5, bat: 1.5, ms: 5.9, arm: 2.5, arl: .45, hpr: 1.8, ps: 24, asl: .028, build: [0, 1, 5, 3, 9, 7, 6], skills: [2, 1, 2, 0, 2, 3, 2, 0, 0, 3, 0, 1, 1, 3, 1],
    ab: [
      { name: 'Bramble Ring', aim: POINT, range: 11, r: 2.2, mana: [85, 95, 105, 115], cd: [13, 12, 11, 10], v: [60, 110, 160, 210], v2: [2, 2.5, 3, 3.5], desc: 'Thorns shoot up in a ring. Enemies inside are caught and cannot walk out.' },
      { name: 'Rootwalk', aim: MAP, range: 0, r: 0, mana: [50, 50, 50, 50], cd: [50, 40, 30, 20], v: [3, 3, 3, 3], desc: 'Point anywhere on the map. Three seconds later you are there, and so are the trees beside you.' },
      { name: 'Wake the Grove', aim: SELF, range: 0, r: 0, mana: [90, 100, 110, 120], cd: [34, 31, 28, 25], v: [2, 3, 4, 5], v2: [15, 19, 23, 27], v3: [260, 330, 400, 470], desc: 'Young trees wake and fight at your side for 40 seconds. Leave them, and they march down the lane.' },
      { name: 'White Stag', aim: SELF, range: 0, r: 0, mana: [175, 235, 295], cd: [90, 75, 60], v: [130, 180, 230], v2: [10, 13, 16], desc: 'A shining stag leaps from enemy to enemy across the whole map and strikes harder each time.' }] },
];

export const ITEMS = [
  { name: 'Swift Boots', cost: 500, s: { ms: 1.1 }, d: '+1.1 move speed' },
  { name: 'Iron Blade', cost: 450, s: { dmg: 13 }, d: '+13 damage' },
  { name: 'Vital Stone', cost: 550, s: { hp: 230, hpr: 2 }, d: '+230 health, +2 regen' },
  { name: "Scholar's Ring", cost: 450, s: { mp: 200, mpr: 2 }, d: '+200 mana, +2 mana regen' },
  { name: 'Warplate', cost: 1000, s: { arm: 7, hp: 160 }, d: '+7 armour, +160 health' },
  { name: 'Gale Gauntlet', cost: 1200, s: { as: .4, dmg: 12 }, d: '+40% attack speed, +12 damage' },
  { name: 'Bloodletter', cost: 1900, s: { dmg: 28, ls: .18 }, d: '+28 damage, 18% lifesteal' },
  { name: 'Ember Focus', cost: 1700, s: { amp: .22, mp: 260, mpr: 1.5 }, d: '+22% spell power, +260 mana' },
  { name: "Giant's Heart", cost: 2900, s: { hp: 650, hpr: 14 }, d: '+650 health, +14 regen' },
  { name: 'Kingsmaul', cost: 3200, s: { dmg: 68, crit: .25 }, d: '+68 damage, 25% chance to hit for 180%' },
  { name: 'Archmage Crown', cost: 3100, s: { amp: .4, cdr: .2, hp: 200 }, d: '+40% spell power, 20% faster cooldowns' },
  { name: 'Nullstone', cost: 1500, s: { mr: .25, hp: 250 }, d: '+25% magic resist, +250 health' },
];
export const ITEM_ICON0 = 28, MAX_LEVEL = 15, TICK = .05;
export const rankCap = (slot, level) => slot === 3 ? (level < 6 ? 0 : level < 10 ? 1 : level < 14 ? 2 : 3) : Math.min(4, (level + 1) >> 1);
export const xpNeed = level => 150 + 72 * level;
/** the power that moves each hero: a charge, a roll, a blink, a leap or the way through the roots. -1: this one walks */
export const DASH = [1, 1, 2, -1, 0, 1, -1, 2, 2, -1, 2, 1];

/** Old Fenmaw's slam. r: how far it reaches from his middle, in paces: the ring on the ground is drawn just there. warn: seconds from the ring to the blow. first and every: seconds from waking up to his first ring, and from one ring to the next. dmg, and how much more of it with every second of the match. stun: seconds. ROAR: how long he stands and roars */
export const SLAM = { r: 6.3, warn: .9, first: .5, every: 5.4, dmg: 90, more: .08, stun: .5 }, ROAR = 1.2;
/** seconds from the start of a swing to the blow. What is heavy takes longer; everybody else needs SWING */
export const SWING = .32, HEFT = { [K.BRUTE]: .42, [K.BOSS]: .5 };

/** Metres in one pace. The rules count in paces, everything you see is in metres */
export const U = .7;
/** which model number is whom (13 to 20 are buildings, 28 is Rowan, and 28 to 59 are kept for heroes: their number and 17), and how tall they stand, in metres */
export const CAST = ['garrun', 'wrenna', 'cindra', 'maelis', 'sable', 'solenne', 'tamaya', 'footman', 'acolyte', 'husk', 'priest', 'siege_sun', 'siege_dusk', , , , , , , , , 'boar', 'brute', 'fenmaw', 'zeus', 'claudia', 'marina', 'gigi', 'rowan']; CAST[60] = 'treeling';
export const TALL = { garrun: 2.15, wrenna: 2.1, cindra: 2.2, maelis: 2.15, sable: 2.0, solenne: 2.15, tamaya: 2.1, footman: 1.5, acolyte: 1.62, husk: 1.42, priest: 1.78, siege_sun: 1.65, siege_dusk: 1.65, boar: 1.9, brute: 2.6, fenmaw: 3.8, zeus: 2.25, claudia: 2.0, marina: 2.05, gigi: 2.05, rowan: 2.3, treeling: 1.25 };
export const tall = u => TALL[CAST[u.model]] || [6.4, 6.4, 4.6, 4.6, 6.6, 6.6, 3, 3][u.model - 13] || 2;
/** How wide somebody is to a throw, in paces from their middle. Slimmer than the room they take up among others: a throw hits the body you see, not the air beside it */
export const girth = u => u.radius * (u.isBuilding ? .95 : .68);
