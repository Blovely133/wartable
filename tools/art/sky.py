"""A painted evening sky: warm over Sunreach, violet over Duskmere, with a broken moon and layered mountains."""
import paths as _P
import numpy as np, cv2
W, H = 2048, 640; OUT = (_P.WORLD+'/')      # azimuth 0..360 (u=0 looks down +Z), elevation -8..90
C = lambda h: np.array([int(h[i:i+2], 16)/255 for i in (1, 3, 5)], np.float32)
def n3(P, f, seed, oct=5, g=.5):
    r = np.random.default_rng(seed); o = 0; a = 1; t = 0
    for k in range(oct):
        T = r.random((64, 64, 64)).astype(np.float32); q = P*f*2**k+31.7*k; i = np.floor(q).astype(int); d = q-i; d = d*d*(3-2*d); i &= 63; j = (i+1) & 63; x, y, z = d[..., 0], d[..., 1], d[..., 2]; L = lambda a_, b_, t_: a_+(b_-a_)*t_
        v = L(L(L(T[i[..., 0], i[..., 1], i[..., 2]], T[j[..., 0], i[..., 1], i[..., 2]], x), L(T[i[..., 0], j[..., 1], i[..., 2]], T[j[..., 0], j[..., 1], i[..., 2]], x), y), L(L(T[i[..., 0], i[..., 1], j[..., 2]], T[j[..., 0], i[..., 1], j[..., 2]], x), L(T[i[..., 0], j[..., 1], j[..., 2]], T[j[..., 0], j[..., 1], j[..., 2]], x), y), z); o = o+a*v; t += a; a *= g
    return o/t
