"""Rowan: everything grows. Slow, rooted, broad; what he does happens under his feet."""
# 0 Bramble Ring: lifts the staff in both hands, rams it upright into the ground and turns it like a key; the antlers bow
cast(0, keyed([(0, SI),
    (.16, dict(hip=(0, .01, -.03), hr=(-6, -3, 0), sp=(4, -10, 0), nk=(4, -2, 0), rh=(-.10, 1.66, .28), rg=(0, 1, .03), rp=(-1, -.2, -.1), rc=(16, 4), lh=(.10, 1.38, .30), lg=(0, 1, .03), lp=(1, -.3, 0), lc=(6, 8))),
    (.22, dict(hold=True)),
    (.30, dict(hip=(0, -.22, .04), hr=(0, 10, 0), sp=(0, 26, 0), nk=(0, 24, 0), rh=(-.05, 1.10, .46), rp=(-1, 0, 0), rc=(0, 18), lh=(.05, .84, .46), lp=(1, 0, 0), lc=(-4, 18), rf=(-.24, .10, -.10), lf=(.22, .10, .10))),
    (.42, dict(hip=(.02, -.24, .04), hr=(12, 10, 0), sp=(14, 26, 0), rh=(.02, 1.10, .48), rp=(-.7, .7, .3), lh=(-.02, .84, .44), lp=(.7, -.6, -.3))),
    (.66, dict(hold=True)), (1.05, SI)]), hit=.30)
# 1 Rootwalk: the staff planted wide beside him, the other palm to the ground, head bowed; he sinks and sways like a tree for the three seconds (loop 1b)
cast(1, keyed([(0, SI),
    (.20, dict(hip=(0, -.10, 0), hr=(0, 2, 0), sp=(0, 8, 2), nk=(0, 20, 0), rh=(-.62, 1.10, .16), rg=(-.06, 1, 0), rp=(-.6, -.9, -.3), lh=(.60, .84, .26), lg=(.3, 0, 1), lp=(1, .4, -.4), rf=(-.24, .10, -.02), rfr=(-20, 0), lf=(.24, .10, .02), lfr=(20, 0))),
    (.50, dict(hip=(0, -.16, 0), sp=(0, 10, 2)))]), hit=.20)
Rw = dict(hip=(0, -.16, 0), hr=(0, 2, 0), sp=(0, 10, 2), nk=(0, 20, 0), rh=(-.62, 1.10, .16), rg=(-.06, 1, 0), rp=(-.6, -.9, -.3), rc=(0, 0), lh=(.60, .84, .26), lg=(.3, 0, 1), lp=(1, .4, -.4), lc=(0, 0), rf=(-.24, .10, -.02), rfr=(-20, 0), lf=(.24, .10, .02), lfr=(20, 0))
cast('1b', keyed([(0, Rw), (.7, dict(hip=(.03, -.18, 0), sp=(0, 12, -3), lh=(.63, .80, .24))), (1.4, dict(hip=(-.03, -.18, 0), sp=(0, 12, 5), lh=(.58, .90, .26))), (2.1, {})], True), hit=0, loop=True)
# 2 Wake the Grove: one stamp; then he lifts them out of the ground with both arms, palms up, like something heavy and alive
cast(2, keyed([(0, SI),
    (.16, dict(hip=(.05, -.02, -.02), hr=(0, 0, -4), sp=(0, 10, -4), nk=(0, 8, 0), rh=(-.38, .96, .16), rg=(-.2, 1, .1), lh=(.34, .92, .14), rf=(-.16, .46, .20), rfr=(-14, -10))),
    (.26, dict(hip=(0, -.24, .02), hr=(0, 10, 0), sp=(0, 28, 0), nk=(0, 8, 0), rh=(-.42, .72, .34), rg=(-.1, 1, .1), lh=(.40, .56, .40), lg=(.9, .3, -.2), lp=(1, -.2, -.4), rf=(-.22, .10, .08), rfr=(-14, 0), lf=(.20, .10, .02))),
    (.40, dict(hip=(0, -.10, .0), hr=(0, 0, 0), sp=(0, -4, 0), nk=(0, -18, 0), rh=(-.48, 1.18, .44), lh=(.46, 1.22, .50), lp=(1, -.8, -.2), rp=(-1, -.8, -.2))),
    (.56, dict(hip=(0, -.05, -.02), sp=(0, -9, 0), rh=(-.50, 1.30, .42), lh=(.48, 1.36, .46))),
    (.86, dict(hold=True)), (1.30, SI)]), hit=.40)
