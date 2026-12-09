# ⚠️ SPOILER — do not read this before you tried Challenge 3

This file contains the anchors and the patch method. It is here
only for after you tried, or if you are truly stuck. Reading it
first ruins the challenge.

---

# Solution — Wind RankPush 4.7.0 (patch workflow)

This is a method, not a ready-made patched binary. Build the
patched clone yourself, in an isolated lab, from the anchors below.

## 0. Clone

```bash
cp crackme.elf crackme_patched.elf
sha256sum crackme.elf
# 4f65e4e4d98c625ded06189dfec7c1d46ff39d6b0892f17a201e847d9c3c0c5a
```

Work only on `crackme_patched.elf`.

## 1. Anchors (verified by static analysis, no execution)

- `Input key: ` — VA `0x6f4b4`, xref `0xc99e0`, 11 bytes.
  `isatty` at `0xc99d4`, print at `0xc99e0-0xc99f0`,
  input read at `0xc9a00` into `sp+0x88`.
- `Cannot start. Check your key and connection, then try again.`
  — VA `0x5136e`, xref `0xc5064`, 60 bytes.
- `SSL: public key does not match pinned public key!`
  — VA `0x52766`, xref `0x1347dc`.
- `/data/local/tmp/WindRankPushValues.json` — VA `0x6f48e`.
- Entry `0xbb2d0`, `.text 0xbb2d0-0x21a830`, stripped,
  Android clang 18 with `+pgo, +bolt, +lto`.

## 2. Find the enforcement point

In Ghidra, go to the xref at `0xc5064` and walk backwards to
the conditional branch (`cbz / cbnz / tbz / b.ne / b.eq`) that
reaches the failure message. That branch is the enforcement
point. Record every other enforcement point too — a patch
that fixes only the first one will fail if a second check runs.

## 3. Patch the clone

Pick one, in Ghidra Patch Instruction or a hex editor
(file offset = VA for `.text` / `.rodata` here — verify with
`readelf -S` first):

- NOP the branch: `d503201f`
- Invert it: `cbz` ↔ `cbnz`, `b.ne` ↔ `b.eq`
- Force the auth return: `mov w0, #0` (`52800000`) or
  `mov w0, #1` (`52800020`), whichever means success in
  the function you traced.

## 4. Verify in the lab

Run the patched clone in an emulator only, no real account,
input a random key such as `TEST-1234`. Success = the
success path runs instead of `Cannot start…`. Check whether
`WindRankPushValues.json` was created / changed.

If it still fails, a second enforcement point remains — go
back to step 2.

## 5. Limits

A client patch cannot fix a server-side check, and a patched
binary must not be run against a live game or account.
