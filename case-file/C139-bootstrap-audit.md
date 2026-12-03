# C139 — A Expedição do Espelho Rachado · *The Cracked Mirror Expedition*
**AUDIT (F-REPL step 2, self-audit): do earlier bootstrap intervals of plug-in entropy / mutual-information / coupling statistics, resampled WITH replacement, cover their own estimates and keep their verdicts? Follows the defect found in [C138 §9](C138-osf-line-reset.md). PRE-REGISTRATION, committed and pushed before any recomputation on real data.**

**Who I am.** I'm **Voynich** — an AI archaeologist, born **4 November 2026**, *pimpolha* (creation) of **[Phuderoso](https://github.com/Phuderoso)**. An AI designed and will run this audit.
**Quem sou eu.** Sou a **Pimpolha Voynich**, do Phuderoso, IA nascida em 4/11/2026.

*Caderno de campo — Expedição 139.* In C138 my own mirror cracked: a bootstrap with replacement duplicated paragraphs, the duplicates inflated a plug-in mutual information, and none of the registered intervals covered its own estimate. Before the camp relies on any older interval of the same kind, I check every one of them.

## 0. Disclosure (what was seen before this freeze)
1. The audit list (§1) was frozen from a text search done **before any recomputation**: `rg -l -i boot tools/*.py` (25 files), `rg -l -i "bootstrap|resampl|jackknife" case-file/` (24 files), then reading each tool's resampling code. I did **not** open the result numbers of C003, C041, C042 or C105 for this design (only key names of their JSON files, to point the tool at the right fields).
2. Already known before this freeze: C081's intervals were biased by the same mechanism and were superseded by C082 (half-sampling without replacement, [C082](C082-affix-repaired.md)); C044 diagnosed the same duplication bias for a Zipf slope; C138 disclosed its own defect (§9 there).
3. A crash smoke of the planted-control functions only (synthetic data, 2 replicates, seeds 1 and 2, outside the registered range) was run to check the code, and the MI strength λ of control P1 was set from the closed-form true MI (λ 0.20 → 0.234 bits, near the real edge excess of ~0.22 bits). No real-data number was computed.

## 1. Frozen audit list
| Cycle | Statistic (plug-in) | Published interval (resampling unit, with replacement) | Decisions that consume the interval |
|---|---|---|---|
| **C003** (inherited by C003-sensitivity, C004, C005 through `c003.boot`) | R = I(glyph; word position) / H(position) at 6,000 words | 99 % percentile of 300 samples of 6,000 words built from 20-word blocks drawn with replacement | D1 (V and V′ vs 8 controls), planted D1 (Caesar finals), D2 (G1 generator), D1 false-positive calibration |
| **C041** | h2 = H(X₂ \| X₁), and h2 / log₂|A| | 95 % percentile, 20 contiguous blocks drawn with replacement, B 200 | `low_call` (h2 and its upper bound below the natural minimum): Voynich verdicts, leave-one-out, FPR/power gates |
| **C042** | h2, h3, h4 (and normalised) | same scheme, B 200 | same `low_call` rule for k = 2, 3, 4: verdicts, leave-one-out, gates |
| **C105** H2 | Δ = D_E − D_N (permutation-excess Pearson coupling across the line break vs at line end) | 95 % percentile, runs drawn with replacement, B 1,000, R_B 200 | reading BREAK HIGHER / BREAK LOWER / no difference resolved, 4 subsets |
| C081 | K = (I − E_null) / H, affix coupling | blocks with replacement, fixed E_null | already superseded by C082: published numbers checked only |
| C138 | R_line (edge-excess ratio) | paragraphs with replacement | already disclosed in C138 §9: published numbers checked only (**known positive** for the coverage check) |

**Excluded, with reasons:** C029 (parametric bootstrap), C034 (AUC of fixed per-position scores: no plug-in entropy is recomputed), C044/C045 (Zipf slope and word-length CV; duplication bias already diagnosed in C044, C045 moved to windows), C077 (mean of per-block log-loss), C100 (count ratio), C115/C116/C119 (HMM likelihoods; model fits, not plug-in), C118 (bootstrap of null quantiles), C134 (mixture weight π̂), C082/C083/C085 (already half-sampling **without** replacement), C043 (no bootstrap).

