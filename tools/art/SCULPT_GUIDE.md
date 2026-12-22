> Copied from the cloud workspace. In this repo the scripts take their folders from `tools/art/paths.py`, so the fixed `/home/claude/...` paths mentioned below no longer apply here.

# Sculpting guide: state at hand-off (22 Dec 2026)

**No sculpting code exists yet.** Work stopped while I was still reading the pipeline. `sculpt.c`, `sculpt.py`, `anatomy.py` and
`sculpt/zeus.py` were never written, and there is no `out_new/zeus.pkl`. Start from `ART_BRIEF.md`; this file only saves you the reading time.

## What works today: check a finished hero in the real clips
Tested on `out/solenne.pkl`: four small shots in about 3 seconds.
```python
import sys, pickle; sys.path.insert(0, '/home/claude/wartable/art2')
from forge_out import preview
CL, META, J = pickle.load(open('/home/claude/wartable/art2/out/clips.pkl', 'rb'))
o = pickle.load(open('/home/claude/wartable/art2/out/solenne.pkl', 'rb'))
# shot = (clip or None for the T-pose, how far through 0..1, turn in degrees[, (look height, distance)])
preview(o, [(None, 0, 0), (CL['kn_idle'], 0, 30), (CL['kn_atkA'], .37, 40), (CL['kn_ult'], .35, 0)], '/tmp/x.png', res=(200, 300), spp=4)
```
Good test poses for Zeus: `kn_idle`, `kn_run`, `kn_atkA` (overhand throw: wind-up at .20, release at .37), `kn_ult` (both arms up, .35), `kn_castUp` (right arm up, .30).

## Problems to know about (found by reading the code)
- **There are no `bolt` clips.** `meta.weapon='bolt'` needs new clips in `anims.py`, or a mapping to the `kn_` set. I did not check how the web game turns the weapon name into a clip name.
- **`Hero()` still opens the free packs.** Its constructor calls `Source`, which reads pack files for the joint positions and finger pose. A from-scratch hero needs its own joint table (typical values are in the brief).
- **`rig.py` also needs the packs folder**: it imports `glb` from `/home/claude/cc0`.
- **Paths are fixed to this cloud machine**: `/home/claude/cc0` (rig.py), `/tmp/forge` (bake.py, pack.py), `/home/claude/wartable/art2/...` (forge_out.py, pack.py), `/home/claude/dl/astc/bin/astcenc-avx2` (pack.py). Change them before running on another PC.
- **`bake.assemble()` bakes from the same mesh it unwraps**, so detail from a dense sculpt would be lost. It needs a dense-to-game-mesh bake.
- **`pack.py` does not list `zeus`** in `CHARS`, and it reads from `out/`, not `out_new/`.
- Packing fails at 65,536 or more vertices across all three detail levels together.
- 58 bones minus 22 body bones and `weapon` leaves 35 for the mantle, snakes, hair and beard.

## What the game does with your output (from `wartable-web/js/actors.js` and `world.js`)
- Texture alpha: 0 to .5 is shine, .5 to 1 is glow.
- Key light direction (-.60, .62, .50), colour (1.62, 1.30, .92); sky (.52, .60, .84); ground (.32, .27, .27); plus a rim light. Match these in previews.
- The saved `ao` per vertex darkens only the ambient light, down to 45%.
- The pickle holds: name, V, N, U, bi, bw, ao, I, names, par, J, chains, size, tex, lods, meta, clips. Copy the layout from `out/solenne.pkl`.

## Plan I would have followed (a design only, nothing tested)
1. **Shapes** as distance fields in C, evaluated in batches: smooth add and cut, groups, tapered limbs, swept splines, lathe profiles, thick cloth from a sheet.
   Add a "brush" that raises or carves the surface along a curve. Lids, lips, cheek folds and age lines depend on it.
2. **Meshing** in bricks of about 5 cm with one voxel size each, so the face can be fine and the body coarse. Keep skin, hair, cloth, metal and weapon as separate objects so contacts stay crisp.
3. **Clay preview** in a small C rasteriser, before any painting work.
4. **Faces next**: an older bearded man, a sharp elegant woman, a round cheerful young woman. Do not start Zeus until all three read as different people in clay.
5. **Game mesh**: remove hidden faces, reduce with extra weight on face and hands, unwrap, then project each texel back onto the sculpt for normals, creases and shade.
6. **Joint weights** from a smooth gate at each joint, multiplied down the skeleton so they always sum to 1.
7. **Zeus**, to the design in the brief: our own, from Greek myth and sculpture, not from any game.

This plan was shaped by two CPU cores and no GPU. On a stronger PC, first check whether full Blender with a GPU makes steps 2, 3 and 5 unnecessary.

Libraries present here: Python 3.13, bpy 5.3.1, numpy 2.5.3, scipy 1.18.1, cv2 5.0.0, numba 0.68.1. `xatlas` 0.0.11 downloads from pip but was not installed or tried.
