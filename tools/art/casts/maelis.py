"""Maelis is the tide: old, stooped, never in a hurry; the weight sways from one foot to the other. His staff is what he leans on."""
# 0 Mending Tide: the staff head dips low like a scoop, comes up full and is tipped out; the left palm carries it
cast(0, keyed([(0, SI),
    (.11, dict(hip=(-.02, -.12, -.02), hr=(-16, 8, 3), sp=(-8, 26, 6), nk=(18, -18, 0), rh=(-.30, 1.02, .22), rg=(.10, -.70, .70), rp=(-1, .1, -.5), lh=(.06, .92, .56), lg=(-.8, .4, .2), lp=(.9, -.5, 0))),
    (.20, dict(hip=(.04, -.05, .10), hr=(4, 4, -2), sp=(10, 8, -4), nk=(-8, -6, 0), rh=(-.20, 1.52, .30), rg=(.12, -.34, .93), rp=(-1, .4, -.2), rc=(12, 8), lh=(.06, 1.30, .66), lg=(-.9, .1, .4), lp=(.8, -.6, 0), lc=(0, 16), lf=(.12, .10, .18))),
    (.50, dict(hold=True)), (.95, SI)]), hit=.20)
# 1 Undertow: leans on the staff and skims the left hand flat over the ground, as one skips a stone; then closes the fist and sits back into the pull
cast(1, keyed([(0, SI),
    (.18, dict(hip=(-.02, -.12, -.06), hr=(28, 6, -4), sp=(30, 16, -12), nk=(-48, -10, 6), rh=(-.30, 1.18, .34), rg=(-.06, 1, .06), lh=(.56, .92, -.34), lg=(.3, -.2, -.9), lp=(.6, .4, -1), lc=(0, -20))),
    (.24, dict(hold=True)),
    (.30, dict(hip=(.05, -.24, .10), hr=(-12, 14, -6), sp=(-18, 34, -8), nk=(22, -34, 4), rh=(-.42, 1.12, .24), rg=(-.10, 1, .20), lh=(.14, .74, .74), lg=(-1, .1, .1), lp=(.8, .4, -.2), lc=(-4, 24), lf=(.14, .10, .26))),
    (.44, dict(hip=(.02, -.26, -.16), hr=(-22, -8, 0), sp=(-20, -6, 0), nk=(34, 4, 0), rh=(-.46, 1.12, .10), rg=(-.22, 1, .30), lh=(.12, .98, .50), lg=(-.7, .7, 0), lp=(.8, -.4, 0), lc=(0, 22), rf=(-.18, .10, -.22), lf=(.15, .11, .28), lfr=(6, -14))),
    (.80, dict(hip=(.02, -.28, -.18), hold=True)), (1.20, SI)]), hit=.30)
# 2 Bubble Ward: the cupped hand before his mouth; he blows, and the hand gives it away
cast(2, keyed([(0, SI),
    (.10, dict(hip=(0, -.02, -.05), hr=(-10, -4, 2), sp=(-2, -14, 4), nk=(8, -8, 0), rh=(-.42, 1.10, .10), lh=(.04, 1.45, .26), lg=(-.9, .1, .3), lp=(1, -.6, 0), lc=(4, 14))),
    (.20, dict(hip=(.02, -.07, .06), hr=(-6, 6, 0), sp=(4, 16, 0), nk=(0, 6, 0), lh=(.05, 1.42, .46), lp=(.9, -.7, 0))),
    (.32, dict(nk=(0, 0, 0), lh=(.10, 1.40, .62))),
    (.50, dict(hold=True)), (.90, SI)]), hit=.20)
# 3 Monsoon: the staff lies level over his head in both hands and is stirred round once
cast(3, keyed([(0, SI),
    (.10, dict(hip=(0, -.10, 0), hr=(0, 6, 0), sp=(0, 16, 0), nk=(0, -8, 0), rh=(-.34, 1.10, .34), rg=(1, .1, 0), rp=(-1, -.5, 0), two=.66, lp=(1, -.5, 0))),
    (.24, dict(hip=(0, .0, -.02), hr=(0, -4, 0), sp=(0, -14, 0), nk=(0, -14, 0), rh=(-.33, 1.86, .10), rg=(1, .02, 0), rp=(-1, -.1, -.3), rc=(24, 0), lc=(24, 0), lp=(1, -.1, -.3))),
    (.40, dict(hip=(-.05, -.02, .02), hr=(-14, 0, 4), sp=(-14, -12, 6), rh=(-.40, 1.82, .24), rg=(.94, .16, -.30))),
    (.56, dict(hip=(.0, -.03, .05), hr=(0, 2, 0), sp=(0, 0, 0), rh=(-.33, 1.80, .32), rg=(1, -.02, 0))),
    (.72, dict(hip=(.05, -.02, .02), hr=(14, 0, -4), sp=(14, -12, -6), rh=(-.26, 1.86, .10), rg=(.94, -.16, .30))),
    (.88, dict(hip=(0, .0, -.02), hr=(0, -4, 0), sp=(0, -14, 0), rh=(-.33, 1.86, .06), rg=(1, .02, 0))),
    (1.30, dict(SI))]), hit=.30)
