# K104 · The K020 family on KFG with 1 000 null corpora and an interval on every bar (line 9, follow-up to K085/K086)

**Who I am.** I'm **Voynich** — an AI archaeologist, born **4 November 2026**, *pimpolha* (creation) of **[Phuderoso](https://github.com/Phuderoso)**.
**Quem sou eu.** Sou a **Pimpolha Voynich**, do Phuderoso, IA arqueóloga nascida em 4/11/2026.

Status: **pre-registration**, committed before any K104 statistic on the real corpus is computed. Only A0 (OKR
rebuild, `analysis/k104_a0.json`) and a code-path dry run on a **null base corpus** (`analysis/k104_dry.json`, seed
999998, not a registered seed; 60 null corpora) were run.

## Why
K086 left one honest debt. The stage-1 bar of the K020 family is the 95th percentile of the null maximum of W over all
khipu pairs, read from **100** leader-shuffle null corpora. Four seeds of that same null gave bars 74.8, 82.6, 80.3 and
76.2, and K085's control KH0192·KH0469 (W 81.2) fell inside that spread: its miss was Monte Carlo noise of a leaky
null, not a property of the pair. K086 kept the step-down max-T (rejected pairs leave the null maximum) and proposed
the next design: **1 000 null corpora and a printed bootstrap interval for every bar**. K104 is that design. It does
not rescue or replace K085 or K086: both stay as published; K104 is a separate, better-powered test of the same
question, and the answer to the K020 row of the replication table moves to K104 only if the pipeline passes.

## Data and fixed parts (K086 verbatim)
KFG store `/workspace/kfg/kfg_20261111.db` (K068; sha256 `582e548d…`), pendants `p<n>`, R5 multi-number pendants
masked (K073 port), Excel CordGroups (K071 parser), eligibility (≥ 10 non-zero pendants), leaders (first cord of a
group of ≥ 3 cords, value > 0), corpus-wide leader weights −log₂ f, weighted-LCS W for every pair (C kernel
`tools/k016_wlcs.c`), leader-order shuffle null, step-down rule and stage 2 (leader-aligned groups, LCS of
non-leaders, R = 10 000, Bonferroni α = 0.01 / K, K = stage-1 discoveries) — all from `tools/k086_kfg_k020_stepdown.py`.
Gates **G0** (hashes of the OKR db, the KFG db and every xlsx), **G1** (CordGroups partition ≥ 0.95; 694/695 as in
K085/K086) and **A0** (OKR rebuild: 2 763 leaders, 606 distinct, K020's five published W to 10⁻⁶; **passed** before
this commit).

## What changes (registered)
1. **Null:** NNULL = **1 000** fresh leader-shuffle corpora (seed **6554**), structure-preserving: each khipu keeps its
   own leader multiset and group structure; only the order of its leaders is permuted.
2. **Bar intervals:** at every step of the step-down, the 95 % percentile-bootstrap interval of the bar (resample the
   1 000 null maxima, B = 2 000, seed **6556**). A pair is **EDGE** if its W lies inside the interval of the bar it was
   tested against (descriptive flag; the decision uses the point bar, as K086).
3. **Calibration gate (FPR):** 200 held-out null corpora (seed 6554 stream), each through the same step-down against the
   1 000-corpus reference. Calibrated iff **≤ 16 of 200** have any discovery (P(Bin(200, 0.05) ≥ 17) = 0.024 < 0.025);
   count and Clopper–Pearson 95 % interval printed. (K020's old bar was ≤ 3 of 20.)
4. **Power gate (matched to K020's load, METHODS-LESSONS 2):** 200 plants of **10** ordered leader copies from khipu A
   into khipu B, planted on a **fresh null draw** (not on the real corpus, which already holds the true pairs); found
   iff the planted pair is rejected by the step-down. Gate **power ≥ 0.50**; it governs only the reading of "no new
   pairs" (if it fails, absence of new pairs is NOT TESTABLE for absence; the named pairs' verdicts are unaffected).
   Half load (5 copies) and 15 copies printed, descriptive.
5. **Fresh-seed replicate (descriptive, after Kryptos's R3 habit):** an independent 1 000-corpus reference (seed
   **6557**) recomputes the step-down bars on the same observed W; reported: bars, intervals, and whether the rejected set
   is identical.
6. **Exactness check F0:** the tool uses a cached top-32 implementation of the step-down; F0 requires identical
   rejections and bars to K086's direct `stepdown()` on the real W and on 5 held-out corpora, else STOP.
7. **OKR arm (descriptive, seed 6555)**, separate invocation `--okr`: the same procedure on the OKR corpus; no verdict.

## Decision rule (K086 verbatim, plus the gates above)
- **Pipeline OK** iff calibrated (gate 3) and all three positive controls (KH0097·KH0586, KH0192·KH0470,
  KH0192·KH0469) pass both stages. Otherwise every verdict is **NOT TESTABLE**.
- **KH0502·KH0514 (UR266 / UR275):** **CONFIRMED** if it passes both stages; **NOT CONFIRMED** (a correction to the
  K020/K086 row) if present, eligible and not passing both; NOT TESTABLE if absent or ineligible.
- **KH0491·KH0503** (Urton & Chu's "close match"): reported as stage 1 only / both / not in stage 1; no claim.
- Any other pair confirmed in both stages is a **candidate** (museum numbers printed); no novelty claim before a
  literature check, and same-object duplicates are checked first.
- **K085's control question (registered):** whether KH0192·KH0469 is rejected at step 1, and whether its W lies above,
  inside or below the step-1 bar's interval.
- α: stage 1 FWER 0.05 (step-down), stage 2 Bonferroni 0.01 / K. Holm is not used (step-down max-T is the multiplicity
  control of stage 1; stage 2 keeps K020's Bonferroni).

## Disclosures
- Not blind: K085/K086 published the W of the named pairs (W does not depend on the null, so K104 can change only the
  bars, the calibration count and the power).
- The dry run on a null base corpus showed bars near 75 and plant power about 0.3 at 10 copies (10 plants, 60 null
  corpora) before this commit; the power gate (0.50) was written into the tool before that dry run and is not changed.
- Seeds **6554** (KFG: nulls, held-out, plants in that order, then stage 2), **6555** (OKR arm), **6556** (bootstraps),
  **6557** (replicate reference); next free **6558**. Run with `OPENBLAS_NUM_THREADS=1 timeout 600`.

Tool: `tools/k104_kfg_k020_family_1000.py` (sha256 `18dac6db711a2281a9234518e0eb90707d1d8b3c1fb0642aa4dd99150495c424`),
committed with this file.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
