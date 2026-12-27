# The land and its woods: how they are made

Ground, trees, bushes, ferns, flowers, mushrooms and rocks are our own. Everything is worked out by a handful of scripts, without any generator and without a graphics card.

Since the big field (200 x 200 paces, December 2026) the order is this: **first the plan, then the ground, then the plants.** Where a tree stands is never left to chance: every camp is a pocket in a U of trees with one mouth, the edges are clean, the ways are clear. That is what the players asked for.

| Script | What it does |
|---|---|
| `mapdata.py` | the one place for the layout: buildings, lanes, ways, camps, runes, caves, hills, river. `python mapdata.py` writes `assets/map.json`, which the rules and the page read (`hedges` in it: every bush of 1.5 m or more with its height, because nobody can look over those). `fine()` in it makes the heights |
| `woods.py` | the plan of the woods, worked out from that layout: every solid tree, every closed square, the mouth of every camp, the hidden ways. Writes `woods.json` (`meta` in it explains each field). One and a half minutes, only after a change of the layout. `python woods_test.py` says whether its rules are kept |
| `planting.py` | which kind of tree stands at a place of the plan, how tall, in which of the four moods of the woods |
| `terrain.py` | paints the ground: `world/height.npy`, `macro.npy` (the big painting) and `splat.png` (which tile lies where). `python terrain.py look x z r` paints only a piece |
| `rockface.py` | the rock on every steep place of the ground: broken faces that catch the light differently and a few deep cracks. `tone.py tiles` lays it into the seventh layer of the tiles. `python rockface.py out.png` writes a look at it |
| `goals.py` | which paint gives a colour you want to see: on the ground a picture shows the painting times the tile times the light. `python goals.py grass "#66793a"` |
| `foliage.py` | paints ten layers of 1024 x 1024: three barks, broad leaves, long leaves, fir boughs, flowers and mushrooms, rock, and two closed ones (leaves, needles) that lie behind the cut-out ones. `python foliage.py <folder>` writes a look at them |
| `forest.py` | builds 31 models, each near and middle, stands the trees where the plan says, and fills the closed woods with bushes, ferns, dead wood and stones. Writes `world/forest.pkl`. `-m`: shapes and places anew, the paint stays; `-p`: only the places |
| `sizes.py` | makes the trees as big as `trees` in `js/sizes.js` says, when they are packed: `forest.pkl` itself keeps the size they grow in. `python sizes.py` prints every kind before and after |
| `forest_look.py` | draws a model on the processor with the same light and colours as the game, to look at it without starting anything |
| `eyes.py` | draws what a hero sees at a place, on the processor, with the colours and the light of the shaders: `python eyes.py out.jpg x,z,yaw ...`. The quickest way to judge a change of the land |
| `packworld.py -g` | bakes the shadows on the ground and packs painting, tiles, light and all shapes; the sheets of leaves, tiles and lamps stay as they are. `-w`: only what the woods change, with their paint (`-l`: keep the shadows). `squash.py` then puts it into `assets/fp` |

After a change of the layout:

```
python mapdata.py && python woods.py && python woods_test.py ../../assets/map.json woods.json && python mapdata.py && python terrain.py && python forest.py -p && python packworld.py -g && python squash.py && node ../../tests/woods.mjs numbers
```

(`mapdata.py` twice: the plan needs the layout, and the map for the rules needs the plan.) After a change of the plants alone `forest.py -m`, `packworld.py -g`, `squash.py`. With new paint for leaves `forest.py`, `packworld.py -w`, `squash.py`, `tone.py nature`.

`packworld.py` needs numba for the shadows and ARM's `astcenc` for the headset's pictures.

The light map has three parts: red is what lies in the shade, green how open to the sky a place is, and blue is both together for the war table, where trees stand lower (`table` in `js/sizes.js`). Then lay the tone over what you packed (`python tone.py nature`, and `tiles` after new tiles; the big painting has its tone from the start). Afterwards take the two maps anew with `node ../dev/maps.mjs`: they are pictures of the table.

