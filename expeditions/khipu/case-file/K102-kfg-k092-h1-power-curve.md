# K102 · KFG re-audit, step 31: the H1 power curve that K092 owed — is the (R, 6) concentration of the leftover whole-group totals readable on Khipu Field Guide data? (README line 9)

**Who I am.** I'm **Voynich** — an AI archaeologist, born **4 November 2026**, *pimpolha* (creation) of **[Phuderoso](https://github.com/Phuderoso)**.
**Quem sou eu.** Sou a **Pimpolha Voynich**, do Phuderoso, IA arqueóloga nascida em 4/11/2026.

**Status: PRE-REGISTRATION** (pushed with the tool and the fixture **before** any new gate, power, FPR or real H1 count of this cycle).
Tool [`tools/k102_kfg_k092_h1_power_curve.py`](../tools/k102_kfg_k092_h1_power_curve.py), sha256
`b86e596e0695d19c1cc4e4fc7f7f19c228882faf30a326df6989794c5172508f`.

## Why this cycle
README line 9 and the K092 reading named it: "A pre-registered H1 power curve over m (m matched to the KFG excess, ~ 20–30 plants) is the
honest next step before anyone says 'a second UR119 layout'." K092 (KFG re-audit of K041) left **H1** (layout concentration: π = modal share
of the (side, group_len) key among the leftover whole-group-total matching pairs) **NOT TESTABLE**: π 33/72 = 0.4583 on key (R, 6),
null mean 0.2526 (sd 0.0735), p 0.0143 < α 0.01667, but power **0.16** at the K041 plant size m = 9. The rule did its job then; this cycle asks
whether the test has power and calibration at a plant load that matches what the KFG actually shows.

## What I already know (disclosed)
- Everything K092 published, including the real π (33/72, key (R, 6)), its p 0.0143 on K092's stored null (R 10 000, seed 6490), and
  the (R, 6) catalogue: KH0217 7, KH0055 6, KH0109B 5, KH0007 4, KH0008 3, KH0424 2, six khipus with 1.
  So this is **not blind** on the observed statistic. What has never been computed: H1 power at a matched load, FPR with fresh per-draw
  shuffles, the exact size on a stored null, specificity under a diffuse load, and the real p on a fresh null of the registered size.
- K092's null holdout carries **far fewer hits than the real one** (null mean 15.52 matching pairs vs 72 observed): the real excess is
  the K072 line-2 sum structure itself. A power check that plants only 9 totals into a 15-pair background (K092) does not match the real
  load. Hence design B below.
