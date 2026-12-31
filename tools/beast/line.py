# The line of ONE new beast. `start` puts this pattern into your folder as line.py; tools/art/live.py reads it from there (kit.sh hands it over).
# Every word is explained at the head of tools/art/live.py; HOW.md says in which order to fill it in. `pack` lays this file into the game as tools/art/beasts/<name>.py.
# You may use every name of live.py here (step, lab, hexa, mix, around3, clouds, np, F, lifted, plain ...). Finished examples: gloamcap in tools/art/beasts/gloamcap.py on top of his line in live.py (stone skin, a stiff cap, cracks, splits, relief of his own), bramblehare in live.py (fur, ears that swing, toes).
NAME, NO, RAW, h = 'ramlet', 62, 'ramlet_gen2', 1.40          # name, number, folder below wartable-art/gen, metres from the soles to the HIGHEST point (ears, horns, cap)

# ---- 1 joints. Only a first guess: a stocky body on two legs, in parts of its height. Look (bash $K py sticks NAME shots/s1.jpg), then write the true places in metres.
# x > 0 is HIS left (the right half of the picture from the front). Names without _l/_r count for the left and are mirrored.
J = {k: tuple(round(v*h, 3) for v in p) for k, p in dict(
    pelvis=(0, .25, -.02), spine_01=(0, .31, -.02), spine_02=(0, .39, -.02), spine_03=(0, .47, -.02), neck_01=(0, .57, 0), Head=(0, .64, .02),
    clavicle=(.06, .53, -.04), upperarm=(.18, .53, -.05), lowerarm=(.30, .52, -.05), hand=(.40, .51, 0),
    thigh=(.12, .22, -.02), calf=(.14, .13, .01), foot=(.14, .05, -.03)).items()}
ENDS = {k: tuple(round(v*h, 3) for v in p) for k, p in dict(Head=(0, .80, .10), hand=(.47, .49, .05), foot=(.15, .02, .08)).items()}          # where the last bone of a row ends
# how thick the body is about each bone (half its breadth there), and over how many metres one bone hands over to the next
WIDE = {k: round(v*h, 3) for k, v in dict(pelvis=.17, spine_01=.17, spine_02=.17, spine_03=.15, neck_01=.12, Head=.13, clavicle=.08, upperarm=.065, lowerarm=.055, hand=.05, thigh=.08, calf=.06, foot=.06).items()}
SOFT = {k: round(v*h, 3) for k, v in dict(pelvis=.055, spine_01=.055, spine_02=.055, spine_03=.05, neck_01=.045, Head=.035, clavicle=.04, upperarm=.033, lowerarm=.026, hand=.016, thigh=.045, calf=.025, foot=.018).items()}

# ---- 2 which part is what (numbers), and the colours. Leave both out for the first round: `lifted` shows the sculpt's own paint without its painted light, its middle lifted out of the dark.
# Then stay near the sculpt: its light and dark are what somebody liked. bash $K py lost NAME says what got lost: the face must stand out (6 L or more), no part may drift more than 8 L without a reason
EYES = [(.05*h, .80*h, .16*h), (-.05*h, .80*h, .16*h)]          # find them: bash $K py near
def parts(q):
    """0 hide, 1 horn: say here how to tell them apart, by place (q.at), by bone (q.who('hand_l')), by the raw colour (hue(q.R), chroma(q.R))"""
    x, y, z = q.at.T; return np.where(y > 9., 1, 0)
def dye(q):
    x, y, z = q.at.T; g = q.part; own = np.zeros(len(g), F); shine = np.where(g == 0, .03, .12).astype(F)
    A = q.turned([('#50473f', 1.1, .7), ('#6d5d54', 1.1, .7)])          # for every part: the colour of its middle, how much of the sculpt's light and dark stays, how much of its other colours
    A[:, 0] *= .72+.28*step(y, .0, .35*h)          # darker towards the ground
    line = np.clip(-q.soft(q.crease(), .7)/75, 0, 1); A[:, 0] *= 1-.40*line          # dark in the cracks and folds; the light on them comes from the relief (slope.png), do not paint it
    q.rough = .06          # how rough the skin is from close by. q.lift (metres) adds relief of your own: cracks, bark, seams
    for e in EYES:          # an amber ring round a dark pupil; which hue it glows in (amber, blue green) the game decides
        d = np.linalg.norm((q.at-e)/[.030, .021, .036], axis=1)/(1+.6*q.afar); k = step(d, 1.15, .75)*(g == 0); hole = step(d, .56, .36)*(1-q.afar); own = np.maximum(own, k*.78*(1-hole)); f = np.repeat(lab(hexa('#a39c86'))[None], len(k), 0); A = mix(A, mix(f, np.repeat(lab(hexa('#14100d'))[None], len(k), 0), hole), k); s = step(d, 2.6, 1.)*(1-k)*(g == 0); A[:, 0] *= 1-.45*s
    return A.astype(F), shine, own.astype(F)

between = lambda b, k=.45: tuple(round(u+(v-u)*k, 3) for u, v in zip(J[b], ENDS[b]))          # a place between a joint and the end of its bone
T[NAME] = dict(no=NO, raw=RAW, high=h, tris=(9000, 3400, 1100), px=1024, J=J, ends=ENDS, wide=WIDE, soft=SOFT,
    paint=lifted,                                             # then: parts=parts, paint=dye
    face=(0, .78*h, .12*h, .20*h),                            # what `face` shows: x, y, z, half the width
    big=[((0, .78*h, .12*h), .18*h, 1.35), (between('hand'), .12*h, 2.0), (between('foot'), .11*h, 1.7)],          # (middle, radius, how much larger he is held there while he is cut down): triangles for the face, the hands (or they become mittens) and the feet; the left one counts for both
    meta=dict(eye=.80*h, weapon='ram', wild='rl_', solid=1))          # weapon: a word nobody else has; wild: the first letters of his motions