# 3 White Stag: he rears up with it, one knee high, elbows up and hands hanging like hooves; when it leaps (.90) he comes down forward
cast(3, keyed([(0, SI),
    (.20, dict(hip=(0, -.26, .02), hr=(0, 12, 0), sp=(0, 24, 0), nk=(0, 6, 0), rh=(-.40, .84, .20), rg=(-.1, .95, .3), lh=(.38, .80, .18), lg=(.1, .2, 1))),
    (.40, dict(hip=(0, .0, -.10), hr=(0, -10, 0), sp=(0, -16, 0), nk=(0, 4, 0), rh=(-.30, 1.46, .30), rg=(.0, .86, .50), rp=(-1, .9, .1), rc=(22, 6), lh=(.30, 1.50, .32), lg=(-.5, .1, .8), lw=(0, -.8, .6), lp=(1, .9, .1), lc=(22, 6), rf=(-.12, .10, -.12), lf=(.13, .66, .28), lfr=(4, 30))),
    (.78, dict(hip=(0, .01, -.12), sp=(0, -19, 0), hold=True)),
    (.90, dict(hip=(0, -.24, .16), hr=(0, 14, 0), sp=(0, 26, 0), nk=(0, -26, 0), rh=(-.26, .98, .74), rg=(-.05, .60, .80), rp=(-1, .1, 0), rc=(0, 22), lh=(.26, .96, .76), lw=(0, -.4, .9), lp=(1, .1, 0), lc=(0, 22), lf=(.16, .10, .42), lfr=(4, 0), rf=(-.18, .10, -.26))),
    (1.15, dict(hold=True)), (1.60, SI)]), hit=.40)
# he stands with his weight on one hoof and lets the other rest; what moves is the head with the antlers, slowly, as a stag listens
cast('_idle', keyed([(0, up(SI, hip=(-.045, -.026, 0), hr=(-14, 0, -3.5), sp=(10, 3, 4), lf=(.11, .105, .11), lfr=(10, 6))),
    (1.3, dict(hip=(-.041, -.034, .004), sp=(9, 5, 4.4), nk=(20, -3, 4), rh=(-.36, 1.120, .20), lh=(.306, .922, .03))),
    (2.5, dict(hip=(-.046, -.028, .002), sp=(10, 3.4, 3.8), nk=(-14, 6, -3), rh=(-.36, 1.128, .20))),
    (3.8, {})], True), hit=0, loop=True)
