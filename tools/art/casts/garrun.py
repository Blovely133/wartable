"""Garrun is a mountain: everything goes down into the ground. Today's four motions, with a readable wind-up."""
# 0 Shockwave: hammer far back over the right shoulder, stands loaded, smashes it diagonally into the ground before his left foot
cast(0, keyed([(0, MI),
    (.16, dict(hip=(-.05, -.04, -.08), hr=(-40, -4, 0), sp=(-30, -10, 4), nk=(58, 4, 0), rh=(-.36, 1.50, -.10), rg=(-.25, .55, -.80), rp=(-1, .2, -.2), rc=(14, -10), two=.24, lc=(14, 16))),
    (.27, dict(hold=True)),
    (.35, dict(hip=(.05, -.24, .15), hr=(18, 16, 0), sp=(24, 32, 0), nk=(-28, -28, 0), rh=(-.02, .72, .56), rg=(.10, -.46, .88), rp=(-.9, -.1, -.4), rc=(-4, 20), lf=(.20, .10, .28))),
    (.44, dict(hip=(.07, -.26, .13), hr=(32, 14, 0), sp=(38, 30, 0), nk=(-54, -26, 0), rh=(.20, .72, .46), rg=(.66, -.40, .62), rp=(-.7, -.5, .2), rc=(-4, 30), lp=(1, -.1, -.4))),
    (.75, dict(hold=True)), (1.15, MI)]), hit=.35)
# 1 Bull Rush: weight back, the right hoof scrapes twice, horns down. Then today's run ('charge') as long as the dash lasts, then 1b
cast(1, keyed([(0, MI),
    (.08, dict(hip=(0, -.12, -.10), hr=(-20, 10, 0), sp=(-10, 18, 0), nk=(26, -10, 0), rh=(-.30, 1.02, .02), rg=(-.2, .4, -.9), two=0, lh=(.16, 1.16, .34), lg=(-.9, .3, .1), lp=(.8, -.4, .3), rf=(-.22, .18, .04), rfr=(-20, 20))),
    (.16, dict(hip=(0, -.16, -.12), sp=(-14, 26, 0), nk=(30, 2, 0), rf=(-.22, .12, -.34), rfr=(-20, 30))),
    (.22, dict(rf=(-.22, .20, -.10))),
    (.30, dict(hip=(0, -.20, .06), hr=(-24, 16, 0), sp=(-18, 34, 0), nk=(38, 4, 0), rf=(-.22, .12, -.40), rfr=(-20, 40), lf=(.18, .10, .20))),
    (.44, dict(hold=True)), (.62, dict(MI))]), hit=.30, full=True)          # held a little: at .30 the look puts the clip `charge` over it
# the skid: both heels in, body far back, the head of the hammer dragged through the ground behind him as an anchor
cast('1b', keyed([(0, dict(hip=(0, -.14, .04), hr=(-24, 14, 0), sp=(-18, 26, 0), nk=(38, 0, 0), rh=(-.30, 1.02, .02), rg=(-.2, .4, -.9), rp=(-.9, -.3, -.6), lh=(.16, 1.16, .34), rf=(-.22, .12, -.30), lf=(.18, .10, .20))),
    (.10, dict(hip=(0, -.30, -.12), hr=(-30, -12, 0), sp=(-20, 0, 4), nk=(44, 6, 0), rh=(-.44, .84, -.26), rg=(-.14, -.62, -.77), rp=(-1, .2, -.4), lh=(.34, 1.16, .44), lg=(-.3, .8, .4), lp=(1, -.5, 0), rf=(-.24, .12, .16), rfr=(-20, -18), lf=(.22, .12, .36), lfr=(6, -20))),
    (.26, dict(hip=(0, -.28, -.10), hold=True)), (.60, dict(MI))]), hit=0, full=True)
# 2 Stoneskin: hammer as a crossbar, one short stamp; the plates come up to him
cast(2, keyed([(0, MI),
    (.10, dict(hip=(0, -.16, .02), hr=(0, 6, 0), sp=(0, 16, 0), nk=(0, -10, 0), rh=(-.30, 1.22, .36), rg=(.98, .12, .02), rp=(-1, -.7, 0), two=.50, lp=(1, -.7, 0))),
    (.45, dict(hip=(0, -.15, .02), hold=True)), (.85, MI)]), hit=.10)
# 3 Worldbreaker: hammer straight up in both hands, he grows and trembles, then goes down on one knee with it
cast(3, keyed([(0, MI),
    (.16, dict(hip=(0, .02, -.05), hr=(0, -6, 0), sp=(0, -18, 0), nk=(0, 4, 0), rh=(-.10, 1.90, .06), rg=(.02, .80, -.60), rp=(-1, .3, .2), rc=(26, 0), two=.22, lc=(26, 0), rf=(-.26, .10, -.12), lf=(.25, .10, .08))),
    (.38, dict(hip=(0, .03, -.06), sp=(0, -21, 0), hold=True)),
    (.45, dict(hip=(0, -.40, .12), hr=(0, 18, 0), sp=(0, 40, 0), nk=(0, -34, 0), rh=(-.09, .66, .54), rg=(.02, -.60, .80), rp=(-1, -.2, -.3), rc=(-6, 16), lc=(-6, 16), rf=(-.24, .13, -.34), rfr=(-10, 58))),
    (.95, dict(hip=(0, -.42, .12), hold=True)), (1.5, MI)]), hit=.45)
