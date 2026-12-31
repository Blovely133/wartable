# A new beast, from a raw sculpt to a figure that fights

Six beasts of the camps were made this way: Ramlet, Cairnling, Bramblehare, Gloamcap, Hummock, and in the end Barkram's paint and motions too. All of it is one tool, `tools/art/live.py`, with one line per beast, and one script that calls everything, `kit.sh`. The first round takes ten minutes and gives you a beast that already walks, strikes and falls. **You do not make him from nothing. You make him good**, and that takes a day.

Three things that hold for every beast:

1. **Look through the eyes of the player from the first hour** (`eyes`). A beast can be good from all sides and still die straight through the player, or hide his own face while he strikes.
2. **The sculpt is what somebody liked.** Do not wash it out and do not paint over it. Lay both beside each other in the real game after every round (`try`), and ask `lost` what got lost.
3. **Hands, claws, face.** The player stands in front of them. Triangles for them, no stumps, and never an open palm towards him.

## 1. What you need

- A sculpt: `<folder>/body.glb` below `wartable-art/gen` (`WARTABLE_GEN`), about a million triangles and one painted picture, standing upright, arms away from the body, looking towards +z.
- The finished figures of the game (`wartable-art/finished/out`, or `WARTABLE_FIGURES`): the packer writes the shapes of all of them into one file, so all of them have to be there. If one is missing, `pack` stops and lays the old files back.
- Two Pythons, as for all figures: one with numpy, scipy, cv2, embreex, xatlas, fast_simplification (`WARTABLE_PY`), one for the packer (`WARTABLE_PACKER`); `astcenc`, and node with meshoptimizer (`WARTABLE_TOOLS`).
- The game served somewhere: `GAME=http://127.0.0.1:8099/`. Take a copy of it for your work, not the one people play.

Then, in an empty folder of your own outside the game:

    K=<the game>/tools/beast/kit.sh
    bash $K start reedback 67 rb_ 3.0 reedback_gen        name, next free number, letters of his motions, metres high, folder of the sculpt
    bash $K run raw,skin,thin,flat,ask,paint,fig,look     the first round
    bash $K know                                          the game learns his number, height, circle and piece
    bash $K pack                                          motions and figure into the game
    bash $K piece                                         his figure for the war table
    bash $K eyes a1                                       a real fight, seen with the player's eyes

| file in your folder | what it is |
|---|---|
| `line.py` | his line: joints, thickness, repairs of the shape, colours. Every word stands at the head of `live.py` |
| `moves/<name>.py` | his nine motions. The words of a pose stand at the head of `tools/art/two_legs.py` |
| `know.json` | what the game must know. `high` is how high he STANDS in `idle`; `tests/sizes.mjs` prints the number |
| `show.json` | where the camera stands for the large picture and the film |

`pack` lays the first two into the game as `tools/art/beasts/<name>.py` and `tools/art/moves/<name>.py`. **The `.pkl` files in `art/out` are links to the finished figures: never write into one**, the tools replace them.

| | seconds, small / great | MB |
|---|---|---|
| the first round | 67 / 105 | 800 / 2,200 |
| `pack` | 31 | 900 |
| `eyes` | 25 | browser |
| `py rawpack <name>` (once; again after new joints) | 5 / 9 | 1,500 |
| `try`, a round of colours beside the sculpt | 25 / 60 | 1,000 / 2,000 |
| `clips m2`, then `CLIPS=m2 bash $K rules`: a round of motions without packing | 6 + 8 | 300 |

Where to begin again after a change: colours: `paint,fig` (`try` does that). Joints, `wide`, `soft`, `own`: from `skin`. `shape`, `calm`, `big`, `matter`, `thorns`: from `thin` (`STEPS=thin,flat,ask,paint,fig bash $K try ...`). `room`: from `flat`.

**A good order:** first round, `eyes` and `try`, and you know him. Then shape (claws, horns, thin things), then motions (how he stands, his deed), then colours, then everything once more together, tests, pictures.

## 2. Shape

