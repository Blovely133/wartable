# Wartable: notes for whoever works on it next

A five-a-side, three-lane hero battle played in first person in the Quest browser. Plain ES modules, a vendored three.js, no build step.

| | |
|---|---|
| Live site | https://blovely133.github.io/wartable |
| `main` | the live site. A push there is online in about a minute |
| `next` | where work happens. Merge into `main` once every test passes |
| `art-source` | heavy art data: finished models (`out/*.pkl`), terrain, motions. Every release that changes a figure commits its `out/<name>.pkl` (and `out/clips.pkl` when motions changed) there. The sculpts they came from (`gen/`) and the generators (`wartable-tools`) are only on the computer they were made on |

**Everything pushed here is public.** Keep keys and private files out.

## 1. Where things stand (24 December 2026)

| Job | State |
|---|---|
| Aim with the controller, throw with the trigger | Done: ring and line where the hand points, real weapons in flight, a throw needs no target |
| Claudia, Marina, Gigi | Playable: a body, four powers, bots, sounds, a voice, portrait and table figure each. Rules in `abilities.js`, looks in `spells.js` |
| Zeus | Playable, with his own body, bots, effects, sounds, voice and portrait |
| Sable | New powers: a cloak that closes by itself when they neither strike nor cast, harder blows from behind, and a smoke bomb in which enemies cannot cast. The rules and all their numbers are in `abilities.js` (`NIGHT`, `cloak`, `stab`) and `data.js`, the looks in `spells.js` and `actors.js` (`GLASS`) |
| Rowan | The forest hero the players asked for: a ring of thorns nobody inside can walk out of, a way through the roots to any place on the map, up to five trees that fight beside him, and a white stag that leaps from enemy to enemy. Rules and numbers in `abilities.js` (`GROVE`, `rootSpot`, `quarry`) and `sim.js` (`hunt`), looks in `grove.js` and `spells.js`. Playable since release 16, with a body, a staff and trees of his own (`rowan.py`, `treeling.py`). A hero who is not ready gets `soon: true` in `data.js`: that keeps them off the page and out of the bots' draft, and on a page with `?dev` `W.ui('hero', <number>)` still plays them |
| The beasts of the wood | Thorn boars, the stone troll Mossback and Old Fenmaw, the boss at the river, each with a body, motions and sounds of its own. Whoever is only woken by the others of the pack strikes a moment later. Heavy blows take longer to land (`HEFT` in `data.js`). Old Fenmaw roars when somebody breaks his peace, and between two blows he lifts both fists over his head: everybody sees the ring they will come down on and has nine tenths of a second to step out of it (`SLAM` and `ROAR` in `data.js`, `fenmaw` and `slamAt` in `sim.js`, `duck` in `bots.js`: bots on the easy level hardly ever do) |
| Powers that ask for a place on the map | `AIM.MAP`: the button opens a map in front of you and you shoot the place, with the controller, the mouse, a finger, or on the war table itself. `Chart` in `hud.js` draws it, `mapped`, `chart` and `intoMap` in `main.js` run it, `rootSpot` turns the place you hit into open ground nearby. A new power gets all of that by saying `aim: MAP` |
| Sounds | Done with ElevenLabs: 151 effects, 5 pieces of music, 95 spoken lines. Measured and checked, but nobody has listened to them yet |
| New sculpted models | Done, all of them are in the game: the twelve heroes (Tamaya was the last, release 17), Rowan's trees, the beasts of the wood, and the soldiers of the lanes: a badger knight (`footman`), a fox with a lantern (`acolyte`), a goblin raider (`husk`) and a hexer (`priest`) |
| The war table | It is the field itself in miniature: the same ground, water, trees and buildings in the same paint, so it needs no files of its own (`Diorama` in `diorama.js`; it replaced a painted ground, simple trees and towers, 11 MB in all). Trees stand at half the size of houses (`TREE`, `LOW`, `ROCK`, `HOUSE`, `LAMP`), or they would hide everybody behind them; their shade is the blue of the light map, so whoever changes these numbers changes `TABLE` in `packworld.py` too and runs `packworld.py -w`. Only what stands on the visible round is drawn, and from far away (`LEAVES`) only the closed inside of every crown. The two maps, the small one on the console and the large one you shoot at, are pictures of this table from straight above: `node tools/dev/maps.mjs` takes them anew after every change of the ground or the woods |
| Lines across the view | `say` is for what answers the player and comes at once. `tell` is for news: it waits while an important line is being read and is dropped once it is old. `once()` in `vfx.js` explains something a single time per match |
| Gentle light | Done, see section 3 |
| Settings | Done: turning, and what each button does. `Settings` in `hud.js` is the panel in the headset, `settingsPage` in `main.js` the same for a flat screen. Whatever names a button asks `settings.js` for it (`buttonFor`, `powerOn`, `buttonOf`), and a panel that shows one needs `keys` in its key in `panels()`, or it goes on showing the old one. When a page changes under the pointer, a press on the same spot within half a second is the second half of a double click and does nothing (`turned`, `twice` in `main.js`) |
| Basics like in Dota | The players play Dota 2 and want the basics to work as they know them, so when a rule is in doubt, look there. In since 23 December: half a minute together in the fountain, coming back and healing there, a recall that hits do not break, the way from the fountain to the front tower, an enemy fountain that kills, towers that turn on whoever strikes a hero beside them (a power does not count), the dead who buy themselves back, creeps that turn on whoever strikes a hero beside them, towers that reach 12 paces and shrug off what is thrown from further away, a second life from Old Fenmaw, gold runes, first blood. Different on purpose: the shop works everywhere, no couriers, no recipes, no wards, no day and night, and everything goes faster |
| Balance: look at Dota first | The players decided on 24 December that balance questions go by Dota's own numbers first, because those have been tuned for years. So a number is taken from there (Valve's own notes and unit data, patch 7.42) and only bent for a reason that can be said in one sentence. The one big reason: a match takes 18 minutes and not 38. So creeps teach twice as much, creeps and buildings pay about one and a half times as much, heroes strike buildings at full force instead of half, and the fallen are away for .6 of the time |
| Gold, experience and dying | `GOLD`, `RUN`, `WALLS`, `AWAY` and `SHARE` in `data.js`, `kill` in `sim.js`. Straight from Dota: what a hero pays (100, 10 a level, 5n(n+1) for ending a run of n, 15 to each and 50 plus 3.7% of all they own split between everybody near), experience shared evenly within 25 paces, the table of levels, 90 gold a minute, a fortieth of all you own lost by dying, buying yourself back for 200 and a thirteenth, health, armour and blows of towers, barracks and Heart, soldiers with blades doing 70% to buildings, throwing ones 35% and catapults 250% (`WALL`). When a tower or a soldier ends somebody, whoever hurt them last has slain them. Experience by itself is 100 a minute, twice theirs, like that of creeps. Heroes hit catapults in full, as they hit buildings; there it is half. Our own, because the players asked for it: when a creep or a beast falls, the others within 25 paces split a third of its price on top. Tried and thrown out: one more soldier in a wave for each tower taken there. It sounds like a push and fed the side that was behind, which slew more of them at its own towers: a big lead at minute 12 then won 31% of the matches |
| How far a lead carries | The players want it to snowball. In 240 matches between bots a big lead (the top third) wins 71% at minute 8, 80% at minute 10, 89% at minute 12 and 93% at minute 15; in professional Dota whoever is 5,000 gold ahead after 20 minutes wins 87%. Nobody gets hidden help. Bots use a won fight (`spoils` in `bots.js`): with two more alive they go together for the nearest building or for Old Fenmaw, if they can have it before the others are back. While one of their own inner walls (third towers, barracks, Heart) is being struck, only the enemy Heart is worth leaving for. 43% of won fights now end in a building, in release 17 it was 28%. Your team says its plan once it has stood for two looks (2.5 seconds), and never the same words twice in 20 seconds |
| The shop while you are dead | It opens by itself 1.6 seconds after you fall, straight before your eyes, with "Back in N" and Back now at its top (`S.lent` and `S.wary` in `main.js`, `back` in `hud.js`). For .7 seconds it takes no orders and cannot be shut (`S.came`), so a hand still fighting neither buys nor closes. The line with the news hangs a little higher while a page is open. Close it and it stays away until you pull the trigger or press the shop's key. Once you are back it goes when you walk, attack or look elsewhere, and when the match ends. With a second life it does not open |
| Your own body from inside | The players like Solenne's hands, and the size of the world around her, best of all, and made her the measure for everybody. `tools/art/own.py` measures every hero against her while packing (`meta.own`): how big your own body is drawn, how far it stands behind your eyes, and how much slimmer shoulders, arms and hands are, only for your own eyes. Everybody else sees the full figure, and so does your shadow. Arms stretch so that the hand is always exactly where the controller is, and the chest stays upright while you look around |
| Levels, stats, talents, ranges | As the players know them from Dota 2 (asked for on 24 December). Thirty levels. A hero has strength, agility and intelligence (`at`, and `up` for each level); health, mana, armour, attack speed and most of the damage are worked out of them (`PER` and `BASE` in `data.js`, `recalc` in `sim.js`), and one of the three is their `main` one. Points for powers come at 1 to 14 and at 18, the last power opens at 6, 12 and 18 (`POINTS`, `rankCap`); talents have points of their own, as since their patch 7.40, so level 10 brings both. At 10, 15, 20 and 25 you choose one of two talents (`tal`): with any power button of the left or the right hand in the headset, with the keys of the left or the right half of the row, or by pointing at the card; from 27 on the ones you left out come by themselves. `Ab.powers` writes what a talent changes into the hero's own copy of a power, so ask `Ab.info(u, slot)` for its numbers, never `HEROES`. Your picture on the belt (or C) opens your stats: `Hero` in `hud.js`. One pace is 60 of the units players know (`PACE`): blades reach 150, throws 400 to 700. When you point at an enemy beyond your reach, a soft ring on the ground shows how far it goes (`drawAim` in `board.js`), and the cross says so too |
| Damage | How much powers and blows do and how both grow, as in Dota 2 (asked for on 24 December). Health, armour, protection from powers and the worth of an attribute were that already. Changed: spell power from the shop was three to four times too much for its price and added up to 79%, now 20% is the most (`ITEMS`; `recalc` in `sim.js` counts the `amp` of each kind of item once); damage and cooldowns of 22 powers moved towards their counterparts; throwing creeps do half to heroes, catapults all (`SOFT`), and those have hardly any armour but mind powers little; Rowan's trees do 70% to buildings. A critical blow does 1.8 times the damage, on buildings none, and faster cooldowns too count once for each kind of item. The last powers come back sooner than there (about two thirds of the time), because a match takes 18 minutes and not 38. What it looks like in 240 matches between bots: spells do about 55% of all damage to heroes at minute 3, 64% at minute 8 and 50% from minute 20 on; from the first blow to the end takes 4 to 5 seconds. `tests/damage.mjs` holds that shape |
| Real headset | Played on a Quest since 23 December, and people have fun. They asked for smooth turning, no dark edges, more gold for last hits, a trigger that always attacks (melee too), picking powers with their buttons, a fountain like in Dota and easy enemies by default: all done. Still unknown is the frame rate. The pause menu shows, bottom left, how many pictures a second you got (it asks for 72) and how much detail was left (100% is everything, 50% the least): ask a player for those two numbers |

