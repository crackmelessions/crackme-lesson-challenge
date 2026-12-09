# Contributing

Everyone can contribute. No permission needed. Fork, change, open a PR.

## Add a challenge

1. Create `challenges/<slug>/`, for example `challenges/my-crackme/`
2. Add `README.md` + `meta.json` + the challenge file (zip preferred,
   password in the README if any)
3. Add one entry to `manifest.json`, one row to the README table,
   and one page under `pages/`
4. Rebuild the site and the ZIP with `python3 build.py`

Rules:

- It must be a crackme made for learning, not real commercial software
  in live use. Keep the original author and original source link.
- It must run in a VM / isolated lab. Say so in the README.
- No malware, no network call to a live service, no real account.

## Add a solution

1. Create `solutions/<slug>/SOLUTION.md`
2. Write, in order: tools used → method → steps → result.
3. Put the method first. 

## Fix something

Typo, broken link, wrong hint, wrong difficulty: open a PR.
One fix per PR, if you can.
