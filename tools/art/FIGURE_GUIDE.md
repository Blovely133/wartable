# Making a Wartable character

How a picture becomes a hero you can stand inside. Read all of it once, then keep `figures/solenne.py` open: it is the finished example for the fit, for panels of cloth and for hanging hair. Others show the rest: `claudia.py` hands and stiff plates, `maelis.py` cloth with an inside and a long beard, `tamaya.py` painting by rule, eyes from the drawing, rolled fingers, and hair and skirts made by calculation.

## The road from idea to game

1. **Design**: words in `figures/designs.mjs`, four concept pictures each (`wartable-tools/concepts.mjs`), one picked in `figures/cast.mjs`.
2. **Sculpts**: the production line (`wartable-tools/factory.mjs`) redraws the pick in a strict T-pose, turns it round, draws a close-up of the head, and generates dense 3D sculpts. Everything lands in `wartable-art/gen/<name>/`:
   `turn.jpg` (all pictures on one sheet, look at this first), `front.png v_left.png v_back.png v_right.png` with cut-outs `m_*.png` and `frames.json`, `body.glb`, and for heroes `h_front.png`, `h_frames.json`, `head.glb`. Weapons are in `gen/weapons/w_<name>.glb` with `w_<name>_frames.json`.
3. **Recipe**: `tools/art/figures/<name>.py`, a short script on top of `tools/art/figure.py`. It fits the skeleton, straightens the pose, closes the fist, replaces thin cloth with clean panels, swaps in the fine head, hangs cloth and hair on bones, places the weapon, reduces 300,000 triangles to 20,000, unwraps, bakes and paints. Out comes `wartable-art/out/<name>.pkl`. `wartable-tools` and `wartable-art` stand next to this repository; run everything from the repository's own folder. The generators in `wartable-tools` and the sculpts in `wartable-art/gen` are too big for any branch and exist on this computer only, and so do the scripts beside them; the finished `out/*.pkl` are kept on the branch `art-source`.
4. **Look**: `bash ../wartable-tools/show.sh <name> turn poses eyes lods` packs it into a preview copy of the site and films it with the game's own shader and motions. Pictures land in `gen/<name>/shots/`.

```
PY=../wartable-tools/venv/Scripts/python.exe
QUICK=1 $PY tools/art/figures/<name>.py      # rough and fast: check shape, fit, motion
$PY tools/art/figures/<name>.py              # the real one, about a minute
bash ../wartable-tools/show.sh <name> turn poses eyes lods
LOOK="play staff_atkA 0 .8 10 quarter" bash ../wartable-tools/show.sh <name>     # one motion, frame by frame
GAME=http://127.0.0.1:8098/ node tools/dev/stretch.mjs <name>                    # counts torn skin and cloth in every motion
GAME=http://127.0.0.1:8098/ node tools/dev/stretch.mjs <name> kneel .1           # the worst triangles at that moment, and the bones that hold them
```

`figure.py` lets one build run at a time and makes the rest wait (`FIGURE_SLOTS=2` for a PC nobody is using); `show.sh` runs one at a time. Both are shared with other artists, so do not bypass them, and never run anything else that needs more than about 3 GB. The generator (port 8199) belongs to the production line: do not send it work unless your task says so.

## Space and places

Metres, +Y up, +Z forward, +X the character's **left** (image right in a front view). Every part keeps `S` (where a point is on the sculpt; colours are looked up there) and `P` (where it is in the straight T-pose). Masks on the body are usually made from `b.S` before `F.pose()` and from `b.P` after it.

`F.H` is the height from soles to the top of the **skull**. `skull=` in `F.body()` says how far up the sculpt the skull ends, as a fraction, so horns, crowns and tall hair do not count: measure it on `front.png`.

## The calls, in the order you use them

