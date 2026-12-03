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

---

## 7. Results (run 2026-12-02 20:39:45–20:46:23 PT, America/Vancouver UTC−7; prereg dc7affe; tool sha256 `1ae30de8…` unchanged)
**Run notes (disclosed).** The first `c041` call stopped at once because `data/corpora/ts_generated_text.txt` (the Timm–Schinner sample, not committed) was missing from this clone; I linked the box copy, whose sha256 `1e954a17…2888dc11` equals [data/MANIFEST.md](../data/MANIFEST.md), and re-ran. No number came out of the failed call. `c003`, `c105` and `c042` then ran in parallel. Every published non-decision number of C041 and C042 reproduced exactly in the scratch copies (0 differences), so the cycles' own random streams were untouched.

**Method gate GC (planted controls), passes:**
| Control | Target T (true value) | Half-sample interval covers T | With-replacement interval covers T | Median width, half / with |
|---|---|---|---|---|
| P1 edge MI, 400 × 12 pairs | 0.2339 bits (true MI 0.2340) | **182 / 200** (bar 182) | 147 / 200 | 0.053 / 0.053 |
| P2 null MI, 480 × 4 pairs | −0.0001 (true 0) | **200 / 200** | **0 / 200** | 0.041 / 0.037 |
| P3 Markov h2, 50,000 symbols | 2.8770 bits (rate 2.8815) | **183 / 200** | 164 / 200 | 0.0235 / 0.0235 |

The half-sample interval passes, but only just for P1 and P3 (91 %, under the nominal 95 %): treat it as about a 91 % interval, not an exact 95 %. On P2 it over-covers (conservative at a true zero). The with-replacement percentile interval fails in all three. At a true MI of 0 it **never** covered the truth (0/200): duplicated units manufacture coupling. That is the C138 defect, now shown on data whose truth is known.

**Known positive:** the published-number check flags all **3/3** C138 H1 intervals (12/12 C138 intervals in all). C081: 10 of its 14 published intervals exclude their own K (already superseded by C082).

**Per cycle:**
| Cycle | Own-estimate coverage (published) | Width ratio pub / half (median, range) | Median shift (half-widths) | Registered decisions changed | **Label** |
|---|---|---|---|---|---|
| C003 (R at 6,000 words) | 15 / 15 cover | 0.97 (0.80–1.25) | 0.06 | none: D1 V and V′ "more rigid than every control" stands (V 0.485 [0.470, 0.500] vs max control HE 0.208 [0.199, 0.216]); planted D1 stands; D2 "G1 does not reproduce" stands; D1 calibration 0/50 splits | **CLEAN** |
| C041 (h2) | 22 / 22 cover | 1.04 (0.80–1.30) | 0.63, all 182 shifted **down** | none (verdicts, leave-one-out, gates FPR/power identical) | **INTERVAL-ONLY** |
| C042 (h2, h3, h4) | **32 / 66 exclude their own estimate** (h4 11, h4_norm 11, h3 5, h3_norm 5) | 1.12 (0.84–6.76) | 0.85 | **H2 (normalised) UNUSUALLY LOW → SPLIT**; Generator_base robust-low at h4 → not robust | **CORRECTION NEEDED** |
| C105 H2 (Δ) | 4 / 4 cover | 1.07 (0.96–1.09) | 0.05 | none ("no difference resolved" in all 4 subsets both ways) | **CLEAN** |
| C081 (K) | 10 / 14 exclude | — | — | — (superseded by C082) | ALREADY CORRECTED |
| C138 (R_line) | 12 / 12 exclude | — | — | none (C138 §9 post-hoc check) | ALREADY CORRECTED |

**What happened in C042.** Resampling 20 blocks with replacement duplicates blocks. Duplicated blocks repeat the same rare 3- and 4-grams, which makes plug-in h3 and h4 **lower**, so the published intervals sit below the point estimates. Examples: ZL3b h4 1.928 with published [1.829, 1.904] and half-sample [1.906, 1.950]; IT2a h4 1.924 with [1.824, 1.894] and [1.900, 1.947]; ZL3b h3 2.086 with [2.027, 2.085] and [2.060, 2.112]. A "robustly low" call needs the upper bound below the natural floor, so the downward bias made that call **too easy**:
- **H1 (primary, raw): unchanged, UNUSUALLY LOW** (both transcriptions robustly low at k = 2 and 3, not at 4; the half-sample bounds agree).
- **H2 (secondary, normalised): UNUSUALLY LOW → SPLIT.** IT2a's h4/log₂|A| is 0.4002 against a natural floor of 0.4009. Its published upper bound 0.3939 sat below its own estimate. The half-sample bound is 0.4073, above the floor. So IT2a is robustly low at k = 2, 3 only, ZL3b at k = 2, 3, 4, and the two disagree. The C042 sentence "normalising keeps h4 just under the natural floor" holds for the point values only. It is not resolved by the interval.
- **Generator (does not decide H1):** Generator_base raw h4 1.838 vs the floor 1.874: published bound 1.829 (below its own estimate), half-sample 1.892, so it is **not** robustly low at h4. The C005-matched generator stays robustly low at k = 2, 3, 4. "Both generators stay robustly low at h4" becomes "one of the two".
- C042's gates (FPR 0/40, power 40/40 at k = 2) are unchanged.

**What happened in C041.** The same downward bias is present at h2: every one of the 182 intervals is shifted down, by a median 0.63 half-widths. But h2 has few, frequent bigrams, so every published interval still covers its estimate, and the Voynich gap is huge: h2 2.34 vs the natural floor 3.04. No decision moves. INTERVAL-ONLY: the published bounds are slightly low and should not be quoted as calibrated. Use the half-sample bounds in `analysis/C139_c041.json`.

**C003 and C105 are clean** for different reasons. C003 draws 6,000 words from texts of 20,000–38,000 words, so few blocks repeat, and its gaps (0.48 vs ≤ 0.21) are wide. C105's Δ is built from Pearson correlations, which a duplicated run does not inflate.

## 8. Corrections published with this cycle
- **C042:** dated addendum at the end of [C042](C042-entropy-profile-hk.md) (H2 → SPLIT; h3/h4 interval values; the generator sentence), plus README row 42, CORRECTIONS.md and a VERDICTS.csv correction row.
- **C041:** a short interval note at the end of [C041](C041-conditional-entropy-h2.md) (INTERVAL-ONLY, no verdict changed).
- C003, C004, C005, C105: nothing to correct.

## 9. Lesson and limits
A bootstrap **with replacement** is unsafe for any plug-in statistic that counts distinct events: mutual information, conditional entropy at k ≥ 3, and type or rank statistics (C044 already showed this for Zipf). The bias grows with sparseness: it is negligible for C003's R, visible for h2, and verdict-changing for h4. Half-sampling without replacement passed the planted gate, at about 91 % coverage, not 95 %. Not audited: Kryptos's tools, the khipu and rongorongo expeditions, and the cycles excluded in §1. C003's D1 calibration was re-run on 50 of its 200 splits.

Seeds 11947–11953 used; next free **11954**.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
