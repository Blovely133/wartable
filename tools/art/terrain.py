"""The life-size map: heights, surface types and the big colour painting. World is 150 x 150 board units, centred."""
import paths as _P
import sys, numpy as np, cv2, json
sys.path.insert(0, _P.ART); import mapdata as md
OUT = (_P.WORLD+'/'); HALF = 75.; MAP = json.load(open((_P.SITE+'/assets/map.json')))
def fbm(x, z, f, seed, oct=4):
    g = np.random.default_rng(seed); o = 0; a = 1; t = 0
    for k in range(oct): m = g.random((256, 256)).astype(np.float32); u = np.float32((x+200)*f*2**k % 256); v = np.float32((z+200)*f*2**k % 256); m = np.pad(m, 2, mode='wrap'); o = o+a*cv2.remap(m, u+2, v+2, cv2.INTER_CUBIC); t += a; a *= .5
    return np.clip(o/t, 0, 1)
S = lambda v, a, b: (lambda t: t*t*(3-2*t))(np.clip((v-a)/(b-a), 0, 1))
def height(x, z):
    h = md.height(np.clip(x, -58, 58), np.clip(z, -58, 58)); h = np.where(h < 0, h*1.6, h*1.35); ld = md.lane_d(x, z); pd = md.path_d(x, z); bd = md.base_d(x, z); r = np.abs(md.river_s(x, z)); free = S(ld, 3.2, 9)*S(pd, 2.2, 6)*S(bd, 17, 25)*S(r, 6, 11); h = h+free*(fbm(x, z, .09, 3)-.42)*2.1; e = np.maximum(np.abs(x), np.abs(z)); riv = 1-S(r, 5, 9)*1.; out = S(e, 56.5, 67)*(1-riv*.85); return h+out*(4.2+5.*fbm(x, z, .06, 7))+S(e, 66, 75)*3*(1-riv*.7)