### Next

1. **Balance.** Over 480 matches between bots a match takes 18.5 minutes, the sunny side won 255 and the dusk side 225, and every hero wins between 45 and 57%: Claudia, Garrun, Solenne and Rowan least often, Sable and Wrenna most often. Each of these can be 3 off. Rowan's bots die the most, 11 times a match.

## 2. Run it and test it

```
npx http-server . -a 127.0.0.1 -p 8099 -c-1        # then http://127.0.0.1:8099
```

- **On a headset without publishing:** plug it in, `adb reverse tcp:8099 tcp:8099`, open `http://localhost:8099` in its browser. VR needs https or localhost.
- `?dev` in the address puts everything on `window.W` (`W.S` state, `W.S.sim` the match, `W.fps`, `W.board`, `W.field`). `&seed=11` fixes the match.

| Test | What it proves | Last run |
|---|---|---|
| `node tests/throw.mjs` | the rules of hand-aimed throws | 24 of 24 |
| `node tests/match.mjs 60 9000 10` | whole matches between bots finish, and how each hero does | 60 of 60 finish, 28 to 32 |
| `node tests/zeus.mjs` | his four powers, and that no lightning flickers | 46 of 46 |
| `node tests/trio.mjs` | the twelve powers of Claudia, Marina and Gigi, and bots that use them | all good |
| `node tests/home.mjs` | the start in the fountain, the way back into the fight, what a tower answers | all good |
| `node tests/levels.mjs` | what every level, attribute and talent brings, reaches, who learns from whom, and that bots spend all they have | all good |
| `node tests/damage.mjs` | how damage grows: powers lead at level 8, blows at 25, spell power counts once for each kind, what a soldier's blow is worth. `all` behind it prints every hero's blows and powers a second at levels 3, 8, 14 and 25 | all good |
| `node tests/basics.mjs` | buying yourself back, creeps that turn on you, reach of towers, second life, gold runes, first blood | all good |
| `node tests/grove.mjs` | Rowan's ring, his way through the roots, his trees and his stag, and bots that use all of it | all good |
| `node tests/boss.mjs` | Old Fenmaw's roar and ring, who is struck and who is spared, and bots that step out | all good |
| `node tests/cloak.mjs` | when Sable's cloak closes and what opens it, who sees through it, blows from behind, the smoke, and bots that use all of it | all good |
| `node tests/sound.mjs` | every sound the code asks for exists and has a level | 9 of 9 |
| `node tests/paint.mjs` | every figure's shape and paint come from the same model, and nobody loses their head in the far version | all 22 |
| `node tests/gold.mjs` | who is paid for what, the price of dying, how long the fallen are away, what each building is worth | all good |
| `node tests/fallen.mjs` | whoever falls comes to lie on the ground, not half in it and not above it | all good |
| `node tests/walk.mjs` | walking backwards through your own soldiers, round trees, along woods and into corners: no holding up, no shivering, no way into a wall | all good |
| `node tests/woods.mjs` | the trees you see stand where the rules know them, and you can walk under them | all good |
| `node tests/net.mjs` | the game starts although files fail to arrive at first | 4 of 4 |
| `node tests/flat.mjs` | mouse, keys and touch | 142 of 142 |
| `node tests/headset.mjs` | every control in an emulated Quest 3 | 171 of 171 |
| `node tests/heroes.mjs` | every hero through every power, seen from inside and above | 12 of 12 |
| `node tests/light.mjs` | nothing flashes, whites out or darkens the view, no power, no running and no boss (section 3) | 22 of 22 |

