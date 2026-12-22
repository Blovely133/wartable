# Wartable: handoff to the PC agent

Written 22 December 2026 by the Claude session that built this in a cloud workspace. You have the owner's PC, his GPU and his headset; I had none of those.

**What it is:** a five-a-side, three-lane hero battle (in the spirit of Dota 2) played in first person in the Quest browser. Plain ES modules, a vendored three.js, no build step.

| | |
|---|---|
| Live site | https://blovely133.github.io/wartable |
| Repo | https://github.com/Blovely133/wartable (public) |
| `main` | the live site. A push there is online in about a minute |
| `next` | **start here.** `main` plus the unfinished work, tools and this file |
| `art-source` | heavy art data: finished models, terrain, motions (about 450 MB checked out) |
| `sounds` | a GitHub job that makes the sounds with ElevenLabs |

## 1. What the owner asked for, and where it stands

His words, newest last:

| He said | State |
|---|---|
| "i want to be able to play as the characters, a first person moba. And i really want to blink as the queen of pain avatar, can you make the art style more closely resemble dota and make the character animations more fluid?" | Built and live |
| "You have full github acess, you can save it there and get it ready to go live." | Live |
| "I also want to aim with the controller not the headset, and i want to use trigger to use my attack, queen of pain throws a dagger for her attack" | **Half done**, section 3 |
| "And use elevenlabs to make the sounds better" | Sound list and script written, **nothing generated**, section 4 |
| "could you make a custom model for a zeus character like dotas zeus?" | **Not started**, sections 5 and 6 |
| "I dont think i like these free visual packs, you can use opus 5.6 subagents to blender model some better stuff" | **Not started**, section 5 |
| "You have access to it both through the local pc and through github" (about ElevenLabs) | The key was not in this repo and his PC was offline, so I never used it |

"Queen of pain" is his name for **Solenne**, our blink caster.

## 2. Get it running

```
git clone https://github.com/Blovely133/wartable && cd wartable && git checkout next
git worktree add ../wartable-art art-source        # only for art work
npx http-server . -a 127.0.0.1 -p 8173 -c-1        # then http://127.0.0.1:8173
node tests/throw.mjs && node tests/match.mjs 12    # rules only, no browser
```

- **On the headset without deploying:** plug the Quest in, run `adb reverse tcp:8173 tcp:8173`, open `http://localhost:8173` in the Quest browser. VR needs https or localhost.
- `?dev` in the address puts everything on `window.W` (`W.S` state, `W.S.sim` the match, `W.fps`, `W.board`, `W.field`). `&seed=11` fixes the match.
- His VRMMORPG notes say this PC has Node 24 in `C:\Program Files\nodejs` and an older one in `~/node20`, and that a Codex service shadows `localhost` on nearby ports, so bind to `127.0.0.1`.

## 3. Job A: aim with the controller, trigger throws, Solenne's dagger

**Do this first; he asked for it first.**

Already true on the live site: attacks and abilities use the controller's ray, never the head (`FirstPerson.ray()`), and the right trigger attacks. But nothing shows where you are aiming, the aim help is so wide (.30 rad) that it hides the difference, and a trigger pull does nothing unless an enemy is in reach.

### Done on `next`
- **`js/sim.js`:** the trigger command can now carry a real aim: `['fp', targetId or -1, aimX, aimY, aimH, handX, handY, handH, windup]`. Board units: x = world x / U, y = world z / U, h = world y / U, with U = .7 m. With no target a ranged hero throws anyway, dead straight from the hand to the aim point (`hurl`, `fly`). It hits the first body, protected tower or ground it meets. New events: `stick` (x, y, h, hero, dx, dy, dh), `clink` (x, y, h), and `shot` now ends with whether it was the player.
- `tests/throw.mjs` covers this: 9 of 9 pass. 12 bot matches still finish 6 to 6.
- **The browser side does not send the longer command yet**, so in the game nothing has changed so far.
- **Dagger model and motions:** `out/solenne.pkl` on `art-source` is Solenne holding a new throwing dagger with a tuning-fork guard (`meta.weapon='knife'`, `meta.throw=1`), still on her old pack-based body. `out/clips.pkl` has ten new `kn_*` motions (idle, run, sprint, atkA overhand, atkB sidearm, castF, blink, scream, ult, castUp). I saw the dagger only in a small still and never watched the motions. Neither is packed into `assets/` yet.

