"""Where everything lives. Heavy art data sits outside the site, in a checkout of the art-source branch."""
import os, shutil, tempfile
ART = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); SITE = os.path.abspath(ART + '/../..').replace('\\', '/')
DATA = os.environ.get('WARTABLE_ART', os.path.abspath(SITE + '/../wartable-art')).replace('\\', '/')          # git worktree add ../wartable-art art-source
OUT, WORLD, WEB, CC0 = DATA + '/out', os.environ.get('WARTABLE_WORLD', DATA + '/world').replace('\\', '/'), os.environ.get('WARTABLE_WEB', DATA + '/web').replace('\\', '/'), DATA + '/cc0'          # WARTABLE_WORLD, WARTABLE_WEB: a team that builds a new field keeps it in folders of its own until it is finished
TMP = os.environ.get('WARTABLE_TMP', tempfile.gettempdir() + '/wartable').replace('\\', '/'); os.makedirs(TMP, exist_ok=True)
ASTC = os.environ.get('ASTCENC') or next((p for p in map(shutil.which, ('astcenc', 'astcenc-avx2', 'astcenc-sse2')) if p), 'astcenc')
