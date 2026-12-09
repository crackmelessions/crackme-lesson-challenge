# ZIP and repo — how they relate

- `manifest.json` is the single source of truth.
- `index.html` + `pages/crackme-01.html` are built from it, in the same form as the original crackmes.zip.
- The ZIP contains the site files plus the challenge file `challenges/wind-rankpush-4.7.0/crackme_1.zip`, under one top folder.
- The repo contains everything in the ZIP, plus `README.md`, `CONTRIBUTING.md`, `LICENSE`, `solutions/`, `docs/` and `build.py`.
- Edit the manifest, rebuild the site, re-run `build.py`, release a new ZIP.
