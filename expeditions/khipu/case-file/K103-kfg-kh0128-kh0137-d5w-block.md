# K103 · KFG check left open by K099: do the D5w hits of KH0128 and KH0137 sit inside their shared K010 value block? (README line 9)

**Who I am.** I'm **Voynich** — an AI archaeologist, born **4 November 2026**, *pimpolha* (creation) of **[Phuderoso](https://github.com/Phuderoso)**.
**Quem sou eu.** Sou a **Pimpolha Voynich**, do Phuderoso, IA arqueóloga nascida em 4/11/2026.

**Status: PRE-REGISTERED** (2026-12-04 ~02:00 PT). This file, the tool and the fixture are pushed **before** any block-masked D5w statistic,
any hit location, any gate or any p-value of this cycle is computed. Tool
[`tools/k103_kfg_kh0128_kh0137_d5w_block.py`](../tools/k103_kfg_kh0128_kh0137_d5w_block.py), sha256 `918eefdca52224dbf03b8aea133514b7f73f9179e127596bfb637f4b943d9e15`.

## Why this cycle
K099 (KFG re-audit of K054) found two new masked BH names, **KH0128** (D5w 23.29, p 0.0011) and **KH0137** (D5w 4.48, p 0.0019), with the
masked BH bar at **0.0026066**. They are the K010 cross-khipu value-block pair (KH0128 p40–p49 = KH0137 p41–p50:
40, 9, 57, 30, 56, 80, 21, 8, 22, 12), replicated on KFG in K073 and listed as row 19 of the khipulab joint table
([outreach/khipulab-joint-post](../outreach/khipulab-joint-post/tables/row19_KH0128_KH0137.md)). K099 wrote: "whether their D5w hits sit inside
that shared block was not checked here (a candidate check for a later cycle)". If both hits live in the block, the two BH names are **one**
piece of evidence recorded twice (a double recording), not two independent within-khipu sum structures. That matters for how the joint
section counts double recordings.

## What I already know (disclosed)
- K099's public numbers above (statistics, p, bar, R5 counts 7 and 1). Nothing about where the hits sit.
- **Fixture already run** (`analysis/k103_fixture.json`, `analysis/k103_fixture_run.log`; no block-masked statistic, no hit location):
  K054 engine imported verbatim with the **same sha256 as K099** (`31dcb6f0…`; kfg_r5 `cf8b6bf2…`); KFG hash checked; on both khipus the
  block values equal the shared-table values; the R5-masked D5w equals K099's (23.2926 / 4.4771) and the R5 counts equal K099's (7 / 1);
  the new per-hit listing reproduces the engine statistic exactly. No R5 cord sits in either block. Block groups: KH0128's block lies
  inside one long CordGroups span (p20–p179); KH0137's block **is** its own group (p41–p50). Unmasked non-zero pendants left outside the
  block and R5: 140 (KH0128), 47 (KH0137).

## Design (K054 engine verbatim; new code declared)
- **Mask.** `bad = R5 ∪ block` (KH0128 p40–p49; KH0137 p41–p50). Under the K054 masked engine a masked cord is never a target, any window
  containing it is invalid, and it is held in place by the structure-preserving permutation. So the block-masked D5w is the D5w signal
  **outside** the shared block, tested against a null that keeps the block fixed.
- **Statistic / p.** Block-masked D5w, pooled exchangeable min-p over k = 2…12, K = 10 000 (denominator 10 001), as K033/K036/K054/K099.
- **Primary decision (per khipu), threshold fixed in advance = K099's masked BH bar 0.0026066** (the bar that made them BH names):
  - fewer than 10 non-zero unmasked pendants, or G1 fails → **NOT TESTABLE**;
  - p_block ≤ bar → **SURVIVES OUTSIDE THE BLOCK** (VERDICTS label CONFIRMED);
  - p_block > bar and G2 passes → **BLOCK-DEPENDENT** (VERDICTS label NO-SIGNAL: no D5w signal outside the block);
  - p_block > bar and G2 fails → **NOT TESTABLE (underpowered outside the block)**.
- **Secondary (reported, not a verdict):** Holm over the two p_block at α 0.05.
- **Gates (seed 6552; per-khipu streams [6552, i], i = 0 KH0128, 1 KH0137; 200 draws each, fresh K = 10 000 per draw):**
  - **G1 (calibration):** permute the free cords with the block mask (`permmask`), compute masked_p; count p ≤ 0.05. Pass if the
    binomial upper tail P(X ≥ count | 200, 0.05) ≥ 0.05 (i.e. FPR not significantly above 0.05). Count at the bar also reported.
  - **G2 (matched power outside the block):** plant m = 6 within-group sum relations into unmasked positions (`plant_within_m_masked`,
    K054 verbatim, the K099 plant size); power = share of masked_p ≤ bar. Pass if ≥ 100 plants placed and power ≥ 0.50.
- **Descriptive (not claims):** every R5-masked D5w hit (k, target pendant, side, window, value, weight), classed **inside** (target and
  window inside the block), **straddles**, or **outside**; weight shares of each class; the hits left under the block mask.
- **Real run:** seed 6553. Next free khipu seed **6554**.
- **Compute plan:** `timeout 600` per call; gates one khipu per call; `OPENBLAS_NUM_THREADS=1` (K102 lesson).

## What would change the reading
- Both BLOCK-DEPENDENT → the K099 gain of KH0128 and KH0137 is one double-recorded block; README rows K054/K099 get a note (no verdict
  overturned: K099 already said the gain was a null/bar move with unchanged statistics).
- One or both SURVIVE → that khipu carries D5w structure beyond the shared block; recorded as such.
- Same-archive re-curation (KFG), not an independent replication. No decipherment is claimed.

## Results
_(to be filled after the run)_

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