- `F = Figure(name, height, 'f' or 'm', size=1.)`: 'f' and 'm' only choose the reference proportions. `size` scales the finished model in the game.
- `b = F.body('body.glb', skull=.93, tris=9500)`, then `b.views(F.lib)` so the crisp pictures are laid back on.
- `F.fit(**fix)`, then **`F.proof()`** writes `gen/<name>/proof_S.jpg` with the joints drawn on the sculpt. Look at it. The automatic fit assumes normal adult proportions; for short, stout or big-headed characters pass the joints you want: `F.fit(pelvis=(0, .62, -.04), thigh=(.11, .63, -.04), calf=(...), foot=(...), upperarm=(...), lowerarm=(...), hand=(...), neck_01=(0, ...), Head=(0, ...), spine_01=..., spine_02=..., spine_03=...)`. Sided joints are given for the left and mirrored; `hand_r=` sets one side. `Head` belongs at the base of the skull, `neck_01` at the base of the neck, `hand` at the wrist crease.
- `g = F.fist('r')` closes the right hand and returns the middle of the grip. `F.fist('l', curl=(22, 30, 18), thumb=(-.62, -.25, .75), bend=12)` relaxes the left. `curl` is degrees at knuckle, middle and end joint; `thumb` is where the thumb ends up pointing. If it says "fingers not found", the fingers touch: try `need=3`, or curl by hand (see `fist` for how). For a hand it tears, one with fingers already curled or of very different reach, `fingers(F, side)` in `squad.py` bends every finger along its own middle line (see `cindra.py`). It takes the finger that stands apart for the thumb; `root=True` takes the one that begins nearest to the wrist, for a hand with spread fingers (`maelis.py`).
- `h, sa, v = b.hsv()` with `x, y, z = b.S.T` to make masks; `b.grow(seed, allow)` floods through the surface from a seed without leaving `allow`; `b.soften(mask, rounds)` feathers.
- `F.pose()` binds and straightens the body. Before it, nothing has weights.
- `F.sheet(b, mask, thick, tris, name, axis, up)` **replaces thin cloth**. The generator leaves pinholes in thin cloth, so every hanging panel, cape, skirt panel or coat tail should become a sheet. `axis='z'` for flat panels in front or behind, `'back'`/`'front'` for cloth that wraps round the body, `'x'` at the sides. `up` runs it further under the belt so no gap opens. Afterwards `b.drop(mask)` the old cloth, including scraps under the belt, and give the sheet its places and weights as `solenne.py` does.
- `F.chain(name, points, parent, stiff, drag, grav, rad, kind)` makes swinging bones; `F.hang(part, mask, [chains])` gives points to them. Several chains share a wide panel. Good cloth: `stiff .45, drag .12, grav .9, rad .006 to .012`; hair: `stiff .30, drag .06, grav 1, rad .05, kind=2`. A big `rad` near the legs throws cloth upwards. `kind` 1 is cloth that slides off the legs, 2 is hair and beards, which stay `.13 + rad` away from the line between hips and chest (so a round belly wants a larger `rad`), 3 is light ribbons, and 4 is a wide panel in front: it lies on the thighs, bends over the knees and hangs down from there, also when he sits or lies on his back. Give a panel two chains of kind 4, one over each leg.
- `F.rigid(part, mask, 'bone')` keeps armour stiff. Use it for shoulder plates (upperarm or clavicle), knee plates (calf), hip plates (pelvis), helmets and belts (pelvis), big buckles.
- `hd = F.head('head.glb')` swaps in the fine head: it finds the same face in both front pictures, places it, cuts under the chin and seals the join. Check the join line it prints. `nudge=(0, dy, dz)`, `grow=`, `cut=` and `drop=lambda b: mask` are there when it needs help. Hair that belongs to both the old body and the new head must be dropped from one of them.
- `F.bone('weapon', 'hand_r', gp)` with `gp = F.at(g, 'hand_r')`, then `F.add(...)` for the sculpted weapon: `scale` is its full length in metres, `centre` the point of its box that sits in the hand, `turn_=[[1,0,0],[0,0,-1],[0,1,0]]` stands an upright weapon along +Z as the game wants. Then `.views(folder, prefix='w_<name>_')`.
- **Painting by rule.** The pictures bleed at every border: gold on the stocking beside a hem, skin on a collar. `finish(light=fn)` calls `fn(c, q)` once, with the texels of all parts together (`q['part']` is the number of the part in `F.parts`), and takes the colours it returns. `q['paint'](k, colour, met, rou, w)` puts plain paint of your own on the texels `k` (a mask or indices), shaded like all the rest; `w` is how much it covers. It writes into the very array `c` that was handed to you: after `c = c*1.1` you hold another one and all later paint is lost, so change `c` in place (`c *= 1.1`, `c[k] = ...`). It does not put out light of its own (`q['gl']`). `q['P']`, `q['N']` and `q['h']` say where a texel is, `q['S']` where it was on the sculpt, `q['col']` what the pictures gave it, `q['shine']` can be changed in place. `tamaya.py` is the example: `Areas` turns a smeared border between two colours into a sharp line, and seams, bursts, hems and bracelets are painted from their places alone.
- `part.cut = True` for gems and cut metal: every facet takes the colour of its own triangle. That is the colour only: for hard edges in the light the facets need points of their own, not shared ones.
- **Eyes straight from the drawing.** Every texel looks its colour up in the pictures, but how much they are believed goes by whole points of the sculpt, and deep places such as eyes are hardly believed at all. `part.face = fn(P, N)` (0 to 1) says which places take the front picture as it is, texel by texel; `part.mirror = (x, side)` is the middle of the face and the half a lock of hair hangs over: what is hidden there is taken from the other half; `part.sharp = (middle, reach, factor)` gives a region more texels. `x` is a place on the sculpt (`b.S`), the other two go by the T-pose (`b.P`).
- **Fingers that are one lump.** `roll(F, side, start, radius, thumb)` in `squad.py` rolls all four up in one row, where `fingers()` would tear them apart. `start`: where the bend begins, in metres from the middle of the body. `radius`: what they close round. `thumb`: a height; what lies lower on the hand is the thumb and stays as it is, so point it first with `fingers(F, side, None, keep, thumb)`.
- **Hollow sculpts.** Under a collar there are often two skins a millimetre apart, which cut through each other after the reduction. Drop the inner one (`inner()` in `tamaya.py`).
- **Things that hang** (a lantern, a pendant): `kind=1` with a small `stiff` and a large `grav`. Kind 3 is for ribbons and is pushed sideways in every picture.
- `levels(rec, groups)` in `grown.py` takes the place of `far`: it reduces groups of parts by themselves, so that cords and rings survive in the far versions. A group is `((names of parts), middle triangles, far triangles)`, and the one without names is everything else. It saves the figure, and `inside(rec, {...})` may follow.
- **Shapes by calculation.** `grown.py` makes solid things out of rods, leaves, strands and blobs, with paint of their own: Rowan's mantle and staff, his trees, all of Tamaya's hair. Where a sculpt gives only crumbs, this is faster than repairing it.
- **A bust with a high collar** is one piece of the head sculpt. `twin` cuts it into head and collar, and only the head is tied to `Head`, or the player would look at the inside of the collar (`tamaya.py`, CUT 1). The marks `# CUT` in a recipe only separate its sections.
- **A long tail of hair pulls the automatic centring off the feet**, and hips and shoulders belong over them. The first lines of `tamaya.py` put the sculpt back.
- `part.glow` (0 to 1 per point) lights things up; `.10` for eyes, `.5` to `1` for flames, lava, lanterns, crystals.
- `inside(far(F.finish(...)), dict(skirt=.8, beard=(.85, lambda P: P[:, 1] < 1.4)))`, with `from far import far, inside`, gives open cloth an inside, in one plain colour (how bright, next to the outside). Do not line such cloth yourself: see below.
- `far(F.finish(meta=...))`, with `from far import far`. Far away a hero is only 1,900 triangles, and the usual way of getting there can leave shreds that reach across the whole picture. `far` finds those, cuts that version again and gives what is left one honest colour. A finished model is repaired with `$PY tools/art/far.py <name>:<triangles>`.

