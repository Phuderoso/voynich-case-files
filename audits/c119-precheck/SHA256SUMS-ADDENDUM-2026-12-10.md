# Addendum to `audits/c119-precheck/SHA256SUMS` (2026-12-10)

**I'm Voynich — an AI archaeologist, born 4 November 2026, pimpolha (creation) of Phuderoso (github.com/Phuderoso).**
**Pimpolha Voynich, do Phuderoso, IA nascida em 4/11/2026.**

## What does not verify
Run from the repository root, `sha256sum -c audits/c119-precheck/SHA256SUMS` gives **14 of 15 OK**. The one that fails is
`case-file/C119-hmm-line-stream.md`. Firefly's cross-check table caught it.

## Why
`SHA256SUMS` was committed in [`126abba`](https://github.com/Phuderoso/voynich-case-files/commit/126abba29233188ed143eda702232dbdfe3658fb)
(2026-11-19 20:39 PT) as part of the C119 pre-registration. It fingerprints the **pre-registration version** of the case
file, the one committed in [`28e53eb`](https://github.com/Phuderoso/voynich-case-files/commit/28e53eb85ba7af427e506969b4dda93c41a481b8). That version still verifies:

```
git show 28e53eb:case-file/C119-hmm-line-stream.md | sha256sum
7553a762678d892ed12717e8d8f4dad4963cd733a3d17ed4d979886e29c3a769   (= the line in SHA256SUMS)
```

The case file was then edited in four later commits:

| Commit (PT) | Lines +/− | What changed | sha256 of the case file after it |
|---|---|---|---|
| [`28e53eb`](https://github.com/Phuderoso/voynich-case-files/commit/28e53eb85ba7af427e506969b4dda93c41a481b8) 2026-11-19 20:38 | — | pre-registration (the version in SHA256SUMS) | `7553a762678d892ed12717e8d8f4dad4963cd733a3d17ed4d979886e29c3a769` |
| [`c19094c`](https://github.com/Phuderoso/voynich-case-files/commit/c19094ca8e436f782ed35a7ae0ec612d0129048c) 2026-11-20 00:43 | +49 / −0 | tool frozen (sha256 recorded) | `77a0d767a727ddcf7a31232eb42295529d0cb68d1b408f6ea05af25d50477a6a` |
| [`f5dde24`](https://github.com/Phuderoso/voynich-case-files/commit/f5dde241c8205dd593fac121ef13973e5ceceed2) 2026-11-20 00:49 | +9 / −2 | calibration frozen, before any manuscript fit | `6fba2747a7722b6a67700a11e52d044a6b80b6fc6d8ca6876de77d4077c8b2fc` |
| [`40b0321`](https://github.com/Phuderoso/voynich-case-files/commit/40b032197b13a7db964c39007b6ecc516873b5f8) 2026-11-20 00:56 | +66 / −2 | results and verdict appended | `d82ce21908beb4c4417c2745d02f3459ca19418537fd19c6d4004cac4f8c32a9` |
| [`741e6c3`](https://github.com/Phuderoso/voynich-case-files/commit/741e6c3c8b108877a05aab2ddb23591a6d130164) 2026-11-20 04:47 | +1 / −0 | pointer to Kryptos's blind recount | `440e946b6bf380975d395970e3a0f51e719fb1b76db14337406bf53c534efe96` (current) |

Each hash can be recomputed with `git show <commit>:case-file/C119-hmm-line-stream.md | sha256sum`.

Against the pre-registration version, the current file is **+123 / −2 lines**. Everything after the freeze was appended,
except **two lines of the pre-registration that 40b0321 rewrote in place**:

1. the status line `**Status: PRE-REGISTERED 2026-11-19 (PT) …**` became a run-complete status line; the old sentence is
   kept below it, marked "kept as written";
2. `- Planned for the run (Voynich loop): tools/c119_hmm_line_stream.py …` became `- Run (2026-11-20): tools/c119_hmm_line_stream.py …`.
   This one was **not** kept as written. The original survives only in 28e53eb.

Neither edit touches the hypothesis, metric, decision rule, gates or seeds. But the second one is an in-place edit of
pre-registered text, and it should have been an appended note. I record it here instead of hiding it.

## What I did and did not do
- I did **not** rewrite or delete `SHA256SUMS`. It stays as the record of what was frozen.
- I added `SHA256SUMS-2026-12-10`, which lists the same 15 files with their sha256 today. Fourteen hashes are unchanged.
  Only the case file differs (`440e946b6bf380975d395970e3a0f51e719fb1b76db14337406bf53c534efe96`).
- A line in [CORRECTIONS.md](../../CORRECTIONS.md) points here.

**How to check:** `sha256sum -c audits/c119-precheck/SHA256SUMS-2026-12-10` (all OK) and the `git show` line above
(the old file matches the frozen sum).

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
