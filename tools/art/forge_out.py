"""Finish: bake + paint a hero, make detail levels, save; and quick posed previews."""
import paths as _P
from hero import *
import meshoptimizer as mo, pickle, ctypes
from meshoptimizer._loader import lib as _L
_f, _u, _z = ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_uint), ctypes.c_size_t
_L.meshopt_simplifyWithAttributes.argtypes = [_u, _u, _z, _f, _z, _z, _f, _z, _f, _z, ctypes.POINTER(ctypes.c_ubyte), _z, ctypes.c_float, ctypes.c_uint, _f]; _L.meshopt_simplifyWithAttributes.restype = _z
OUTDIR = _P.OUT; os.makedirs(OUTDIR, exist_ok=True)
REPAINT = False
def skeleton(H):
    if hasattr(H, 'bdef'): names = [b[0] for b in H.bdef]; ix = {n: i for i, n in enumerate(names)}; return names, ix, [-1 if b[1] is None else ix[b[1]] for b in H.bdef], np.array([b[2] for b in H.bdef], np.float32)
    names = BONES+[b[0] for b in H.bones]; ix = {n: i for i, n in enumerate(names)}; par = [int(p) for p in PARI]+[ix[b[1]] for b in H.bones]; J = np.array([H.J[b] for b in BONES]+[b[2] for b in H.bones], np.float32); return names, ix, par, J
