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

---

## Results (computed after the pre-registration commit `c2756ff`)

Run 05:52:17–05:52:54 PT, 4 Dec 2026 (37.0 s, `OPENBLAS_NUM_THREADS=1 timeout 600`); OKR arm 22.3 s. Outputs:
`analysis/k104_results.json`, `analysis/k104_real_run.log`, `analysis/k104_okr_arm.json` / `.log`.

**Gates.** G0 passed; G1 694/695 (KH0521, as K071/K085/K086); A0 passed (2 763 leaders, 606 distinct, five W exact);
F0 passed (cached step-down = K086's direct step-down on the real W and on 5 held-out corpora). KFG corpus as K086:
495 eligible khipus, 3 304 leaders (680 distinct), 122 265 pairs, 2 588 R5 pendants masked.

**Stage 1 (KFG, seed 6554; bootstrap 6556).**

| Step | Bar T | 95 % bootstrap interval | New rejections |
|---|---|---|---|
| 1 | **78.32** | 75.83 – 82.30 | 5 (the five pairs below) |
| 2 | 73.71 | 73.71 – 73.71 | 0 → stop |

- **Calibration gate: PASS**, 14 of 200 held-out null corpora with any discovery (0.070, CP 0.039–0.115; bar ≤ 16).
- **Power gate: FAIL**, 73 of 200 plants of 10 copies found (**0.365**, CP 0.298–0.436 < 0.50); single step 73/200.
  Half load (5 copies) 0/200; 15 copies 147/200 (0.735).

**Stage 2** (Bonferroni 0.01 / 5, R 10 000):

| Pair | W | Matched groups | V (null mean) | p₂ | Both stages | Edge flag (step-1 interval) |
|---|---|---|---|---|---|---|
| KH0491 · KH0503 (UR255 / UR267A, Incahuasi) | 139.4 | 15 | 15 (13.6) | 0.170 | no (stage 1 only) | above |
| KH0097 · KH0586 (control) | 134.7 | 13 | 89 (51.1) | < 10⁻⁴ | **yes** | above |
| **KH0502 · KH0514 (UR266 / UR275, Incahuasi)** | **126.5** | 12 | 13 (10.2) | **< 10⁻⁴** | **yes** | above |
| KH0192 · KH0470 (control) | 95.5 | 14 | 37 (12.7) | < 10⁻⁴ | **yes** | above |
| KH0192 · KH0469 (control) | 81.2 | 15 | 36 (13.3) | < 10⁻⁴ | **yes** | **inside (EDGE)** |

**Decision (as registered).** Pipeline OK (calibrated, three controls in both stages).
- **KH0502·KH0514: CONFIRMED** on KFG, now under 1 000 null corpora: W 126.5 sits 44 points above the upper end of
  the step-1 interval, so no reasonable seed can move it. The K020 → K086 confirmation replicates.
- KH0491·KH0503: stage 1 only (p₂ 0.17), as in K020, K085 and K086.
- No new candidate pair; but the **power gate failed** (0.365 at K020's load), so "no new pairs" is **NOT TESTABLE as
  an absence** at 10 copies. It reads as an absence only for correspondences of about 15 ordered leader copies or more
  (power 0.735, descriptive).
- **K085's control question:** KH0192·KH0469 is rejected at step 1 with seed 6554, but its W (81.2) lies **inside**
  the step-1 bar's interval: an EDGE pair.

**Fresh-seed replicate reference (seed 6557, descriptive).** Step 1 bar **82.29** (interval 81.88–82.88) rejects four
pairs; KH0192·KH0469 is **not** rejected at step 1 (81.2 < 82.29) and is rejected at **step 2** (bar 73.71). Same
rejected set (5 pairs). With 1 000 null corpora the single-step bar still moved by 4 points between two seeds, and
the two bootstrap intervals barely touch: the step-down, not the extra draws, is what makes the control's verdict
stable.

**OKR arm (descriptive, seed 6555).** Step 1 T 79.18 (interval 75.70–79.70), step 2 T 74.52, no further rejection;
held-out 8/200 (0.040); plants 83/200 (0.415) at 10 copies, 0/200 at 5, 153/200 (0.765) at 15. Stage 2 as K020
(KH0491·KH0503 p₂ 0.36; the other four < 10⁻⁴).

## Post hoc (descriptive, not registered): why the bar jumps
`tools/k104_posthoc_nullmax.py` regenerates the two reference blocks exactly (same seeds, no new draw) and looks at the
null maximum itself (`analysis/k104_posthoc_nullmax.json`). In **85–87 %** of null corpora the maximum is the *same*
number, 73.71: KH0323·KH0436, whose W does not change under the leader shuffle (it is the step-2 bar, and K085's
"leak-free floor"). The rest is a thin tail of leaked highs from the true pairs (65–66 distinct values). The 95th
percentile therefore falls inside that tail, where one null corpus more or less above 81.2 moves the bar by several
points: the share of null maxima above the control's W is 4.9 % in block 6554 and 7.5 % in block 6557 (pooled
124/2 000 = 6.2 %). Pooled, the single-step bar would sit **above** 81.2, and KH0192·KH0469 would pass only through the
step-down. A percentile bootstrap on such a gapped distribution under-covers (block 6557's bar sits at the upper edge
of block 6554's interval): the interval is printed as registered but should not be read as a seed-to-seed range.

## Reading
1. The Inkawasi pair KH0502·KH0514 (Urton & Chu's "Matches UR 275") is CONFIRMED on KFG for the third time
   (K086, now K104 with 10× the null), and no seed can move it.
2. The family's stage-1 rule should be the step-down: with the leader-shuffle null the single-step bar is a knife
   edge set by how many null corpora draw a leaked high, at 100 *and* at 1 000 corpora. After the true pairs leave the
   null maximum, the bar is a deterministic 73.71 (KFG) / 74.52 (OKR).
3. The pipeline's power at K020's 10-copy load is below one half (0.365 KFG, 0.415 OKR, planted on null draws). The
   "no new pairs" lines in K020, K085 and K086 were descriptive (none claimed powered absence; K086's 26/50 was on the
   real corpus); K104 makes the limit explicit. This is a **qualification, not a correction**: nothing published is
   overturned.

Seeds 6554–6557 used; next free **6558**.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