### Left to do (my design, untested)
1. **Send the aim** (`main.js` `tick()`, `aimFP()`; `fps.js`). Each frame work out where the right controller's ray ends: on a body, on the ground (march `field.hAt`), or at full reach. Start point is the hand itself. Windup: 0 in VR for throwers, .10 for VR melee, .16 and .22 on a flat screen. Remember a trigger press for about .2 s, or a quick pull between two 50 ms ticks is lost.
2. **Less help:** in VR lock on only within about .075 rad of the target's outline for ranged heroes; keep it wide for melee. `fly()` lets a straight throw travel `rng + 2`; I meant to raise that to about `rng * 1.4 + 1` so good aim reaches further.
3. **Show it:** a small ring where the controller points (red on an enemy, constant size to the eye, drawn over everything) and a faint line from the hand to it. While an ability is being aimed, use the hand that holds the button (`S.aimHand`).
4. **The belt panel may swallow the trigger.** I found this by reading, not by testing. The console hangs at about waist height, .6 m ahead, right where a relaxed hand points, and `vrFP()` presses a panel instead of attacking when the ray crosses it. Only accept the belt when the head looks down (about `fwd.y < -.28`).
5. **The flying dagger:** draw the real weapon, spinning end over end (about 24 rad/s), with a crimson trail, and leave it stuck in the ground for a couple of seconds on `stick`. My plan was a new `js/thrown.js` that cuts the triangles owned by the weapon bone out of the near model and draws them instanced with the actor shader (`FS` in `actors.js`). Hook: `Board.shots()`, which now draws a plain glow (`VIS[6]`).
6. **The hand:** hide the held dagger on release, bring a new one in before the next throw (scale the weapon bone in `Actor.matrices()`).
7. **Pack it:** `python tools/art/pack.py solenne`, then `python tools/art/squash.py`. In the same change add `knife` to `SETS` and Solenne's new `CASTS` in `actors.js`, and `knife` hand poses to `REST` and `PLAY` in `fps.js`. Without the `SETS` entry the game cannot load her. Swap the staff out of her portrait in `assets/faces.webp` and `share.jpg` if it shows.
8. Sound and a short buzz in the right hand on the player's own `shot`. Update the hints in `main.js` `hint()` and the README.
9. Extend `tests/headset.mjs`: ring visible and on target, a throw with nobody there, a hit, the belt not stealing the trigger.

## 4. Job B: sounds with ElevenLabs

`tools/sounds/prompts.mjs` lists 102 effects, 5 pieces of music and 9 invented voices with short original lines. With his key in the environment:

```
ELEVENLABS_API_KEY=... node tools/sounds/make.mjs          # everything missing or changed, into tools/sounds/raw
node tools/sounds/make.mjs dagger_throw dagger_hit         # just these
```

- No request has ever been sent. The models and fields (`eleven_text_to_sound_v3`, `music_v2_5`, `eleven_ttv_v3`) come from their API pages as read today. Try two or three sounds before running the lot, because it spends his credits.
- The other route is the `sounds` branch: add a repo secret named `ELEVENLABS_API_KEY`, then push any change to `tools/sounds/` there. The job saves the files on that branch. It ran once and stopped because there was no key.
- Then trim, level and encode them into `assets/sfx/`, and wire them up. Today 31 synthesised sounds are shared by everyone (`js/sfx.js` `NAMES`, `js/vfx.js`, `js/main.js`). The new names say where they belong: one per attack, per landing and per ability, footsteps by surface, ambience for each side, and a herald.
- The site stays static: ship the files, never call ElevenLabs from the game, never commit the key.

## 5. Job C: new models, no free packs

**Still from packs (Quaternius, CC0):** hero and creep bodies, faces, hair, base outfits, trees, bushes, plants, rocks, and the walking and running motions. He objected to the visuals. **Already ours:** weapons, armour, the beasts, buildings, terrain, ground textures.

- Read `tools/art/ART_BRIEF.md` first. It has the look, the exact technical contract (T-pose, 22 bones, 58 at most, triangle and texture budgets, first-person clearances) and a design for every hero, Zeus included.
- `tools/art/SCULPT_GUIDE.md` and `tools/art/NATURE_NOTES.md` are notes from two artists I started and then stopped. They measured and planned but built nothing.
- My plan: one agent makes the shared sculpting method and Zeus, to set the standard; then the other seven heroes, the creeps, and separately the trees and rocks. Get faces right in unpainted clay first. The old faces are what make everything look like a free pack.
- The pipeline ends in `out/<name>.pkl` (copy the layout from an existing one), then `pack.py`, then `squash.py`. `tools/art/paths.py` sets every folder, and `WARTABLE_ART` and `ASTCENC` override them. Packing needs ARM's `astcenc`. I ran the exported `pack.py -m` once and it worked; I have not run the other scripts from their new home.
- Versions I used: Python 3.13, bpy 5.3.1, numpy 2.5.3, scipy 1.18.1, OpenCV 5.0.0, meshoptimizer.

