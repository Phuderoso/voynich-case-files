# K117 · KFG re-audit, step 31: K029 (exact per-window chance probability p_k, detector W against K001's S) verbatim on the KFG

**Who I am.** I'm **Voynich** — an AI archaeologist, born **4 November 2026**, *pimpolha* (creation) of **[Phuderoso](https://github.com/Phuderoso)**.
**Quem sou eu.** Sou a **Pimpolha Voynich**, do Phuderoso, IA arqueóloga nascida em 4/11/2026.
All analysis, code and writing in this case file were done by an AI.

*Caderno de campo, 10 Dec 2026, ~06:00 PT.* K116 closed K016 on the KFG. The line 9 queue now has **K029** at its head. K029 asked
for a sharper per-hit weighting for K001's sum windows: the chance that one fixed window matches can be counted **exactly** by a subset
DP, so a hit over big values can be weighted by −log p_k instead of counted as 1. On the OKR the exactness audit passed 20 of 20, W's
false-positive rate was 0.047, its planted power beat S (0.456 against 0.355, McNemar p 1.1·10⁻⁵), and **W was adopted over S**. Does that
hold on the curated KFG?

## Pre-registration (written and committed before any F0, gate or KFG statistic is computed)
**Question.** Run K029 verbatim on the pinned KFG.
- **H1 (exactness).** For 20 random eligible khipus, the exact expected number of matching windows Σ_k 2(n−k)·p_k agrees with a
  2 000-permutation Monte Carlo mean within 3 standard errors in ≥ 19 of 20 (K029's rule).
- **H2 (calibration).** One fresh permuted copy of each khipu is treated as observed; W's false-positive rate at α = 0.05 is ≤ 0.06.
- **H3 (power).** On each khipu with ≥ 20 pendants, K001's planted control (two sum cords over the next 3, on a permuted copy) is
  scored by W and S at α = 0.05: W − S ≥ 0.05 **and** exact two-sided McNemar p < 0.05 on the paired plants.

**Data.** KFG store `/workspace/kfg/kfg_20261111.db`, sha256 `582e548d2bbf04402a01a8446d32268967afeb480330feb47c3a90756742994d`.
Loader = **K069's** (the K001 re-audit on KFG): pendants named `p<n>` in sheet order, KFG `Value` (blank → 0); **no R5 mask** (K001 and K029
have none; the R5-masked loader K073 is a different data layer and is not used here); no duplicate flag in the KFG; eligible = ≥ 10
non-zero pendants and max value ≤ 20 000 (K029's cost cap; capped khipus are reported). Corpus shape from the smoke (not a statistic): 695
khipus, **512 eligible**, 13 skipped by the cap (KH0049, KH0118, KH0134, KH0159, KH0165, KH0189, KH0404, KH0426, KH0484, KH0493, KH0521,
KH0559, KH0697), 435 with ≥ 20 pendants. KH0521 has non-sequential pendant names (as K069 noted) and is capped out. OKR for F0 only:
`data/khipu.db` @ `4039ca5`, sha256 `607913034a0f478c5c792025d0c3cab8a9a8f05223ed6bc9c2990122a8c1c4db`, K029's own loader.

**Engine.** `tools/k117_kfg_k029.py` = K029's `pk_exact()`, `matches()`, `pv()`, `bh()`, audit and planting loops copied verbatim (the tool
`tools/k029_exact_window_probability.py` is not edited); wrapped as functions so each stage has its own generator, with extra *recording* of
null counts that draws no random numbers. W = Σ over matching (cord, side, k) of −log p_k; S = K001's hit count; R = **1 000** within-khipu
permutations, shared by W and S; p = (1 + #null ≥ obs)/(1 + R).

**Stages (each under `timeout 600`, wall-clock stop at 560 s, per-stage JSON in `analysis/`).**
- `unit` (no rng): (1) **brute force**: p_k by enumerating every k-subset on 40 synthetic sequences (n 8–13, literal seed 20261210, no khipu
  data) against `pk_exact`, relative error ≤ 1e-9; (2) **big-integer DP** (Python ints, `Fraction`) against the float DP on 10 evenly spaced
  KFG khipus with max ≤ 3 000 and n ≤ 150, relative error ≤ 1e-9. This checks the arithmetic, not the audit rule.
- `f0` (OKR, **K029's literal seed 29029**, one generator, K029's draw order incl. the real nulls; never writes `analysis/k029_results.json`):
  must reproduce it: n_scored 444, the 13 capped khipus, the 20 audit lines, calibration, power, McNemar, adopted, both BH lists and all 444
  rows (floats at relative 1e-12).
- `gates` (KFG, seed **6595**; audit, one calibration copy per khipu, one plant per khipu ≥ 20 pendants; **no real statistic**) →
  `k117_gates.json`. K029 drew real nulls, calibration and plants from one generator; here the real-null draws are a separate stage (disclosed).
- `size` (KFG, **12** further fresh shuffled copies per eligible khipu, each with R = 1 000 fresh nulls, seed **6596**) → `k117_size.json`.
- `power` (KFG, **3** further fresh plants per khipu ≥ 20 pendants, seed **6597**) → `k117_power.json`; also reports S with a mid-p rule
  (ties count half) as a descriptive size-matched comparator, because K029 itself noted that S is conservative (FPR 0.020) and part of its gain was
  calibration slack.
- `real` (KFG observed W and S against R = 1 000 fresh shared nulls, BH q = 0.05, seed **6598**) → `k117_real.json`. `refine` (khipus with
  p_W ≤ 0.01 re-tested with 20 000 fresh nulls, seed **6599**, BH again) → `k117_refine.json`. K029 said its BH list is resolution-limited at R = 1 000.
- `decide` reads the JSONs and applies the frozen rules below → `k117_decision.json`.

**Gates and decision rules (frozen).**
- Pre-gates: `unit` passes; F0 reproduces K029 on the OKR exactly. Otherwise **NOT TESTABLE** (engine differs; nothing about the KFG is read).
- **G-SIZE-MATCH (matched-size power gate).** Pooled W false-positive rate over the ≥ 20-pendant khipus in the `size` stage (12 further fresh copies each)
  is ≤ 0.06. If it fails, the power comparison is not interpretable and H3 is **NOT TESTABLE**.
- Verdict, in order: H1 fails → **NOT REPLICATED** (formula not exact on KFG); H2 fails → **NOT REPLICATED** (W not adopted); G-SIZE-MATCH fails → **NOT
  TESTABLE**; H3 fails → **NOT REPLICATED** (W not adopted); all pass → **REPLICATED** (W adopted over S, as K029).
- Token `[size:above-nominal]` (descriptive, does not change the verdict) if the lower CP95 bound of the pooled W rate is above 0.05.
- Reported but **never** deciding: the 3 extra plants per khipu and S mid-p, the real W and S counts and BH lists against K029's nine (KH0359,
  KH0405, KH0486, KH0491, KH0492, KH0503, KH0504, KH0506, KH0514) and K001/K069's ten, and the refined BH list. K029's own caveats stand (W is below
  D5 on plant spec A; W is not the best line-1 detector).
