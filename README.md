# Wartable

A five-a-side hero battle you fight from inside your hero, in a VR headset's browser. It also plays on a computer or a phone.

**Play it:** open the site in the Quest browser and press **Enter VR**.

Three lanes, two towers each, creeps every 26 seconds, last-hit gold, a shop with 12 items, a river boss, and seven heroes. Break the enemy Heart to win. The other nine heroes are bots with three skill levels.

## Controls

| | Headset | Keyboard and mouse | Phone |
|---|---|---|---|
| Walk | left stick, or really walk | W A S D | left thumb |
| Look | your head, right stick turns | mouse | right thumb |
| Attack | hold right trigger | hold left click | hold the big button |
| Abilities | hold A B X Y to aim, let go to cast | hold Q E R F (or 1 to 4) | hold, drag, let go |
| Blink, dash or roll | hold left trigger, let go | hold Space or right click | hold its button |
| Cancel an aim | either grip | click | |
| Shop, recall | point at your belt | B, H | top left |
| War table | click left stick | M or Tab | War table button |
| See yourself | click right stick | V or mouse wheel | |

The **war table** shows the whole battle from above. You can give orders there too.

## Heroes

Garrun the Stone Warden, Wrenna the Longshot, Cindra the Ashcaller, Maelis the Tidemender, Sable the Nightblade, Solenne the Midnight Aria, Tamaya the Firework Witch. Names, designs, kits and map are original.

## Comfort

The view darkens at the edges while you move, turning is in 30 degree steps, nothing shakes a headset's view, and dying or recalling fades through black. A blink closes in colour and opens where the arc landed. No strobing effects.

## Running it yourself

Everything is static files: plain ES modules, no build step. Serve the folder (`python3 -m http.server`) and open it. A headset only allows VR on `https://` or `localhost`.

```
js/sim.js abilities.js bots.js data.js   the match: pure data, 20 steps a second, no graphics
js/field.js actors.js world.js           the life-size battlefield and its characters
js/fps.js                                eyes, hands, aiming, the blink arc
js/board.js                              the war table, plus sparks, marks and bars for both views
js/vfx.js hud.js sfx.js main.js          effects, panels, sound, and what ties it together
tests/match.mjs                          whole bot matches with no graphics: node tests/match.mjs 20
tests/headset.mjs tests/flat.mjs         plays through an emulated Quest 3, then mouse, keys and touch
```

The browser tests need `playwright-core` and Chrome; the headset one also needs `iwer.min.js` from Meta's Immersive Web Emulator Runtime.

## Credits

- Base bodies, outfits, hair, motion library, trees and rocks: **Quaternius** (quaternius.com), CC0. Weapons, armour, creatures, buildings, painting and hero designs on top are made for this game.
- three.js (MIT). Fonts: Grenze and Barlow (SIL Open Font License).