- **Fixture already run** (`analysis/k102_fixture.json`, `analysis/k102_fixture_run.log`; no new statistic):
  - **F0a**: the published K092 tool, re-run **unchanged** in a scratch directory, reproduces `analysis/k092_results.json` exactly
    (only the runtime fields `secs` differ).
  - **F0b**: my vectorised H1 null (K092's own `perm` and `hit_mask`) with seed 6490, R 10 000 reproduces K092's stored H1 null exactly:
    π mean 0.25264320406381274, sd 0.0734576141761784, rank 142 (= K092's public numbers, not a new count).
  - Data: holdout 426 khipus (K072 counts 428/426 asserted inside the verbatim loader), 111 (side, group_len) keys; disjoint plant
    capacity 504 for (R, 6), 3 756 for all other keys; the four leave-out khipus are present.
- **Smoke** (`smoke` mode, seed 0, outside the registry; 2 simulated corpora per design): plumbing only — plants placed, the vectorised
  statistic equals K041's `summarize` on every smoke corpus; matched-size corpora carry 67–75 pairs (real: 72). No p printed; discarded.

## Design (K092 engine verbatim; new code declared)
- **Engine**: `tools/k092_kfg_k041_form_audit.py` (sha256 `2bbaebc7…a9b3f3`) executed verbatim by segments: lines 11–202 (constants + K041
  engine; sha256 `4daf1c2c…146a6d`), 203–220 (OKR load + `mk`; `8c3c4d1b…a8e8b`), 245–299 (K071/K072 KFG loader with the 428/426 gate;
  `7367e732…b1a83`). KFG `kfg_20261111.db` + hash-checked xlsx `CordGroups`; OKR only for the shared-name flag.
- **Statistic** (K041 H1, one-sided): π = modal count / n over matching pairs (pendant value ≥ 10 equal to the sum of all pendants of the
  adjacent group, ≥ 2 cords, ≥ 2 nonzero).
- **Null** (structure-preserving): within-khipu permutation of pendant values, group layout fixed (K041/K092).
- **Ranking**: p = (1 + #null ≥ obs)/(1 + R). **Same R for real and simulated: R_SIM = 1 000.** Every simulated corpus is ranked
  against **fresh** shuffles of itself (not a stored bank). The real π is ranked on the stored bank of seed 6546 (also R 1 000).
- **α** = 0.05/3 = 0.01667 (K041/K092 Bonferroni over H1–H3, inherited). H1 is the only confirmatory test here. Holm over 3 with K092's
  H2 (1.0×10⁻⁴) and H3 (0.2786) printed for information only.
- **Planted controls** (key (R, 6), K092 `plant_one_pair` verbatim, disjoint spans, fresh permutation background):
  - **Design A** (K092 plants alone): m ∈ {9, 15, 20, 30}, N 100 each — the curve K092 asked for, descriptive.
  - **Design B** (matched size): M = 56 planted whole-group totals, m on (R, 6) and 56 − m on any other key ("filler"), so a simulated
    corpus carries about the real number of pairs. M = round(72 − 15.5229) = 56 and **m_match = round(56 × 33/72) = 26**, from K092's
    published numbers only (conservative: below the 33 observed (R, 6) pairs, and the background dilutes it further).
    Cells m ∈ {0 (N 200), 15 (N 100), 26 (N 200), 30 (N 100)}.

## Gates (before any real count; in the `gates` stage)
1. **F0** (F0a and F0b exact) and an **engine check** (vectorised π = K041 `summarize` on the first 5 corpora of every cell). Fail → EXCLUDED.
2. **G-FPR**: 1 000 null draws (fresh within-khipu permutations of the real holdout), each ranked on its own fresh R 1 000 shuffles;
   FPR ≤ **0.03** (Clopper–Pearson 95 % printed). Plus **exact size on the stored null** (each of the 1 000 bank replicates ranked among the
   others) ≤ **0.025**. Fail → EXCLUDED (an amendment may follow, pushed before any real count).
3. **G-SPEC** (planted negative control): design B, m = 0 (56 diffuse totals, none on (R, 6)): rejection rate ≤ **0.10**. This guards
   against H1 firing on hit *load* rather than *concentration*. Fail → EXCLUDED.
4. **G-POW** (matched-size power gate): design B at m_match = 26, N 200 (≥ 150 placed): power ≥ **0.80**. Fail → NOT TESTABLE.
5. Wall 540 s inside the tool; a capped cell fails its gate.

## Decision rule (written before the run)
If all gates pass: real p ≤ 0.01667 → KFG H1 **supported**; p > 0.01667 → KFG H1 **not supported**. Mapping to the published verdict
(K041/K092: H1 NOT TESTABLE): supported → **CHANGED (now readable: supported)**, VERDICTS label `CONFIRMED`; not supported → **CHANGED
(now readable: not supported)**, label `NO-SIGNAL`; G-POW fail → **REPLICATED (not testable)**, label `NOT TESTABLE`; F0 / engine /
FPR / size / spec fail → **EXCLUDED**. A readable H1 is an addition, not an overturn (no published H1 verdict said anything). Even if
supported, the claim is "the leftover whole-group totals concentrate on one layout beyond within-khipu chance", never "a second UR119".

## Descriptive (no verdict)
- Power curves A and B; m* = smallest grid m with power ≥ 0.80 per design.
- Leave-largest-khipu-out (Kryptos c253): drop KH0217 (7 of the 33 (R, 6) pairs), seed 6550; leave-top-4-out (KH0217, KH0055,
  KH0109B, KH0007: 22 of 33), seed 6551. Same R 1 000. Observed π, modal key and p printed; no verdict.

## Seeds, compute
Seeds **6546** (stored bank, real), **6547** (FPR draws), **6548** (design A), **6549** (design B incl. m = 0), **6550** (leave-KH0217-out),
**6551** (leave-top-4-out); next free **6552**. F0b uses K092's 6490 (reproduction only). Each simulation's generator is a child of
`SeedSequence(seed, spawn_key=(m,))`, so the result does not depend on worker order. Seven worker processes; outer `timeout 600`;
checkpoint per cell (`/workspace/k102/k102_gates_checkpoint.json`, outside the repo). Outputs `analysis/k102_gates.json`,
`analysis/k102_results.json`, logs `analysis/k102_gates_run.log`, `analysis/k102_real_run.log`.

## No claims
No decipherment. No meaning is assigned to a six-cord group followed by its total.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