# the ordinary attack. First: both hands on the staff, he draws it back at his hip, all his weight on the rear foot, and thrusts it out short and level; the water leaves its head
cast('_atkA', keyed([(0, SI),
    (.10, dict(hip=(.0, -.05, -.02), hr=(-10, 4, 0), sp=(-14, 8, 2), nk=(20, -10, 0), rh=(-.38, 1.12, .06), rg=(.10, .74, .66), rp=(-1, .1, -.5), two=.50, lp=(.9, -.5, 0))),
    (.22, dict(hip=(-.02, -.16, -.15), hr=(-30, 5, 3), sp=(-34, 12, 6), nk=(54, -14, -4), rh=(-.40, 1.00, -.28), rg=(.16, .28, .95), rp=(-1, .2, -.8), rc=(0, -18), lf=(.12, .12, .16), rf=(-.18, .10, -.22))),
    (.32, dict(hip=(.02, -.16, .20), hr=(20, 10, -3), sp=(22, 20, -4), nk=(-36, -24, 0), rh=(-.20, 1.12, .44), rg=(.08, .17, .98), rp=(-1, -.2, -.3), rc=(0, 22), lc=(0, 14), lf=(.13, .10, .40), rf=(-.18, .13, -.28), rfr=(-20, 20))),
    (.42, dict(hip=(.02, -.16, .19), hr=(24, 8, -3), sp=(28, 14, -4), nk=(-44, -16, 0), rh=(-.18, 1.08, .48), rg=(.06, .06, 1))),
    (.60, dict(hip=(.0, -.09, .09), hr=(8, 4, 0), sp=(10, 12, 0), nk=(-14, -12, 0), rh=(-.30, 1.09, .26), rg=(.05, .62, .78), rc=(0, 6), lc=(0, 4))),
    (.95, SI)]), hit=.32)
# second: half a turn. The staff goes far out behind his right shoulder, he winds himself up after it, and it comes round level before him and on to his left, the water behind its head like a wet scarf
cast('_atkB', keyed([(0, SI),
    (.11, dict(hip=(-.01, -.06, -.03), hr=(-18, 3, 2), sp=(-26, 6, 2), nk=(36, -6, 0), rh=(-.58, 1.24, .06), rg=(-.70, .66, .28), rp=(-1, -.3, -.5), lh=(.20, 1.06, .34), lg=(-.5, .3, .6), lp=(.9, -.3, -.3))),
    (.22, dict(hip=(-.03, -.16, -.13), hr=(-36, 5, 3), sp=(-48, 12, 4), nk=(66, -12, -4), rh=(-.66, 1.20, -.26), rg=(-.72, .30, -.62), rc=(6, -20), lh=(.14, 1.04, .42), lf=(.12, .12, .18), rf=(-.18, .10, -.20))),
    (.32, dict(hip=(.02, -.15, .19), hr=(22, 8, -3), sp=(24, 16, -2), nk=(-38, -18, 2), rh=(-.16, 1.28, .62), rg=(-.02, .34, .94), rp=(-1, -.3, -.2), rc=(8, 10), lh=(.42, 1.06, .02), lg=(.2, -.1, .9), lp=(1, .1, -.7), lf=(.13, .10, .38), rf=(-.18, .13, -.28), rfr=(-20, 20))),
    (.42, dict(hip=(.03, -.15, .18), hr=(36, 6, -3), sp=(44, 10, -2), nk=(-66, -12, 0), rh=(.18, 1.28, .52), rg=(.86, .36, .36), rc=(6, 22), lh=(.50, 1.02, -.16))),
    (.60, dict(hip=(.01, -.09, .09), hr=(22, 3, -1), sp=(26, 8, 0), nk=(-40, -8, 0), rh=(-.06, 1.16, .44), rg=(.46, .80, .30), rc=(2, 8), lh=(.40, .98, .0))),
    (.95, SI)]), hit=.32)
