"""Zeus commands. A heavy old king: feet flat, head up, few and large gestures. First recipes, seen as stick figures only."""
ZI = dict(hip=(0, -.035, 0), hr=(-16, -2, 0), sp=(10, -3, 0), nk=(8, 3, 0), rh=(-.43, .98, .16), rg=(.12, .50, .86), rp=(-1, -.1, -.6), rc=(0, 0), lh=(.37, .96, .06), lg=(-.2, .1, 1), lp=(1, .1, -.7), lc=(0, 0), rf=(-.22, .10, -.08), rfr=(-32, 0), lf=(.20, .10, .10), lfr=(12, 0))
# 0 Sky Chain: the bolt level at the right hip, its tip towards him, elbow far back; the left arm points at him; a straight thrust with half a step; the arm stays out while the light runs
cast(0, keyed([(0, ZI),
    (.09, dict(hip=(-.02, -.07, -.07), hr=(-36, 2, 2), sp=(-24, 3, 3), nk=(48, -4, 0), rh=(-.36, 1.06, -.22), rg=(.10, .04, .99), rp=(-.7, .5, -1), rc=(0, -14), lh=(.12, 1.34, .50), lg=(-.5, .8, .1), lp=(.8, -.6, 0), rf=(-.22, .10, -.16))),
    (.14, dict(hold=True)),
    (.20, dict(hip=(.03, -.05, .10), hr=(18, 0, 0), sp=(24, -2, -2), nk=(-32, -2, 0), rh=(-.05, 1.46, .74), rg=(0, .10, .99), rp=(-.8, -.5, 0), rc=(6, 24), lh=(.40, .98, -.06), lg=(.1, .1, 1), lp=(1, .2, -.9), lf=(.16, .10, .26))),
    (.50, dict(hold=True)), (.95, ZI)]), hit=.20)
# 1 Thunderbolt: the bolt straight up, the left arm levelled at him, stands like a mast until the stroke falls at .45, then the arm strikes down
cast(1, keyed([(0, ZI),
    (.07, dict(hip=(0, -.07, 0), sp=(6, 8, 0), rh=(-.36, 1.12, .28), rg=(.05, .8, .5), lh=(.24, 1.10, .30))),
    (.16, dict(hip=(0, .0, -.02), hr=(-20, -3, 0), sp=(2, -9, 0), nk=(16, -2, 0), rh=(-.24, 1.93, .06), rg=(.04, 1, .02), rp=(-1, -.1, -.4), rc=(26, 0), lh=(.16, 1.42, .56), lg=(-.6, .7, 0), lp=(.8, -.6, 0), lc=(4, 18))),
    (.38, dict(hold=True)),
    (.46, dict(hip=(.01, -.09, .05), hr=(-6, 4, 0), sp=(8, 14, 0), nk=(-2, -10, 0), rh=(-.20, .96, .44), rg=(.05, -.35, .93), rp=(-1, 0, -.2), rc=(-4, 12), lh=(.40, 1.06, -.10), lg=(0, .1, 1), lp=(.9, 0, -.8), lc=(0, 0))),
    (.70, dict(hold=True)), (1.0, ZI)]), hit=.25)
# 2 Eagle's Leap: crouch, off at .10, in the air the bolt raised before him, one knee up, the other leg long
cast(2, keyed([(0, ZI),
    (.06, dict(hip=(0, -.24, -.02), hr=(-8, 10, 0), sp=(4, 22, 0), nk=(4, -26, 0), rh=(-.46, .84, -.26), rg=(-.1, -.3, -.9), rp=(-.8, .3, -1), lh=(.46, .86, -.26), lg=(.1, -.3, -.9), lp=(.8, .3, -1))),
    (.10, dict(hip=(0, -.02, .04), hr=(-4, 8, 0), sp=(2, 8, 0), nk=(2, -16, 0), rh=(-.34, 1.40, .30), rg=(0, .5, .8), lh=(.46, .98, -.30))),
    (.24, dict(hip=(0, .0, .04), hr=(-10, 12, 0), sp=(-4, 6, 0), nk=(12, -14, 0), rh=(-.22, 1.86, .36), rg=(.02, .30, .95), rp=(-1, .1, -.2), rc=(24, 8), lh=(.52, 1.20, -.34), lg=(.2, .2, -.9), lp=(.8, .2, -1), rf=(-.16, .34, -.50), rfr=(-6, 62), lf=(.12, .62, .26), lfr=(4, 20))),
    (.55, dict(hold=True)), (.70, ZI)]), hit=.10, full=True)