- `J`: joints in metres, `x > 0` is his left. `bash $K py sticks <name> shots/s1.jpg` draws them into the sculpt, `py near <name> shots/n1.jpg x y z half` shows one place with a net of metres. `ends`: where the last bone of a row stops. If jaw or brow follow the neck, the head needs more lines (`lines=dict(Head=[...])`), one to the nose, one along each horn.
- `wide`: how thick the body is about each bone; the border between two bones lies where the way to both, divided by `wide`, is equal. `soft`: over how many metres they hand over. Less at hands and feet, under 1 cm for stone.
- **Decide first who gets the two spare bones** (`extra`) and the chains that swing by themselves (`chains`: ears, tail). Whoever growls wants a jaw before anything else. Gloamcap gave both away for his cap and cannot open his mouth.
- What is stiff follows ONE bone (`stiff`, `own(q)`), or it bends like rubber: stones, horns, a hive, antlers on the skull and not on the ears.
- **`big`: triangles where the player looks**: face 1.35, hands 2.0, feet 1.7. Look at the hands (`look a1 cmp:hands`) and move the balls until fingers are fingers.
- **What is thinner than about 1.7 hundredths of his height is drawn in and ends as a stump**: claws, horn tips, antlers, twigs. Put it on again in `shape(s)` with `s.rod(a, b, r0, r1)`, stouter than that at its thin end.
- `calm=[(where(p, n), rounds)]`: fur, moss, gills, made smooth before they are cut down; their lines come back as relief. Four rounds for fur.
- `room(p, n)`: more of the picture for what the player sees in a fight. Face and what is on his forehead first, back and soles last. At his own striking distance one point of a headset is about 1.5 mm of him; 300 points to a metre look sharp there, 200 do not.

## 3. Colours and relief

- The fine shape of the sculpt comes as a picture of slopes (`<name>_n`), which the game puts under its own light: folds, bark, tufts, cracks. **Do not paint light and shadow of what is fine.** Into the paint belongs only what light does not do by itself: dark in the cracks (`q.crease()`), dirt about them, worn pale edges. `q.lift` (metres) is relief of your own on top, `q.rough` (.05 to .10) how rough the skin is from close by.
- The first round is the sculpt's own paint (`paint=lifted`). Then `parts` and `paint=dye`, and stay near it.
- **Large light and dark before anything small.** The face stands out (6 L or more against belly and shoulders), the legs grow darker towards the ground. That is what makes him readable at 20 m. `py lost <name>` says it in numbers.
- Three or four colours that belong together, warm in the light parts, cold in the dark ones, and **greyer than you think**: the game's light makes everything yellower and louder. Moss is an old hide, not a lawn: in OKLab a chroma of .035 to .050 at a hue of 100 to 120 is as much as he may have.
- Little shine (.03 to .08). What shines needs a dark rim, or it glitters. Wet, brown and shiny is chocolate.
- Own light (`own`): 0 none; .10 to .60 faint until his deed raises it (gills, a hive, rings on a forehead); from .76 on always bright: eyes. Paint it a neutral light grey, the game makes it amber on the sunny half and blue green on the dusky one.
- Eyes: narrow, under a heavy lid that falls towards the nose. A round yellow ring looks like a toy. `q.afar` makes them larger in the far version, or they are gone at 12 m: look at 7, 11, 17 and 25 m, in the sun as well.
- What is drawn by a rule (rings, cracks) has to be drawn into the far version by the same rule, only coarser, or it disappears at the change. `q.dot` is how many metres one point of the picture covers: no line thinner than two of them.
- Limits come LAST in `paint`: what is multiplied after a limit gets past it. L of 1 % not below 4 to 7, of 99 % not above 72; strong colour under 10 %.

## 4. Motions

Nine clips that begin with his letters: `idle run atkA atkB slam roar hit stun death`. What is missing is simply not played. The pattern works out from his own bones how far he comes forward, how high his head is held, how quick his steps must be and how his arms fall when he is dead. Then make it **his own**: how he stands, how he looks aside, and above all `slam`, his one deed.

**Four rules** (`rules` says `good` or `NOT YET` for each in eight seconds):

1. **A blow ends where the hero stands:** within .40 m of his body between .36 and .60 s; it lands at .44. The great ones strike from 2.34 m, the small ones from 1.79 m, middle to middle. His head stays .70 m off the hero's eyes. Nobody comes nearer to him than that: whoever walks on is stopped just inside it (`glide` in `js/sim.js`).
2. **Nobody dies through the player:** he falls backward or to the side, nothing of him comes nearer than .60 m to the eye.
3. **A foot that stands does not slide:** 5 cm in a motion, 7 in a blow into which he steps, 4.5 with every step of the walk. Two keys with the same `rf` / `lf` hold it.
4. **The dead lie on the ground:** trunk between -2 and +7 cm, no arm in the air. `b.lay(pose)` lets head and arms fall.

