> Copied from the cloud workspace. In this repo the scripts take their folders from `tools/art/paths.py`, so the fixed `/home/claude/...` paths mentioned below no longer apply here.

# Vegetation and rocks: handover notes

**State: nothing is built yet.** I was stopped after reading the code and measuring the old set. There is no `nature2.py`, no
`nature_new.pkl`, no new textures and no renders. The game still uses the free CC0 pack through `nature.py` and `world/nature.pkl`.
Everything below about the code comes from reading it. I have not run the packer, the game or the test rig.

## The old set, measured from `world/nature.pkl` (near model / middle model)
Trunk radius is half the width of a horizontal cut at 0.1 / 0.5 / 1.0 m, scale 1. "Placed" is sun side + dusk side. Keep the order: the game finds kinds by number.

| # | kind | triangles | vertices | leaf triangles | leaf area m2 | height m | widest radius m | trunk radius m | placed |
|---|---|---|---|---|---|---|---|---|---|
| 0 | common1 | 3384 / 789 | 3299 / 800 | 1040 / 260 | 771 / 886 | 6.24 / 7.06 | 2.46 / 3.57 | .46 .37 .31 | 61 + 0 |
| 1 | common2 | 3700 / 1067 | 3341 / 909 | 960 / 240 | 533 / 604 | 6.29 / 6.79 | 2.25 / 2.93 | .39 .34 .31 | 55 + 0 |
| 2 | common3 | 2163 / 719 | 2487 / 729 | 920 / 240 | 456 / 495 | 6.83 / 7.33 | 1.97 / 2.66 | .39 .31 .25 | 48 + 0 |
| 3 | common5 | 2194 / 781 | 2382 / 733 | 840 / 220 | 497 / 523 | 6.40 / 7.26 | 2.17 / 3.11 | .45 .34 .27 | 43 + 0 |
| 4 | pine1 | 2318 / 1173 | 1973 / 1327 | 770 / 743 | 56 / 66 | 6.51 / 6.52 | 2.57 / 2.69 | .17 .13 .12 | 70 + 0 |
| 5 | pine2 | 2476 / 1029 | 2194 / 1138 | 770 / 556 | 70 / 100 | 6.56 / 6.61 | 2.95 / 3.52 | .17 .15 (*) | 80 + 47 |
| 6 | pine4 | 2377 / 1202 | 2527 / 1408 | 1210 / 787 | 76 / 106 | 7.79 / 7.87 | 2.57 / 3.16 | .25 .17 (*) | 73 + 54 |
| 7 | twist1 | 4137 / 1060 | 4045 / 1051 | 1280 / 340 | 807 / 784 | 7.73 / 8.12 | 5.50 / 6.18 | .54 .41 .38 | 0 + 90 |
| 8 | twist3 | 4409 / 1398 | 4177 / 1221 | 1280 / 340 | 664 / 666 | 7.54 / 8.21 | 3.43 / 4.03 | .37 .31 .26 | 0 + 80 |
| 9 | twist5 | 4135 / 1118 | 3925 / 1054 | 1200 / 320 | 732 / 714 | 7.32 / 7.83 | 3.26 / 3.91 | .49 .38 .26 | 0 + 74 |
| 10 | dead1 | 3746 / 1495 | 1958 / 773 | 0 | 0 | 5.67 / 5.67 | 2.31 / 2.25 | .29 .22 .17 | 0 + 43 |
| 11 | dead3 | 4247 / 1608 | 2221 / 838 | 0 | 0 | 6.56 / 6.42 | 2.12 / 2.12 | .33 .28 .23 | 0 + 34 |
| 12 | bush | 220 / 72 | 440 / 144 | 220 / 72 | 35 / 28 | 1.05 / 1.15 | .82 / 1.11 | - | 98 + 109 |
| 13 | fern | 288 (one level) | 243 | 288 | .7 | .27 | .52 | - | 107 + 137 |
| 14 | plant | 360 (one level) | 360 | 360 | .4 | .56 | .28 | - | 88 + 81 |
| 15 | rock1 | 342 / 123 | 351 / 165 | 0 | 0 | 1.99 / 1.95 | 1.86 / 1.86 | - | 33 + 46 |
| 16 | rock2 | 244 / 104 | 249 / 140 | 0 | 0 | 1.85 / 1.85 | 1.88 / 1.88 | - | 53 + 43 |
| 17 | rock3 | 419 / 105 | 458 / 52 | 0 | 0 | 2.00 / 1.97 | 2.61 / 2.61 | - | 49 + 43 |