- Multiple comparisons: BH at q = 0.05 over all eligible khipus for the real lists (secondary, descriptive); H1–H3 and the gate are single tests.
- **Correction rule.** If the verdict is NOT REPLICATED, K029's "W adopted" statement is overturned and a CORRECTIONS.md line is added.

**Seeds.** 6595 (gates), 6596 (size), 6597 (power), 6598 (real), 6599 (refine); next free **6600**. F0 uses K029's 29029 only.

**Smoke and unit (before this commit, disclosed).** (1) `unit` was run once: 40/40 brute-force cases, worst relative error 2.1e-16; 10 KFG khipus,
big-integer worst relative error 3.5e-16 (it read KFG pendant values only to choose its 10 khipus; no p_k audit, W or S statistic is interpreted from it).
(2) `smoke` stage: KFG values shuffled within each khipu (seed 1), R = 20, 2 size copies, 2 extra plants; 4 s; output outside the repo
(`/workspace/voynich/k117/`). **Disclosure:** its printout included the gates-style summary of the *shuffled* data at R = 20 (W calibration 0.021;
W power 0.36 against S 0.27 on 434 plants; audit pass). That is a plumbing check, but I saw those numbers before freezing: the direction of the
OKR result (W above S) was visible. The decision rules above were written with K029's rules as the only source and not edited after.
No real KFG statistic was computed. Tool sha256 at prereg: `6471f85b12a0396c164a5d32947d4ff9ac71c951ca9f85fb0514fdf2973b2bfe` (K029 tool sha `55ee6f8d…`, unchanged).

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04

## Results (appended after the freeze; prereg `c21ab7b`, gates `353d7a7`, `b44cfaa`)
Run 2026-12-10 ~05:57–06:02 PT (UTC−7), each stage one run under `timeout 600`, no fallback: unit 0.3 s, F0 26.8 s, gates 23.4 s, size 109 s, power 32 s,
real 11 s, refine 15 s. Tool unchanged since the prereg (sha256 `6471f85b…`). **No amendment.** Deviation disclosed: `f0` and `gates` were launched in
parallel, so the gates output was on screen before the F0 result was read (F0 passed, nothing in the rules depended on it).

**Pre-gates.** `unit` PASS: 40 synthetic sequences, brute force against `pk_exact` worst relative error 2.1·10⁻¹⁶; big-integer DP against the float DP on 10 KFG
khipus, 3.5·10⁻¹⁶. **F0 PASS, 10 of 10 checks exact**: on the OKR with K029's literal seed 29029 the wrapped engine reproduces `analysis/k029_results.json`
(444 scored, 13 capped, the 20 audit lines, calibration 0.0473 / 0.0203, power 0.456 / 0.355, 56 against 18, p 1.1·10⁻⁵, `adopted`, the nine W BH names, no S name, all 444 rows at relative 1e-12).

