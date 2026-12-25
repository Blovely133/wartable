# Wartable art brief (read all of it before you start)

Wartable is a first-person VR hero battle that runs in the Quest 3 browser (three.js, WebXR). Players stand life-size next to
these models and look down at their own body. The owner saw the first version, which was built on free CC0 packs (bodies, faces,
hair, outfits, trees, rocks) and said he does not like them. **Everything visible must now be modelled from scratch by us.**
Your work replaces that. The bar is a hand-sculpted, hand-painted hero from a top-tier MOBA, seen from one metre away.

## Look
- **Changed on 24 December 2026. The players want less of a cartoon and more of the worn, earthy look of Dota 2. Where a line below says something else, this one counts.** Weathered real materials, each with its own wear: chalky stone, tarnished bronze, split bark, matted fur, faded cloth. Colours of earth, quiet: strong colour on less than a tenth of a figure, a twentieth of a building; full strength only for magic and eyes.
  Three brightness steps far apart (one large part really dark, one really light), dark at the foot, light at the head. No outline, no light line round every plate, nothing evenly clean, nothing mirrored to the last scratch. Faces earnest, eyes small and deep; round doll eyes and smiles are out. Shapes and ideas stay as they are.
  Paint as you always did: the last step of colour is laid over the packed picture by `tools/art/tone.py`, where a new figure gets a rule of its own, or none if it stands well beside Solenne, the Mossback and the boar.
- Stylised, painterly, sculpted. Big readable shapes first, then secondary forms, then sparse small detail. Leave calm areas (about 70/30).
- Strong silhouettes that read at 40 m and still reward a look at 50 cm. Exaggerate: hands 1.15 to 1.25x, forearms, calves, feet, shoulders,
  collars, hair masses. Head slightly large (about 7 heads tall for slim heroes, 6.5 for heavy ones). Never mannequin-like, never generic.
- Faces are adult, characterful and all different: clear planes for brow, cheekbone, nose bridge, jaw; eyelids with thickness; sculpted lips with a real
  parting line; ears. Eyes 10 to 15% larger than life. Not anime, not photoreal, not doll-like. A face that looks like a smooth egg with paint fails.
- Hair is sculpted in thick tapering locks with ridges and overlaps, built over a proper scalp mass. No helmets, no spaghetti.
- Cloth has thickness, hems, and folds that start somewhere for a reason (pins, belts, knees). Metal has bevels, layered plates, rims.
- Hands: five separate, jointed, believable fingers. The player sees their own hands all the time, so they get extra care.
- Paint: hand-painted light. Warm bright tops falling to cooler darker feet, painted ambient shade in the cavities, crisp lighter edges on hard
  materials, hue shifts in the shadows (never plain grey), visible but soft brushwork. Three-colour schemes, 60/30/10.
- Original designs only. Do not imitate any existing game's, film's or comic's character. Ours are listed at the end.
- Comfort: no strobing or high-contrast fine stripes (they shimmer in a headset).

## Hard contract (the game reads exactly this)
- Units metres, +Y up, +Z forward, +X = the character's LEFT. Rest pose is a **T-pose**: arms straight out along X, palms down (-Y), thumbs forward (+Z), feet flat, toes forward.
- Skeleton: the 22 bones in `rig.py` (`BONES`, `PAR`, `PARI`): pelvis, spine_01..03, neck_01, Head, clavicle/upperarm/lowerarm/hand _l _r, thigh/calf/foot/ball _l _r.
  All animation clips are rotations from this T-pose, so you may move joints to change proportions (longer legs, wider shoulders); arms must stay on one straight line along X.
  Typical joints, female 1.73 m: pelvis (0,.932,-.046) spine_01 (0,1.055,-.015) spine_02 (0,1.164,-.002) spine_03 (0,1.291,-.002) neck_01 (0,1.485,-.041) Head (0,1.550,-.011)
  clavicle_l (.029,1.431,.016) upperarm_l (.152,1.418,-.054) lowerarm_l (.392,1.418,-.059) hand_l (.641,1.418,-.052) thigh_l (.111,.944,-.052) calf_l (.111,.535,-.032) foot_l (.111,.071,-.077) ball_l (.111,.015,.062).
  Male 1.80 m: pelvis y .949, neck y 1.52, Head y 1.60, upperarm x .192 y 1.456, lowerarm x .443, hand x .683, thigh x .091 y .971, calf y .542, foot y .087.
- Extra bones: `H.bone(name, parent, pos)`, and `H.chain(...)` for anything that swings (hair tails, skirts, capes, tassels). **At most 58 bones in all.** Give each chain real thickness and sensible weights.
- Every vertex has up to 4 bone weights that sum to 1. Joints must bend cleanly: elbows and knees to 130 degrees, shoulders from T-pose down to the hips and up overhead, wrists 60 degrees. Keep volume.
- Hands: the right hand is a closed fist round a grip of about 13 mm radius whose axis is +Z through the palm centre `g`. The weapon hangs on bone `weapon` (parent `hand_r`, at `g`) and points along +Z in the T-pose.
  The left hand is relaxed and slightly open unless the design says otherwise. Fingers are rigid with the hand bone (no finger bones).
- First person: the camera sits at `meta.eye` (height of the eyes) and everything weighted to Head is hidden for the owner (what hangs on neck_01 is not). So anything that stands above chin height or within 15 cm in front of the eyes must be weighted to Head,
  and collars, pauldrons and chest pieces must leave a clear view forward and down.
