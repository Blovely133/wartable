"""Assembly in Blender: modifiers, unwrap, bakes. Then the painting itself, done on the baked maps in numpy."""
import paths as _P
import bpy, numpy as np, os, cv2, math, time
from forge import *
import numba as nb
TMP = _P.TMP; os.makedirs(TMP, exist_ok=True)

@nb.njit(parallel=True, fastmath=True, cache=True)
def _noise(P, f, seed):
    n = P.shape[0]; out = np.empty(n, np.float32)
    def h(x, y, z):
        k = (x*374761393+y*668265263+z*1274126177+seed*974711) & 0xffffffff; k = ((k ^ (k >> 13))*1103515245) & 0xffffffff; return ((k ^ (k >> 16)) & 0xffff)/65535.
    for i in nb.prange(n):
        x, y, z = P[i, 0]*f+100, P[i, 1]*f+100, P[i, 2]*f+100; a, b, c = int(x), int(y), int(z); u, v, w = x-a, y-b, z-c; u = u*u*(3-2*u); v = v*v*(3-2*v); w = w*w*(3-2*w)
        out[i] = ((h(a, b, c)*(1-u)+h(a+1, b, c)*u)*(1-v)+(h(a, b+1, c)*(1-u)+h(a+1, b+1, c)*u)*v)*(1-w)+((h(a, b, c+1)*(1-u)+h(a+1, b, c+1)*u)*(1-v)+(h(a, b+1, c+1)*(1-u)+h(a+1, b+1, c+1)*u)*v)*w
    return out
def noise(P, f, seed=0, oct=3):
    P = np.ascontiguousarray(P, np.float32); o = np.zeros(len(P), np.float32); a = 1; t = 0
    for k in range(oct): o += a*_noise(P, f*2**k, seed+k); t += a; a *= .5
    return o/t

# how each made-up material is painted: base colour, how wet it looks, edge wear, glow
PS = [1.]; EDGE_R = [.012]        # pattern scale and edge-wear width, larger for buildings
MATS = {}
def mat(name, col, kind, spec=.1, edge=.2, glow=0., **kw):
    MATS_add(name, col, kind, spec, edge, glow, **{k: v for k, v in kw.items() if k not in ('brick', 'wall')}); MATS[name].update({k: v for k, v in kw.items() if k in ('brick', 'wall')}); return name
def MATS_add(name, col, kind, spec=.1, edge=.2, glow=0., tip=None, dark=None, soft=None, band=None, run=(.45, .98)): MATS[name] = dict(soft=.5 if kind == 'hair' and soft is None else soft or 0., band=band, run=run, col=hexlin(col), kind=kind, spec=spec, edge=edge, glow=glow, tip=None if tip is None else hexlin(tip), dark=None if dark is None else hexlin(dark), id=len(MATS)); return name
TEX = {}     # painted source textures, each with a recolouring function
def tex(name, path, fn, orm=None, edge=.1, soft=0.): TEX[name] = dict(path=path, fn=fn, orm=orm, edge=edge, soft=soft, id=len(TEX)); return name