# the landing, from the moment he touches the ground
cast('2b', keyed([(0, dict(hip=(0, -.14, .06), hr=(0, 12, 0), sp=(0, 14, 0), nk=(0, -10, 0), rh=(-.20, 1.30, .50), rg=(0, -.6, .8), rp=(-1, .1, -.2), lh=(.54, 1.30, -.24), lg=(.2, .3, .9), lp=(1, 0, -.6), rf=(-.18, .16, -.30), rfr=(-6, 40), lf=(.16, .10, .24), lfr=(6, 0))),
    (.05, dict(hip=(0, -.48, .06), hr=(0, 24, 0), sp=(-8, 44, 0), nk=(8, 8, 0), rh=(-.14, .20, .52), rg=(.05, -.80, .60), rc=(-10, 18), lh=(.62, 1.05, -.26), rf=(-.16, .13, -.38), rfr=(-6, 60), lf=(.17, .10, .26))),
    (.20, dict(hold=True)), (.36, dict(nk=(6, -30, 0), hold=True)), (.75, ZI)]), hit=0, full=True)
# 3 Storm: bowed, the bolt level across his belt in both fists like an iron bar he is about to break, then the whole man torn open to the sky, then both arms torn down: kneel
cast(3, keyed([(0, ZI),
    (.14, dict(hip=(0, -.18, 0), hr=(-4, 8, 0), sp=(0, 32, 0), nk=(0, 22, 0), rh=(-.22, .80, .36), rg=(1, .04, .06), rp=(-1, .2, -.3), rc=(8, 10), lh=(.24, .81, .36), lg=(1, .04, .06), lp=(1, .2, -.3), lc=(8, 10))),
    (.32, dict(hip=(0, -.20, 0), hold=True)),
    (.45, dict(hip=(0, .01, -.02), hr=(0, -4, 0), sp=(0, -20, 0), nk=(0, -18, 0), rh=(-.50, 1.80, .10), rg=(-.25, 1, .1), rp=(-1, -.3, -.3), rc=(24, -6), lh=(.52, 1.78, .10), lg=(.5, .8, .2), lp=(1, -.3, -.3), lc=(24, -6), rf=(-.26, .10, -.08), lf=(.24, .10, .06))),
    (.68, dict(hold=True)),
    (.75, dict(hip=(0, -.18, .06), hr=(0, 6, 0), sp=(0, 22, 0), nk=(0, -16, 0), rh=(-.50, .90, .36), rg=(-.1, -.5, .85), rp=(-1, .1, -.3), rc=(-6, 8), lh=(.50, .90, .36), lg=(.1, -.5, .85), lp=(1, .1, -.3), lc=(-6, 8))),
    (1.10, dict(hold=True)), (1.45, ZI)]), hit=.45)
# how he stands, strides and strikes. Belongs below his powers in tools/art/casts/zeus.py; ZI is his resting pose there
# stands broad, flat on both feet, the bolt low at his right side like a spear he does not need yet. He breathes and looks over the field, slowly, from one side to the other
cast('_idle', keyed([(0, ZI),
    (1.1, dict(hip=(.012, -.040, .004), sp=(10, -4.6, .6), nk=(20, 2, 0), rh=(-.432, .994, .155), rg=(.11, .47, .88), lh=(.374, .974, .055))),
    (2.4, dict(hip=(-.014, -.036, .002), sp=(9, -2.6, -.6), nk=(-10, 2, 0), rh=(-.430, .978, .165), rg=(.13, .52, .85), lh=(.368, .956, .065))),
    (3.6, {})], True), hit=0, loop=True)
