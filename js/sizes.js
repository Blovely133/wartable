/** How big everything is beside a hero. This is the one place: the rules (data.js, sim.js), the field and its figures (field.js, actors.js), bars and circles (board.js), the war table (diorama.js, board.js) and the packers (tools/art/sizes.py, tools/dev/pieces.mjs and piecesize.mjs) all read this list. Change a number here and nowhere else, then pack what it says:
 *    tall, size, strong, circle, blocked, wall, shot, trunk, bar    nothing to pack, the next match has them
 *    builds, trees, table                                     python tools/art/packworld.py -s, python tools/art/squash.py, node tools/dev/maps.mjs
 *    table.pieces                                             node tools/dev/piecesize.mjs
 *  node tests/sizes.mjs measures the packed shapes and says so when a number was changed and not packed.
 *
 *  Below stands plain JSON, without remarks inside, because Python reads it too. Metres, unless it says paces (1 pace = .7 m). Names of figures and buildings are those of CAST and BUILD in data.js.
 *    tall      how high everybody stands in the game, size and all: what a throw meets, where the bar floats. A hero's is measured on the figure and comes from its recipe
 *    size      a figure is drawn so many times as big as it was packed
 *    strong    soldiers whose enemy has lost the barracks of their kind in that lane are so many times as big as the others. strongest: once he has lost all six
 *    circle    paces: how near the middle of somebody you can come. blocked: paces: the cells round a building nobody walks on. beside: on both sides of its middle, so many paces away, lies another such circle, so large. behind: its circle lies so many paces behind its middle (a pool is free, its statue is not)
 *    wall      how far the wall of a building stands from its middle: there a throw ends and there the sparks fly
 *    shot      paces above the ground: where a tower and a fountain shoot from, which is where their crystals hang
 *    trunk     paces: a trunk stops a throw that comes nearer to its middle, times the size of the tree (in map.json)
 *    bar       the health bar of a tower lies at most so high on it, as a part of its height, or it would lie across the crystal
 *    builds    how the raw shapes of the buildings are changed before they are packed, part by part. trees: the same for the woods. tools/art/sizes.py tells how to read them
 *    table     the war table: how many paces a metre of the field becomes there, and in `pieces` how many paces its little figures stand high (the heroes: 2.9). The hearts do not grow with the other houses, or nobody would see who stands behind them */