And what no number says, only the pictures of `eyes`:

- **The striking hand is seen from the first moment**, out to the side at the height of the shoulder. Behind the back or in front of the belly nobody knows what is coming. Two blows must be told apart in the first tenth of a second.
- **He looks at whom he strikes.** What he wears on his forehead goes up or aside when he winds up. Barkram's first motions lowered the head, and all one saw of the blow was his disc. In the wind-up both eyes should be visible, and nothing of him should fill more than a third of the view.
- **Never an open palm.** In `rb` / `lb` a roll above 0 turns it to the player. A beast hangs, winds up and strikes with a roll of -30 to -60 and the fingers down (20 to 50). If the thumb points up at the landing he offers you his hand: turn on until the back of the hand is up.
- **Small ones are seen from above**: crown, shoulders, back. Let them look up.
- Wind up with the trunk, not with the shoulder; an arm thrown far back tears the skin under the armpit.
- A heavy one is slow at the start and fast before the blow, stands still for a tenth after it and comes back slowly. What is large and stiff on his head comes later than the head (`b.lag`). What swings by itself must not whip through the view: make it stiffer.

| clip | what the game does with it |
|---|---|
| `idle` | loop: breath, weight from foot to foot, once a round a look aside |
| `run` | loop at 3.64 m a second |
| `atkA`, `atkB` | in turn, stretched so that `hit=.44` falls on the blow of the rules; a stun breaks them off |
| `slam` | his deed. The motion is there, no rule uses it yet: warning .9 s, the blow at `hit`, his own light is raised with it |
| `roar` | he notices you, and the whole camp looks up. Struck from afar he has no time for it and only his voice is heard |
| `hit` | only after a hard blow (70 life or more), never over a blow of his own |
| `stun` | loop, hangs |
| `death` | last pose with `dict(hold=True)`, `touch=1` in the poses on the ground |
| `nap`, `wake`, `up` | only for one who lies there as a heap until somebody comes (`doze` in `js/field.js`; Cairnling). His stones are also pushed off their places: `ob` in his motions |

`run check` measures the finished figure: torn triangles, what goes into the ground or into what.

## 5. In the game

    bash $K eyes a3                                             notices you, blows, death, with the player's eyes
    ONLY=1 bash $K try a3 raw,now whole+face+hands+back sun,dusk     beside the sculpt
    bash $K look a3 row lod far glitter table lie:2.3 between:walk+stunned+dies

Ask each time: is he grim, weathered, quiet, with one clear outline? Do he and the boar look like one family?

- `far`, `lod`: as large and as fine as a headset shows him. A leap in colour or shape where one version gives way to the next? The great ones (`great=1`) change at 7 and 17 m, the others at 4.6 and 11.
- `glitter`: he should not flicker more than the boar.
- War table: `piece` in `know.json`: how rich his colours are there, over how many neighbours they are blended, how strong his light and dark is. A thumb needs a stronger drawing than a giant: 1.2, 3, 1.7 for all six.

**Where he lives, and what he is worth.** `BEASTS` in `js/data.js` (life, damage, armour, worth) and `CAMPS` (who comes together, and where each of them stands). Every crew of a level must be worth the same and be as hard as the others there. Life, damage a second, gold and experience are the mean of the others; armour then settles what is left, and only fights settle armour: let heroes of a real match clear every crew of that level a hundred times. **A giant alone with the numbers of a whole crew costs twice as much life**, because his damage never gets less: that is why Gloamcap and Hummock come with company. After that `node tests/camps.mjs`, `node tests/life.mjs`, and 150 matches before and after (`node tests/match.mjs`): length, gold from the woods and wins stay where they were.

**His voices.** Five of them: `<name>_notice` (he has seen you), `_blow` and `_blow_b` (his two blows), `_hurt`, `_death`. Words in `tools/sounds/prompts.mjs`, picks in `picks.json`; section 6 of HANDOFF.md says the rest.