def to_bpy(p, name):
    me = bpy.data.meshes.new(name); me.from_pydata(p.V.tolist(), [], p.F); me.update(); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); L = me.uv_layers.new(name='src'); A4 = np.array([c for u in p.uv for c in u], np.float32); L.data.foreach_set('uv', A4[:, :2].ravel()); L2 = me.uv_layers.new(name='bake'); auto = np.array([u[0][2] != u[0][2] or bool(p.bev or p.sub) for u in p.uv]); L2.data.foreach_set('uv', np.nan_to_num(A4[:, 2:]).ravel()); z = me.attributes.new('auto', 'BOOLEAN', 'FACE'); z.data.foreach_set('value', auto)
    G_ = {}
    for i, w in enumerate(p.W):
        for b, x in w.items(): G_.setdefault(b, []).append((i, x))
    for b, l in G_.items():
        g = ob.vertex_groups.new(name=b)
        for i, x in l: g.add([i], float(x), 'REPLACE')
    me.polygons.foreach_set('use_smooth', [not p.flat]*len(me.polygons)); bpy.context.view_layer.objects.active = ob
    if p.sub: m = ob.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = p.sub
    if p.bev: m = ob.modifiers.new('b', 'BEVEL'); m.width = p.bev; m.segments = 1; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(28); m.use_clamp_overlap = True
    if p.sub or p.bev:
        dg = bpy.context.evaluated_depsgraph_get(); me2 = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); ob.modifiers.clear(); ob.data = me2; me = me2
    a = me.attributes.new('mid', 'FLOAT', 'FACE'); a.data.foreach_set('value', np.full(len(me.polygons), float(MATS[p.mat]['id'] if p.mat in MATS else 200+TEX[p.mat]['id']), np.float32)); sw = me.attributes.new('swing', 'FLOAT', 'FACE'); arm = np.array([sum(sum(x for b_, x in p.W[i].items() if b_.startswith(('upperarm', 'lowerarm', 'hand', 'weapon'))) for i in f)/len(f) > .5 for f in p.F]) if not (p.sub or p.bev) else np.array([sum(sum(x for b_, x in p.W[p.F[0][0]].items() if b_.startswith(('upperarm', 'lowerarm', 'hand', 'weapon'))) for _ in (0,)) > .5]*len(me.polygons)); sw.data.foreach_set('value', np.full(len(me.polygons), 1., np.float32) if getattr(p, 'swing', 0) else np.where(arm, 2., 0.).astype(np.float32)); c = me.attributes.new('dens', 'FLOAT', 'FACE'); c.data.foreach_set('value', np.full(len(me.polygons), getattr(p, 'dens', 1.), np.float32)); return ob
