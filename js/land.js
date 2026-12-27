// How large the field is, and where its great places lie. Both stand in assets/map.json and in the painted world (assets/fp/world.json). Here they are read once, when both have arrived and before anything is built, and everything on the page asks here: no size is written out anywhere else.
// Places are paces from the middle of the field, x to the right and y towards you, as in the rules.
/** half: from the middle to the edge of the field, which is a square. rim: from the middle to the edge of what is painted, with the woods and rocks that stand outside */
export const LAND = { half: 100, rim: 100 };
/** the same two for every shader */
export const LAY = { fieldR: { value: 100 }, worldR: { value: 100 } };
/** by side, sunny first: the middle of each pool and of each heart */
export const POOLS = [{ x: 0, y: 0 }, { x: 0, y: 0 }], HEARTS = [{ x: 0, y: 0 }, { x: 0, y: 0 }];
/** the caves of Old Fenmaw. On a field without any he sleeps where the map says */
export const CAVES = [];
/** open places in the woods which everybody knows from the map, where the sun comes through: x, y, how strongly. js/woodlight.js */
export const OPEN = [];
/** map: assets/map.json. world: fp/world.json, whose heights stand one pace apart, so their number says how far it reaches */
export function survey(map, world) {
  LAND.half = LAY.fieldR.value = map.half || (Math.sqrt(map.height.length) - 1) / 2; LAND.rim = LAY.worldR.value = world ? (world.height[1] - 1) / 2 : LAND.half;
  for (const b of map.buildings) { const p = b.kind === 'fountain' ? POOLS : b.kind === 'core' ? HEARTS : null; if (p) Object.assign(p[b.team], { x: b.x, y: b.z }); }
  CAVES.length = 0; for (const [x, y] of map.caves || [map.boss]) CAVES.push({ x, y });
  OPEN.length = 0; for (const c of map.camps) for (let i = 0; i < 6; i++) OPEN.push([c.x + (i ? 3.4 * Math.cos(i * 1.26) : 0), c.z + (i ? 3.4 * Math.sin(i * 1.26) : 0), 1]); for (const [x, y, k] of map.runes) if (k === 'gold') for (let i = 0; i < 3; i++) OPEN.push([x + 1.6 * Math.cos(i * 2.1), y + 1.6 * Math.sin(i * 2.1), 1]);
  for (const p of map.paths || []) { let to = 3; for (let i = 1; i < p.length; i++) { const [a, b] = p[i - 1], [c, d] = p[i], l = Math.hypot(c - a, d - b); for (; to < l; to += 7) OPEN.push([a + (c - a) * to / l, b + (d - b) * to / l, .8]); to -= l; } }
}
/** is this place on the field at all? less: how many paces before its edge that ends */
export const inside = (x, y, less = 0) => Math.max(Math.abs(x), Math.abs(y)) < LAND.half - less;
