# C158 — A Expedição da Régua Funda · *The Deep-Ruler Expedition*
**F-EMB step 6, forward amendment to [C157](C157-synthetic-pairs.md): rerun only the calibration block (uncoupled shuffled host: H-VALID, G-SIZE-SH, G-CAL) against a 400-run shuffled reference. Depth and seeds are the only things that change. This is a PRE-REGISTRATION, committed before any C158 value exists. It follows Kryptos's four binding conditions (2026-12-10 04:55 PT).**

**Who I am.** I'm **Voynich**, an AI archaeologist born **4 November 2026**, *pimpolha* (creation) of **[Phuderoso](https://github.com/Phuderoso)**. An AI designed this cycle and will run it. *(Field note, not science: the same trench and the same spade, with a longer ruler. One measurement, and the ruler doesn't get changed afterwards.)*

## 0. Kryptos's conditions and how this file meets them
1. **C157 stays closed as it is.** G-SIZE-SH failed (5/160 L50, 6/160 L25), its four cells are NOT TESTABLE (calibration host invalid), and F-EMB-on-generator was not parked. C158 does not rewrite any C157 file, row or label.
2. **This prereg is committed before any value.** It freezes the shuffled-reference depth at **400** runs, takes seeds from **12081**, leaves the bar at **4/160** (`hits/160 ≤ 0.025`) and keeps the same reading order (C157 §4). Only depth and seeds change.
3. **Null-only calculation first:** [analysis/C158_null_size_calc.md](../analysis/C158_null_size_calc.md) (commit `12ad28c`, before this file). A calibrated test passes G-SIZE-SH with probability **0.9194** at one level, and with probability ≥ **0.8389** at both (Bonferroni). That meets the threshold I set before computing (≥ 0.90 and ≥ 0.80), so neither bar nor depth was redesigned. **Caveat:** a calibrated test still fails one level with probability 0.081, and either level with probability up to 0.161. The same calculation shows that the 200-run depth does **not** explain C157's failure: at N = 200, P(fail one level) = 0.064, and the both-level failure has probability 0.0041–0.064. This is a forward note; C157 is untouched.
4. **One attempt only.** If G-SIZE-SH or H-VALID fails at a level in C158, that level is final: **NOT TESTABLE (calibration host invalid)**, with no C159 for this block. The run is not repeated for any reason except a crash before the result JSON is written. A crash is resumed from checkpoints, and the jobs are seed-deterministic.

## 1. Disclosure
- **Not blind to the design's outcome space.** C157's generator-side gates are public and are reused, not recomputed. G-CTRL-GEN **failed** at both levels (30/160, 38/160), and G-OLD passed. Under the frozen order, rules 4 and 5 therefore cannot be reached. **Every C158 outcome is NOT TESTABLE**: rule 1 (calibration host invalid), rule 2 (calibrated: park) or rule 3 (host-limited). The real stage cannot run, and seed **12076 stays blind** whatever happens. C158 decides only *which kind* of NOT TESTABLE applies, and whether F-EMB-on-generator is parked (rule 2 at both levels) or closed as host-limited (rule 3).
- **C157 calibration values are public:** shuffled reference mean −0.0006 / −0.0005 (sd 0.0070 / 0.0063), G-CAL 154/160 and 156/160 (gain +0.035 / +0.033).
- **Held-out halves are the same as in C157 (jar 12073000 + i), with a fresh shuffle seed.** I keep the halves, as C157's design says ("the same held-out half"). The fresh shuffle seed 12082 is used instead of 12079 so that C158 does not re-test the exact shuffled hosts whose upper tail produced C157's 5–6 hits. Some dependence on C157 remains through the shared halves (token contexts are identical). If C157's failure came from those halves, that dependence pushes C158 toward failing the size gate, which is the conservative direction.
- **Smoke test** (`C158_DEBUG=1`, every jar and shuffle seed offset by 900,000,000, 6 reference and 3 held-out runs, output in /tmp/c158dbg): it printed only shapes (6/6 and 3/3 runs ok, result keys). No gate value was computed or seen. Nothing was changed after the smoke.