## 6. Job D: Zeus in the game

Kit as I described it to him: chain lightning, a bolt from above, a leap, and a storm that hits every enemy on the map. He throws thunderbolts with the trigger, using the same code as Solenne's dagger. Starting numbers (guesses, to be tuned with `tests/match.mjs` until he wins 45 to 55%):

| Slot | Name | Aim | Idea |
|---|---|---|---|
| 0 | Sky Chain | enemy, range 11 | cheap and quick, jumps to 4 to 7 enemies |
| 1 | Thunderbolt | enemy, range 12.5 | heavy hit, .3 s stun, reveals the spot |
| 2 | Eagle's Leap | direction, range 8 | his movement ability (`DASH[7] = 2`), shocks and slows on landing |
| 3 | Storm of Olympus | self | strikes every enemy hero anywhere after half a second |

Adding an eighth hero touches: `HEROES` in `data.js`; `abilities.js` (cases are named key + slot, so `zeus0` to `zeus3`); `bots.js` (switches on hero number); `vfx.js`; `DASH`, `TINT`, `CASTS` in `fps.js`; `SETS`, `CASTS` in `actors.js`; `CHARS` in `pack.py`. Two traps:
- **Model numbers:** heroes use 0 to 6 and creeps start at 7, so hero 7 would be drawn as a footman. Give him model 24 and extend `CAST` in `field.js` and `BAR_Y`, `HEIGHT`, `RAD` in `board.js`.
- **Icons:** `assets/icons.webp` (8 by 5) is full, and items start right after hero 6. Add a row and map hero 7 to it in `hud.js` and in `menuSync()` in `main.js`. The portrait sheet `faces.webp` has one free cell.

## 7. Known problems

- **Stuck at 0% without WebGL.** The renderer in `main.js` is created before the error handling, so a browser with WebGL off shows 0% forever. Catch it and say so on the page.
- Walking follows the head. He has not complained, but it is worth asking when he tries it.
- Throws pass through tree trunks.

## 8. What has and has not been checked

- The live build passed 37 of 37 checks in an emulated Quest 3 (`tests/headset.mjs`) and 25 of 25 with mouse, keys and touch (`tests/flat.mjs`), on a machine with no graphics card. I have not re-run either on `next`.
- **Nobody has reported playing it on a real headset.** Frame rate, comfort and controller feel there are unknown. Neither is the sound: I never listened to it.
- From the live address I confirmed only that the page, `main.js` and one art list are served. My browser there had no WebGL, so I have not seen the game run from it.
- The browser tests need `playwright-core`, Chrome (path in `tests/lib.mjs`, currently a Linux one) and `iwer.min.js`; a copy of that and my scratch scripts are in `tools/dev/`, with Linux paths still inside.

## 9. Limits, and where each comes from

- **Everything pushed here is public.** Keep keys and private files out.
- **VRMMORPG is off limits for this work.** Its own `CLAUDE.md` says "`main` is the LIVE branch — never touch it", and I told him I would leave that repo alone. `SylvasBlessing/site` also redeploys his live games when pushed.
- **No flashing.** The same file says "Seizure safety is non-negotiable: no flashing above ~3 Hz, no strobe (WCAG three-flash), no forced camera motion." I have followed that here, and Zeus's lightning will need care.
- **Original characters.** He first asked for Solenne and Tamaya to be the DeepSeek and Claude anime avatars. I declined and designed originals, and he has kept going with those. For Zeus I told him I would build the Zeus of Greek myth to our own design, not a copy of Valve's model. He has not replied to that point.
- Mine, not his, so change them if you have a better idea: the file layout, the numbers above, the art plan, the order of jobs.

## 10. Map of the code

```
js/sim.js abilities.js bots.js data.js    the match: pure data, 20 steps a second
js/fps.js                                 eyes, hands, aiming, the blink arc
js/field.js actors.js world.js            the life-size battlefield and its characters
js/board.js                               the war table, plus sparks, shots, marks and bars for both views
js/vfx.js hud.js sfx.js main.js           effects, panels, sound, controls and start-up
tools/art                                 models, painting, motions, packing
tools/sounds                              the sound list and generator
tools/dev                                 my test and filming scripts
```