def grid(n): a = (np.arange(n)+.5)/n*2*HALF-HALF; return np.meshgrid(a.astype(np.float32), a.astype(np.float32))
def main():
    a = np.arange(151)-75.; X, Z = np.meshgrid(a, a); H = height(X, Z).astype(np.float32); np.save(OUT+'height.npy', H); print('height', H.min(), H.max())
    n = 2048; x, z = grid(n); ld = md.lane_d(x, z); pd = md.path_d(x, z); bd = md.base_d(x, z); sd = (x-z)*.7071; r = np.abs(md.river_s(x, z)); wob = (fbm(x, z, .35, 11)-.5)*2; w2 = (fbm(x, z, 1.1, 12)-.5)*2; e = np.maximum(np.abs(x), np.abs(z)); side = S(sd, -1.5, 1.5)
    dirt = 1-S(ld+wob*1.3+w2*.7, 2.5, 4.1); pth = (1-S(pd+wob*1.1+w2*.7, 1.0, 2.3))*.92; camp = 0*x
    for c in MAP['camps']: camp = np.maximum(camp, 1-S(np.hypot(x-c['x'], z-c['z'])+wob*1.2, 2.6, 5.0))
    pit = 1-S(np.hypot(x+27, z+27)+wob*1.3, 5.5, 8.); dirt = np.maximum.reduce([dirt, pth, camp*.95, pit*.8]); base = 1-S(bd+wob*.5, 16.2, 18.4); mud = (1-S(r+wob*.8, 4.8, 7.0)); lane_in_river = (1-S(ld, 3., 6.))
    pav = base*(1-S(w2*.5+fbm(x, z, .22, 15), .66, .8)*S(bd, 8, 16)*.8); mud = mud*(1-.55*lane_in_river); pav = pav*(1-mud); dirt = dirt*(1-pav)*(1-mud*.9); grs = np.clip(1-pav-dirt-mud, 0, 1); W = np.stack([grs, dirt, pav, mud], -1); W /= W.sum(-1, keepdims=True)
    big = fbm(x, z, .045, 21, 5); mid = fbm(x, z, .19, 22, 4); fin = fbm(x, z, .9, 23, 3); C = lambda h: np.array([int(h[i:i+2], 16)/255 for i in (1, 3, 5)], np.float32); mix = lambda a, b, t: a+(b-a)*t[..., None]
    shade = 0*x
    for t in MAP['trees']: X0 = int((t[0]+75)/150*n); Z0 = int((t[1]+75)/150*n); q = 40; xs = slice(max(0, X0-q), X0+q); zs = slice(max(0, Z0-q), Z0+q); shade[zs, xs] = np.maximum(shade[zs, xs], np.exp(-((x[zs, xs]-t[0])**2+(z[zs, xs]-t[1])**2)/(1.9*t[3])**2))
    sg = mix(mix(np.broadcast_to(C('#5c7a2c'), (n, n, 3)), C('#87a03c'), S(big, .40, .66)), C('#3c5a2a'), S(mid, .52, .74)*.8); sg = mix(sg, C('#2e4524'), shade*.65); sg = mix(sg, C('#a79a48'), S(1-ld/9, 0, 1)*.25+S(fin, .62, .8)*.12)
    dg = mix(mix(np.broadcast_to(C('#4c4760'), (n, n, 3)), C('#625672'), S(big, .42, .64)), C('#3a4456'), S(mid, .5, .72)*.8); dg = mix(dg, C('#27283a'), shade*.6); dg = mix(dg, C('#7a4a5c'), S(fbm(x, z, .13, 27), .56, .74)*.55)
    sd_ = mix(mix(np.broadcast_to(C('#a0764a'), (n, n, 3)), C('#b98c5a'), S(mid, .4, .66)), C('#7c5936'), S(big, .52, .7)*.7+S(1-np.abs(ld-3.2)/1.4, 0, 1)*.35); dd = mix(mix(np.broadcast_to(C('#6a5262'), (n, n, 3)), C('#7f6472'), S(mid, .4, .66)), C('#473a50'), S(big, .52, .7)*.7+S(1-np.abs(ld-3.2)/1.4, 0, 1)*.35)
    sp = mix(mix(np.broadcast_to(C('#bba67c'), (n, n, 3)), C('#d4c294'), S(mid, .42, .66)), C('#8f8a5a'), S(big, .5, .7)*.6); dp = mix(mix(np.broadcast_to(C('#575068'), (n, n, 3)), C('#6c6480'), S(mid, .42, .66)), C('#3c3850'), S(big, .5, .7)*.7); mu = mix(mix(np.broadcast_to(C('#5e6a58'), (n, n, 3)), C('#46585a'), S(mid, .4, .7)), C('#35484c'), S(1-r/5, 0, 1)*.7)
    s = side[..., None]; col = W[..., :1]*(sg*(1-s)+dg*s)+W[..., 1:2]*(sd_*(1-s)+dd*s)+W[..., 2:3]*(sp*(1-s)+dp*s)+W[..., 3:4]*mu; col *= (.90+.20*fin)[..., None]; col = mix(col, C('#26301f')*(1-s)+C('#22222f')*s, S(e, 60, 72)*.55)
    # medallions in the bases: a sun and a broken moon
    for t, (cx, cz) in enumerate(((-47.5, 47.5), (47.5, -47.5))):
        d = np.hypot(x-cx, z-cz); an = np.arctan2(z-cz, x-cx); g = C('#e2b04a') if t == 0 else C('#8a63d8'); ring = lambda q, w: 1-S(np.abs(d-q), w*.5, w); ray = (np.cos(an*12) > .62)*(d > 5.6)*(d < 8.6-1.6*(np.cos(an*12) < .8)); m = np.clip(ring(5.2, .28)+ring(9.4, .22)+ring(10.1, .12)+ray*.8, 0, 1)*(d < 11); wear = S(fbm(x, z, .8, 31+t), .30, .52); col = mix(col, g, m*wear*.72)
    np.save(OUT+'macro.npy', np.clip(col, 0, 1).astype(np.float32)); cv2.imwrite(OUT+'macro.png', np.uint8(np.clip(col, 0, 1)[..., ::-1]*255+.5)); sp_ = cv2.resize(W.astype(np.float32), (1024, 1024), interpolation=cv2.INTER_AREA); cv2.imwrite(OUT+'splat.png', cv2.cvtColor(np.uint8(np.clip(sp_, 0, 1)*255+.5), cv2.COLOR_RGBA2BGRA)); return col, W
if __name__ == '__main__':
    col, W = main(); v = cv2.resize(np.uint8(col[..., ::-1]*255), (800, 800), interpolation=cv2.INTER_AREA); H = np.load(OUT+'height.npy'); h = cv2.applyColorMap(np.uint8(np.clip((cv2.resize(H, (800, 800))+2)/12, 0, 1)*255), cv2.COLORMAP_VIRIDIS); w = cv2.resize(np.uint8(W[..., [3, 1, 0]]*255), (800, 800), interpolation=cv2.INTER_AREA); cv2.imwrite((_P.TMP+'/terr.jpg'), np.hstack([v, h, w]))
