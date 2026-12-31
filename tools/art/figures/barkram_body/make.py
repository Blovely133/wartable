"""Barkram's body: from the grown sculpt (WARTABLE_ART/gen/barkram_gen2/body.glb, 989,000 triangles, strict T-pose) to the finished figure for pack.py (WARTABLE_ART/out/barkram.pkl, three versions of 11,700, 4,400 and 1,300 triangles, one picture of 2,048 and one of slopes, 1,024).

    python tools/art/figures/barkram_body/make.py               everything, about 4 minutes and up to 3 GB; the figure stays in the work folder (WARTABLE_TMP/barkram_body/art/out/barkram.pkl)
    python tools/art/figures/barkram_body/make.py paint4        from this step on (paint4: only other colours, about two minutes)
    python tools/art/figures/barkram_body/make.py paint4 give   and hand it to the packer

What is grown and what is calculated: face, ears, hands and the mass of the body are the grown sculpt. Calculated are the sawn disc with its five rings, the horns, the hooves, the moss, and all the wool on back, flanks, arms, throat and beard (wool2.py, lib_wool.py), because
the sculpt had a blanket of big single leaves there and a back like melted wax. Everything is modelled in the STANCE in which he stands in the camp (form2.py, BK) and only then carried back into the T-pose, which is nothing but a store: never judge him in the T-pose.

The steps, each writes its picture into look/ if the word look is given:
  raw, masks       the sculpt out of its file, points welded (it tears otherwise), what is horn, moss, hide by its colour
  s0, s1, s2, s3   a light copy, weights by place, longer arms (1.30 to 1.63 m from shoulder to wrist), trunk .70 m longer, rump further back, narrower hips
  claws            where the tips of the grown claws are, so that they can be worn blunt
  r1, shell        softer weights, one closed smooth skin under all the hair
  r2, r3           where moss and wool grow, the locks, the moss in cushions; the pieces of parts.py (disc, horns with an old break and splinters, hooves)
  mid2             all of it melted into one skin (in two halves, or it needs too much memory), then low2: cut down in the measure of the stance; far2: the version for far away, claws joined to the hand
  see_share        how much of the player's eye every triangle gets, looked at from where a hero stands in the fight
  unwrap3          the places in the picture: the more the eye gets, the finer (packit.py and packer.py lay the pieces close together; they need numba, so they run with `py -3.12`); bakeA: which piece, how deep, along which lock every point of the picture lies; bakeB: how closed in it is
  paint4           the paint. GAIN is the brightness of each material (generated hide, wool, moss, horn, splinters, disc, hoof, bare skin), QUIET how much of its colour each of them keeps (the drawing is only half as colourful as the first versions were in the sun of the game), WOOL the dyes of the wool from root to tip. The blades of the moss and the lines across the horns are drawn by strokes.py. The live light is much darker than the light of see.py
  relief           the picture of slopes out of the fine skin and out of the paint, and the worn pale edges
  fig2             softer hand-overs from bone to bone (soft.py), middle version, how open to the sky, 3.4 m high; `give` hands it to the packer

His motions are tools/art/moves/barkram.py, the light in the rings on his forehead is js/actors.js (RINGS). After this: anims.py, pack.py barkram, tests/paint.mjs, tests/fallen.mjs, tools/dev/pieces.mjs barkram."""
import os, sys, shutil, subprocess, time; HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); ART = os.path.abspath(HERE+'/../..').replace('\\', '/'); sys.path.insert(0, ART); import paths as _P
W = _P.TMP+'/barkram_body'; STEPS = [['raw'], ['masks'], ['s0'], ['s1'], ['s2'], ['s3'], ['claws'], ['r1'], ['shell'], ['r2'], ['r3'], ['mid2', 'r'], ['mid2', 'l'], ['mid2', 'both'], ['low2', '11700'], ['far2', '1290'], ['see_share'], ['unwrap3'], ['bakeA'], ['bakeB'], ['paint4', 'look'], ['relief', 'look'], ['fig2', 'look']]
if __name__ == '__main__':
    for d in ('tmp', 'r', 'look', 'art/out', 'art/tmp'): os.makedirs(W+'/'+d, exist_ok=True)
    for f in os.listdir(HERE):
        if f.endswith('.py') and f != 'make.py': shutil.copyfile(HERE+'/'+f, W+'/'+f)
    shutil.copyfile(_P.OUT+'/clips.pkl', W+'/art/out/clips.pkl'); a = sys.argv[1:]; first = next((i for i, s in enumerate(STEPS) if a and s[0] == a[0]), 0); env = {**os.environ, 'BK_DATA': _P.DATA, 'BK_ART': ART, 'WARTABLE_TOOLS': os.environ.get('WARTABLE_TOOLS', os.path.abspath(_P.SITE+'/../wartable-tools')), 'CUDA_VISIBLE_DEVICES': '-1'}
    for s in STEPS[first:]:
        t = time.time(); r = subprocess.run([sys.executable, '-W', 'ignore', s[0]+'.py', *s[1:], *(['give'] if s[0] == 'fig2' and 'give' in a else [])], cwd=W, env=env, capture_output=True, text=True); print('==', *s, round(time.time()-t), 's', r.stdout[-700:].strip(), r.stderr[-1500:] if r.returncode else '', flush=True)
        if r.returncode: sys.exit('stopped at '+s[0])