The browser tests need `playwright-core`, Chrome and a local server (`GAME`, port 8099 if you say nothing). Run all of them before anything goes to `main`, and `heroes` and `light` whenever a hero or an effect changes. Run `headset` by itself: it works in real time and misses things when the computer is busy. `node tools/dev/soak.mjs 8` plays a long match with one hero and says whether anything keeps growing. `node tools/dev/crowd.mjs 9,10,8,0,1 10,8,9,2,5` counts what one eye has to draw when ten chosen heroes fight in front of you: about 650,000 triangles at worst, and only the nearest four or five heroes get their finest version (`ration` in `field.js`).

## 3. Light: the one rule that is not up for discussion

No flashing above 3 a second, no strobe, no forced camera motion. The measure is the web's own (WCAG): a flash is a patch of the view that gets a tenth of full white brighter and darker again.

`tests/light.mjs` casts every ability in a view as wide as a headset's and measures it. Before it existed, Maelis's rain flickered up to 10 times a second over 40% of the view, and three ultimates turned more than half of it white. What keeps it calm now:

- **Glows** (`glowMat` in `gfx.js`): in first person the more of your view a glow fills, the dimmer it is, and it hides a little of what is behind it instead of only adding to it. Forty sparks on top of each other come out about as bright as one. The war table still simply adds.
- **Domes** (`board.js`) level off the same way.
- **Rain** is thin and pale from inside.
- **Lightning** (`bolts.js`) brightens the view at most twice a second, however many strokes there are.
- **Rowan's stag** (`hunt` in `spells.js`) takes shape five paces in front of you, strikes you from in front of you and runs past beside you. When it still ran through your eyes, its white body flickered in 7% of the view.
- **Smoke** (`SMOKE` in `spells.js`) is measured from the ground up in every pixel and ends at the knee, on slopes too. Whoever stands in it sees as well as before; the powers on their belt look switched off instead.
- **No friend moves your eyes, and none holds you up.** People back out of a fight without seeing what is behind them, and there stood their own creeps: half the way out of a lane went at half speed. Now everybody on your side steps out of your way in time (`aside` in `sim.js`), and nobody of yours ever pushes you. Woods, rocks and walls have a smooth skin although the map knows only squares (`wall`), at a slant you keep most of your speed along them, and straight against a single tree you slip round it (`along`). Slopes never stopped anybody. Enemies may move you: a shove, or Marina's Riptide that reels you in, is something you see happen. The view used to stay dark for that long, and the players want nothing of the kind.
- **The ground evens out while you move** (`calm` in `world.js`, used by `TERRAIN` in `field.js`): stones and patches of straw that pass under you one after the other become equally bright, while every crack stays sharp. Without it the ground flickers over a sixth of the view when you run, and over a quarter at home.
- **Nothing darkens, tints or narrows the view of somebody alive.** There used to be dark edges for this. The players do not want them, so please do not bring them back: `headset.mjs` fails if anything covers the view, `light.mjs` fails if a power takes a quarter of the light from more than a fifth of it, and `light.mjs run` measures running.

