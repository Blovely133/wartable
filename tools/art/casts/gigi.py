"""Gigi corrects the text. The book is in the right hand; the left one points, claps, crosses out. She plays with her whole trunk, like an actress."""
# 0 Foretell: reads it with a finger, close to her face; then turns the open book round and holds it under his nose, the other finger raised like a teacher's: mark my words
cast(0, keyed([(0, SI),
    (.10, dict(hip=(0, -.05, -.03), hr=(-10, 0, 2), sp=(2, 12, 4), nk=(6, 18, 4), rh=(-.10, 1.22, .28), rg=(.05, .90, -.40), rp=(-1, -.3, 0), rc=(2, 14), lh=(.05, 1.46, .34), lg=(-.6, .7, .2), lp=(1, -.5, 0), lc=(4, 14))),
    (.15, dict(hold=True)),
    (.20, dict(hip=(.0, -.08, .10), hr=(-4, 6, 0), sp=(-4, 8, 0), nk=(6, -10, 0), rh=(-.12, 1.22, .76), rg=(.05, .97, .24), rp=(-.9, -.6, 0), rc=(4, 26), lh=(.30, 1.74, .20), lg=(-.2, .2, -1), lp=(1, -.7, .2), lc=(12, 4), lf=(.12, .10, .20))),
    (.52, dict(hold=True)), (.92, SI)]), hit=.20)
# 1 Echoes: presents them, one to the left, one to the right: the whole trunk leans after the arm, one, two; on two they step out
cast(1, keyed([(0, SI),
    (.13, dict(hip=(.09, -.10, 0), hr=(10, 0, -8), sp=(16, 4, -18), nk=(10, -4, 8), rh=(-.16, 1.62, .20), rg=(.55, .80, .1), rp=(-1, .3, 0), rc=(14, 4), lh=(.74, 1.26, .16), lg=(.3, .9, .1), lp=(.6, -.8, -.2), lc=(4, 0))),
    (.18, dict(hold=True)),
    (.30, dict(hip=(-.09, -.10, .02), hr=(-10, 0, 8), sp=(-16, 4, 18), nk=(-10, -4, -8), rh=(-.74, 1.26, .18), rg=(-.55, .80, .1), rp=(-.6, -.8, -.2), rc=(4, 0), lh=(.16, 1.66, .20), lg=(-.6, .7, .1), lp=(1, .3, 0), lc=(14, 4))),
    (.62, dict(hold=True)), (1.0, SI)]), hit=.30)
# 2 Revision: holds the book wide open before her face, claps it shut and is gone; at the new place she looks over its edge
cast(2, keyed([(0, SI),
    (.10, dict(hip=(0, -.04, -.03), hr=(0, -2, 0), sp=(0, 2, 0), nk=(0, 2, 0), rh=(-.36, 1.40, .42), rg=(-.30, .95, 0), rp=(-1, -.5, 0), rc=(4, 10), lh=(.36, 1.42, .42), lg=(.3, .95, 0), lp=(1, -.5, 0), lc=(4, 10))),
    (.14, dict(hold=True)),
    (.20, dict(hip=(0, -.16, 0), hr=(0, 4, 0), sp=(0, 20, 0), nk=(0, 22, 0), rh=(-.05, 1.30, .36), rg=(0, 1, .05), rc=(0, 24), lh=(.05, 1.32, .36), lg=(0, 1, .05), lc=(0, 24))),
    (.30, dict(hip=(0, -.20, 0), hold=True)),
    (.44, dict(hip=(0, -.08, .02), hr=(-14, 0, 0), sp=(-6, 6, 4), nk=(14, -6, 0), rh=(-.16, 1.24, .38), rg=(.1, .95, -.2), rc=(2, 10), lh=(.18, 1.30, .36), lc=(2, 10))),
    (.80, SI)]), hit=.20)
# 3 Not the Ending: the left hand crosses it out, one long stroke at the height of her eyes from far right to far left
cast(3, keyed([(0, SI),
    (.16, dict(hip=(-.04, -.06, -.02), hr=(-30, 0, 2), sp=(-32, 2, 6), nk=(54, -2, 0), rh=(-.40, 1.00, .10), rg=(-.05, 1, .05), lh=(-.34, 1.62, .34), lg=(-.7, .5, .3), lp=(.5, -.6, .7), lc=(8, 34))),
    (.21, dict(hold=True)),
    (.30, dict(hip=(.03, -.06, .06), hr=(6, 2, 0), sp=(8, 2, 0), nk=(-8, -4, 0), lh=(.26, 1.62, .66), lg=(-.5, .8, .2), lp=(.9, -.6, 0), lc=(8, 16))),
    (.38, dict(hip=(.06, -.07, .05), hr=(26, 0, -2), sp=(32, 0, -4), nk=(-50, -4, 0), lh=(.72, 1.56, .02), lg=(.5, .8, -.1), lp=(.6, -.7, -.5), lc=(8, -14))),
    (.74, dict(hold=True)), (1.15, SI)]), hit=.30)