# he strides and does not leap: one hoof is nearly always on the ground. The staff goes with him like the stick of somebody who has walked a long way
Rr, Rl = dict(pos=(-.35, 1.10, .16), grip=(.02, .97, .18), pole=(-.9, -.4, -.7), sw=(.010, .020, .07), gs=(0, .02, .16), clav=(3, 0)), dict(pos=(.33, .98, .05), grip=(-.14, .10, 1), pole=(1, 0, -.8), sw=(-.012, .016, -.15), clav=(3, 0))
cast('_run', carry(heavy(stride(.46), .10), r=Rr, l=Rl, lean=(0, -15, 0)), hit=0, loop=True, speed=2.9)
cast('_sprint', carry(heavy(stride(.66), .10), r=up(Rr, grip=(.04, .90, .42)), l=Rl, lean=(0, -15, 0)), hit=0, loop=True, speed=3.7)
# first strike: the staff goes back over the shoulder like a rod, the free hand points the way, one hoof comes up; then the whole man comes down over it, and the antlers bow
cast('_atkA', keyed([(0, SI),
    (.13, dict(hip=(-.03, -.03, -.07), hr=(-36, -3, 2), sp=(-24, -8, 3), nk=(46, 3, 0), rh=(-.42, 1.50, -.14), rg=(.06, .58, -.81), rp=(-1, .1, -.5), rc=(16, -16), lh=(.14, 1.30, .46), lg=(-.4, .8, .3), lp=(.8, -.6, 0), rf=(-.17, .10, -.18), lf=(.09, .27, .16), lfr=(2, 26))),
    (.23, dict(hip=(.0, -.01, .02), hr=(-10, 3, 0), sp=(0, 2, 0), nk=(6, -2, 0), rh=(-.24, 1.74, .22), rg=(.03, .97, .22), rp=(-1, .1, -.3), rc=(22, 8), lh=(.30, 1.20, .16), lf=(.11, .18, .28))),
    (.32, dict(hip=(.04, -.13, .13), hr=(18, 9, -1), sp=(28, 17, -3), nk=(-30, -10, 0), rh=(-.10, 1.27, .64), rg=(.03, .24, .97), rp=(-.8, -.5, -.1), rc=(4, 24), lh=(.44, 1.04, -.22), lg=(-.1, .2, 1), lp=(1, .1, -.8), lf=(.12, .10, .28), lfr=(4, 0))),
    (.43, dict(hip=(.04, -.16, .13), sp=(32, 25, -3), nk=(-32, -2, 0), rh=(-.04, 1.00, .58), rg=(.08, -.16, .98))),
    (.62, dict(hip=(.02, -.07, .06), hr=(2, 2, 1), sp=(16, 8, -3), nk=(-6, -4, 0), rh=(-.24, 1.06, .38), rg=(.08, .62, .76), lh=(.36, .95, -.04), lf=(.10, .10, .14))),
    (.94, SI)]), hit=.32)
# second: upright in both hands and into the ground, knees bent; what it wakes comes out of the earth before him
cast('_atkB', keyed([(0, SI),
    (.13, dict(hip=(0, .03, -.05), hr=(-6, -4, 0), sp=(4, -14, 0), nk=(4, -2, 0), rh=(-.12, 1.68, .30), rg=(0, 1, .04), rp=(-1, -.2, -.1), rc=(20, 6), lh=(.08, 1.38, .32), lg=(0, 1, .04), lp=(1, -.3, 0), lc=(8, 8), rf=(-.17, .13, -.06), rfr=(-20, 24), lf=(.13, .13, .05), lfr=(8, 24))),
    (.21, dict(hold=True)),
    (.32, dict(hip=(0, -.25, .05), hr=(0, 12, 0), sp=(0, 28, 0), nk=(0, -22, 0), rh=(-.07, 1.05, .50), rp=(-1, 0, 0), rc=(0, 20), lh=(.04, .77, .50), lp=(1, 0, 0), lc=(-6, 20), rf=(-.24, .10, -.12), rfr=(-24, 0), lf=(.22, .10, .12), lfr=(8, 0))),
    (.39, dict(hip=(0, -.22, .04), rh=(-.07, 1.12, .50), lh=(.04, .84, .50))),
    (.47, dict(hip=(0, -.24, .05), rh=(-.07, 1.07, .50), lh=(.04, .79, .50))),
    (.62, dict(hip=(.01, -.12, .03), hr=(-6, 6, 1), sp=(6, 14, -1), nk=(2, -8, 0), rh=(-.24, 1.10, .36), rp=(-.8, -.4, -.3), lh=(.24, .90, .22), lg=(-.2, .5, .8), lp=(.9, 0, -.5))),
    (.94, SI)]), hit=.32)