S = lambda v, a, b: (lambda t: t*t*(3-2*t))(np.clip((v-a)/(b-a), 0, 1))
az = (np.arange(W)+.5)/W*2*np.pi; el = np.radians(90-98*(np.arange(H)+.5)/H); A, E = np.meshgrid(az, el); D = np.stack([np.sin(A)*np.cos(E), np.sin(E), np.cos(A)*np.cos(E)], -1).astype(np.float32); K = np.array([-.60, .62, .50]); K /= np.linalg.norm(K)
s = S((D[..., 0]-D[..., 2])*.7071/np.maximum(np.cos(E), .55), -.72, .72)[..., None]; e = np.clip(np.sin(E), 0, 1); mix = lambda a, b, t: a+(b-a)*t
def grad(*st): x = [p[0] for p in st]; return np.stack([np.interp(e, x, [C(p[1])[k] for p in st]) for k in range(3)], -1)
sun = grad((0, '#f0b679'), (.07, '#e6a878'), (.20, '#a9a29a'), (.42, '#5f86a0'), (1, '#2c4c74')); dusk = grad((0, '#8a4c74'), (.08, '#744678'), (.22, '#4a3a72'), (.48, '#2a2a56'), (1, '#171b3c')); sky = mix(sun, dusk, s)
g = np.clip((D*K).sum(-1), 0, 1); hz = np.exp(-e*5.5); a_ = np.clip((D[..., 0]*K[0]+D[..., 2]*K[2])/np.hypot(K[0], K[2])/np.maximum(np.cos(E), .05), -1, 1)*.5+.5; sky += (C('#ffb060')*(hz*a_**5*.55)[..., None])+C('#ffe2a8')*(g**40*.35)[..., None]
# stars and the broken moon over Duskmere
st = np.random.default_rng(4); star = np.zeros((H, W), np.float32)
for _ in range(1500): x, y = st.integers(0, W), int(H*.86*st.random()**1.3); star[y, x] = st.random()**4
star = cv2.GaussianBlur(star, (0, 0), .7)*2.4; sky += star[..., None]*np.array([.9, .9, 1.])*(.25+.75*s)*S(e, .12, .4)[..., None]
M = np.array([.72, .50, -.60]); M /= np.linalg.norm(M); R = np.cross(M, [0, 1, 0]); R /= np.linalg.norm(R); U_ = np.cross(R, M); mx, my, mz = (D*R).sum(-1), (D*U_).sum(-1), (D*M).sum(-1); q = 1/.085; X, Y = mx*q/np.maximum(mz, .1), my*q/np.maximum(mz, .1); gap = np.abs(X*.8+Y*.6+.10*np.sin(Y*9)+.06*np.sin(X*17)-.12); shift = np.where(X*.8+Y*.6 > .12, .16, 0.); X2, Y2 = X-shift*.8, Y-shift*.6; d = np.hypot(X2, Y2); disc = (1-S(d, .97, 1.0))*(mz > 0)*S(gap, .05, .075); tex = n3(np.stack([X2, Y2, 0*X], -1), 2.6, 9, 4); sh = np.clip(.42+.5*(-X2*.6+Y2*.5), .12, 1.1); moon = (mix(C('#b9a8e8'), C('#efe4ff'), tex[..., None])*sh[..., None]); sky += C('#7a5ac8')*(np.exp(-np.maximum(d-1, 0)*2.2)*.32*(mz > 0))[..., None]
for i in range(16): a = st.normal(-.6, .5); r = st.uniform(.05, .65); cx, cy = .12*.8+.6*np.cos(a+2.2)*0+st.normal(.1, .34), st.normal(.15, .5); k = (np.hypot(X-cx-.05, Y-cy) < st.uniform(.015, .05))*(mz > 0)*(gap < .10); disc = np.maximum(disc, k*.8)
sky = sky*(1-disc[..., None])+moon*disc[..., None]
# clouds: long bands low down, broken puffs higher; bright on the side that faces the sun
P = D/np.maximum(D[..., 1:2]+.22, .12)*np.array([1, .6, 1]); lo = n3(P, .55, 11, 6, .55); hi = n3(P*np.array([1, 1, 1]), 1.3, 15, 5); dens = S(lo*.72+hi*.28, .465, .575)*S(e, .015, .12)*(1-.45*S(e, .55, 1)); P2 = P+K*np.array([1, .3, 1])*.10; lo2 = n3(P2, .55, 11, 6, .55); hi2 = n3(P2, 1.3, 15, 5); lit = np.clip(.5+((lo*.72+hi*.28)-(lo2*.72+hi2*.28))*6.5, 0, 1); cs = mix(C('#8a7f92'), C('#ffd9a0'), lit[..., None])*(.75+.35*a_[..., None]); cd = mix(C('#2c2650'), C('#b06a9c'), lit[..., None]); cl = mix(cs, cd, s); sky = mix(sky, cl, (dens*.80)[..., None])
# mountains, nearest darkest
for L, (h0, amp, f, cs_, cd_, hzf) in enumerate(((.125, .115, 3.2, '#b08f86', '#5e4676', .55), (.085, .10, 5.5, '#83807a', '#44365e', .42), (.045, .075, 9., '#5c6f5c', '#30284a', .30))):
    q = np.stack([np.sin(az), 0*az, np.cos(az)], -1); r = np.abs(n3(q, f*.5, 21+L, 6, .5)-.5)*2; r = 1-r; rid = h0+amp*(r**2.2-.42)*1.7+.02*n3(q, f*4, 41+L, 3); m = (np.sin(E) < rid[None, :]); b = np.clip((rid[None, :]-np.sin(E))/.12, 0, 1); q3 = np.stack([np.sin(A)*8, np.sin(E)*26, np.cos(A)*8], -1); tx = n3(q3, .8, 51+L, 4); base = mix(C(cs_), C(cd_), s)*(.80+.42*tx[..., None]); haze = mix(C('#e2b48a'), C('#74486e'), s); col = mix(base, haze, (hzf*(.35+.65*b))[..., None]); sky = np.where(m[..., None], col, sky)
sky = np.where((E < 0)[..., None], mix(C('#7d8a78'), C('#3a3050'), s), sky); sky = np.clip(sky, 0, 1); cv2.imwrite(OUT+'sky.png', np.uint8(sky[..., ::-1]*255+.5)); cv2.imwrite((_P.SITE+'/assets/fp/sky.webp'), np.uint8(sky[..., ::-1]*255+.5), [cv2.IMWRITE_WEBP_QUALITY, 88])