## 4. Models

Read `tools/art/FIGURE_GUIDE.md` first; it has the whole road from an idea to a hero you can stand inside, and names a finished figure as the example for each subject. `tools/art/ART_BRIEF.md` has the look and the budgets.

- A recipe usually ends with `far(F.finish(...))`, or with `levels` from `grown.py` in its place when small parts must survive far away. `far.py` cuts the farthest version again when it came out torn, looks at every triangle that is left, and lays those that show something else than the near version anew on the picture. Look at `lods` afterwards: for a hero with a large smooth cloak the old cut can be the better one, and `python tools/art/far.py <name>:<triangles>` repairs a finished one.
- Open cloth (robes, front panels, beards) gets its inside at the very end: `inside(far(F.finish(...)), dict(skirt=.8))`. Every triangle has a twin right behind it that faces the other way. A lining made earlier is cut down to other triangles than the cloth and comes through it as soon as the cloth folds: Maelis's robe was full of dark holes that way. Many a sculpt has such an inner wall of its own, so look for one and drop it (`covered` in `maelis.py`).
- `pack.py <name>` packs the shapes of all figures and the paint of those you name, `squash.py` compresses them. Point `WARTABLE_ART` at a folder that holds finished models only (`wartable-art/finished` on this computer, which `ship.sh` in `wartable-tools` fills for you), never at the folder somebody is still working in: a draft of Garrun once went live that way, new shape in old paint. `tests/paint.mjs` notices it now. Afterwards look at everybody with `node tools/dev/look.mjs all line`. Packing needs ARM's `astcenc`.
- Small bodies (soldiers, beasts) have their own box of tools, `tools/art/squad.py`: paws that close round a handle, things that only touch cut apart, legs that stand close kept apart, hidden skin found and dropped. `goblin.py` and `hexer.py` show all of it. It helps with heroes as well: `wrenna.py` cuts hood, braid and brooches out of the finely sculpted head, closes what that opens (`lid`, `hem`), lets every leaf of a skirt swing on its own (`petals`, `swing`), and makes thin leaves a little thicker so that no lining comes through (`thicken`). Before you cut along a colour mask, look for small patches in it (`islands`): each of them becomes a hole. `part.thin = True` belongs in every new recipe: without it the paint of the inside of a thin sheet can end up on its outside.
- In `actors.js`, `CASTS` says which motions a hero uses for the four powers and `SETS` which set goes with the weapon.
- What a recipe says about its figure (`meta`) goes into the game as it is: `eye` height, `weapon` set, `throw`, `lift` (degrees the left arm hangs further out at rest, for wide hips), `solid` (closed everywhere, cloth with a lining: drawn from the front only, so a coat never shows through its own lining), `slide` (metres a long shaft slides forward through the hand in a blow and on the run, so that its end does not go through the body), `sink` (where the hidden head goes when you look through this hero's eyes, measured from the neck joint: a long beard wants a place under the chin, or it is drawn into the neck). Set `solid` only after looking at the figure from all sides, also running. `lie` is not for you to write: `pack.py` works it out.
- All who walk on two legs fall with one motion, made for a thin body, and used to end up to 17 cm in the ground. `lie.py` looks at each finished figure in the last picture of that motion and finds how much higher the hips must end and by how little neck, arms and legs must turn so that everything rests on the ground; `settle` in `actors.js` lays that over the fall. Hair and capes of the fallen go limp and lie on the ground. On a slope the whole figure leans with it (`slope` in `field.js`, `lean` in `actors.js`). The beasts have falls of their own.
- `node tools/dev/stretch.mjs <name>` counts skin and cloth that tears in motion. Fewer than 150 torn triangles and none longer than 20 cm is good; more needs a look.
- The woods are worked out by three scripts and need no generator: read `tools/art/FOREST_GUIDE.md` before you touch a tree. Kinds and places are fixed, because the rules know them too.
- Rowan's stag is no figure with bones: `python tools/art/stag.py` sculpts it by calculation and writes `assets/fp/stag.bin.gz`, in which every point knows how far it goes with a leg and with what is below the knee. The shader `STAG` in `grove.js` moves it. The file is only loaded when a Rowan is in the match.
- Motions: `python tools/art/anims.py` works out every motion and writes `out/clips.pkl`. The beasts have sets of their own (`hg_` boar, `tr_` troll, `bs_` Old Fenmaw), solved on their own bones, so do it again when one of them gets other joints. `hit` in a blow is the moment it lands; the game stretches the motion until that meets the moment the rules say. A forearm that rolls past half a turn jumps to the other side from one frame to the next and takes the fist with it: `unroll` and `even` in there are the cure.
- The picture people see when somebody passes the link on (`assets/share.jpg`) is a line-up of heroes in the dusk wood: `node tools/dev/share.mjs`. Take it again when somebody in it looks different.
- War table figures: `node tools/dev/pieces.mjs <name>` makes one from the packed model. `OWN` in there says how tall, how fine and how dark the odd ones are.
- Portraits: `node tools/dev/portraits.mjs <name>` takes one from the packed model. `<name>=picture.png` uses a painted head instead, as for Zeus. The sheet (`assets/faces.webp`) is four in a row and grows by itself; `main.js` counts the rows, `index.html` has their number in `0 0/400% 300%`.

## 5. Adding a hero

`HEROES` in `data.js` (attributes, reach, the order in which bots learn and buy, eight talents) with `CAST`, `TALL` and `DASH`; `abilities.js` (cases are named key + slot, such as `zeus0` to `zeus3`); `bots.js`; `TINT` and `REST` in `fps.js`; `SETS` and `CASTS` in `actors.js`; the tables at the top of `board.js`; `spells.js` for anything new to draw; `LETS`, `LANDS`, `CAST`, `FX`, `WARN` and `LASTS` in `vfx.js`; `MIX` in `sfx.js`; icons (`tools/dev/icons.mjs`), portrait, table figure, sounds and voice (`CAST` in `voices.py`). Look at every power with `node tools/dev/powers.mjs <hero> <slot> <eyes|side|back|foe|table> <times>`. Then `tests/heroes.mjs` and `tests/light.mjs`.

Who sees whom is decided in one place, `sim.seen(unit, team)`. Three small functions in `abilities.js` say what the views make of it: `unseen` (nobody of the other side sees them), `shimmer` (how much of an unseen enemy the player makes out up close) and `veiled` (what the belt shows). `u.hush` counts down while somebody stands in an enemy's smoke, and `Ab.ready` and `Ab.request` ask it before every power.

Two traps:
- **Model numbers:** heroes 0 to 6 use models 0 to 6, creeps, buildings and beasts own 7 to 23, and later heroes are their number + 17. Zeus is 24, Claudia 25, Marina 26, Gigi 27, Rowan 28. His trees are 60: 28 to 59 are kept for heroes.
- **Icons:** `assets/icons.webp` is 8 by 8 with room for one more hero. After that it needs another row: `ICON_ROWS` in `hud.js` and the two `800% 800%` in `index.html`. The page on which you pick a hero holds twelve and is full. `node tools/dev/icons.mjs sable` draws only Sable's new pictures and leaves every other one as it is. It saves the sheet without loss (700 KB): before you commit it, save it once more as WebP at quality 94 (150 KB, no visible difference).

## 6. Sounds

Everything is made ahead of time and shipped as files. **Never call ElevenLabs from the game, never commit the key.** It is read from `ELEVENLABS_API_KEY`.

1. `tools/sounds/prompts.mjs` holds the words for every effect, piece of music and spoken line.
2. `node tools/sounds/make.mjs <names>` makes the first take, `node tools/sounds/takes.mjs --n=3 <names>` more of them, into `tools/sounds/raw`. That folder is not in git and cost credits, so do not delete it.
3. `python tools/sounds/score.py` judges the takes by measurement (`--quick <names>` only looks at those and is done in a minute), `picks.json` names the chosen ones, `python tools/sounds/build.py` cuts, levels and encodes them into `assets/sfx`, and `python tools/sounds/check.py` proves the result. `voices.py` does the same for the spoken lines; with names behind it, it touches only those speakers.
4. `MIX` in `js/sfx.js` sets each level and reach; `HEARD` in `js/vfx.js` says what is heard when.

## 7. Known problems

- Walking follows the head, not the controller.
- `tools/dev/film.mjs` and `mix.py`, which made a trailer, still expect the machine they were written on.
- The first computer to open the site without WebGL sees a message, not the game.

## 8. House rules

- **Original characters only.** The kits are in the spirit of the genre; names, looks, voices and lines are our own.
- Only this repository. The owner's other projects are off limits for this work.

## 9. Map of the code

```
js/sim.js abilities.js bots.js data.js    the match: pure data, 20 steps a second, no graphics
js/gfx.js                                 light, shaders, and fetching every file, again and again if it must
js/fps.js reticle.js thrown.js            eyes and hands, where you point, weapons in flight
js/field.js actors.js world.js            the life-size battlefield and its characters
js/board.js                               the war table's figures, plus sparks, shots, marks and bars for both views
js/diorama.js                             the war table's ground, water, woods and buildings: the field in miniature
js/bolts.js                               all lightning
js/spells.js grove.js                     fire, water, whales, written pages: what Claudia, Marina and Gigi cast, Sable's smoke, and Rowan's vines, leaves and stag
js/vfx.js hud.js sfx.js main.js           effects, panels, sound, controls and start-up
js/settings.js                            turning, and what each button of the controllers does
tools/art                                 models, painting, motions, packing
tools/sounds                              the sound list and everything that makes the files
tools/dev                                 portraits, icons, table figures, both maps, pictures and films of the game, and the checks for torn cloth and leaks
```