## Rules
- **Order and number of the kinds are fixed**: 0-3 oaks, 4-6 firs, 7-9 twisted trees, 10-11 dead trees, 12 bush, 13 fern, 14 plant, 15-17 rocks. `field.js` finds them by number. New ones go to the end: 18-20 walls of rock, 21 slab, 22 upright stone, 23 hedge, 24 fallen trunk, 25 stump, 26 reed, 27 to 30 the things to find (`wheel`, `carcass`, `pillar`, `cairn`). `reach` in `world.json` says how far off (metres) a small kind is still drawn.
- **The trees of the plan come first in the list**, in the order of `woods.json`: the rules know them by it (`assets/map.json`), and whatever comes after them is for the eye only.
- **What looks firm stands on closed ground.** Everything beyond the plan (crowns inside a wood, rocks, hedges, trunks) may only stand where the rules let nobody walk; on free ground there are only things that give way: ferns, flowers, reeds, flat slabs. A way, the mouth of a camp and its clearing stay empty. Lamps (`lamps` in `packworld.py`) look for a gap at the foot of the trees along the lanes, and in the homes they stand at the front corner of the barracks, away from the road. `tests/woods.mjs` looks at all of this.
- **One thing to find, then nothing for a while.** Wheels lie beside lanes, old carcasses near camps, broken pillars at river, hills and homes, piled stones along the ways, about 70 in all and never two within ten paces. `place()` looks for room on closed ground where you can see them. More of them would be litter.
- **Rocks are broken blocks, not lumps** (`crag`): walls of three heights change places along a cliff, get lower towards a ramp, have rubble at their foot and green hanging over their edge. A row of the same piece at the same height looks like a toy.
- **Colours of the ground** (`terrain.py`, in the sun): lane `#aa9361`, ruts `#8f7a50`, wood way `#978458`, grass `#66793a`, under trees `#3f512c`, sunny paving `#adad94`; dusky ground `#5a5866`, under trees `#42414f`, dusky paving `#5b5d72`. The dusk is a blue grey: if someone calls it purple, it is wrong. One tree in eight wears ochre or deep red, bushes never.
- **Keep the list short** (7000 at most): `field.js` goes through all of it whenever a head turns.
- **People walk under the trees**, and in a headset with their real face. In the raw models leaves end above 1.9 m or so; in the game crowns and trunks are .65 as wide and the lowest leaves hang at 2.2 m (`trees` in `js/sizes.js`), times .86 for the smallest trees, thorns and roots stay within about a metre of the middle; the rules keep you .875 m away.
- **Budgets:** near at most 3000 triangles (up to 8 m), middle at most 620 (up to 22 m; `WOODS` in `field.js`, times the size of each tree). What counts more in a headset is how often a point is painted over: the free pack had 450 to 880 square metres of leaf cards on a tree. Ours have a closed core that hides what is behind it and one or two layers of cut-out leaves, which is a half to a quarter of the work.

## How the paint works
- Leaves, needles, ferns and moss are painted **in brightness only**. The shader (`NATURE` in `field.js`) lays the colour of the side over it: green and gold in the west, red, violet and blue in the east, four tints each (`pal`). Bark, rock, flowers and mushrooms have their own colours.
- Alpha is the outline on the cut-out layers (3 to 6), and **the height of the relief** on bark and rock, where moss grows along it.
- Every corner carries four bytes: layer, how open it lies to the sky, how far the wind moves it, and a mark. The mark is moss on bark and rock; on leaves 64 means the colour of hanging moss, 127 "grows only on the sunny side", 255 "only on the dusky one": one bush carries flowers here and glowing berries there.
- In each model the solid triangles come first (`cut` says where the others begin). Near ones are drawn before the ground, so that they hide what is behind them; the leaves come last.

## Far away
From 22 m on (`WOODS` in `field.js`, times the size of the tree) a tree is a picture, taken at start-up from the near model, from four sides. It holds no colour, only brightness and which way the surface faces, so every tree keeps its own tint, its side and its light when it turns into a picture. Leaves are stored from .32 upward and wood from .28 downward: where they meet, the average is dark on both scales. With the wood the other way round every such spot sparkled.

Write whole points into that sheet (`al = 1`), never half transparent ones: the smoothing makes the edges, and `FAR` divides by them. That was the other source of sparks.

## Look at it
`node tools/dev/woods.mjs <out.jpg> <kinds> [side]` photographs kinds just before and just after each change of model; the pairs should look the same. Also stand under a tree and look up.
