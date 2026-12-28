"""Wrenna: the wind in the string. She leans away from what she aims at; the string hand always flies open."""
# 0 Piercing Shot: longer and stiller than an ordinary shot, drawn to the ear, leaning away
cast(0, keyed([(0, BI), (.10, DR),
    (.22, dict(rh=(-.16, 1.485, -.02), rp=(-1, .35, -.4), rc=(10, -16), sp=(-22, -5, 0), hip=(-.01, -.07, -.05), nk=(74, 4, 0), lf=(.05, .10, .24))),
    (.34, dict(hold=True)),
    (.39, dict(rh=(-.50, 1.46, -.24), rg=(.6, .6, .4), lh=(.09, 1.45, .64), sp=(-30, -8, 0))),
    (.70, dict(hold=True)), (1.05, BI)]), hit=.35)
# 1 Tumble: the roll of the library, so quick that it is over when the way is over
cast(1, cut('Roll', .10, 1.28, 2.7), hit=.05, full=True)
# 2 Quickdraw: reaches over the shoulder, a fan of arrows between the fingers at her cheek
cast(2, keyed([(0, BI),
    (.10, dict(hip=(0, -.05, 0), hr=(-30, -2, 0), sp=(-6, -6, 0), nk=(30, -4, 0), rh=(-.26, 1.72, -.14), rg=(.2, -.3, -.9), rp=(-1, .5, -.2), rc=(22, -8), lh=(.22, 1.10, .40), lg=(-.3, .94, .2))),
    (.18, dict(hold=True)),
    (.28, dict(hr=(-34, 0, 0), sp=(-10, 2, 0), nk=(38, 0, 0), rh=(-.24, 1.50, .24), rg=(-.5, .85, .1), rp=(-1, -.2, -.3), rc=(8, 0), lh=(.12, 1.36, .56))),
    (.48, dict(hold=True)), (.80, BI)]), hit=.05)
# 3 Rain of Arrows: bow steeply up, she leans back over the hind leg, a bundle on the string
cast(3, keyed([(0, BI),
    (.12, up(DR, lh=(.07, 1.84, .34), lg=(-.1, .62, -.74), rh=(-.02, 1.66, .20), nk=(62, -28, 0), sp=(-12, -16, 0), hip=(0, -.10, -.10), rf=(-.10, .10, -.30))),
    (.22, dict(rh=(-.14, 1.40, -.10), rp=(-1, .1, -.3), rc=(8, -14), sp=(-14, -24, 0), nk=(64, -26, 0))),
    (.34, dict(hold=True)),
    (.39, dict(rh=(-.42, 1.26, -.28), rg=(.6, .6, .4), lh=(.08, 1.90, .36))),
    (.75, dict(hold=True)), (1.10, BI)]), hit=.35)
# her ordinary shot, two of them that one knows apart from afar. First: side on, drawn to the cheek, weight on the hind leg. At .32 the string goes: the hand flies back and opens, the bow arm jumps forward, and the bow tips over in her hand
SH = up(DR, hip=(-.01, -.06, -.03), hr=(-62, 0, 0), nk=(70, 2, 0), rf=(-.12, .10, -.28), lf=(.06, .10, .20))
cast('_atkA', keyed([(0, BI), (.11, up(SH, lh=(.08, 1.50, .54), rh=(-.01, 1.47, .40))),
    (.25, dict(hip=(-.02, -.08, -.08), rh=(-.155, 1.495, -.02), rp=(-1, .38, -.4), rc=(12, -16), sp=(-24, -6, 0), nk=(76, 5, 0), lh=(.075, 1.465, .60))),
    (.32, dict(rh=(-.175, 1.50, -.045), sp=(-26, -7, 0))),
    (.36, dict(hip=(.0, -.06, .01), rh=(-.50, 1.47, -.24), rg=(.6, .6, .4), rc=(14, -22), sp=(-36, -9, 0), nk=(86, 6, 0), lh=(.09, 1.47, .67), lg=(-.10, .94, .30))),
    (.45, dict(rh=(-.54, 1.36, -.26), lh=(.10, 1.42, .63), lg=(-.10, .74, .66))),
    (.60, dict(hip=(-.01, -.05, -.01), rh=(-.44, 1.16, -.12), sp=(-16, -2, 0), nk=(58, 2, 0), lh=(.16, 1.30, .50), lg=(-.12, .84, .5))),
    (.90, BI)]), hit=.32)
# second: from the hip, deep in the knees, the bow lies level before her
cast('_atkB', keyed([(0, BI), (.11, up(SH, hip=(0, -.17, -.02), hr=(-56, 4, 0), sp=(-12, 12, 0), nk=(60, -12, 0), lh=(.10, 1.13, .53), lg=(-.97, .22, .08), lp=(.8, -.6, .1), rh=(.0, 1.10, .36), rg=(.6, .5, .2), rp=(-1, .1, -.5), rf=(-.18, .10, -.30), lf=(.12, .10, .26))),
    (.25, dict(hip=(-.02, -.19, -.07), rh=(-.27, 1.09, -.08), rc=(4, -16), sp=(-24, 10, 0), nk=(74, -10, 0))),
    (.32, dict(rh=(-.29, 1.09, -.105))),
    (.36, dict(hip=(.01, -.16, .04), rh=(-.60, 1.05, -.30), rg=(.5, .6, .5), rc=(4, -24), sp=(-34, 8, 0), nk=(82, -8, 0), lh=(.11, 1.13, .62), lg=(-.90, .20, .38))),
    (.46, dict(rh=(-.60, .98, -.30), lh=(.13, 1.08, .57), lg=(-.72, .24, .66))),
    (.60, dict(hip=(-.01, -.10, .0), rh=(-.42, .96, -.08), sp=(-14, 4, 0), nk=(54, -2, 0), lh=(.24, 1.04, .42), lg=(-.45, .72, .5))),
    (.92, BI)]), hit=.32)
