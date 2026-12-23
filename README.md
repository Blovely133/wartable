# Wartable

A five-a-side hero battle you fight from inside your hero, in a VR headset's browser. It also plays on a computer or a phone.

**Play it:** open the site in the Quest browser and press **Enter VR**.

Three lanes, two towers each, creeps every 26 seconds, last-hit gold, a shop with 12 items, a river boss, and eleven heroes. Break the enemy Heart to win. The other nine heroes are bots with three skill levels.

## Controls

| | Headset | Keyboard and mouse | Phone |
|---|---|---|---|
| Walk | left stick, or really walk | W A S D | left thumb |
| Look | your head, right stick turns | mouse | right thumb |
| Attack | point with your right hand, hold the trigger | hold left click | hold the big button |
| Abilities | hold A B X Y to aim, let go to cast | hold Q E R F (or 1 to 4) | hold, drag, let go |
| Blink, dash, roll or leap | hold left trigger, let go | hold Space or right click | hold its button |
| Cancel an aim | either grip | click | |
| Shop, recall | point at your belt | B, H | top left |
| War table | click left stick | M or Tab | War table button |
| See yourself | click right stick | V or mouse wheel | |

The **war table** shows the whole battle from above. You can give orders there too.

## Heroes

Garrun the Stone Warden, Wrenna the Longshot, Cindra the Ashcaller, Maelis the Tidemender, Sable the Nightblade, Solenne the Midnight Aria, Tamaya the Firework Witch, Zeus the Sky Father, Claudia the Kindled Heart, Marina the Whalesinger, Gigi the Page Turner. Names, designs, kits and map are original; Zeus is our own take on the old god.

## Comfort

The view darkens at the edges while you move or something carries you off, turning is in 30 degree steps, nothing shakes a headset's view, and dying or recalling fades through black. A blink closes in colour and opens where the arc landed. Nobody else moves your eyes: your own creeps walk around you, and if an enemy reels you in it is dark until you have arrived.

Nothing strobes. Lightning brightens the view at most twice a second however many bolts fall, and big spells dim as they fill your view. A test measures every ability of every hero against the web's flashing limit (three a second). That is a measurement and not a medical promise, so take care if flashing light affects you.

## Running it yourself

Everything is static files: plain ES modules, no build step. Serve the folder (`python3 -m http.server`) and open it. A headset only allows VR on `https://` or `localhost`.

```
js/sim.js abilities.js bots.js data.js   the match: pure data, 20 steps a second, no graphics
js/field.js actors.js world.js           the life-size battlefield and its characters
js/fps.js reticle.js thrown.js           eyes, hands, where you point, the blink arc, weapons in flight
js/board.js                              the war table, plus sparks, marks and bars for both views
js/bolts.js js/spells.js                 lightning, then fire, water and pages: everything Claudia, Marina and Gigi cast
js/vfx.js hud.js sfx.js main.js          effects, panels, sound, and what ties it together
tests/match.mjs                          whole bot matches with no graphics: node tests/match.mjs 20
tests/throw.mjs tests/zeus.mjs           hand-aimed throws, and Zeus's powers, also with no graphics
tests/trio.mjs                           the twelve powers of Claudia, Marina and Gigi, also with no graphics
tests/sound.mjs                          every sound the game asks for is there and has a level
tests/paint.mjs                          every figure wears the paint that belongs to its shape
tests/net.mjs                            the game starts although the Wi-Fi drops out for a moment
tests/headset.mjs tests/flat.mjs         plays through an emulated Quest 3, then mouse, keys and touch
tests/heroes.mjs tests/light.mjs         every hero through every power, and how much each one flashes
```

The browser tests need `playwright-core` and Chrome; the headset one uses `iwer.min.js` from Meta's Immersive Web Emulator Runtime, which is in `tools/dev`.

## Credits

- Base bodies, outfits, hair, motion library, trees and rocks: **Quaternius** (quaternius.com), CC0. Weapons, armour, creatures, buildings, painting and hero designs on top are made for this game.
- The new bodies of Solenne, Claudia, Marina and Gigi: original designs. The concept pictures and the rough sculpts come from image and 3D generators; the skeletons, cloth, painting and motions are the work of `tools/art`. The other heroes will follow.
- Sounds, music and voices: made with **ElevenLabs** from the descriptions in `tools/sounds/prompts.mjs`. The voices are invented, not copies of real people.
- three.js (MIT). Fonts: Grenze and Barlow (SIL Open Font License).
