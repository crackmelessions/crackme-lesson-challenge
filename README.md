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

### Challenge 3 — Patch analysis: build a patched clone

Goal: build a patched copy that accepts a random key, in an
isolated lab only. Do **not** patch the original file, and do
**not** run a patched binary against a live game or account.

#### Step 0 — Clone the file, never patch the original

```bash
# in an isolated VM / emulator, no real game account
cp crackme.elf crackme_original.elf
cp crackme.elf crackme_patched.elf
sha256sum crackme.elf crackme_original.elf crackme_patched.elf
# all three must match at this point:
# 4f65e4e4d98c625ded06189dfec7c1d46ff39d6b0892f17a201e847d9c3c0c5a
```

Work only on `crackme_patched.elf`. Keep the original hash above
as your proof that the clone started clean.

#### Step 1 — Find the two anchors (verified by static analysis)

| Anchor | Virtual address | File offset | Xref (VA) | What it proves |
| --- | --- | --- | --- | --- |
| `Input key: ` | `0x6f4b4` | `0x6f4b4` | `0xc99e0` | key prompt, 11 bytes (`mov w2, #0xb` at `0xc99ec`) |
| `Cannot start. Check your key and connection, then try again.` | `0x5136e` | `0x5136e` | `0xc5064` | failure path, 60 bytes (`mov w2, #0x3c` at `0xc5070`) |
| `SSL: public key does not match pinned public key!` | `0x52766` | `0x52766` | `0x1347dc` | SSL pinning is present — a client patch cannot fix a server check |
| `/data/local/tmp/WindRankPushValues.json` | `0x6f48e` | `0x6f48e` | string present, xref not a simple adrp+add | auth state / values file to watch in the lab |

How to find them yourself: `strings -t x crackme.elf | grep -E 'Input key|Cannot start|WindRankPushValues'`, then in Ghidra search for the address and list cross-references. Entry point is `0xbb2d0`, `.text` is `0xbb2d0-0x21a830` (size `0x15f560`), stripped, LTO/PGO/BOLT optimised — so do not expect one small clean auth function. The prompt and the failure message live in the same large, optimised region around `0xc4b70-0xc9a04`.

At `0xc99d0-0xc9a00` you can see the prompt flow in disassembly:
`isatty` at `0xc99d4`, then the `Input key: ` print at `0xc99e0-0xc99f0`, then the input read at `0xc9a00` (`bl d167c`) into a buffer at `sp+0x88`.

#### Step 2 — Find the enforcement point

1. In Ghidra, go to the xref at `0xc5064` (failure message) and
   walk backwards to the conditional branch that reaches it.
   Look for `cbz / cbnz / tbz / tbnz / b.ne / b.eq` on the auth
   result — that branch **is** the enforcement point.
2. Set a breakpoint in the emulator **after** the remote auth
   call and **before** that branch. Run with a random key, for
   example `TEST-1234`, and record: auth return value, auth
   state, and which branch is taken.
3. Also record the other enforcement points from Challenge 2.
   A patch that only fixes the first branch will fail if a
   second check runs afterwards. List them all before patching.

#### Step 3 — Patch the clone (three equivalent options, pick one)

Patch `crackme_patched.elf` only, in Ghidra (Patch Instruction)
or with a hex editor at the file offset that matches the VA
(`file offset = VA` for `.rodata` / `.text` in this ELF — verify
it in `readelf -S` before you edit).

- **Option A — NOP the branch:** replace the conditional branch
  with `NOP` (`d503201f`). The failure path is never taken.
- **Option B — Invert the branch:** `cbz` (`0x34…`) ↔ `cbnz`
  (`0x35…`), `b.ne` (`0x54…`) ↔ `b.eq`. Success and failure swap.
- **Option C — Force the auth result:** at the instruction that
  sets the auth return value, write `mov w0, #0` (`52800000`)
  or `mov w0, #1` (`52800020`) — whichever value means success
  in the function you traced. Check the decompiler first; do
  not guess the value.

Do not patch by string: changing `Cannot start…` to another
message does not change the auth result. The patch must change
the branch or the return value.

#### Step 4 — Verify the patched clone in the lab

```bash
sha256sum crackme_patched.elf   # must differ from the original now
# run ONLY in an emulator / isolated VM, no real account, no live game
# input a random key, e.g. TEST-1234
# expected, if the patch worked: no "Cannot start…" message,
# the success path runs instead
# check: /data/local/tmp/WindRankPushValues.json — was it created / changed?
```

If it still shows `Cannot start…`, your patch hit the wrong
branch or a second enforcement point — go back to Step 2, do
not try random bytes.

#### Step 5 — What a patch does NOT do

- It does not fix a server-side check. SSL pinning
  (`0x52766`) and the remote `Authorization: Bearer` check
  cannot be patched from the client.
- It does not make the software licensed, and it does not
  make it safe or allowed to use in a live game. This
  challenge is to understand enforcement, in a lab.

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