- `H.meta = dict(eye=<eye height>, weapon='<motion set>', grip=g.tolist(), tip=<weapon tip in T-pose>.tolist())`.
- Budget after `finish()`: 20-22k triangles for the near model, 7.6k middle, 1.9k far, one 2048x2048 texture (RGB = painted colour, alpha above .5 = glow strength). No separate transparent parts.
- Output goes to `out/<name>.pkl` in the art folder. What the game ships is packed from `finished/out`, and only a finished figure is copied there.

## Tools that exist in `/home/claude/wartable/art2` (python3, bpy 5.3.1, numpy, scipy, cv2, meshoptimizer; gcc is available)
- (In this repo the tools are in `tools/art` and the data in the `art-source` checkout; read `art2/` below as those two.)
- `rig.py` quaternions, forward kinematics, the bone tables. `forge.py` `Part` meshes and hard-surface builders: `tube, lathe, sheet (cloth panel with thickness), box, prism, ball, blade, shell, merge, weld`; `Part.on(bone) / .by(fn) / .move / .rot / .scale / .mirror / .bevel / .subd / .hard`.
- `hero.py` `Hero` (`add(part, dens=)`, `bone`, `chain`, `near` = copy weights from the closest part, `reshape`). Its `Source`, `body()`, `hair()`, `outfit()` and `suit()` load the packs: **do not use any of those, or any file from `/home/claude/cc0`, for shapes or textures.** (The motion clips from there are fine for posing previews.)
- `bake.py` `mat(name, colour, kind, spec, edge, glow, tip=, dark=, band=, run=)` paint materials (kinds: cloth, leather, metal, stone, gem, glow, hair, ...), `assemble()` unwrap + bake, `paint()` the painter. `forge_out.py` `finish(H)` and `preview(o, shots, file)` for posed renders with the real clips.
- `anims.py` has every motion as `out/clips.pkl` -> `(CL, META, J)`; `CL[name] = (local rotations per frame, hip offsets)`. `preview` accepts such a pair in place of a clip name.
- `heroes.py` is how the first version was built. Use it for each hero's costume idea, palette, weapon and chain layout, not for its pack parts.

## Machine rules
- Two CPU cores, 7 GB, no GPU, and other artists are working at the same time. Prefix heavy jobs with `nice -n 10`, run one heavy job at a time, keep previews small, write hot loops in C (`gcc -O3 -march=native -ffast-math`), never leave a process running.
- Only write inside your own files (named in your task), `art2/review/`, `art2/out_new/` and your own `/tmp/<name>/` folder. Do not edit shared files unless your task says you own them. No git, no network, no installs beyond pip.
- Look at your work. Render, open the picture with Read, write down what is wrong, fix it, repeat. Expect 15 or more rounds. Always check: front, side, back, three-quarter, a face close-up filling the frame, both hands close up,
  the view from the hero's own eyes looking down 50 degrees, and poses (idle, run, attack, cast, arms overhead, deep crouch). Judge the clay (unpainted) model first: if the clay is not impressive, paint will not save it.
- Be your own harshest critic. "Good for generated geometry" is not the bar.

## The heroes
- **Zeus, the Sky Father** (new). The Zeus of Greek myth, built from Greek sculpture and vase painting, not from any game. Colossal bearing, about 1.95 m, a V-shaped torso like an early classical bronze, about sixty but at full power, sun-bronzed skin, right side of chest and right arm bare.
  Hair and full beard like thunderheads: heavy sculpted curls, storm-slate at the roots to pale silver at the tips, swept up and back as if by wind. A crown of bronze oak leaves and acorns (his oak at Dodona). Stern straight brow, long straight Greek nose, eyes with a faint electric glow.
  One great mantle (himation), deep storm indigo outside, pale sky inside, wide gold key-pattern border, wrapped round the waist, thrown over the left shoulder, falling long behind, with large sculptural folds. On the left shoulder and chest the aegis: overlapping bronze scales with a small round gorgon-face boss and a fringe of little coiled snakes.
  Bronze belt with an eagle, one bronze vambrace with feather relief, short pteruges, bronze greaves, laced open sandals with real toes. In his fist the keraunos, the ancient double-ended thunderbolt: bronze grip, lotus-bud prongs at both ends, a white-blue glowing core, about 60 cm. `weapon='bolt'`. He throws it.
- **Garrun, the Stone Warden**: a walking keep of living granite with gold bands, horned great helm with a glowing visor slit, two-handed stone maul.
- **Wrenna, the Longshot**: ranger, copper braid, freckles, green hood and cloak, gold leaf trims, a huge recurved bow.
- **Cindra, the Ashcaller**: volcanic sorceress, dark skin with ember cracks, hair of flame, charred plate over a red-orange gown, ember staff.
- **Maelis, the Tidemender**: old sea hermit, teal skin, white beard, coral crown, shell pauldrons, deep sea robes, water staff.
- **Sable, the Nightblade**: hooded assassin, violet and black, slit mask, long scarf tails, twin curved daggers.
- **Solenne, the Midnight Aria**: opera diva and assassin, silver to rose twin tails, a halo of piano keys behind the head, crimson and black petal gown with a tall collar, a slim throwing dagger with a tuning-fork guard. `weapon='knife'`.
- **Tamaya, the Firework Witch**: festival fireworks maker, black hair with a magenta streak in a high tail, white and red festival coat, paper-lantern staff.