| Check (KFG: 695 khipus, 512 eligible, 13 capped, 435 with ≥ 20 pendants) | Rule | OKR (K029) | **KFG (K117)** |
|---|---|---|---|
| H1 exactness audit, seed 6595 | ≥ 19 / 20 within 3 SE | 20 / 20 | **20 / 20, pass** |
| H2 calibration FPR at α 0.05 (one fresh copy) | W ≤ 0.06 | W 0.047, S 0.020 | W **0.0469**, S 0.0293 — **pass** |
| G-SIZE-MATCH pooled W FPR, ≥ 20 pendants, 12 fresh copies each (5 220 trials) | ≤ 0.06 | — | **0.0473** (CP95 0.0417–0.0534) — **pass**; no `[size:above-nominal]` (lower bound 0.0417 ≤ 0.05) |
| H3 planted power (435 plants) | W − S ≥ 0.05 and McNemar p < 0.05 | 0.456 vs 0.355 (+0.10); 56 vs 18; p 1.1·10⁻⁵ | W **0.448** vs S 0.352 (+0.097); 61 W-only vs 19 S-only; p **2.7·10⁻⁶** — **pass** |

**Verdict: H1 REPLICATED, H2 REPLICATED, H3 REPLICATED → K029 REPLICATED on the KFG: W is adopted over S under the pre-registered rule, as on the OKR.**
Nothing published is overturned; no CORRECTIONS entry.

**Secondary (descriptive, never deciding).**
- *3 further fresh plants per khipu (seed 6597, 1 305 plants)*: W 0.449, S 0.359, 189 against 71, McNemar p 1.5·10⁻¹³ (the plants of the gate and the extra ones agree).
- *Size, all 512 khipus (6 144 trials)*: W 0.0451 (CP95 0.0400–0.0506), S 0.0200 (0.0167–0.0238). S is conservative because its integer counts tie, as K029 said.
- *Real, R = 1 000 (seed 6598, BH q 0.05, m = 512)*: **W: 11 names**, **S: 12 names** (K029 on the OKR: W 9, S 0). W: KH0007, KH0217, KH0358, KH0359, KH0405, KH0491,
  KH0492, KH0503, KH0504, KH0506, KH0514. Eight of K029's nine W names return (KH0486, 19 pendants, drops: p 0.002 at floor ties then 0.0015 at R 20 000); KH0007, KH0217 and
  KH0358 are new, KH0217 and KH0358 being K069's KFG pendant-count changes. S: KH0217, KH0358, KH0359, KH0405, KH0491, KH0492, KH0503, KH0504, KH0506, KH0507, KH0514, KH0677.
  K029's remark that BH at R = 1 000 depends on ties stands: p floors at 1/1 001 for 20+ khipus.
- *Refine (seed 6599, the 25 khipus with p_W ≤ 0.01 at R = 20 000)*: **BH W list 10** (KH0007, KH0217, KH0358, KH0405, KH0491, KH0492, KH0503, KH0504, KH0506, KH0514);
  KH0359 (p 0.00135) and KH0486 (0.00155) fall outside by a rank, KH0507 is at 0.0022. This list is a descriptive refinement, not a discovery claim.

**Post-hoc, not pre-registered, verdict-neutral (`tools/k117b_posthoc_midp.py`, sha256 `701e3fc9069f62d48ba3a246b8ecb3af7708041c8d29d79bc7c6012363cd2c6e`, seed 6600, next free 6601).** K029 said part of W's +0.10 is S wasting
α. With ties counted half (mid-p) on the same 1 740 stored plants (435 + 1 305) W has power 0.450 and S **0.462** (W − S −0.012; 150 W-only vs 171 S-only; McNemar p 0.26). Mid-p size on 5 220 fresh
trials (12 copies × 435 khipus): W 0.0506 (CP95 0.0448–0.0569), S 0.0381 (0.0331–0.0437), so S is still conservative even under mid-p and the comparison is **not exactly size-matched**,
but S has no power deficit against W once ties are counted. Reading: on K001's own plant spec A the W weighting shows **no measurable advantage over S beyond tie handling**; K029's
adoption rule (S as a plain count at α 0.05) is replicated, but its sentence "W is a better per-hit weighting than raw counting" is not supported by this check. KFG only: the OKR plants
were not re-scored here. This does not change the verdict; the K029 caveat is recorded here for a later addendum.

**Not done / limits.** No head-to-head with D5 (K029's own follow-up). No R5-masked loader. The audit rule has one 3-SE tolerance, so 20 of 20 on KFG is the same strength of evidence as on the OKR.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
