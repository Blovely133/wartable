/** The shapes of all solid things that fly, stick or hang on a body: 1 long, looking along +z. tail and nose: where it ends behind and in front. Five rings [z, half its width, half its height]. rough: how uneven, box: four corners, skew: the nose is cut off slantwise, curl: how far the sides bend back, arch: how far the whole thing is bent upwards. A fourth number in a ring: every other of its points is only that far out, which makes three vanes. A hoop is a third of a ring, 1 wide, that lies across z */
export const SHAPES = {
  barb:   { tail: -.50, nose: .50, rough: .02, rings: [[-.44, .026, .026], [-.16, .030, .026], [-.30, .190, .024], [ .08, .062, .036], [ .26, .036, .026]] },
  arrow:  { tail: -.47, nose: .50, rough: 0,   rings: [[-.490, .024, .024, .009], [-.435, .034, .034, .009], [-.20, .009, .009], [.385, .009, .009], [.345, .036, .010]] },
  thorn:  { tail: -.50, nose: .50, rough: .05, arch: .11, rings: [[-.48, .075, .070], [-.26, .060, .056], [ .00, .043, .040], [ .20, .028, .026], [ .36, .015, .014]] },
  spear:  { tail: -.50, nose: .50, rough: .04, rings: [[-.38, .030, .030], [ .02, .060, .056], [ .24, .085, .050], [ .10, .200, .040], [ .32, .090, .040]] },
  drop:   { tail: -.50, nose: .48, rough: .03, rings: [[-.32, .035, .035], [-.08, .100, .100], [ .14, .175, .170], [ .32, .165, .160], [ .44, .090, .090]] },
  rock:   { tail: -.46, nose: .45, rough: .15, rings: [[-.36, .250, .230], [-.16, .420, .370], [ .04, .480, .440], [ .22, .400, .410], [ .37, .210, .230]] },
  shell:  { tail: -.50, nose: .50, rough: .02, rings: [[-.42, .270, .270], [-.22, .450, .450], [ .00, .500, .500], [ .22, .450, .450], [ .42, .270, .270]] },
  rocket: { tail: -.48, nose: .50, rough: 0,   rings: [[-.50, .080, .080], [-.46, .095, .095], [ .18, .095, .095], [ .18, .125, .125], [ .25, .112, .112]] },
  log:    { tail: -.50, nose: .50, rough: .06, rings: [[-.50, .100, .100], [-.46, .125, .115], [ .00, .120, .125], [ .45, .130, .115], [ .50, .100, .100]] },
  plate:  { tail: -.05, nose: .125, rough: .08, curl: .55, rings: [[-.05, .310, .440], [ .02, .340, .470], [ .07, .300, .420], [ .10, .200, .290], [ .12, .080, .110]] },
  slab:   { tail: -.26, nose: .47, rough: .10, box: 1, skew: .30, rings: [[-.25, .390, .150], [ .04, .420, .165], [ .24, .400, .140], [ .38, .330, .125], [ .45, .180, .070]] },
  page:   { tail: -.006, nose: .006, rough: .015, box: 1, curl: .45, rings: [[-.006, .380, .520], [-.003, .380, .520], [.000, .380, .520], [.003, .380, .520], [.006, .380, .520]] },
  hoop:   { hoop: 1.75, thin: .022, high: .055 },
  head:   { tail: -.30, nose: .50, rough: .03, rings: [[-.28, .050, .050], [-.08, .060, .060], [-.50, .330, .330, .050], [-.10, .215, .215, .052], [ .26, .085, .085, .034]] },
  feather: { tail: -.50, nose: .50, rough: .10, arch: .10, rings: [[-.45, .085, .010], [-.30, .160, .017], [-.02, .165, .020], [ .27, .110, .017], [ .43, .036, .014]] },
};
const BOX = [[1, 1], [-1, 1], [-1, 0], [-1, -1], [1, -1], [1, 0]], dice = n => { const s = Math.sin(n * 12.9898) * 43758.5453; return (s - Math.floor(s)) * 2 - 1; };
/** all of them in one geometry: 32 points and 60 triangles each, so the k-th shape is the index from k * 180 on, 180 long. There are no normals: the light takes the slope of the surface in the picture */
export function solids() {
  const position = [], index = []; Object.values(SHAPES).forEach((S, k) => {
    const o = position.length / 3; if (S.hoop) {
      for (let i = 0; i < 8; i++) { const a = (i / 7 - .5) * S.hoop, t = 1 - .7 * Math.abs(i / 7 - .5) * 2; for (const [r, z] of [[1, 1], [-1, 1], [-1, -1], [1, -1]]) { const R = .5 + r * S.thin; position.push(Math.cos(a) * R, Math.sin(a) * R, z * S.high * .5 * t + .012 * dice(i * 3 + k)); } }
      for (let i = 0; i < 7; i++) for (let j = 0; j < 4; j++) { const a = o + i * 4 + j, b = o + i * 4 + (j + 1) % 4; index.push(a, b, a + 4, b, b + 4, a + 4); } index.push(o, o + 2, o + 1, o, o + 3, o + 2, o + 28, o + 29, o + 30, o + 28, o + 30, o + 31); return; }
    const flat = S.nose < .3, put = (x, y, z) => position.push(x, y + (S.arch || 0) * (z + .5) ** 2, z - (S.curl || 0) * x * x + (S.skew || 0) * x * Math.max(0, z + .1)); put(0, 0, S.tail);
    S.rings.forEach(([z, w, h, v], r) => { for (let i = 0; i < 6; i++) { if (v && i & 1) { const a = (i + .5) / 6 * 6.28318; put(Math.cos(a) * v, Math.sin(a) * v, z); continue; } const a = (i + .5) / 6 * 6.28318, [x, y] = S.box ? BOX[i] : [Math.cos(a), Math.sin(a)], q = 1 + S.rough * dice(k * 97 + r * 13 + i * 7) * (S.box ? 1 : 1.6); put(x * w * q, y * h * q, z + (flat ? 0 : S.rough * .25 * dice(k * 31 + r * 5 + i))); } }); put(0, 0, S.nose);
    const at = (r, i) => o + 1 + r * 6 + i % 6, end = o + 31; for (let i = 0; i < 6; i++) { index.push(o, at(0, i + 1), at(0, i)); for (let r = 0; r < 4; r++) index.push(at(r, i), at(r, i + 1), at(r + 1, i), at(r, i + 1), at(r + 1, i + 1), at(r + 1, i)); index.push(at(4, i), at(4, i + 1), end); }
  }); return { position, index };
}