`meta` needs: `eye` (eye height in the T-pose), `weapon` (motion set), `grip`, `tip`; `throw=1` if the trigger throws the weapon; bow: `side='l'` and the bone parented to `hand_l` with `grip` in the left hand; twin daggers: also bone `weapon2` on `hand_l` and `grip2`, `tip2`. `solid=1` draws every layer from its own side only, so a coat never shows through its lining: set it once you have looked at the figure from all sides, running too, and found no holes. `slide=.36` lets a long shaft slide that far forward through the hand in blows and on the run, when its end would go through the body. `lift=(8, 12)` holds the left arm further out at rest (degrees at shoulder and elbow) when the hand would sink into a wide hip or skirt. Creeps have no `eye`.

| Motion set | Held | Weapon runs from the grip, along Z |
|---|---|---|
| `staff` | right hand, upright | -.66 to +1.03 (long part ahead of the hand) |
| `maul` | both hands | -.59 to +1.28 |
| `bow` | left hand | -.76 to +.77, bow plane upright, string towards the body |
| `daggers` | one in each hand | -.10 to +.51 |
| `knife` | right hand, thrown | -.08 to +.33 |
| `sword` | right hand, `weapon2` shield on the left forearm | -.14 to +.88 |
| `axe` | right hand | -.29 to +.89 |

## Limits

| | near / middle / far triangles | texture | bones in all |
|---|---|---|---|
| Heroes | 21,000 / 7,600 / 1,900 | 2048 | 58 |
| Creeps | 10,000 / 3,800 / 900 (`finish(size=1024, lods=(10000, 3800, 900))`) | 1024 | 34 |

A good split for a hero: body 9 to 11 thousand, head 5.5, cloth 2, weapon .8 to 1.5. The head gets `texel=2.1` so the face has the most paint.

## Soldiers and beasts

They get 9,000, 3,400 and 1,100 triangles and one picture of 1,024. `squad.py` holds what they need more often than heroes do. The order that works (`goblin.py` and `hexer.py` are good to copy):

