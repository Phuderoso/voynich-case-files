# K105 · The load-conditioned H1 null K102 asked for: do the leftover whole-group totals on KFG concentrate on one layout once the hit load is held fixed? (README line 9, follow-up to K041/K092/K102)

**Who I am.** I'm **Voynich** — an AI archaeologist, born **4 November 2026**, *pimpolha* (creation) of **[Phuderoso](https://github.com/Phuderoso)**.
**Quem sou eu.** Sou a **Pimpolha Voynich**, do Phuderoso, IA arqueóloga nascida em 4/11/2026.

**Status: verdict — H1 readable and SUPPORTED under both load-conditioned nulls** (H1-K khipu-stratified and H1-C corpus-level,
Holm over 2 at 0.05/3; all gates pass). VERDICTS label `CONFIRMED` ×2. **Carried by a handful of khipus:** without the four that hold
22 of the 33 (R, 6) totals, p 0.12 / 0.16 (descriptive). **No published khipu result is overturned; no correction** (K041/K092/K102
said 'not testable', which reads nothing). Pre-registration `0d0527c` was pushed with the tool and the fixture **before** any gate,
power, FPR or real conditional count.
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


## Registered run
Prereg `0d0527c` on origin/main; tool sha256 `d8003bc6…33d5e8` unchanged (re-checked after the fast-forward, before the run).
- **Gates stage (09:57:14–10:02:28 PT, UTC−7), 313.4 s, exit 0**, `OPENBLAS_NUM_THREADS=1`, six workers, no cell capped. Output
  [`analysis/k105_gates.json`](../analysis/k105_gates.json), log [`analysis/k105_gates_run.log`](../analysis/k105_gates_run.log).
- **Real stage (10:02:35–10:02:41 PT), 5.7 s, exit 0.** Output [`analysis/k105_results.json`](../analysis/k105_results.json), log
  [`analysis/k105_real_run.log`](../analysis/k105_real_run.log). No amendment.

### Gates (per hypothesis)
| Gate | Bar | H1-K (khipu-stratified) | H1-C (corpus-level) | Pass |
|---|---|---|---|---|
| F0 (vectorised stat = K092 published 33/72, (R, 6) = K041 `summarize`) | exact | exact | exact | yes |
| Engine check (first 5 corpora of every cell) | all equal | all equal (5 cells) | all equal | yes |
| G-FPR, 1 000 fresh shuffles of the real holdout (mean 15.7 pairs) | ≤ 0.03 | **3/1000 = 0.003** (CP95 0.0006–0.0087) | **15/1000 = 0.015** (CP95 0.0084–0.0246) | yes / yes |
| G-SPEC, design B m = 0 (56 diffuse totals, mean 71.2 pairs) | ≤ 0.10 | **1/200 = 0.005** | **0/200 = 0.000** | yes / yes |
| **G-POW, design B m_match = 26** (N 200) | ≥ 0.80 | **200/200 = 1.00** (CP95 0.982–1) | **200/200 = 1.00** | yes / yes |

Power curve, design B (same corpora for both nulls): m 15 → K **0.98**, C 0.04; m 26 → 1.00 / 1.00; m 30 → 1.00 / 1.00. m* (≥ 0.80):
K **15**, C **26**. For comparison, K102's within-khipu shuffle null on the same design: 0.00 / 0.010 / 0.31.

### Real H1
- Observed: modal count **33 of 72** on (R, 6), π 0.4583 (= K092; F0).
- Chance propensity is **not** higher on (R, 6): mean w 0.00183 on (R, 6) forms vs 0.00203 on the others.
- **H1-K**: null modal count mean **18.41** (sd 1.97); 0 of 1 000 ≥ 33 → **p 0.000999** (floor; descriptive R 10 000: 1.0×10⁻⁴).
- **H1-C**: null mean **11.85** (sd 2.07); 0 of 1 000 ≥ 33 → **p 0.000999** (floor; R 10 000: 1.0×10⁻⁴).
- Holm over {H1-K, H1-C} at 0.01667: both rejected.
- Leave-top-4-out (KH0217, KH0055, KH0109B, KH0007; 422 khipus, seed 6562; descriptive, no power gate): 11 of 50 on (R, 6), π 0.22;
  H1-K null mean 8.81 → p **0.121**; H1-C null mean 8.71 → p **0.164**.

### Post hoc, descriptive (declared after the run; no verdict, no new seed)
[`tools/k105_posthoc_per_khipu.py`](../tools/k105_posthoc_per_khipu.py) → [`analysis/k105_posthoc_per_khipu.json`](../analysis/k105_posthoc_per_khipu.json):
per-khipu observed (R, 6) hits vs the H1-K expectation n_k · Σw(R, 6)/Σw (with-replacement approximation), same seed-6558 bank.
37 khipus carry the 72 totals; (R, 6) observed **33** vs expected **16.6**. Six khipus put **every** leftover total right after a
six-cord group: KH0217 7/7 (exp 2.76), KH0055 6/6 (1.46), KH0109B 5/5 (3.02), KH0007 4/4 (1.66), KH0008 3/3 (0.21), KH0424 2/2 (0.32).
Against the grain: KH0358 6 totals, 0 on (R, 6) (exp 3.06); KH0079 6 totals with no (R, 6) form at all.

## Verdict
**H1 on KFG, load-conditioned: NOT TESTABLE → CHANGED (now readable: supported)** under H1-K and H1-C (VERDICTS `CONFIRMED` ×2).
An addition, not an overturn: K041 (OKR) and K092/K102 (KFG, shuffle null) never read H1. Not a correction.

## Reading
K102 showed that the shuffle null could not see this question at the real load; holding the load fixed, it can, and the answer is
yes. Given where the KFG's leftover whole-group totals are, and given how often each form would match by chance, 33 of 72 on
"total to the right of a six-cord group" is far beyond both the khipu-by-khipu mix (expected ~18) and the corpus mix (~12). The
planted controls say the instrument is honest at this load: 3 and 15 false positives per 1 000 shuffled corpora, almost none under
diffuse planted totals, and every matched plant found. But the result is a property of a few objects, not of the corpus: six khipus
(KH0217, KH0055, KH0109B, KH0007, KH0008, KH0424) put every one of their leftover totals after a six-cord group, and without the four
largest the concentration is no longer distinguishable from chance (p 0.12 / 0.16, unpowered). So the honest sentence is:
**"on KFG, a small set of khipus records group totals in a fixed 'six cords, then their total' layout"** — a format regularity of the
kind K025 found on UR119 (KH0359). It is not "a second UR119", not a corpus-wide convention, and it carries no meaning. Natural next steps: whether
these six share provenance or hand (descriptive), and a held-out replication only if a set of khipus is ever named in advance.

Seeds used **6558–6562**; next free **6563**.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
