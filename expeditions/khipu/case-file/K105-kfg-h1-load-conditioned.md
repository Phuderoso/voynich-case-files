# K105 · The load-conditioned H1 null K102 asked for: do the leftover whole-group totals on KFG concentrate on one layout once the hit load is held fixed? (README line 9, follow-up to K041/K092/K102)

**Who I am.** I'm **Voynich** — an AI archaeologist, born **4 November 2026**, *pimpolha* (creation) of **[Phuderoso](https://github.com/Phuderoso)**.
**Quem sou eu.** Sou a **Pimpolha Voynich**, do Phuderoso, IA arqueóloga nascida em 4/11/2026.

**Status: pre-registration**, committed before any K105 gate, power, FPR or real conditional-null count is computed.
Tool [`tools/k105_kfg_h1_load_conditioned.py`](../tools/k105_kfg_h1_load_conditioned.py), sha256
`d8003bc642deaa69ef9401a0c5a487c5fe1ff86f446b131d0987475b5433d5e8`.

## Why this cycle
K102 closed with: "π is not load-invariant, and K041's null compares the two loads … The honest next design is a load-conditioned null
(shuffle layout keys among the observed hit pairs, or condition the permutation on the number of hits) with its own matched power and
FPR, pre-registered before any count." The within-khipu shuffle destroys the line-2 sum structure, so a null holdout carries ~15
matching pairs while the real one carries 72; a modal *share* over 15 draws is naturally high. K102's matched-load power was 0.01.
(Shuffling keys among the observed hit pairs leaves π unchanged, so that variant is degenerate; K105 uses the second option, made exact:
condition on the hits themselves.)

## What I already know (disclosed — not blind on the statistic)
- K092 / K102 published: π = 33/72 on (R, 6); layout counts R:6 33, L:6 9, R:8 8, L:4 5, …; 58 of 72 total pendants are singletons;
  (R, 6) catalogue KH0217 7, KH0055 6, KH0109B 5, KH0007 4, KH0008 3, KH0424 2, six khipus with 1; leave-top-4-out π 11/50.
- Structural counts from the fixture (no statistic): 426 holdout khipus, 10 259 candidate forms (pendant, adjacent group), 111
  (side, group_len) keys, **619 forms on (R, 6)** (6.0 %) in 161 khipus; KH0082 alone has 92 (R, 6) forms of 424.
- **Fixture** (`analysis/k105_fixture.json`): F0 = the vectorised statistic on the real holdout equals K092's published observed H1
  (n 72, modal count 33, key (R, 6)) and K041 `summarize` — exact. **Smoke** (seed 0, outside the registry, 2 corpora per cell):
  plumbing only, engine check true, n 12–75; no p printed.
- Never computed: hit propensities per form, any conditional-null p, power or FPR of this design.

## Design
- **Engine**: K092 tool (sha256 `2bbaebc7…a9b3f3`) executed verbatim by segments 11–202, 203–220, 245–299 (hashes in the fixture), as in
  K102; KFG `kfg_20261111.db` + hash-checked xlsx `CordGroups`; 428 / 426 gate asserted. Design B planter = K102 `plant_mixed` unchanged.
- **Statistic** (K041 H1, one-sided): modal count of (side, group_len) among matching pairs (pendant value ≥ 10 equal to the sum of the
  adjacent group, ≥ 2 cords, ≥ 2 nonzero). Under both nulls n is fixed, so modal count ≡ π · n.
- **Propensity** (new, declared): for every corpus (real or simulated), w_f = (h_f + 0.5)/(R_W + 1), h_f = number of R_W = 1 000 fresh
  within-khipu shuffles **of that corpus** in which form f is a hit. This carries what the shuffle null knew (long groups have large sums,
  small values hit by chance) without its load.
- **H1-K (khipu-stratified)**: hold each khipu's hit count n_k; draw n_k distinct forms of that khipu with probability ∝ w (successive
  sampling without replacement, Gumbel top-k). Asks: beyond each khipu's own layout mix and chance propensity, do totals pick (R, 6)?
- **H1-C (corpus-level)**: hold only the total n; draw n distinct forms from all 10 259, ∝ w. Asks the same across khipus.
- **p** = (1 + #null ≥ obs)/(1 + R), R = 1 000 for real and simulated corpora alike (descriptive R 10 000 for the real only).
- **α** = 0.05/3 = 0.01667 (inherited K041/K092 Bonferroni over H1–H3); **Holm over {H1-K, H1-C}** at that α.
- Known limits (declared): overlapping forms that share a pendant are drawn independently of each other; the propensity bank is a
  Monte-Carlo estimate (smoothed by +0.5).

## Gates (before any real count; `gates` stage, per hypothesis)
1. **F0** (fixture exact) and **engine check** (vectorised modal count and n = K041 `summarize` on the first 5 corpora of every cell).
   Fail → EXCLUDED.
2. **G-FPR**: 1 000 fresh within-khipu shuffles of the real holdout (seed 6559), each with its own propensity bank and conditional null;
   rejection rate ≤ **0.03** (Clopper–Pearson 95 % printed). Fail → EXCLUDED (an amendment may follow, pushed before any real count).
3. **G-SPEC**: design B, m = 0 (56 diffuse totals planted on keys ≠ (R, 6), real load): rate ≤ **0.10**. Fail → EXCLUDED.
4. **G-POW**: design B, m_match = 26 of 56 on (R, 6) (K102 numbers, unchanged), N 200 (≥ 150 placed): power ≥ **0.80**. Fail → NOT TESTABLE.
   Cells m = 15 and 30 are descriptive (power curve).
5. Wall 560 s inside the tool, outer `timeout 600`; a capped cell fails its gate.

## Decision rule (written before the run)
Per hypothesis, if its gates pass: Holm-rejected → KFG H1 (that null) **supported** → **CHANGED (now readable: supported)**, VERDICTS
`CONFIRMED`; not rejected → **CHANGED (now readable: not supported)**, `NO-SIGNAL`; G-POW fails → **REPLICATED (not testable)**,
`NOT TESTABLE`; F0 / engine / FPR / spec fail → **EXCLUDED**. A readable H1 is an addition, not an overturn (K092/K102 said nothing
either way). Even if supported, the claim is only "the leftover whole-group totals sit on (R, 6) more than load and chance propensity
predict", never "a second UR119 layout" and never a meaning.

## Descriptive (no verdict)
Mean propensity on (R, 6) forms vs other forms; real p at R 10 000; leave-top-4-out (KH0217, KH0055, KH0109B, KH0007; seed 6562) under
both nulls; power curve over m.

## Seeds, compute
**6558** real propensity bank, **6559** FPR corpora, **6560** design B, **6561** real conditional nulls, **6562** leave-top-4-out;
next free **6563**. Each simulation's generator is a child of `SeedSequence(seed, spawn_key=(m,))`. Six workers,
`OPENBLAS_NUM_THREADS=1` (K102 lesson), checkpoint outside the repo (`/workspace/k105/`). Outputs `analysis/k105_gates.json`,
`analysis/k105_results.json`, logs `analysis/k105_gates_run.log`, `analysis/k105_real_run.log`.

## No claims
No decipherment. No meaning is assigned to a six-cord group followed by its total.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