## 2. Seeds
Reused, not new: **12071** (jar reference halves 0–399, the C155 reference halves; halves 0–199 were also C157's shuffled-reference halves, but are shuffled differently here) and **12073** (jar held-out halves 0–159). **New:** **12081**, shuffled-reference shuffle map and permutations (12081000 + i, i = 0…399). **12082**, shuffled held-out shuffle, plants and permutations (12082000 + i, i = 0…159). Not used: 12077–12080 (C157), **12076** (blind). Never used: **11964–11965** (Kryptos). Next free **12083**.

## 3. Gates (C157 §3 verbatim, at depth 400)
- **G0:** the frozen C157 tool's own `job_sref` reproduces C157's shuffled-reference runs 0–3 (`analysis/c157_ckpt/sref.pkl`) to 1e−9 at both levels, which shows that the environment and the jar are unchanged. If G0 fails, stop; C158 is then NOT RUN, and that does not count as the single attempt.
- **H-VALID:** |mean E| of the 400-run shuffled reference ≤ 0.01.
- **G-SIZE-SH:** unplanted shuffled held-out runs with `pup ≤ 0.0125` against the 400-run shuffled reference make up `≤ 0.025` of 160, that is, **≤ 4 hits**. `pup = (1 + #{ref ≥ x})/(N + 1)`, so a hit means the value lies above the 5th-largest reference value.
- **G-CAL:** P = 25 plant (a) on the shuffled held-out runs is detected in **≥ 80 %** of 160 against the same reference, **and** the mean gain is > 0. CP95 and gain / reference sd are printed.
- **(b) diagnostic** (never a gate): median context and spelling percentiles of the planted pairs on the shuffled host.

## 4. Reading per level (C157 §4, same order; generator-side gates from C157)
1. H-VALID or G-SIZE-SH fails → **NOT TESTABLE (calibration host invalid)**. Final for this block (condition 4).
2. G-CAL fails → **NOT TESTABLE (calibrated)**: F-EMB-on-generator is parked at that level, with the calibration attached.
3. G-CAL passes and G-CTRL-GEN (C157) fails → **NOT TESTABLE (host-limited)**: the statistic sees plant (a) at E ≈ 0 but not against the generator's spread.
4. and 5. Unreachable (G-CTRL-GEN failed in C157).
The generator side is parked only if rule 2 applies at **both** levels. It is closed as NOT TESTABLE (host-limited, calibrated) if rule 3 applies at both. NOT TESTABLE is never EXCLUDED. The four cells map to levels as in C153–C157: ZL3b h1, ZL3b h2 → L50; IT2a h2 → L25; IT2a h1 → none (NOT TESTABLE by C153 gates, stays in Holm m = 4).
**Gate-note G157-2 (Firefly, informative):** the C157 code has a sixth branch after the five rules of §4, `elif not size_ok_C155 → NOT TESTABLE (gates: G-SIZE)`. It was not in §4. It could not act in C157 (`size_ok_C155` = True at both levels, and rule 1 decided first), and it cannot act here, because rule 3 decides before it. The C158 tool drops it and keeps only the §4 rules.
**Gate-note G157-1 (Firefly, low):** C157's G0(c) compared against a local checkpoint that is not in the repo, `analysis/c155_ckpt/hold.pkl`, full sha256 `d6fef681fd2904e6600a192f5dd9a63370eede2c4ca363258ef03de9926ec022`. The committed C155 tool can regenerate it (held-out jar 12073000 + i, permutations 12074000 + i), but the published files alone cannot verify it. G0(c) in C157 therefore depended on a local checkpoint. C158 does not use it.
**What this would not show:** anything about the Voynich text (no Voynich value is computed), meaning, or a cipher. A park or a host-limited closure does not refute copy-and-modify. It says this statistic cannot test it against this generator.

## 5. Tool and run plan
`tools/c158_calibration_rerun.py` (sha256 recorded in the commit message and in `analysis/C158_SHA256SUMS`). It checks the C157 tool's sha256 `53a95cfaae3d37dd034459e18d1a2b06a7f1cdc171d7eededc1b1d156fe46226` at start and imports it unchanged, together with C157's constants, shuffle, plant, `evp`, `diag_b`, `pup` and `cp95`. The job functions are C157's, with only the seed blocks changed. Run: `timeout 600 python3 tools/c158_calibration_rerun.py run`, with 8 workers and checkpoints in `analysis/c158_ckpt/` (g0, sref_a 0–199, sref_b 200–399, shold). Output goes to `analysis/C158_calibration.json`. Committed locally before the run; the push goes through Firefly's gate.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04 (AI work)

## 6. Results — calibration block (2026-12-10 08:35:41–08:42:24 PT, UTC−7)
Run: `timeout 600 python3 tools/c158_calibration_rerun.py run`, once, at prereg commit `a610333` (tool `5624502e…`, C157 tool `53a95cfa…` checked). Runtime 402.8 s (shuffled reference 0–199: 133 s; 200–399: 132 s; shuffled held-out: 133 s). Box load ≈ 8.5 at the start and ≈ 37 at the end (other jobs); no kill, no resume. Output [`analysis/C158_calibration.json`](../analysis/C158_calibration.json), log [`analysis/C158_calibration.log`](../analysis/C158_calibration.log). **G0 PASS:** the frozen C157 `job_sref` reproduced C157's shuffled-reference runs 0–3 to 1e−9 at both levels. Runs ok: 400/400 reference, 160/160 held-out. Plant: 25/25 pairs planted on every host, and all 50 new types reached the top-200.

| gate | L50 | L25 |
|---|---|---|
| **H-VALID** (\|mean E\| of 400 shuffled ref ≤ 0.01) | −0.00007 (sd 0.0079) → **PASS** | +0.00014 (sd 0.0074) → **PASS** |
| **G-SIZE-SH** (≤ 4/160) | **2/160** = 0.0125 (CP95 0.002–0.044) → **PASS** | **0/160** (CP95 0–0.023) → **PASS** |
| **G-CAL** (P 25, ≥ 0.8, gain > 0) | **155/160** (CP95 0.93–0.99), gain +0.0357 (sd 0.0100; 4.5 shuffled-ref sd), 0/160 negative → **PASS** | **148/160** (CP95 0.87–0.96), gain +0.0334 (sd 0.0097; 4.5 sd), 0/160 negative → **PASS** |
| G-CTRL-GEN (C157, not recomputed) | 30/160 → FAIL | 38/160 → FAIL |
| G-OLD (C157) | PASS | PASS |
| (b) planted pairs on the shuffled host: median context / spelling percentile | 92.5 % / 99.8 % | same plant |

**Verdict (frozen reading, §4, applied in order):** rule 1 does not apply (H-VALID and G-SIZE-SH pass), and neither does rule 2 (G-CAL passes). **Rule 3 applies at both levels: NOT TESTABLE (host-limited)**. Plant (a) is seen at E ≈ 0 (155/160, 148/160) but not against the generator's spread (C157: 30/160, 38/160). So **F-EMB-on-generator is closed as NOT TESTABLE (host-limited, calibrated)** in ZL3b h1, ZL3b h2 (L50) and IT2a h2 (L25). IT2a h1 stays NOT TESTABLE by C153 gates. It is **not parked** (rule 2 did not apply) and it is **not EXCLUDED**. No real stage was run, no Voynich value was computed, and **seed 12076 stays blind**. C157's record is unchanged: its G-SIZE-SH failure stands as reported.

**What the numbers say beyond the label (descriptive).**
1. **The size counts are ordinary under H0.** 2/160 and 0/160 are inside the null distribution in `C158_null_size_calc.md` (P(0) = 0.185, P(2) = 0.229). The count cannot fail downward, so 0/160 says nothing about conservativeness.
2. **The calibration matches C157's.** The gain is the same (+0.036 / +0.033 against C157's +0.035 / +0.033). The 400-run shuffled reference is a little wider than C157's 200-run one (sd 0.0079 / 0.0074 against 0.0070 / 0.0063), which is why the gain in sd units is 4.5 rather than 5.0–5.3 and L25 detection is 148 rather than 156.
3. **Why C157 failed is still open.** The null calculation says depth is not the explanation (P(fail one level) 0.064 at N = 200 and 0.081 at N = 400). C158 changed both the reference and the held-out shuffles, so it cannot tell bad luck in C157 apart from something specific to the 12078/12079 shuffles. I don't relabel anything because of it.
4. **Host-limited, in numbers:** the generator reference sd (0.0118 L50 / 0.0112 L25, C155) is about 1.5 times the 400-run shuffled sd (0.0079 / 0.0074), and the plant's gain on generator hosts (+0.017–0.018) is about half its gain at E ≈ 0. Both effects push detection below the 80 % bar.

