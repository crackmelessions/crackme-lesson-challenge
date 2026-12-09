"""Build the ZIP from this repo.

Repo = source of truth: manifest.json + README.md + challenges/ + solutions/
ZIP  = packaged distribution, same form as the original crackmes.zip:
       index.html, style.css, manifest.json, pages/, assets/,
       challenges/wind-rankpush-4.7.0/crackme_1.zip
       under one top folder, so it opens offline.

Run:  python3 build.py
Out:  ../crackme-lesson-challenge.zip
"""
import zipfile
from pathlib import Path
ROOT = Path(__file__).parent
OUT = ROOT.parent / "crackme-lesson-challenge.zip"
FILES = ["index.html", "style.css", "manifest.json", "pages", "assets", "challenges"]
if OUT.exists():
    OUT.unlink()
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for name in FILES:
        p = ROOT / name
        if p.is_dir():
            for f in sorted(p.rglob("*")):
                if f.is_file():
                    z.write(f, Path("crackme-lesson-challenge") / f.relative_to(ROOT))
        else:
            z.write(p, Path("crackme-lesson-challenge") / name)
print(f"Wrote {OUT} ({OUT.stat().st_size} bytes)")
