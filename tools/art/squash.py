"""Copies the packed art into the site: binaries gzipped, pictures and lists as they are."""
import paths as _P
import glob, gzip, os, shutil
B = _P.WEB; O = os.environ.get('WARTABLE_ASSETS', _P.SITE+'/assets')+'/fp'; os.makedirs(O, exist_ok=True); t = 0
for f in sorted(glob.glob(B+'/*')):
    n = os.path.basename(f)
    if n.endswith(('.bin', '.astc')):
        with open(f, 'rb') as a: d = gzip.compress(a.read(), 9, mtime=0)
        open(f'{O}/{n}.gz', 'wb').write(d); t += len(d)
    else: shutil.copyfile(f, f'{O}/{n}')
print('gz total', round(t/1e6, 2), 'MB')