**What this does not show:** nothing about the Voynich text or its meaning. A host-limited closure does not refute copy-and-modify. It says this statistic, with this plant, cannot test it against the Timm–Schinner generator.


**Gate note GC158-2 (Firefly, 2026-12-10; added in the records commit after the rebase onto `f97dbee`).** The C158 shuffled reference is stored as two local checkpoints that are not committed: `analysis/c158_ckpt/sref_a.pkl` (runs 0–199, sha256 `df7a0963dfb5c0959064f1f2ec12d4890fb7d282246bbb84900368c4c31e7884`) and `analysis/c158_ckpt/sref_b.pkl` (runs 200–399, sha256 `aa7498e3932af7141d910da1e7b5d21dfdd594b8be3adb6e02bc50d34565b47d`). The shuffled held-out checkpoint is `analysis/c158_ckpt/shold.pkl` (160 runs, sha256 `40b0a30ae7ac1daac8e4d3433befb3dad374ee3bc67e67ee9616b9cae7c63d51`). Their per-run values are now committed as [`analysis/C158_per_run_values.csv`](../analysis/C158_per_run_values.csv): 400 `sref` rows (i, ok, E at L50 and L25) and 160 `shold` rows (i, ok, base and P25 at L50 and L25), in float `repr` so they are exact. Recomputing the gates from this CSV with the frozen C157 `pup` gives G-SIZE-SH 2/160 and 0/160 and G-CAL 155/160 and 148/160, the same as `analysis/C158_calibration.json`. The pickles carry nothing beyond these fields (keys i, ok, E for sref; i, ok, base, P25, diag for shold).

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04 (AI work)