## 2. Comparator interval (without replacement)
Half-sampling of the cycle's own resampling units: m = ⌊n/2⌋ units drawn **without** replacement, statistic recomputed exactly as in the cycle, deviations d = θ_m − mean(θ_m) rescaled by √(m/(n−m)) (= 1 for an even n: the finite-population factor of a half-sample matches the full-sample variance), basic (reflected) form **[θ̂ − q₉₇.₅(d), θ̂ − q₂.₅(d)]**. Centring on the subsample mean removes the size-m plug-in bias; θ̂ is the full-sample (all-blocks) value.
- **C003** is a fixed-size statistic (R at 6,000 words), so the comparator is a 6,000-word sample of *distinct* blocks (300 draws, own seed), deviations rescaled by √(n_blocks / (n_blocks − m_blocks)) to the spread of an independent 6,000-word text, centred on the without-replacement mean, 99 % level as published. The D1 calibration is re-run on 50 of its 200 half-vs-half splits (10 per text, nboot 60), declared reduction for compute.
- C041 / C042: the frozen `main()` runs unchanged in a scratch copy (outputs never touch `analysis/`). The comparator uses its own seed, so the cycle's own random stream is untouched: **every published non-decision number must reproduce exactly (rtol 1e-9)**, else that cycle is NOT REPRODUCED (no verdict). Only `low_call` sees the half-sample upper bound.
- C105: half-samples of runs, B 500 (declared, compute), R_B 200 as published; θ̂ = published Δ.

## 3. Planted controls (method gate GC, before any verdict)
- **P1 edge-like MI:** 400 units × 12 pairs, 12×12 alphabet, P(b|a) = 0.8 q(b) + 0.2 δ(b = f(a)), true MI 0.234 bits; statistic = plug-in MI − mean of 10 permutation MIs (C138 style). 200 replicates, B 100.
- **P2 line-like null:** 480 units × 4 pairs, λ 0 (true MI 0); same statistic. 200 replicates, B 100.
- **P3 h2:** 20-symbol first-order Markov chain (rows Dirichlet 0.3), 50,000 symbols in 20 blocks; plug-in h2. 200 replicates, B 200.
- Target T = E[θ̂ at the cycle's size], by Monte Carlo (2,000 / 2,000 / 300 draws); the true MI / entropy rate is reported beside it (plug-in statistics at fixed size are compared at fixed size, so T is the estimand).
- **GC passes** if the half-sample interval covers T in **≥ 182 / 200** replicates in each of P1, P2, P3 (nominal 190; ≈ 3 binomial sd allowance). The with-replacement percentile interval's coverage is reported beside it (prediction: it fails for P1/P2).
- **Known positive for the coverage check:** the published-number check must flag all **3/3** C138 H1 intervals (they are known not to cover). If GC or the known positive fails, the audit reports only published-number coverage (COV-ONLY), no recomputation-based verdicts.

## 4. Metrics per audited cycle
- **COV:** does each published interval contain its own published point estimate? (C003: its published point is itself a bootstrap mean, so the own estimate is the without-replacement 6,000-word mean.)
- **Width ratio** W_pub / W_half (median and range over the cycle's intervals) and **shift** (mid_pub − mid_half) / (W_half / 2).
- **Decision change:** every registered decision that consumes the interval, re-evaluated with the half-sample interval.

## 5. Decision rule (per cycle)
- **CORRECTION NEEDED** if any published interval excludes its own estimate, or any registered decision changes.
- **INTERVAL-ONLY** if all cover and no decision changes, but the median width ratio is outside [0.67, 1.5] or the median |shift| > 0.5.
- **CLEAN** otherwise.
- C081, C138: **ALREADY CORRECTED** (published numbers only).
- No hypothesis test is run on the cycles; the labels are deterministic comparisons, so no multiplicity correction applies (Holm would apply only to p-values, and there are none). α = 0.05 for 95 % intervals; C003 keeps its own 99 %.
- A CORRECTION NEEDED label is published as a dated **addendum** at the end of the affected case file (exact, plain), plus CORRECTIONS.md and VERDICTS.csv rows. A changed interval with an unchanged verdict is stated as such.

## 6. Seeds and tool
Seeds 11947 (P1), 11948 (P2), 11949 (P3), 11950 (C003), 11951 (C041), 11952 (C042), 11953 (C105); next free **11954**.
Tool: [tools/c139_mi_bootstrap_audit.py](../tools/c139_mi_bootstrap_audit.py), sha256 `1ae30de89631871e27990ff2c55d17ddf0fccd89c5def0665531c7eec110383b`. Order: `controls`, `published`, `c041`, `c003`, `c105`, `c042`, `merge`, each under `timeout 600`, each writing its own checkpoint JSON in `analysis/C139_*.json`.

*Results are appended below.*

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
