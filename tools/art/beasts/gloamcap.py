# Gloamcap (65), the mushroom giant: what he is beyond his first line in live.py: paint, cracks, light in the gills.
c = T['gloamcap']
near_to = lambda q, at, r: np.linalg.norm((q.at-np.array(at, F))/np.array(r, F), axis=1)
# The old roof is split from its rim inward. Each: at which angle (0 in front, to his left), how deep the open notch and how wide its half at the rim, how far a fine crack runs on from there. In groups, with quiet stretches between
SPLITS = ((.40, .30, .055, .26), (.57, 0, .008, .15), (.17, 0, .006, .10), (-.80, .20, .040, .13), (-.98, 0, .009, .30), (-1.42, 0, .006, .13), (1.50, .28, .052, .20), (1.67, 0, .007, .18), (1.27, 0, .006, .11), (2.62, .20, .042, .42), (2.86, 0, .008, .17), (2.42, 0, .006, .12), (-2.30, .30, .056, .16), (-2.12, 0, .007, .23), (-2.60, 0, .006, .12), (3.62, 0, .008, .22))
def gl_split(p, R):
    """to every split: how far beside its middle each place lies (metres), how wide the open notch is there, how wide the crack"""
    r, a = rim(p), np.arctan2(p[..., 0], p[..., 2]+.02) if p.ndim == 2 else None; bow = lambda r, w: .040*np.sin(r*5+w)+.016*np.sin(r*13+w*2.3)+.007*np.sin(r*33+w*5.1)
    for (a0, deep, half, on), R_ in zip(SPLITS, R): d = abs((a-a0-bow(r, a0*7)+bow(R_, a0*7)+np.pi) % (2*np.pi)-np.pi)*r; yield d, half*np.clip((r-(R_-deep))/deep, 0, 1)**.85*(1+.22*np.sin(r*55+a0*5)+.12*np.sin(r*120+a0*3)) if deep else 0*r, (.0085 if deep else half)*np.clip((r-(R_-deep-on))/on, 0, 1)**.55*(.72+.28*np.sin(r*41+a0*9)), r > R_-deep-on
def gl_rims(p):
    """how far out the roof reaches beside every split"""
    r, a = rim(p), np.arctan2(p[:, 0], p[:, 2]+.02); o = []
    for a0, *_ in SPLITS: d = abs((a-a0+np.pi) % (2*np.pi)-np.pi); m = (d > .06) & (d < .15); o.append(r[m].max() if m.any() else 1.3)
    return o
def gl_shape(s):
    """the scabs go, and the rim gets its notches"""
    gc_shape(s); m = s.P[:, 1] > under(s.P)-.16; R = gl_rims(s.P[m & (s.P[:, 1] > 1.95)]); G, p = s.box((-1.6, 1.75, -1.6), (1.6, 3.4, 1.6)); q = p.reshape(-1, 3); far = np.nonzero((rim(q) > .85) & (q[:, 1] > under(q)-.35))[0]; k = np.ones(len(q), F); q = q[far]; v = np.ones(len(q), F)
    for d, half, _, _ in gl_split(q, R): v = np.minimum(v, np.where(half > 0, np.clip((d-half)/s.cell+.5, 0, 1), 1))
    k[far] = v; G *= k.reshape(G.shape)
def gl_matter(p, n):
    r = rim(p); cap = p[:, 1] > under(p)-.10; notch = np.zeros(len(p), F); far = np.nonzero(cap & (r > .85))[0]
    for d, half, _, _ in gl_split(p[far], gl_rims(p[cap])): notch[far] = np.maximum(notch[far], (half > 0)*step(d-half, .06, .02))
    back = step(-n[:, 2], .1, .5)*step(p[:, 1], .95, 1.1)*step(p[:, 1], 1.75, 1.6)*(abs(p[:, 0]) < .8); thigh = step(p[:, 1], .28, .36)*step(p[:, 1], .80, .70); return np.where(cap & (r > .5), np.where(n[:, 1] > 0, .66, .40)+.45*notch, (1+.7*gc_band(p))*(1-.24*back)*(1-.20*thigh))
