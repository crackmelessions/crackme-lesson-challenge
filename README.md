# CrackMe Lesson Challenge — Wind RankPush 4.7.0

> One Android ARM64 ELF, three staged reverse engineering challenges.
> Learn packing checks, license/auth flow mapping, and patch analysis —
> in an isolated lab only.

![Wind RankPush 4.7.0](assets/wind-rankpush-4.7.0.png)

**Run everything in a VM / isolated lab only. Never run this binary
on a phone with a real game account, and never use a patched binary
against a live game.**

## The binary

| Field | Value |
| --- | --- |
| Name | Wind RankPush 4.7.0 |
| File | `crackme.elf` (inside `crackme_1.zip`, password: `crackinglessons.com`) |
| Format | ELF 64-bit LSB PIE, ARM aarch64, Android/Linux |
| Interpreter | `/system/bin/linker64` |
| Size | 2,409,080 bytes |
| SHA256 | `4f65e4e4d98c625ded06189dfec7c1d46ff39d6b0892f17a201e847d9c3c0c5a` |
| BuildID (SHA1) | `57283c12c533d08a6c6f4aac074185b74812e065` |
| Build date | 08/11/2026 (dd/mm/yyyy, as supplied) |
| Stripped | Yes |
| On launch | Shows “Wind RankPush 4.7.0” and an `Input key:` prompt |

## Authorship — read this first

Author: **WIND**, as supplied by the user on 2026-12-09. The binary
identifies itself as Wind RankPush 4.7.0 and references
`com.rekoo.pubgm`. This repo does **not** claim crackinglessons.com
wrote it — that was an earlier unverified suggestion, and it is
corrected here.

## The three challenges

### Challenge 1 — Packing, obfuscation and VM protection

Determine, from static evidence only, whether the ELF is packed,
obfuscated, or VM-protected (VMP).

What to check, and record what you find for each one:

- Section headers: is there a UPX section, an unusual section, or
  a missing section table? (Static check: standard sections
  `.text`, `.rodata`, `.data`, `.got` are present; no UPX marker
  was found in the section names.)
- `.text` size and entropy: is the code readable in a disassembler,
  or is it high-entropy / encrypted?
- Imports and dynamic section: `BIND_NOW`, `liblog`, `libandroid`,
  `libz`, `libEGL`, `libGLESv2`, `libc`, `libm`, `libdl`.
- Compiler markers in `.comment`: Android clang 18.0.1 with
  `+pgo, +bolt, +lto` — optimised code is not the same as
  obfuscated or VM-protected code. Do not confuse the two.

Deliverable: a short verdict per item — packed / obfuscated /
VM-protected — with the evidence that supports or rules it out.

### Challenge 2 — License / auth flow

Reverse engineer the binary and map the license/auth flow end to end.

Map, in order:

1. **Key input** — where the `Input key:` value is read and stored.
2. **Remote check** — how the key is sent (the binary contains
   `Authorization: Bearer`, `auth=Bearer %s`, SSL certificate
   pinning strings, and “Cannot start. Check your key and
   connection, then try again.”). Note what is checked locally
   versus remotely.
3. **Auth state** — what state is kept after a check, and where
   it lives (memory, file — note `/data/local/tmp/WindRankPushValues.json`).
4. **Side effects** — what else happens on a successful or a
   failed check, besides printing a message.
5. **Enforcement points** — every place where a failed check
   changes behaviour (exit, block, degraded mode). List them all,
   not just the first one you find.
6. **Protectors** — anti-tamper and anti-analysis: what detects
   a debugger, a modified binary, or a hooked function, and
   what happens when it triggers.

Deliverable: a flow diagram or a numbered list of the flow,
with the enforcement points marked.

### Challenge 3 — Patch analysis: random-key login

In an **isolated lab only**, identify the enforcement point that a
patch would target so that a random key is accepted, and explain
what the patch changes and what it does not change.

- Name the exact check / branch, not just “the auth function”.
- Say what a successful patch would have to bypass: the local
  check, the remote check, the auth state, or all three.
- Say what it would **not** fix: for example, a server-side check
  cannot be patched from the client.

Do **not** run a patched binary against a live game or account.
The point of this challenge is to understand enforcement, not to
use the software without a licence or to cheat in a live game.

## Tools

- [Ghidra](https://github.com/NationalSecurityAgency/ghidra) — disassembler / decompiler
- [radare2 / Cutter](https://cutter.re/) — open-source RE framework
- `readelf`, `strings`, `file` — first static pass
- [Frida](https://frida.re/) — dynamic analysis, lab only, with an emulator

No paid tool is required.

## How to use this repo

1. Clone the repo, or download the ZIP (see below).
2. Unzip `challenges/wind-rankpush-4.7.0/crackme_1.zip`
   (password: `crackinglessons.com`) in an isolated VM.
3. Do Challenge 1 first, then 2, then 3. Do not skip to the patch.
4. Do not read a solution before you have tried. There is no
   solution in this repo yet — see `solutions/`.

```bash
git clone https://github.com/crackmelessions/crackme-lesson-challenge.git
```

## ZIP and repo — how they relate

`manifest.json` is the single source of truth. `index.html` and
`pages/crackme-01.html` are built from it, in the same form as the
original `crackmes.zip` site.

- **Repo:** everything — site files, `README.md`, `CONTRIBUTING.md`,
  `LICENSE`, `challenges/`, `solutions/`, `docs/`, `build.py`.
- **ZIP:** `crackme-lesson-challenge.zip` — the site files
  (`index.html`, `style.css`, `manifest.json`, `pages/`, `assets/`)
  plus the challenge file, under one top folder. Download it,
  unzip it, double-click `index.html` to view it offline.
- Edit the manifest, rebuild the site, re-run `python3 build.py`,
  release a new ZIP. See `docs/zip-and-repo.md`.

## Contributing

Everyone can contribute. See [CONTRIBUTING.md](CONTRIBUTING.md).
Add a challenge, a solution, or a fix — one folder, one
`README.md` + `meta.json`, one entry in `manifest.json`.
Keep the original author and source. Do not claim someone
else's work as your own.

## Disclaimer

This binary is presented for reverse engineering study in an
isolated environment only. It references a commercial mobile
game package (`com.rekoo.pubgm`). Do not use it, or a patched
version of it, to play, to cheat, or to bypass a licence in a
live game. That would violate the game's terms and, in many
places, the law.

## License

This repo is released under the Unlicense — see [LICENSE](LICENSE).
Do anything with the repo files: copy, fork, remix, teach with them.
The challenge binary itself is a user-supplied file, author WIND;
the Unlicense covers the repo's own text and structure, not a
claim of ownership over that binary.