**Tests.** `bash $K tests`, then all others of HANDOFF.md, section 2. Three of them concern beasts in particular:
- `node tests/light.mjs deaths`: whoever dies lights up once and never again. A great body is half of the view, and a flash that comes back six times a second is a danger, not a picture.
- `node tests/quick.mjs` stands before every crew of `CAMPS`: nothing may be built at that moment. If it says `built for ...`, a shader was prepared in another way than it is drawn, and in a headset the picture stands still for a third of a second.
- `node tests/afar.mjs`: the download. Raise its limits and `total` in `js/gfx.js` (the bar while loading) together.

## 6. What a beast costs

| | small (Ramlet, Cairnling, Bramblehare) | great (Barkram, Gloamcap, Hummock) |
|---|---|---|
| triangles near, middle, far | 9,000, 3,400, 1,100 | 11,700, 4,400, 1,300 |
| picture, picture of slopes | 1,024, 1,024 | 2,048, 1,024 |
| download, headset / others | .7 / .5 MB | 1.6 / .8 MB |
| of it: body, motions, voices | 160, 50, 45 KB | 220, 65, 55 KB |
| piece for the war table | 3,800 triangles, 45 KB | the same |

All six together are 6.9 MB for a headset and 3.8 for everything else. One beast is one more figure and no shader of his own; a light he carries (`lamp`) and the rings on Barkram's forehead are one each. A whole crew before you is still less than two sides of heroes.

## 7. Traps

- **Splinters.** Pressed-on scabs, threads and leaf edges end as dark needles. The tool draws a closed skin round a heap of cubes; if you still see needles: `thorns=(.2, 100)`, or cut them in `shape`.
- **Weights across a gap.** The way is measured through the body: where arm and belly touch in the sculpt, the hand pulls at the belly. `gaps=1` keeps narrow gaps open.
- **Toes sink into the ground while he walks:** the foot rolls over its tip. Give `ball` or a longer `ends foot`.
- **A clip's name without his letters is not found**, and he stands there with his arms out.
- **He is drawn as somebody else on the war table:** his piece is missing (`piece`).
- **Judge the paint in the game, not in the pictures of `look`** the tool makes itself: in the game it is yellower, harder and shinier.
- **A picture of slopes from another round** looks like old bark in the wrong places. Always `paint,fig` together, then `pack`.
- **`X has a new shape and old paint`** in `tests/paint.mjs`: his body was packed without his picture. Pack him once more.
- **Laying flat a picture of 2,048 takes twenty minutes.** The tool lays flat at 1,024 and paints at 2,048; do not change this. If `flat` stands still for more than two minutes, the skin has needles: see splinters.
- **Paint that disappears:** the fourth channel of his picture lies below 9 somewhere, and the packer takes that for unpainted.
- **A browser shows an old picture under the same name.** Give every round a mark of its own (`a1`, `a2`): that is what the marks are for.

## 8. What gets lost, honestly

Outline, face, the drawing of folds and cracks and the places of light and dark stay. Thin ends, torn flaps, undercuts and fine hair go: a million triangles have become twelve thousand. A little more than half of the sculpt's range of light and dark is left, in part on purpose, because its black would be a hole in the game's light. From arm's length the paint of a belly is soft. When a blow lands, a forearm comes nearer than .8 m to the eye for a moment and is drawn as a raster: the game's rule for everything so near.

## 9. Whose file to read for what

| | in `tools/art/beasts` | in `tools/art/moves` |
|---|---|---|
| Ramlet | rings painted by rule, near and far; a disc tilted back so that the eyes are seen | a butt with the head; quick steps |
| Cairnling | four stones, each on one bone; roots as wood; dark gaps | sleeping as a heap, waking, falling apart |
| Bramblehare | fur, antlers and claws put on again, ears that swing | a leap; two fists |
| Gloamcap | a stiff cap, cracks and splits of its own relief, gills that glow (`lamp`) | heavy steps from stump to stump, the cap comes later than the head |
| Hummock | a face carved out of a hive (`shape`), honey, eyes that carry far (`q.afar`), light in the holes (`lamp`) | very long arms |
| Barkram | grown and calculated together, in a workshop of his own: `tools/art/figures/barkram_body/make.py`; room in the picture by what the player sees (`see_share.py`), the closest packing (`packer.py`) | on all fours, the head thrown up before he strikes |