def gloam(q):
    """an old thing out of the dark of the wood: a hood of wet bark, out of which a pale snout looks; a belly the colour of an old root, dark legs, black roots tied round it; a dull, wrinkled roof with splits in its rim"""
    tone = lambda v: (v+16)/116          # brightness as the eye counts it (0 black, 100 white) into the L of OKLab
    x, y, z = q.at.T; g = q.part; own = np.zeros(len(g), F); roof = g == 1; r = rim(q.at)
    bend = q.crease(); line = np.clip(-q.soft(bend, .7)/75, 0, 1); edge = np.clip(q.soft(bend, 1.2)/70, 0, 1)*(1-line); dirt = q.soft(line, 5); open_ = q.soft(q.fine, 1.2); belt = gc_belt(q)
    # what is light and what is dark: the snout before everything, then belly and hands, then arms and back; legs dark, hood darkest
    front = step(q.N[:, 2], -.30, .55); hand = q.who('hand_l', 'hand_r'); L = np.full(len(g), tone(25.5), F); to = lambda L, v, k: L+(tone(v)-L)*k
    L = to(L, 36, step(near_to(q, (0, 1.32, .42), (.66, .50, .50)), 1.25, .40)*front); L = to(L, 28, step(abs(x), .70, .95)*step(y, 1.2, 1.35)); L = to(L, 31, hand*step(np.hypot(x, z), 1.18, 1.32)); L = to(L, 39, hand*step(np.hypot(x, z), 1.30, 1.50))
    L = to(L, 18, step(y+.03*clouds(q.at, .2, 31), .92, .64)); L = to(L, 32, q.who('foot_l', 'foot_r')*step(z, .18, .42)*step(y, .32, .14))
    deep = q.soft(np.clip(1-q.fine, 0, 1), 1.5)-.12+.5*q.soft(line, 1.5); rag = y+.07*clouds(q.at, .17, 21)+.045*clouds(q.at, .055, 22)+.16*np.clip(deep, -.2, .6); hood = np.maximum(step(rag, 1.63, 1.75), step(near_to(q, (0, 2.02, .30), (.46, .42, .60)), 1.14, .96)*step(y, 1.55, 1.75))*(1-step(abs(x), .62, .86)); L = to(L, 14.5, hood)
    L = to(L, 34, step(near_to(q, (0, 2.03, .50), (.44, .34, .36)), 1.20, .74)*step(q.N[:, 2], -.35, .35)*.9); L = to(L, 25, step(near_to(q, (0, 2.31, .50), (.42, .10, .22)), 1.3, .7)*hood*.8); L = to(L, 45, step(near_to(q, (0, 2.0, .66), (.31, .25, .28)), 1.28, .66)*step(q.N[:, 2], -.35, .25))
    # what the sculptor painted himself over a hand's breadth, a part of it; soft unrest of the skin; what stands out of it keeps the light it has in the sculpt
    Rs = q.soft(q.A[:, 0], .035/q.dot); L += np.clip(.40*(Rs-np.median(Rs[g == 0])), -.045, .045); L *= 1+.045*clouds(q.at, .30, 5)+.030*clouds(q.at, .11, 6)
    fine_ = q.A[:, 0]-q.soft(q.A[:, 0], .016/q.dot); knob = step(q.rise, .010, .022)*(g == 0)*(1-belt); L += np.minimum(fine_, 0)*.70+np.maximum(fine_, 0)*.34+knob*np.clip(q.A[:, 0]-Rs, -.10, .14)*.8
    warm, cold = lab(hexa('#7a6b59')), lab(hexa('#494642')); t = np.clip((L-.25)/.22, 0, 1)[:, None]; A = np.zeros((len(g), 3), F); A[:, 0] = L; A[:, 1:] = cold[1:]*(1-t)+warm[1:]*t; A[:, 1:] += np.clip(q.A[:, 1:]-np.median(q.A[g == 0, 1:], 0), -.012, .012)*.22; A[:, 1] += .0016*clouds(q.at, .22, 9)
    # roots: colder and nearly black, worn pale on their backs
    b = lab(hexa('#2a2522')); W = np.repeat(b[None], len(g), 0); W[:, 0] += .085*step(open_, .55, 1.)-.03+.9*np.minimum(fine_, 0)+.35*np.maximum(fine_, 0); A = mix(A, W.astype(F), belt*.96)
    # the roof: one dull colour, dry, here and there finely fibred from the middle outward; crusts hardly lighter than it, with a dark seam; its splits show a paler flesh at their lips
    crust = step(np.minimum(q.rise, 2.2*(q.rise-q.soft(q.rise, 16))), .006, .012)*roof; seam = np.clip(q.soft(crust, 2.5)*2.2, 0, 1)*(1-crust); an = np.arctan2(x, z+.02); fib = clouds(np.c_[np.cos(an)*1.5, r*.13, np.sin(an)*1.5].astype(F), .042, 11, 40)*step(r, .12, .40)*step(clouds(q.at, .42, 33), -.35, .55)
    D = np.repeat(lab(hexa('#40302d'))[None], len(g), 0); D[:, 1:] *= .92; D[:, 0] *= 1+.06*clouds(q.at, .45, 5)+.055*clouds(q.at, .10, 7)+.045*fib; D[:, 0] *= 1-.16*step(r, 1.10, 1.32)-.14*step(r, .42, .10); D[:, 0] += np.clip(q.A[:, 0]-q.soft(q.A[:, 0], .03/q.dot), -.12, .03)*.9; D = mix(D, D*0+lab(hexa('#56473f')), crust*.55); D[:, 0] *= 1-.22*seam
    cut, lip, m = np.zeros(len(g), F), np.zeros(len(g), F), np.nonzero((q.who('cap') > .5) & (r > .4) & (g == 1))[0]
    for d, half, crack, there in gl_split(q.at[m], gl_rims(q.at[q.who('cap') > .5])): cut[m] = np.maximum(cut[m], there*step(d-half, crack*1.3+.0015, crack*.5)*(half < .004)); lip[m] = np.maximum(lip[m], there*np.maximum(step(d-half, .022, .006)*(half > .004), .6*step(d, crack+.014, crack+.003)))
    cut *= 1-crust; lip = lip*(1-cut)*(1-crust); D = mix(D, D*0+lab(hexa('#6b5a4b')), lip*.45); D[:, 0] *= 1-.60*cut; A = np.where(roof[:, None], D, A)
    j = gc_lines(q); G = np.repeat(lab(hexa('#33271f'))[None], len(g), 0); G[:, 0] *= .70+.60*j; A = np.where((g == 2)[:, None], G, A); ray = j*step(r, 1.03, .86)*step(r, .47, .62)*(.55+.45*step(r, 1.0, .6)); own = np.maximum(own, .176*step(ray, .10, .42)*(g == 2))
    q.lift = (-.010*q.soft(cut, .8)+.003*q.soft(lip, 1.5)+.0010*fib*(1-cut))*roof+.006*q.soft(j, .8)*(g == 2)
    q.rough = np.where(g == 2, .03, np.where(roof, .085, .085*(1-.5*belt)))*(1-line)
    # cracks and folds dark, dirt about them, edges worn
    k = np.where(g == 2, .25, 1.); A[:, 0] *= 1-k*.46*line; A[:, 0] *= 1-k*.24*np.clip(dirt*1.6, 0, 1); A[:, 0] += k*.030*edge*(A[:, 0]/.35); A[:, 1:] *= (1+.20*line)[:, None]
    nail = (q.who('foot_l', 'foot_r')*step(z, .34, .42)*step(y, .03, .06)*step(y, .16, .10)+hand*step(np.hypot(x, z), 1.44, 1.54)); A[:, 0] += .04*nail
    nose = step(near_to(q, (0, 2.10, .80), (.13, .09, .12)), 1.2, .7); shine = np.where(g == 0, .035+.035*hood*(1-line)+.03*belt+.09*nose*(1-line), .02).astype(F)
    for e in EYES:          # a narrow eye under a heavy lid that falls towards the nose; it glows from below, deep in its hole
        u, v, w = ((q.at-e)/[.036*np.sign(e[0]), .016, .05]/(1+.45*q.afar[:, None])).T; lid = v+.30-.42*u; d = np.sqrt(u*u+v*v+w*w); m = step(d, 1.22, .60)*step(lid, .72, .18)*(g == 0); own = np.maximum(own, m*.80); f = np.repeat(lab(hexa('#a39c86'))[None], len(m), 0); f[:, 0] *= .50+.50*step(v, .35, -.55)*step(abs(u), 1.1, .2); A = mix(A, f, m); s = step(d, 2.7, 1.0)*(1-m)*(g == 0); A[:, 0] *= 1-.50*s
    return A.astype(F), shine, own.astype(F)
c.update(paint=gloam, shape=gl_shape, matter=gl_matter, big=[((0, 2.08, .42), .50, 1.45), ((1.40, 1.60, .16), .32, 1.9), ((.54, .08, .20), .30, 1.65), ((.31, 1.74, .42), .15, 1.7)], relief=.35, hollow=1.6, grain=.002, clean=.3, range=(.15, .74), even=.8, quiet=[(.224, .5), (.08, .4)])
