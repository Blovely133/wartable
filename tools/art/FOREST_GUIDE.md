# The woods: how they are made

Trees, bushes, ferns, flowers, mushrooms and rocks are our own. They used to come from a free pack; since release 13 everything is worked out by three scripts, without any generator and without a graphics card.

| Script | What it does |
|---|---|
| `foliage.py` | paints ten layers of 1024 x 1024: three barks, broad leaves, long leaves, fir boughs, flowers and mushrooms, rock, and two closed ones (leaves, needles) that lie behind the cut-out ones. `python foliage.py <folder>` writes a look at them |
| `forest.py` | builds 18 models, each near and middle, and knows where every one of them stands. Writes `world/forest.pkl` |
| `sizes.py` | makes the trees as big as `trees` in `js/sizes.js` says, when they are packed: `forest.pkl` itself keeps the size they grow in. `python sizes.py` prints every kind before and after |
| `forest_look.py` | draws a model on the processor with the same light and colours as the game, to look at it without starting anything |
| `packworld.py -w` | bakes the shadows on the ground and packs only what the woods change (`-l`: keep the shadows). `squash.py` then puts it into `assets/fp` |

The whole road takes a minute and a half:

```
WARTABLE_ART=<art folder> python forest.py && python packworld.py -w && python squash.py && node ../../tests/woods.mjs numbers
```

`packworld.py` needs numba for the shadows and ARM's `astcenc` for the headset's pictures.

The light map has three parts: red is what lies in the shade, green how open to the sky a place is, and blue is both together for the war table, where trees stand lower (`table` in `js/sizes.js`). Then lay the tone over what you packed (`python tone.py nature`). Afterwards take the two maps anew with `node ../dev/maps.mjs`: they are pictures of the table.

## Rules
- **Order and number of the kinds are fixed**: 0-3 oaks, 4-6 firs, 7-9 twisted trees, 10-11 dead trees, 12 bush, 13 fern, 14 plant, 15-17 rocks. `field.js` finds them by number.
- **Places are fixed.** The rules know every tree and rock inside the walls (`assets/map.json`), so `place()` must draw its random numbers in the same order for ever. `tests/woods.mjs` compares both lists.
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
