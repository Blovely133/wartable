"""the generated body once and for all in a small file: welded points in metres, faces, places on its picture; and its picture"""
import json, struct, numpy as np, time, io, os
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
t0 = time.time(); H = os.path.dirname(os.path.abspath(__file__)); b = open(os.environ['BK_DATA']+'/gen/barkram_gen2/body.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20+n]); B = b[20+n+8:]
print({k: (v if k not in ('accessors', 'bufferViews') else len(v)) for k, v in g.items()})
def acc(i):
    a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; dt = {5126: np.float32, 5125: np.uint32, 5123: np.uint16}[a['componentType']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[a['type']]; o = v.get('byteOffset', 0)+a.get('byteOffset', 0); st = v.get('byteStride', 0); sz = np.dtype(dt).itemsize*k
    if st and st != sz: r = np.lib.stride_tricks.as_strided(np.frombuffer(B, np.uint8, offset=o), (a['count'], sz), (st, 1)); return np.frombuffer(r.tobytes(), dt).reshape(-1, k)
    return np.frombuffer(B, dt, a['count']*k, o).reshape(-1, k)
p = g['meshes'][0]['primitives'][0]; V = acc(p['attributes']['POSITION'])*np.float32(5.02); V = V-[0, V[:, 1].min(), 0]; I = acc(p['indices']).reshape(-1, 3).astype(np.int64); U = acc(p['attributes']['TEXCOORD_0'])
q = np.round(V*2000).astype(np.int64); key = (q[:, 0]+20000)*(1 << 34)+(q[:, 1]+100)*(1 << 17)+(q[:, 2]+20000); _, first, inv = np.unique(key, return_index=True, return_inverse=True); W, F = V[first].astype(np.float32), inv.ravel()[I]; ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); F, C = F[ok], U[I[ok]]
E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); _, c = np.unique(E[:, 0]*len(W)+E[:, 1], return_counts=True); print('points', len(V), '->', len(W), 'faces', len(F), 'open edges', int((c == 1).sum()), 'edges with more than two', int((c > 2).sum()))
im = g['images'][g['textures'][g['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]; v = g['bufferViews'][im['bufferView']]; T = Image.open(io.BytesIO(B[v.get('byteOffset', 0):v.get('byteOffset', 0)+v['byteLength']])).convert('RGB'); print('picture', T.size)
np.savez(H+'/tmp/raw.npz', V=W, F=F.astype(np.int32), C=C.astype(np.float32)); np.save(H+'/tmp/raw_pic.npy', np.asarray(T)); print('box', W.min(0), W.max(0), round(time.time()-t0, 1), 's')
