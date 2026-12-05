"""Apply the current reservation form (tools/reserve_form.html + src/assets/fc) to an
already-built public/ folder, without downloading the live site again.
    python3 site/tools/apply_form.py"""
import os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import convert_forms, OUT, SRC

n = 0
for dirpath, _, files in os.walk(OUT):
    for fn in files:
        if not fn.endswith('.html'):
            continue
        p = os.path.join(dirpath, fn)
        html = open(p, encoding='utf-8').read()
        if 'fc-reserve-form' not in html:
            continue
        new = convert_forms(html)
        if new != html:
            open(p, 'w', encoding='utf-8').write(new)
            n += 1
            print('form updated:', os.path.relpath(p, OUT))
for rel in ('assets/fc/reserve.css', 'assets/fc/reserve.js'):
    shutil.copy2(os.path.join(SRC, rel), os.path.join(OUT, rel))
print(n, 'pages updated')