def node_mat(name, img=None, orm=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; out = N('ShaderNodeOutputMaterial'); em = N('ShaderNodeEmission'); em.name = 'em'; t.links.new(em.outputs[0], out.inputs[0]); uv = N('ShaderNodeUVMap'); uv.uv_map = 'src'; src = {}
    if img: im = N('ShaderNodeTexImage'); im.image = img; t.links.new(uv.outputs[0], im.inputs[0]); src['color'] = im.outputs[0]
    else: v = N('ShaderNodeRGB'); v.outputs[0].default_value = (.5, .5, .5, 1); src['color'] = v.outputs[0]
    if orm: i2 = N('ShaderNodeTexImage'); i2.image = orm; t.links.new(uv.outputs[0], i2.inputs[0]); src['orm'] = i2.outputs[0]
    else: v2 = N('ShaderNodeRGB'); v2.outputs[0].default_value = (1, .6, 0, 1); src['orm'] = v2.outputs[0]
    geo = N('ShaderNodeNewGeometry'); src['pos'] = geo.outputs['Position']; src['nrm'] = geo.outputs['Normal']; src['uv'] = uv.outputs[0]; at = N('ShaderNodeAttribute'); at.attribute_name = 'mid'; src['mid'] = at.outputs['Fac']; bv = N('ShaderNodeBevel'); bv.samples = 6; bv.inputs[0].default_value = EDGE_R[0]; d = N('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; t.links.new(bv.outputs[0], d.inputs[0]); t.links.new(geo.outputs['True Normal'], d.inputs[1]); src['edge'] = d.outputs['Value']; m['ok'] = 1
    df = N('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value = (.8, .8, .8, 1); df.name = 'df'; tg = N('ShaderNodeTexImage'); tg.name = 'target'; u2 = N('ShaderNodeUVMap'); u2.uv_map = 'bake'; t.links.new(u2.outputs[0], tg.inputs[0]); t.nodes.active = tg; return m, src, out
def assemble(parts, size=2048, log=''):
    """returns dict of maps (float arrays, bottom-up rows flipped to top-down) and the final corner data"""
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.render.threads_mode = 'AUTO'; mats = {}; obs = []; imgs = {}
    for i, p in enumerate(parts):
        ob = to_bpy(p, f'p{i}'); k = p.mat if p.mat in TEX else 'flat'
        if k not in mats:
            im = om = None
            if k in TEX:
                im = bpy.data.images.load(TEX[k]['path'], check_existing=True); im.colorspace_settings.name = 'Non-Color'
                if TEX[k]['orm']: om = bpy.data.images.load(TEX[k]['orm'], check_existing=True); om.colorspace_settings.name = 'Non-Color'
            mats[k] = node_mat(k, im, om)
        ob.data.materials.clear(); ob.data.materials.append(mats[k][0]); ob['tex'] = int(k in TEX); obs.append(ob)
    for o in obs: o.data.uv_layers.active = o.data.uv_layers['bake']
    def edit(objs, fn):
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs: o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); fn(); bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); ob = bpy.context.view_layer.objects.active; me = ob.data; me.uv_layers.active = me.uv_layers['bake']
    au = np.empty(len(me.polygons), bool); me.attributes['auto'].data.foreach_get('value', au); S.tool_settings.use_uv_select_sync = True
    if au.any(): bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT'); me.polygons.foreach_set('select', au); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    edit([ob], lambda: bpy.ops.uv.average_islands_scale())
    nl = len(me.loops); U = np.empty(nl*2, np.float32); me.uv_layers['bake'].data.foreach_get('uv', U); U = U.reshape(-1, 2); dens = np.empty(len(me.polygons), np.float32); me.attributes['dens'].data.foreach_get('value', dens); ls = np.empty(len(me.polygons), np.int32); lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_start', ls); me.polygons.foreach_get('loop_total', lt); U *= np.repeat(dens, lt)[:, None][np.argsort(np.concatenate([np.arange(a, a+b) for a, b in zip(ls, lt)]))]; me.uv_layers['bake'].data.foreach_set('uv', U.ravel())
    edit([ob], lambda: bpy.ops.uv.pack_islands(udim_source='CLOSEST_UDIM', rotate=True, scale=True, margin_method='FRACTION', margin=.0022, shape_method='CONCAVE', merge_overlap=False))
    me = ob.data; me.calc_loop_triangles(); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(48)) if hasattr(bpy.ops.object, 'shade_smooth_by_angle') else None; print(log, 'unwrapped', len(me.loop_triangles), 'tris', round(time.time()-t0, 1), 's')
    B = S.render.bake; B.margin = 10; B.margin_type = 'EXTEND'; out = {}
    def bake(kind, spp, sz):
        im = bpy.data.images.new('b_'+kind, sz, sz, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; S.cycles.samples = spp
        for m, src, o in mats.values():
            t = m.node_tree; t.nodes['target'].image = im; t.nodes.active = t.nodes['target']; t.nodes['target'].select = True
            if kind == 'sky': t.links.new(t.nodes['df'].outputs[0], o.inputs[0])
            else: t.links.new(t.nodes['em'].outputs[0], o.inputs[0]); t.links.new(src[kind], t.nodes['em'].inputs[0])
        bpy.context.view_layer.objects.active = ob; ob.select_set(True)
        if kind == 'sky':
            S.cycles.max_bounces = 1; S.cycles.diffuse_bounces = 1; g = np.empty(len(ob.data.polygons), np.float32); ob.data.attributes['swing'].data.foreach_get('value', g)
            def part(sel):
                me2 = ob.data.copy(); o2 = bpy.data.objects.new('t', me2); S.collection.objects.link(o2); import bmesh; bm = bmesh.new(); bm.from_mesh(me2); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(~sel)[0]], context='FACES'); bm.to_mesh(me2); bm.free(); return o2
            sets = [(g != 1, None)]+([(g == 1, g == 0)] if (g == 1).any() else []); ob.hide_render = True; first = True
            for sel, occ in sets:
                o2 = part(sel); o3 = part(occ) if occ is not None else None; bpy.ops.object.select_all(action='DESELECT'); o2.select_set(True); bpy.context.view_layer.objects.active = o2; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=5, margin_type='EXTEND', use_clear=first); first = False; bpy.data.objects.remove(o2)
                if o3: bpy.data.objects.remove(o3)
            ob.hide_render = False
        else: bpy.ops.object.bake(type='EMIT', margin=10, margin_type='EXTEND')
        a = np.empty(sz*sz*4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(sz, sz, 4)[::-1, :, :3].copy()
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; t = w.node_tree; tc = t.nodes.new('ShaderNodeTexCoord'); sx = t.nodes.new('ShaderNodeSeparateXYZ'); rp = t.nodes.new('ShaderNodeValToRGB'); mp = t.nodes.new('ShaderNodeMath'); mp.operation = 'MULTIPLY_ADD'; mp.inputs[1].default_value = .5; mp.inputs[2].default_value = .5; t.links.new(tc.outputs['Generated'], sx.inputs[0]); t.links.new(sx.outputs['Y'], mp.inputs[0]); t.links.new(mp.outputs[0], rp.inputs[0]); t.links.new(rp.outputs[0], t.nodes['Background'].inputs[0]); e = rp.color_ramp.elements; e[0].position = .15; e[0].color = (.30, .30, .30, 1); e[1].position = .9; e[1].color = (1.25, 1.25, 1.25, 1); k = rp.color_ramp.elements.new(.5); k.color = (.72, .72, .72, 1)
    for k, n in (('color', 4), ('orm', 2), ('pos', 1), ('nrm', 1), ('uv', 1), ('mid', 1), ('edge', 6)): out['suv' if k == 'uv' else k] = bake(k, n, size)
    out['sky'] = cv2.resize(cv2.bilateralFilter(bake('sky', 28, size//2)[..., 0], 7, .16, 2.5), (size, size), interpolation=cv2.INTER_CUBIC); out['mid'] = np.round(out['mid'][..., 0]).astype(int); out['edge'] = np.clip(1-out['edge'][..., 0], 0, 1); print(log, 'baked', round(time.time()-t0, 1), 's')
    # final corners
    me.calc_loop_triangles(); nt = len(me.loop_triangles); tl = np.empty(nt*3, np.int32); me.loop_triangles.foreach_get('loops', tl); tv = np.empty(nt*3, np.int32); me.loop_triangles.foreach_get('vertices', tv); V = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); U = np.empty(len(me.loops)*2, np.float32); me.uv_layers['bake'].data.foreach_get('uv', U); U = U.reshape(-1, 2); cn = np.empty(len(me.loops)*3, np.float32); me.corner_normals.foreach_get('vector', cn); cn = cn.reshape(-1, 3); gn = [g.name for g in ob.vertex_groups]; W = [{gn[g.group]: g.weight for g in v.groups if g.weight > .003} for v in me.vertices]
    out.update(V=V, tv=tv, uv=U[tl]*[1, -1]+[0, 1], n=cn[tl], W=W); return out

def rgb2hsv(c): return cv2.cvtColor(np.float32(c)[None], cv2.COLOR_RGB2HSV)[0]
def hsv2rgb(c): return cv2.cvtColor(np.float32(c)[None], cv2.COLOR_HSV2RGB)[0]
def lum(c): return c@np.float32([.3, .59, .11])
def ramp(l, *cs):
    """maps brightness to colours: ramp(l, (0, dark), (1, light))"""
    x = [c[0] for c in cs]; return np.stack([np.interp(l, x, [hexlin(c[1])[k] for c in cs]) for k in range(3)], 1).astype(np.float32)
def paint(M, spec_src=None):
    """turns the maps into the finished colour texture: RGB = painted colour, A = 0..0.5 shine, 0.5..1 glow"""
    h, w = M['mid'].shape; ok = np.abs(M['pos']).sum(2) > 0; P = M['pos'][ok]; col = M['color'][ok].astype(np.float32); N = M['nrm'][ok]; uv = M['suv'][ok]; mid = M['mid'][ok]; edge = M['edge'][ok]; sky = np.clip(M['sky'][ok], 0, 1.4)/1.0; spec = np.zeros(len(P), np.float32); glow = np.zeros(len(P), np.float32); ew = np.full(len(P), .1, np.float32); soft = np.zeros(len(P), np.float32)
    P0 = P; P = P*np.float32(PS[0])
    n1 = noise(P, 9, 1); n2 = noise(P, 42, 5); n3 = noise(P*np.float32([1, .28, 1]), 90, 9, 2)
    for name, m in MATS.items():
        k = mid == m['id']
        if not k.any(): continue
        c = np.repeat(m['col'][None].astype(np.float32), k.sum(), 0); p = P[k]; u = uv[k]; a, b, d = n1[k], n2[k], n3[k]; kd = m['kind']; v = u[:, 1]; s = m['spec']
        if m['tip'] is not None and kd != 'hide': t = smooth(v+(b-.5)*.18, *m['run'])[:, None].astype(np.float32); c = c*(1-t)+m['tip'].astype(np.float32)*t
        if kd == 'hair': st = _noise(np.ascontiguousarray(np.stack([u[:, 0]*46, v*2.2, np.zeros(len(u))], 1), np.float32), 1., 3); st2 = _noise(np.ascontiguousarray(np.stack([u[:, 0]*14, v*1.1, np.zeros(len(u))], 1), np.float32), 1., 7); c *= (.74+.26*st+.28*st2)[:, None]; spec[k] = s*(.4+.9*st2)
        elif kd == 'metal': band = .5+.5*np.sin((N[k][:, 1]*2.6+N[k][:, 0]*1.3+a*1.6)*2.4); c *= (.62+.42*band+.26*(b-.5)+.16*(d-.5))[:, None]; spec[k] = s*(.65+.7*d)
        elif kd == 'stone': c *= (.72+.5*(a-.5)+.62*(b-.5)+.28)[:, None]; crack = np.abs(noise(p, 13, 21, 2)-.5); c *= (1-.45*smooth(-crack, -.022, -.004))[:, None]; spec[k] = s
        elif kd == 'brick':      # courses laid round the vertical axis (or flat walls by facing)
            q = P0[k]; nn = N[k]; bh, bw = m.get('brick', (.19, .40)); r_ = np.hypot(q[:, 0], q[:, 2]); flat_ = m.get('wall'); al = np.where(np.abs(nn[:, 0]) > np.abs(nn[:, 2]), q[:, 2], q[:, 0]) if flat_ else np.arctan2(q[:, 0], q[:, 2])*np.round(r_/.12)*.12; row = np.floor(q[:, 1]/bh); fx = al/bw+.5*(row % 2)+.13*np.sin(row*7.1); cx = np.floor(fx); hx = np.modf(np.abs(np.sin(row*12.9898+cx*78.233)*43758.5453))[0]; ex = np.minimum(fx-cx, 1-(fx-cx))*bw; ey = np.minimum(q[:, 1]/bh-row, 1-(q[:, 1]/bh-row))*bh; e_ = np.minimum(ex, ey)+(b-.5)*.012; j_ = smooth(e_, .004, .020); top = np.abs(nn[:, 1]) > .75; j_ = np.where(top, 1., j_); tone_ = np.where(top, 1., .80+.34*hx); c *= (tone_*(.70+.40*(a-.5)+.42*(b-.5)+.22)*(.42+.58*j_)+.10*smooth(ey-ex*0, .0, .03)*(j_ > .9))[:, None]; spec[k] = s
        elif kd == 'wood': g = noise(p*np.float32([1, 1, 1]), 26, 4, 2); st = _noise(np.ascontiguousarray(np.stack([u[:, 0]*30, v*5, np.zeros(len(u))], 1), np.float32), 1., 13); c *= (.62+.42*st+.3*g)[:, None]; spec[k] = s
        elif kd == 'cloth': fold = noise(p*np.float32([1.6, .35, 1.6]), 16, 31, 2); c *= (.72+.34*fold+.18*b+.06*d)[:, None]; spec[k] = s*(.3+fold)
        elif kd == 'leather': c *= (.68+.35*a+.3*b)[:, None]; spec[k] = s*(.4+.9*b)
        elif kd == 'gem': f = np.clip(.45+.65*np.abs(N[k]@np.float32([.5, .6, .62]))+.3*(a-.5), 0, 1.4); c = c*f[:, None]+np.float32([.5, .5, .5])*smooth(f, .95, 1.25)[:, None]; spec[k] = s
        elif kd == 'skin': c *= (.93+.12*a)[:, None]; spec[k] = s
        elif kd == 'fur': st = noise(p*np.float32([1, .55, .16]), 95, 41, 2); c *= (.52+.66*st+.34*a)[:, None]; spec[k] = s*st
        elif kd == 'hide': sp_ = noise(p, 24, 51, 2); w_ = smooth(noise(p, 58, 57, 1), .62, .74); c *= (.66+.42*sp_+.22*b)[:, None]; c = c*(1-.35*w_[:, None])+m['tip'].astype(np.float32)*.35*w_[:, None] if m['tip'] is not None else c*(1-.25*w_)[:, None]; spec[k] = s*(.5+.8*b)
        elif kd == 'moss': g_ = noise(p, 70, 61, 2); c *= (.50+.75*g_+.25*b)[:, None]; spec[k] = .02
        elif kd == 'glow': c *= (.85+.3*a)[:, None]
        if m['dark'] is not None: t = smooth(a, .45, .75)[:, None].astype(np.float32)*.6; c = c*(1-t)+m['dark'].astype(np.float32)*t
        if m['band']:       # stripes of trim across a cloth: (from, to, colour)
            for lo, hi, cc in m['band']: t = ((v > lo) & (v < hi))[:, None].astype(np.float32); c = c*(1-t)+hexlin(cc).astype(np.float32)*(.78+.4*b[:, None])*t
        col[k] = c; ew[k] = m['edge']; glow[k] = m['glow']; soft[k] = m['soft']
        if not m['spec'] and kd != 'glow': spec[k] = .02
    M['ok'], M['P'], M['N'], M['cavity'] = ok, P, N, n2
    for name, t in TEX.items():
        k = mid == 200+t['id']
        if not k.any(): continue
        o = M['orm'][ok][k]; col[k], sp, gl = t['fn'](col[k].copy(), P[k], N[k], o); col[k] *= (.35+.65*o[:, :1]); spec[k] = sp; glow[k] = gl; ew[k] = t['edge']; soft[k] = t['soft']
    # light painted in: cool, dark creases, bright upper faces, pale worn edges
    L = np.clip(sky, 0, 1.25); L = L+(np.clip(L*.55+.5, 0, 1.15)-L)*soft; s_ = (.30+.78*L**1.15)[:, None].astype(np.float32); tint = np.float32([.86, .84, 1.08])*(1-L[:, None].clip(0, 1))+np.float32([1.04, 1.0, .95])*L[:, None].clip(0, 1); lit = col*s_*tint*(.94+.12*n2[:, None]); e = np.clip(edge*7, 0, 1)[:, None]*ew[:, None]; lit = lit+(np.clip(col*1.5+.16, 0, 1.2)-lit)*e
    g = glow[:, None]; lit = lit*(1-g)+np.clip(col*1.25, 0, 1)*g; out = np.zeros((h, w, 4), np.float32); out[ok, :3] = np.clip(lit, 0, 1); al = np.where(glow > .02, .5+.5*glow, np.clip(spec, 0, 1)*.48); out[ok, 3] = al; return fill(out, ok)
def fill(a, ok):
    """bleed colour outwards so mip levels never pick up black"""
    m = ok.astype(np.float32); o = a.copy(); lv = [(a*m[..., None], m)]
    while min(lv[-1][1].shape) > 4: c, k = lv[-1]; lv.append((cv2.resize(c, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), cv2.resize(k, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)))
    c, k = lv[-1]; f = c/np.maximum(k, 1e-4)[..., None]
    for c, k in lv[-2::-1]: f = cv2.resize(f, (c.shape[1], c.shape[0]), interpolation=cv2.INTER_LINEAR); t = np.minimum(k*4, 1)[..., None]; f = c/np.maximum(k, 1e-4)[..., None]*t+f*(1-t)
    o[~ok] = f[~ok]; return o