export default {
  "tall": {
    "garrun": 1.96, "wrenna": 1.77, "cindra": 2.03, "maelis": 1.89, "sable": 1.67, "solenne": 2.0, "tamaya": 1.89, "zeus": 1.93, "claudia": 1.84, "marina": 1.81, "gigi": 1.73, "rowan": 2.18, "bones": 2.16,
    "footman": 1.55, "acolyte": 1.64, "husk": 1.45, "priest": 1.75, "siege_sun": 1.63, "siege_dusk": 1.75, "boar": 1.79, "brute": 2.77, "barkram": 3.72, "hummock": 2.98, "cairnling": 1.3, "ramlet": 1.28, "bramblehare": 1.95, "gloamcap": 3.2, "fenmaw": 4.5, "treeling": 1.7,
    "tower_sun": 4.5, "tower_dusk": 4.8, "rax_sun": 3.8, "rax_dusk": 4.0, "core_sun": 8.3, "core_dusk": 8.3, "fountain_sun": 6.5, "fountain_dusk": 6.5
  },
  "size": { "husk": 1.16, "treeling": 1.16, "fenmaw": 1.09 },
  "strong": 1.2, "strongest": 1.4,
  "circle": { "hero": 0.8, "echo": 0.7, "soldier": 0.62, "catapult": 1, "treeling": 0.55, "boar": 0.75, "brute": 1, "barkram": 1.5, "hummock": 1.5, "cairnling": 0.8, "ramlet": 0.8, "bramblehare": 1, "gloamcap": 1.5, "fenmaw": 2, "tower": 1.8, "rax": 2.7, "core": 4.6, "fountain": 0.1 },
  "blocked": { "tower": 1.75, "rax": 3.6, "core": 4.55, "fountain": 2.9 }, "beside": { "core": [2.2, 3.35] }, "behind": { "fountain": 4.2 },
  "wall": { "tower_sun": 0.72, "tower_dusk": 0.89, "rax_sun": 1.45, "rax_dusk": 1.82, "core_sun": 2.4, "core_dusk": 1.6, "fountain_sun": 2.2, "fountain_dusk": 2.2 },
  "shot": { "tower": 6.2, "fountain": 8 },
  "trunk": 0.33,
  "bar": { "tower": 0.75 },
  "builds": {
    "tower_sun": { "steps": [[0, 0], [0.62, 0.5], [4.2, 2.5], [6.7, 4.5]], "wide": 1 },
    "tower_dusk": { "steps": [[0, 0], [1.3, 1], [4.35, 2.95], [6.55, 4.8]], "wide": 0.9 },
    "rax_sun": { "steps": [[0, 0], [2.06, 2.06], [2.98, 2.1], [4.72, 3.31], [5.45, 3.8]], "wide": 1, "parts": [
      { "name": "upper storey", "where": { "y": [2.4, 2.6] }, "drop": true },
      { "name": "corner towers", "where": { "ax": [1.6, 1.75], "az": [1.2, 1.3] }, "steps": [[0, 0], [2.8, 2.1], [3.95, 2.9], [4.08, 2.99]] },
      { "name": "sun on the gable", "where": { "ax": [0, 0.6], "y": [3.05, 4.25], "z": [1.29, 1.4] }, "even": 0.695, "about": [0, 3.65, 1.3] },
      { "name": "roof and gable", "where": { "y": [2.95, 5.6] }, "steps": [[2.84, 1.98], [2.93, 2.04], [3.07, 2.18], [4.72, 3.31], [5.45, 3.8]] }] },
    "rax_dusk": { "steps": [[0, 0], [1.7, 1.7], [4.7, 3.55], [5.25, 4]], "wide": 1, "parts": [
      { "name": "skull over the door", "where": { "ax": [0, 0.25], "y": [1.9, 2.45], "z": [1.7, 2.1] }, "even": 0.8, "about": [0, 2.3, 1.85] }] },
    "fountain_sun": { "steps": [[0, 0], [1, 1]], "wide": 1, "parts": [
      { "name": "pillars", "where": { "ax": [1.4, 1.55], "az": [1.4, 1.55], "y": [0.8, 1.1] }, "stack": [[0.1, 1.62, 1.28], [1.7, 1.62, 1.12]] },
      { "name": "balls on the pillars", "where": { "ax": [1.4, 1.55], "az": [1.4, 1.55], "y": [1.9, 2.1] }, "even": 1.25, "foot": 3.32 },
      { "name": "altar", "where": { "r": [0, 0.1], "y": [0.5, 0.8] }, "even": 1.25, "foot": 0.05 },
      { "name": "crystal", "where": { "r": [0, 0.1], "y": [1.8, 2.2] }, "drop": true }], "more": [
      { "name": "crystal and rings of the heart", "from": "core_sun", "where": { "r": [0, 0.1], "y": [4.4, 4.8] }, "even": 0.6, "about": [0, 4.6, 0], "to": [0, 3.43, 0] },
      { "name": "claws of the heart", "from": "core_sun", "where": { "r": [0.9, 1.1], "y": [3.1, 3.25] }, "even": 0.9, "about": [0, 2.65, 0], "to": [0, 1.46, 0] }] },
    "fountain_dusk": { "turn": 15, "steps": [[0, 0], [1, 1]], "wide": 1, "parts": [
      { "name": "tusks", "where": { "r": [1.9, 2.1], "y": [1, 1.2] }, "steps": [[0, 0], [0.01, 0.01], [2.2, 3.8]], "thick": 1.2 },
      { "name": "altar", "where": { "r": [0, 0.1], "y": [0.5, 0.8] }, "even": 1.25, "foot": 0.04 },
      { "name": "crystal", "where": { "r": [0, 0.1], "y": [1.8, 2.2] }, "drop": true }], "more": [
      { "name": "crystal and splinters of the tower", "from": "tower_dusk", "where": { "r": [0, 0.6], "y": [5.45, 6.05] }, "even": 1.25, "about": [0, 5.695, 0], "to": [0, 3.355, 0] },
      { "name": "small horns of the tower", "from": "tower_dusk", "where": { "r": [0.85, 0.97], "y": [4.9, 5.1] }, "even": 0.9, "about": [0, 4.55, 0], "to": [0, 1.47, 0] }] }
  },
  "trees": {
    "crown": 0.65, "free": 2.2,
    "begin": { "oak1": 2.466, "oak2": 2.973, "oak3": 2.408, "oak4": 2.69, "fir1": 2.12, "fir2": 2.054, "fir3": 2.33, "twist1": 2.54, "twist2": 2.651, "twist3": 2.945, "dead1": 2.25, "dead2": 2.23 },
    "outside": {},
    "beside": { "tower": 1.25, "within": 10 },
    "turn": []
  },
  "table": {
    "house": 1.28, "heart": 1, "tree": 0.7, "low": 0.78, "rock": 0.62, "lamp": 0.8,
    "pieces": { "footman": 2.3, "acolyte": 2.5, "husk": 2.2, "priest": 2.6, "siege_sun": 2.42, "siege_dusk": 2.42, "boar": 2.75, "brute": 4.1, "barkram": 4.4, "hummock": 4.5, "cairnling": 2.1, "ramlet": 2.2, "bramblehare": 2.9, "gloamcap": 4.6, "fenmaw": 6.1, "treeling": 2.45 }
  }
};