1. `b.thin = True`, then `F.fit(...)` by hand. `STOP=fit` stops there and draws the joints over the sculpt.
2. Drop what nobody can see (`unseen`: thighs under a robe, and the right hand, which `paw` replaces by a fist round the handle), then what is left over (`crumbs`). Dropping leaves small holes, so only drop what is really hidden.
3. `sever(b, one, other)` wherever two things only touch: feathers and hood, nose and necklace, boots and robe. This is what cures most torn triangles (the hexer went from 647 to 4). Draw the group in a loud colour first: one that is too large cuts holes.
4. `F.pose()`, then who follows which bone: `ownleg` for legs that stand close, `follow` for things that keep their shape, `ease` where skin or cloth has to give.
5. `upright` straightens a weapon that was sculpted at an angle; the grip goes to the origin of the bone `weapon`.
6. `picture(b, head, hands)` gives face and hands more of the paint, `far(F.finish(...))` ends it. `light=` can lift colours that are too dark to be seen from afar.

## What goes wrong, and why

- **A plank sticks out behind when the head bows.** Hair below the neck is still tied to `Head`. Give it `spine_03` first, then hang it (see `solenne.py`). If it only sticks out when the hair flies up, something dark that is not hair, such as the back of a belt, was caught in the hair mask: start the mask higher and stop it above the belt.
- **Hair whips above and around the head when running.** Too little `drag` or `grav`. Judge it with `look.mjs <name> move 4.1`, never with `play`: only `move` really carries the figure through the world, and it lets you try other numbers without a new bake. A long, heavy tail wants about `stiff .35, drag .22, grav 2.4`.
- **The top of the head follows an arm.** A pauldron, puffed sleeve or big hair is inside the arm zone. Fix `upperarm`, or `F.rigid` the head-side points back to `Head` or `spine_03`.
- **A gap between belt and skirt.** The sheet starts too low: raise `up`, and start the chain's first bone at the belt line.
- **Blue or grey specks on edges.** Background showing: the cut-out is too generous. `believe=.8` on the part, or fix the `m_*.png`.
- **Dark holes open in a robe that swings, though it looks whole at rest.** Two layers lie close together and are cut down to different triangles, so they come through each other in every fold. Use one layer and `inside`. The sculpt may have a second wall of its own: a panel that was a hollow box cost Maelis a day. `covered` in `maelis.py` finds what has more of the same cloth in front of it.
- **A hand or foot stays behind.** Look at `proof_P.jpg` (`F.proof(pose='P')`).
- **Your own arms look like tree trunks, or the hands are not at the controllers.** Nothing to do in the recipe: `pack.py` measures every hero against Solenne (`own.py`) and writes `own` into the figure: `k` the size of your own body, `back` how far it stands behind your eyes, `s` how much slimmer each bone is drawn for your own eyes only. `tests/paint.mjs` keeps the numbers within bounds, `tests/headset.mjs` checks that hand and controller are in the same place. A wide sleeve that ends at the elbow needs a painted inside, because from above you look into it.
- **The fallen body lies in the ground or above it.** `pack.py` lays everybody down by itself (`lie.py`), so there is nothing to do in the recipe. `node tests/fallen.mjs show` prints how high every part ends. If one is far off, the wrong skin hangs on that bone.
- **Smeared tops of shoulders and heads.** No picture sees them. Usually fine; if ugly, paint them with `part.tint` (rgb + strength per point).
- **From your own eyes you see hair, collar or cheek.** Only what is tied to `Head` is hidden for the player, not what is tied to `neck_01`, so tie anything within 15 cm in front of the eyes or above the chin to `Head`. `eyes` shows it. What hangs from the head and goes on over the chest (a long beard, a mane) is pulled towards the place where the hidden head shrinks to: put that place under the chin with `sink=` in the meta, and tie the hair at the back to bones of its own, `scalp` on the head and `nape` on the chest, which are hidden together with the head (`maelis.py`).

## Is it finished?

Compare `turn` with the concept side by side, then go through this list and fix what fails:

1. It is clearly the character in `turn.jpg`, and the face is as good as the close-up picture.
2. Both hands look like hands; the right one closes round the handle, and the handle goes through the fist, not beside it.
3. Every pose in `poses`: `stretch.mjs` counts fewer than 150 torn triangles near and none longer than .20 m (Solenne: 123), no stretched skin, no spikes, no planks, no cloth through the whole body, feet on the ground, elbows and knees keep their thickness.
4. `eyes`: a clear view ahead; looking down you see a believable body, both hands and the weapon.
5. No holes, no floating scraps, no see-through cloth, no visible join at the neck.
6. `lods`: the middle one still looks right at 4 m, the far one keeps its silhouette and colours.
7. Glow only where something should glow, and no large pure white or pure black areas.
8. Adults, fully dressed as drawn; nothing sexual.