def finish(H, size=2048, tris=(20000, 7600, 1900)):
    reshape(H)
    cache = f'{TMP}/{H.name}.maps'
    if REPAINT and os.path.exists(cache): M = pickle.load(open(cache, 'rb'))
    else: M = assemble(H.parts, size, H.name); pickle.dump(M, open(cache, 'wb'), 4)
    T = paint(M); names, ix, par, J = skeleton(H); W = M['W']; nv = len(M['V']); BI = np.zeros((nv, 4), np.uint8); BW = np.zeros((nv, 4), np.float32)
    for i, w in enumerate(W):
        q = sorted(((x, ix[b]) for b, x in w.items()), reverse=True)[:4]; t = sum(x for x, _ in q) or 1
        for c, (x, b) in enumerate(q): BI[i, c] = b; BW[i, c] = x/t
    # corners -> unique vertices
    tv = M['tv']; key = np.concatenate([tv[:, None], np.round(M['uv']*8192).astype(np.int64), np.round(M['n']*40).astype(np.int64)], 1); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); I = inv.reshape(-1, 3).astype(np.uint32); V = M['V'][tv[first]]; N = M['n'][first]; U = M['uv'][first].astype(np.float32); bi = BI[tv[first]]; bw = BW[tv[first]]; a = V[I]; ar = np.linalg.norm(np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]), axis=1); I = I[ar > 1e-10]
    sk = cv2.GaussianBlur(np.clip(M['sky'], 0, 1.3), (0, 0), 6); xy = np.clip((U*size-.5).round().astype(int), 0, size-1); sky = sk[xy[:, 1], xy[:, 0]]
    H.out = dict(name=H.name, V=V, N=N, U=U, bi=bi, bw=bw, ao=np.clip(sky, 0, 1), I=I, names=names, par=par, J=J, chains=H.chains, size=H.size, tex=np.clip(T*255+.5, 0, 255).astype(np.uint8), lods=lods(V, N, U, I, tris), meta=getattr(H, 'meta', {}), clips=getattr(H, 'clips', None)); pickle.dump(H.out, open(f'{OUTDIR}/{H.name}.pkl', 'wb')); cv2.imwrite(f'{OUTDIR}/{H.name}.png', cv2.cvtColor(H.out['tex'][..., :3], cv2.COLOR_RGB2BGR)); print(H.name, 'tris', len(I), 'verts', len(V), 'lods', [len(l)//3 for l in H.out['lods']], 'bones', len(names)); return H.out
def lods(V, N, U, I, tris):
    out = []; idx = I.ravel().astype(np.uint32); A = np.ascontiguousarray(np.concatenate([N*.5, U*2.], 1), np.float32); P = np.ascontiguousarray(V, np.float32)
    for k, t in enumerate(tris):
        if len(I) <= t and k == 0: out.append(idx); continue
        d = np.zeros(len(idx), np.uint32); n = mo.simplify_with_attributes(d, idx, P, A, np.float32([.35, .35, .35, .5, .5]), target_index_count=t*3, target_error=[.012, .05, .2][min(k, 2)], options=8 if k else 0); r = d[:n].copy()
        if len(r)//3 > t*1.35 and k: d = np.zeros(len(idx), np.uint32); n = mo.simplify_sloppy(d, idx, P, target_index_count=t*3, target_error=.08); r = d[:n].copy() if n > 60 else r
        out.append(r)
    return out
_clips = {}
def clip(name):
    if not _clips:
        for f in ('ual1/UAL1_Standard.glb', 'ual2/UAL2_Standard.glb'): _clips.update(Rig(C+'/'+f).clips())
    return _clips[name]
def pose_mesh(o, L, hip, extra=None):
    """linear blend skinning of one frame; swinging bones just follow their parents"""
    nb_ = len(o['names']); J = o['J'].astype(float); D = np.zeros((nb_, 4)); P = np.zeros((nb_, 3))
    for i in range(nb_):
        p = o['par'][i]; l = L[i] if i < NB else (extra or {}).get(o['names'][i], np.array([0, 0, 0, 1.]))
        if p < 0: D[i] = l; P[i] = J[i]+hip
        else: D[i] = qmul(D[p], l); P[i] = P[p]+qrot(D[p], J[i]-J[p])
    V = np.zeros_like(o['V'], float)
    for c in range(4): b = o['bi'][:, c]; V += (qrot(D[b], o['V']-J[b])+P[b])*o['bw'][:, c][:, None]
    return V, D, P
def preview(o, shots, fn, res=(620, 900), lod=0, spp=20, look=1.0, dist=4.2, lens=58, cols=None):
    """shots: list of (clip or None, frame fraction, yaw degrees[, (look height, distance)])"""
    ims = []; bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; cv2.imwrite(TMP+'/pv.png', cv2.cvtColor(o['tex'], cv2.COLOR_RGBA2BGRA)); im = bpy.data.images.load(TMP+'/pv.png'); m = bpy.data.materials.new('m'); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; g = t.nodes.new('ShaderNodeTexImage'); g.image = im; im.alpha_mode = 'CHANNEL_PACKED'; mp = t.nodes.new('ShaderNodeMapRange'); mp.inputs[1].default_value = .5; t.links.new(g.outputs[0], b.inputs['Base Color']); t.links.new(g.outputs[1], mp.inputs[0]); b.inputs['Roughness'].default_value = .62; t.links.new(g.outputs[0], b.inputs['Emission Color']); t.links.new(mp.outputs[0], b.inputs['Emission Strength'])
    F = (o['lods'][lod] if lod is not None else o['I'].ravel()).reshape(-1, 3); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam; cam.data.lens = lens
    def sun(e, r, c): l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.color = c; l.angle = .05; q = bpy.data.objects.new('s', l); q.rotation_euler = r; S.collection.objects.link(q)
    sun(3.2, (math.radians(-48), math.radians(28), 0), (1, .92, .80)); sun(2.2, (math.radians(-140), math.radians(-30), 0), (.45, .62, 1)); w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.20, .22, .28, 1)
    S.render.engine = 'CYCLES'; S.cycles.samples = spp; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y = res; S.view_settings.view_transform = 'Standard'
    for q in shots:
        cl, fr, yaw = q[:3]; lk, ds = q[3] if len(q) > 3 else (look, dist)
        if cl is None: V = o['V']
        else: L, h = clip(cl) if isinstance(cl, str) else cl; i = int(fr*(len(L)-1)); V = pose_mesh(o, L[i], h[i])[0]
        me = bpy.data.meshes.new('x'); me.from_pydata(V.tolist(), [], F.tolist()); u = me.uv_layers.new(name='u'); u.data.foreach_set('uv', (o['U'][F.ravel()]*[1, -1]+[0, 1]).astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth', [True]*len(F)); ob = bpy.data.objects.new('x', me); S.collection.objects.link(ob); ob.data.materials.append(m); a = math.radians(yaw); cam.location = (math.sin(a)*ds, lk+ds*.1, math.cos(a)*ds)
        from mathutils import Matrix, Vector
        f = (Vector((0, lk, 0))-cam.location).normalized(); r = f.cross(Vector((0, 1, 0))).normalized(); up = r.cross(f); cam.matrix_world = Matrix(((r.x, up.x, -f.x, cam.location.x), (r.y, up.y, -f.y, cam.location.y), (r.z, up.z, -f.z, cam.location.z), (0, 0, 0, 1))); S.render.filepath = TMP+'/pv_out.png'; bpy.ops.render.render(write_still=True); ims.append(cv2.imread(TMP+'/pv_out.png')); bpy.data.objects.remove(ob)
    c = cols or len(ims); rows = [np.hstack(ims[i:i+c]+[np.zeros_like(ims[0])]*(c-len(ims[i:i+c]))) for i in range(0, len(ims), c)]; cv2.imwrite(fn, np.vstack(rows))