(*) low branches cross the 1 m cut, so there is no clean trunk number. Placement scale is about .9 to 1.6 for trees and .1 to 1.7 for rocks.

## File format to match
`dict(kinds, mesh, layers, place)`. `mesh[kind]` is a list of levels, each `V N U L ao sw I` (metres, Y up; L = texture layer; ao and sw 0..1; I flat uint32; each level has its own vertices).
`layers` is float32 (8, 512, 512, 4), sRGB colour + alpha. `place` is float32 (1739, 6): x, z (board units, x .7 = metres), turn, scale, kind, tint. UVs must stay inside -8..8.

## Facts that shape the art
- Layers 0-2 (bark) and 7 (rock) are opaque. Layers 3-6 are cut out at alpha .5, flutter in the wind, and have no back-face flip, so bent normals work on both sides.
- Colour multipliers, linear, over the texture. Layers 3 and 4 by tint 0-3: sun (.85,1.33,.31) (.61,1.15,.35) (1.22,1.37,.31) (.44,.96,.41); dusk (.74,.11,.21) (.39,.16,.47) (.87,.23,.14) (.25,.19,.47).
  Layer 5 at tint 1: sun (.31,.74,.35), dusk (.31,.37,.68). Layer 6: sun (.80,1,.62), dusk (.50,.32,.80). Layer 7: sun (1.12,1,.80), dusk (.64,.56,.86), river (.66,.74,.72). Bark: none.
- So **teal is impossible on layers 3 and 4 at dusk** (green is at most .23). Paint teal leaves into layer 5, for example linear (.25,1,.72), or into layer 6.
- Near model under 11 m, middle 11 to 25 m, beyond that a 160x240 picture taken from the near model with tint `kind % 4`. Placement tints are random, so trees change colour at 25 m. Setting the tree tints in `place` to `kind % 4` fixes that without touching the game.
- The far pictures of kinds 4-6 always use sun colours, so the 101 pines on the dusk side turn green in the distance. That needs a small change in `field.js`.
- Collision ignores the kind: the map blocks a fixed 1.25 board units (.875 m) round every tree. Trunks and roots inside about .75 m are safe. Keep leaves above about 2.2 m, because players walk underneath.
- The common and twist trees carry 450 to 800 m2 of leaf cards each, which is a lot of overdraw for a headset. Aim well below that.

## Lines to change in `packworld.py`
- Line 34 (`light()`) and line 94 (`main()`): `'nature.pkl'` becomes `'nature_new.pkl'`. Nothing else, if the 18 kinds keep their names and order.
- Line 46 scatters one shadow point per .055 m2 of leaf. With much less leaf area the ground shadows get lighter; lower that number to match.
- Line 48 lists the small plants by name. Extend it only if new kinds are added.

## What I would do next (ideas, none tried)
1. Write a small preview renderer with the exact `NATURE` shader maths from `field.js`, or use `wartable-web/tests/pages/battlefield.html`, and judge everything through it.
2. Trunks: blend tapered capsules (trunk, 5-7 roots, 4-7 limbs) as a distance field, carve twist ridges and 2-3 big scars, mesh it, reduce to about 1,100 triangles near and 250 middle.
3. Foliage: 6-9 domed clumps with flat undersides. Each is a dark opaque inner volume plus 25-30 folded cards laid like shingles, bases tucked in, tips outward and down. Normals from the clump surface, ambient from ray casts so gaps between clumps go dark.
4. Leaf layers: three 256 px sprays of 12-18 fat leaves (warm top, middle, cool underside) and one opaque leaf-mass square. Keep a margin between them for the mip levels.
5. Families: sun = broad twisted oaks; dusk = thorned, half bare, violet clumps with teal accents and hanging moss; third = slim curved trunks with stacked flat pads and a hanging fringe.
6. Rocks: flat facets with hard normals, strata ledges, moss caps; side UVs run with height so the layers line up round corners. Flowers and mushrooms go inside `plant` and `fern`, because the kind list is fixed. Give both a second, lighter level.
7. Then the review sheets: `review/trees.png`, `review/plants_rocks.png`, `review/grove.png` (eye height 1.6 m, at 2, 8 and 30 m).
