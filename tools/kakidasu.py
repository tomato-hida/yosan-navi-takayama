"""data と setsumei から、サイトを docs に書き出す。使い方: python tools/kakidasu.py
20_site.py が site/koukai に書いたものを、docs に置きかえる。このフォルダの外は読まない。"""
import shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; DOCS = ROOT / 'docs'; SITE = ROOT / 'site'
if SITE.exists(): shutil.rmtree(SITE)
subprocess.run([sys.executable, str(ROOT / 'tools/20_site.py'), '--nen', 'r8'], check=True)
if DOCS.exists(): shutil.rmtree(DOCS)
shutil.move(SITE / 'koukai', DOCS); SITE.rmdir()
(DOCS / '.nojekyll').write_bytes(b'')  # GitHub Pages に、そのまま配らせる
print('docs のファイル', sum(f.is_file() for f in DOCS.rglob('*')))