# how she stands: she reads. The open book lies in her right hand, the left one rests on the page; now and then she turns one, and looks up from it
RD = up(SI, hip=(.030, -.020, 0), hr=(-10, 0, 2.5), sp=(8, 5, -3), nk=(4, 13, 2), rh=(-.20, 1.10, .34), rg=(.05, .84, .54), rp=(-.9, -.7, -.2), rc=(0, 8), lh=(.06, 1.16, .40), lg=(-.7, .4, .5), lp=(.9, -.8, .1), lc=(0, 8))
cast('_idle', keyed([(0, RD), (1.9, dict(hip=(.026, -.028, .003), sp=(8, 6, -2.6), nk=(5, 14, 1), rh=(-.20, 1.094, .34), lh=(.055, 1.155, .405))),
    (2.3, dict(nk=(-2, 15, 2), lh=(-.20, 1.24, .42), lg=(-.6, .5, .4), lc=(2, 14))),
    (2.75, dict(nk=(8, 12, 2), lh=(.02, 1.36, .40), lg=(-.3, .9, .2))),
    (3.05, dict(nk=(10, 12, 2), lh=(.12, 1.18, .38), lg=(-.7, .4, .5), lc=(0, 8))),
    (4.0, dict(nk=(14, 0, 1), sp=(8, 4, -3))), (4.8, {})], True), hit=0, loop=True)
# her ordinary strikes. First: she lays a hand on the page, tears it out up to her right shoulder and flings it flat from there, backhand, like something that spins. At .32 it leaves the fingers, the arm runs on out to the left, the book goes back to her hip
cast('_atkA', keyed([(0, SI),
    (.11, dict(hip=(-.02, -.05, -.02), hr=(-26, 2, 2), sp=(-22, 8, 3), nk=(36, 6, 0), rh=(-.28, 1.18, .30), rg=(.08, .88, .46), rp=(-1, -.4, -.3), rc=(2, 6), lh=(-.18, 1.26, .38), lg=(-.7, .3, .5), lp=(.8, -.7, .2), lc=(4, 26))),
    (.22, dict(hip=(-.03, -.08, -.08), hr=(-40, 0, 3), sp=(-36, 2, 5), nk=(66, 0, 0), rh=(-.38, 1.08, .24), rg=(.02, .86, .50), lh=(-.26, 1.52, .16), lg=(-.6, .6, -.5), lp=(.7, .1, .7), lc=(12, 34), rf=(-.18, .10, -.12), lf=(.10, .12, .14))),
    (.32, dict(hip=(.05, -.10, .15), hr=(14, 4, -1), sp=(24, 8, -4), nk=(-26, -8, 0), rh=(-.46, 1.02, .02), rg=(-.02, .92, .38), rc=(0, -12), lh=(.20, 1.36, .70), lg=(.2, .1, 1), lp=(.9, .2, -.2), lc=(6, 18), lf=(.13, .10, .32))),
    (.42, dict(hip=(.06, -.10, .15), hr=(26, 2, -2), sp=(40, 6, -6), nk=(-52, -6, 0), rh=(-.48, 1.00, -.04), lh=(.72, 1.34, .30), lg=(.8, .2, .5), lp=(.8, .1, -.6), lc=(6, -10))),
    (.62, dict(hip=(.03, -.05, .06), hr=(0, 1, 1), sp=(16, 3, -4), nk=(-8, 0, 0), rh=(-.38, 1.06, .16), rg=(.04, .98, .18), rc=(0, 0), lh=(.42, 1.04, .14), lg=(0, .2, 1), lc=(0, 0))),
    (.92, SI)]), hit=.32)
# second: the pen. A finger dips into the open book, goes up behind her left ear and comes down like a whip: a line of ink flies off its tip
cast('_atkB', keyed([(0, SI),
    (.11, dict(hip=(.0, -.05, -.02), hr=(-8, 4, 1), sp=(6, 14, 0), nk=(2, 14, 0), rh=(-.18, 1.06, .36), rg=(.08, .70, .70), rp=(-1, -.5, -.2), rc=(0, 10), lh=(.0, 1.14, .42), lg=(-.4, -.5, .7), lp=(.9, -.4, .2), lc=(0, 14))),
    (.22, dict(hip=(.03, -.03, -.08), hr=(22, -3, -2), sp=(30, -8, -6), nk=(-40, -2, 0), rh=(-.22, 1.14, .38), rg=(.06, .84, .54), lh=(.38, 1.72, -.12), lg=(.1, .8, -.6), lp=(1, .5, -.1), lc=(20, -16), rf=(-.18, .10, -.10), lf=(.11, .10, .0))),
    (.32, dict(hip=(-.01, -.12, .14), hr=(-14, 8, 0), sp=(-16, 16, 3), nk=(24, -12, 0), rh=(-.44, 1.04, .10), rg=(.0, .92, .38), rc=(0, -8), lh=(.12, 1.44, .70), lg=(.0, -.05, 1), lp=(.9, .1, .1), lc=(10, 24), lf=(.13, .10, .32))),
    (.42, dict(hip=(-.02, -.14, .14), hr=(-20, 10, 0), sp=(-26, 22, 4), nk=(36, -16, 0), lh=(-.06, 1.02, .56), lg=(-.3, -.7, .6), lp=(.9, -.1, .2), lc=(0, 28))),
    (.62, dict(hip=(.01, -.06, .06), hr=(-14, 2, 2), sp=(2, 6, -1), nk=(12, -2, 0), rh=(-.38, 1.08, .16), rg=(.04, .98, .18), rc=(0, 0), lh=(.26, .98, .20), lg=(-.2, .1, 1), lc=(0, 6))),
    (.92, SI)]), hit=.32)
