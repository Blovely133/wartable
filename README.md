# Wartable art data

Heavy source files for `tools/art` on the `next` branch. Check this branch out next to the site:

    git worktree add ../wartable-art art-source

- `out/*.pkl` finished models (mesh, skin weights, bones, painted 2048 texture, detail levels), one per character, creature and building, plus `clips.pkl` with all motions
- `world/` terrain height, ground tiles, baked light, trees and rocks (`nature.pkl`)
- `cc0/ual1, ual2` motion library by Quaternius (CC0), used for walking, running and previews
- `web/` is written by the packers and not stored
