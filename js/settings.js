// What players set for themselves: how the right stick turns them, which way the left one takes them, and what each button of the two controllers does out on the field. Kept in this browser between visits.
const KEEP = 'wartable-settings', own = (o, k) => Object.prototype.hasOwnProperty.call(o, k), within = (v, a, b, or) => typeof v === 'number' && v >= a && v <= b ? v : or;
/** every button: the hand it is on, its name there (see readHands in main.js), what it is called, and a short form for small labels. The handiest come first */
export const BUTTONS = {
  rt: ['right', 'trigger', 'Right trigger', 'R trigger'], rg: ['right', 'grip', 'Right squeeze', 'R squeeze'], lt: ['left', 'trigger', 'Left trigger', 'L trigger'], lg: ['left', 'grip', 'Left squeeze', 'L squeeze'],
  ra: ['right', 'a', 'A', 'A'], rb: ['right', 'b', 'B', 'B'], la: ['left', 'a', 'X', 'X'], lb: ['left', 'b', 'Y', 'Y'], rs: ['right', 'click', 'Right stick click', 'R click'], ls: ['left', 'click', 'Left stick click', 'L click']
};
/** everything a button can do. dash is whichever power moves your hero: a blink, a charge, a roll or a leap. For the few who only walk it is their second power */
export const ACTIONS = { attack: 'Attack', p0: 'First power', p1: 'Second power', p2: 'Third power', p3: 'Fourth power', dash: 'Dash, blink or leap', cancel: 'Stop aiming', self: 'Look at yourself', table: 'War table', shop: 'Shop', recall: 'Recall', none: 'Nothing' };
/** those that are not a power, in a few more words. And what a button goes on doing elsewhere, whatever it is given out on the field */
export const ABOUT = { attack: 'strike or throw, hold it to go on', cancel: 'let go of a power without using it, or close a page', self: 'see your hero from outside, and back', table: 'see the whole battle from above, and back', shop: 'open and close it', recall: 'home to your fountain, from there to the front', none: 'the button does nothing' };
export const STILL = { rt: 'On a panel it always presses what you point at. At the war table it always moves your hero. While you are down it opens the shop.', lt: 'At the war table it always sends your hero to fight where you point.', rg: 'At the war table it always holds the table.', lg: 'At the war table it always holds the table.', rs: 'At the war table it always steps back into your hero.', ls: 'At the war table it always finds your hero.' };
/** the key of a keyboard that uses a thing: the first of the row under the hand that walks, with nothing beside it that hurts */
export const USE_KEY = 'KeyZ';
/** the ways to turn: [step, name]. The speeds for turning smoothly: [turn, name] */
export const TURNS = [[0, 'Smooth'], [30, 'Steps of 30°'], [45, 'Steps of 45°']], SPEEDS = [[60, 'Slow'], [100, 'Calm'], [150, 'Usual'], [200, 'Quick'], [250, 'Fast'], [300, 'Very fast']];
/** what the left stick walks towards: [walk, name] */
export const WALKS = [['hand', 'Left hand'], ['head', 'Head']];
/** turn: degrees a second with the stick all the way over. step: 0 turns smoothly, anything else is the degrees each flick of the stick turns you */
export const USUAL = { turn: 150, step: 0, /* which way the left stick takes you: where the left hand points, so that you may look about while you walk, or where you look */ walk: 'hand', /* how far the hands you see are tipped against the controllers, in degrees, up or down. Nothing in the menu sets it so far */ tilt: 0, /* whether the circle lies on the ground round you, as far as you reach */ circle: true, keys: { rt: 'attack', rg: 'p2', lt: 'dash', lg: 'cancel', ra: 'p0', rb: 'p1', la: 'p3', lb: 'shop', rs: 'self', ls: 'table' } };
export const SET = { turn: USUAL.turn, step: USUAL.step, walk: USUAL.walk, tilt: USUAL.tilt, circle: USUAL.circle, keys: { ...USUAL.keys } };
try { const o = JSON.parse(localStorage.getItem(KEEP)) || {}; if (!o.v && o.keys && o.keys.la === 'p2' && o.keys.lb === 'p3') Object.assign(o.keys, { la: 'p3', lb: Object.entries({ ...USUAL.keys, ...o.keys }).some(([k, job]) => k !== 'la' && job === 'p2') ? 'shop' : 'p2' }); /* kept before the last power moved from Y to X. Whoever had given the right squeeze something else gets the third power on Y */ SET.turn = within(o.turn, 30, 360, SET.turn); SET.step = within(o.step, 0, 90, SET.step); SET.walk = WALKS.some(w => w[0] === o.walk) ? o.walk : SET.walk; SET.circle = o.circle !== false; for (const k in SET.keys) if (o.keys && own(ACTIONS, o.keys[k])) SET.keys[k] = o.keys[k]; } catch { }          // a private window keeps nothing: then it is the usual
export function save() { try { localStorage.setItem(KEEP, JSON.stringify({ v: 2, ...SET })); } catch { } }
export function usual() { SET.turn = USUAL.turn; SET.step = USUAL.step; SET.walk = USUAL.walk; SET.circle = USUAL.circle; Object.assign(SET.keys, USUAL.keys); save(); }
/** the handiest button that does a job, or undefined */
export const buttonOf = job => Object.keys(BUTTONS).find(k => SET.keys[k] === job);
/** The button that uses the thing you carry, or undefined: the one that stops aiming, as long as nothing is aimed. At the war table there is none: the squeezes hold it, and A B X Y belong to the powers (faceJob) */
export const useButton = table => table ? undefined : buttonOf('cancel');
/** which of a hero's four powers a button's job is about, or -1. dash: the slot of the power that moves this hero, or -1 */
export const slotOf = (job, dash) => job === 'dash' ? dash < 0 ? 1 : dash : /^p[0-3]$/.test(job) ? +job[1] : -1;
/** what a button does at the war table, where the triggers point and the squeezes hold the table: a power that has none of A B X Y gets one of those that are not a power */
export function faceJob(k, dash) { const F = ['ra', 'rb', 'la', 'lb'], at = F.map(q => slotOf(SET.keys[q], dash)), lost = [0, 1, 2, 3].filter(s => !at.includes(s)), i = F.filter((q, n) => at[n] < 0 && SET.keys[q] !== 'table').indexOf(k); return i >= 0 && i < lost.length ? 'p' + lost[i] : SET.keys[k]; }
/** the button that uses a power, or undefined. face: only A B X Y count, as on the war table, where the triggers point and the squeezes hold the table */
export const powerOn = (slot, dash, face) => Object.keys(BUTTONS).find(k => face ? /^[rl][ab]$/.test(k) && slotOf(faceJob(k, dash), dash) === slot : slotOf(SET.keys[k], dash) === slot);
/** the buttons to hold for aiming, one for each power that has one. inside: out in the field, where every button does its own job; one of A B X Y goes first, for a trigger may throw a power at once */
export const holds = (dash, inside) => [0, 1, 2, 3].map(i => inside ? ['ra', 'rb', 'la', 'lb'].find(k => slotOf(SET.keys[k], dash) === i) || powerOn(i, dash) : powerOn(i, dash, true)).filter(Boolean);
/** what to call it, short enough for a label. Empty when no button does */
export const buttonFor = (slot, dash, face) => { const k = powerOn(slot, dash, face); return k ? BUTTONS[k][3] : ''; };