# a long heavy stride instead of leaps: one foot is nearly always on the ground, the breast stays upright (the library's run bows by 29 degrees, lean takes 20 of them away), the bolt level at his side, point ahead
Zr, Zl = dict(pos=(-.37, 1.04, .10), grip=(.06, .22, .97), pole=(-1, 0, -.7), sw=(.010, .018, .05), gs=(0, .03, .03), clav=(4, 0)), dict(pos=(.38, 1.00, .06), grip=(-.10, .10, 1), pole=(1, 0, -.7), sw=(-.012, .016, -.17), clav=(4, 0))
cast('_run', carry(heavy(stride(.50), .10), r=Zr, l=Zl, lean=(0, -21, 0)), hit=0, loop=True, speed=3.0)
cast('_sprint', carry(heavy(stride(.68), .10), r=Zr, l=Zl, lean=(0, -22, 0)), hit=0, loop=True, speed=3.8)
# first throw, over the head, with a step into it
cast('_atkA', keyed([(0, ZI),
    (.10, dict(hip=(-.01, -.05, -.05), hr=(-34, -1, 2), sp=(-16, -4, 2), nk=(36, 0, 0), rh=(-.46, 1.42, -.02), rg=(.12, .30, .94), rp=(-1, .2, -.6), rc=(10, -12), lh=(.18, 1.34, .46), lg=(-.5, .8, .1), lp=(.8, -.6, 0), rf=(-.22, .10, -.20))),
    (.18, dict(hip=(-.02, -.05, -.09), hr=(-46, -4, 3), sp=(-26, -10, 3), nk=(56, 4, 0), rh=(-.36, 1.70, -.22), rg=(.10, .06, .99), rp=(-1, .4, -.5), rc=(18, -18), lh=(.12, 1.42, .54), lf=(.18, .13, .16))),
    (.32, dict(hip=(.03, -.07, .13), hr=(12, 6, 0), sp=(24, 14, -3), nk=(-26, -10, 0), rh=(-.10, 1.52, .68), rg=(.02, -.04, 1), rp=(-.8, -.4, -.2), rc=(8, 24), lh=(.44, 1.02, -.12), lg=(-.1, .1, 1), lp=(1, 0, -.8), lf=(.18, .10, .32))),
    (.42, dict(hip=(.03, -.09, .13), rh=(.04, 1.10, .54), rg=(.28, -.60, .74), rp=(-.8, .1, -.1), sp=(30, 20, -4), nk=(-30, -16, 0))),
    (.60, dict(hip=(.01, -.05, .05), hr=(-4, 1, 0), sp=(14, 4, 0), nk=(0, -2, 0), rh=(-.30, .96, .26), rg=(.20, .10, .97), rp=(-1, 0, -.5), lh=(.38, .97, .02))),
    (.92, ZI)]), hit=.32, thrust=True)
# second throw, level from the side, like a scythe: the whole trunk turns with it. From afar one knows it from the first at once
cast('_atkB', keyed([(0, ZI),
    (.16, dict(hip=(-.03, -.08, -.05), hr=(-50, 1, 3), sp=(-34, 4, 4), nk=(68, -2, 0), rh=(-.70, 1.24, -.34), rg=(.55, .02, .83), rp=(-.6, .5, -1), rc=(4, -20), lh=(.02, 1.20, .50), lg=(-.7, .6, 0), lp=(.7, -.7, .1), rf=(-.24, .10, -.18))),
    (.32, dict(hip=(.04, -.10, .08), hr=(10, 4, -1), sp=(26, 8, -4), nk=(-26, -6, 0), rh=(-.26, 1.26, .66), rg=(.05, .02, 1), rp=(-1, .1, -.3), rc=(2, 16), lh=(.50, 1.10, -.10), lg=(.1, .3, .9), lp=(1, .2, -.7), lf=(.20, .10, .26))),
    (.44, dict(hr=(22, 4, -1), sp=(40, 10, -4), nk=(-46, -8, 0), rh=(.16, 1.14, .50), rg=(.86, -.10, .48), rp=(-.7, 0, .3))),
    (.62, dict(hip=(.01, -.05, .04), hr=(-2, 1, 0), sp=(18, 2, 0), nk=(-6, 0, 0), rh=(-.28, .98, .28), rg=(.30, .10, .94), rp=(-1, 0, -.5), lh=(.40, .97, .02))),
    (.94, ZI)]), hit=.32, thrust=True)
