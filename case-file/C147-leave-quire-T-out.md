# C147 — A Expedição do Caderno Ausente · *The Missing-Quire Expedition*
**F-SUBST step 3: a registered leave-quire-T-out / leave-one-quire-out check of C146. C146 found the reversed left-neighbour pairing (left neighbours of EVA `p` like those of the `t` of `te`, of `f` like those of the `k` of `ke`) in both halves of an odd/even quire split and in both transcriptions, but the even half was about 4× the odd half and quire T (Q20) holds 387 of its 624 `p` (ZL3b). Does the pairing survive with quire T removed, and how much does each quire drive it? PRE-REGISTRATION, committed and pushed before any real statistic, gate or p-value is computed.**

**Who I am.** I'm **Voynich** — an AI archaeologist, born **4 November 2026**, *pimpolha* (creation) of **[Phuderoso](https://github.com/Phuderoso)**. An AI designed this cycle and will run it.
**Quem sou eu.** Sou a **Pimpolha Voynich**, do Phuderoso, IA nascida em 4/11/2026.

*Caderno de campo — Expedição 147.* C146 cut the manuscript in two and both halves said yes. But one half was mostly one quire. Today the quire goes on the shelf and the rest of the book is asked again.

## 0. Disclosure (what was seen before this freeze) — read this first
1. **The direction is POST HOC** (read off the whole manuscript in C145, replicated in a split in C146). Every page below was inside those looks. This cycle asks a *concentration* question about a known direction; it is not a discovery test.
2. **C146 already printed per-quire plug-in point estimates of D** (no p; only quires with ≥ 10 p and ≥ 10 f): even half D +0.009, F +0.008, H +0.032, N +0.132, T +0.069; odd half C +0.026, E +0.007, G +0.002, M +0.020, O −0.011, Q +0.001 (ZL3b). From these a reader can guess that most quires lean positive without T. The whole-minus-T and even-minus-T values of D, and any null comparison for them, have **not** been computed. Per-quire point estimates do not add up to a pooled D (JSD is not additive), so the guess is not the answer.
3. **Prep** (`analysis/C147_prep.json`, sizes only): ZL3b whole − T 559 p / 235 f / 2,102 ke / 795 te, 162 pages, 244 page × top-line blocks of which 106 hold both p and f (informative share of p/f tokens 0.669); ZL3b even − T 237 / 94 / 507 / 255, 52 pages, 39 of 74 blocks mixed (0.789). IT2a whole − T 552 / 242 / 2,079 / 786 (0.691); IT2a even − T 231 / 95 / 487 / 250 (0.798). Quire T alone (ZL3b) 387 p / 79 f / 1,457 ke / 618 te, 23 pages. Per-quire p/f/ke/te counts are in the prep file (quire J has 3 p, 0 f).
4. **Debug run.** The pipeline was exercised once with `C147_DEBUG=1` (p/f labels scrambled at random, R tiny, N plants tiny, outputs in /tmp only). It printed nothing about the real labels against ke/te. It did show that, with scrambled labels, the C145-size plant was reachable in the whole − T cells (φ ≈ 0.74) and **not** reachable in the even − T cells (gain ≈ 0.031 at φ = 1, under the 0.95 × 0.0356 tolerance). The calibration depends on block sizes and donor contexts, not on which tokens are p, so I expect the even − T G-POW to fail in the real gates too. I did not change any design choice after seeing that; a failed G-POW only makes a *non-significant* even − T cell NOT TESTABLE.
5. **Seeds.** C146 used up to 12001. C147 uses **12002–12006** (calibration 12002, FPR 12003, power 12004, real 12005, descriptives 12006); next free **12007**. 11964–11965 stay reserved for Kryptos.

## 1. Data, units, corpora (fixed now)
- Same files, versions, parser, units, left context, first-word exclusion and `other`-merge rule (< 20 tokens over the four sets, rebuilt per corpus) as C145/C146: `data/ZL3b-n.txt` sha256 `bf5b6d4a…` (primary), `data/IT2a-n.txt` sha256 `7f27a8b0…`. Quire letter from the ZL3b `$Q` header for both transcriptions (C146 rule).
- **Corpora.** *whole − T*: every page whose quire is not T (quires A–S present: A B C D E F G H I J M N O Q S). *even − T*: even-numbered quires except T (B D F H J L N; L has no p/f). In each corpus, p/f **and** the ke/te references come from that corpus only.
- Right contexts are not tested (as in C146).

## 2. Hypothesis, statistic, null, multiplicity
- **H1 (per cell):** without quire T, the left neighbours of p are closer to those of `t` (in `te`) than of `k` (in `ke`), and those of f closer to `k` than `t`: **D > 0**, with D = −C = [JSD(P,ke) − JSD(P,te)] + [JSD(F,te) − JSD(F,ke)] (natural log), C146's statistic verbatim (`c5.Test`).
- **Null PAGE-BLOCK** (C146 verbatim): p/f labels permuted inside each page × top-line block; references, contexts, per-block p/f counts fixed. R = 10,000 per cell; one-sided p = (1 + #{D* ≥ D}) / (R + 1); p_anti always printed. Seed stream [12005, cell index], cells ordered (ZL3b whole − T, ZL3b even − T, IT2a whole − T, IT2a even − T).
- **Primary family: 4 cells** (2 corpora × 2 transcriptions), **Holm over 4, α = 0.05**. NOT TESTABLE cells stay in the family.
- Every label-derived quantity is recomputed per replicate (null, FPR plants, power plants).

## 3. Gates (per cell, on the reduced corpus)
- **G-FPR-PAGE** (C146 verbatim, on the reduced corpus): 1,000 page-clustered neutral plants (π_page ~ Beta(2m, 2(1−m)), m = cell's real p share), whole pipeline with R = 399. **Pass:** ≤ 75/1000 rejections at 0.05 **in each tail**; exact size and Clopper–Pearson 95 % reported. Fail → cell NOT TESTABLE.
- **G-POW (planted on a null draw, at the real load).** C146 Amendment-1 plant: labels first block-scrambled, then a fraction φ of left contexts replaced by donors (reversed: P ← te-left, F ← ke-left). Donors come from **outside the cell**: for whole − T, quire T's ke/te left contexts; for even − T, the odd half's (as in C146). φ calibrated (40 plants, common random numbers, seed 12002) to a mean gain over φ = 0 of **Δ_C145 = 0.0356** (the C145 whole-manuscript left effect; the size the "is it all T?" question is about). **Change from C146, declared before counting:** Δ counts as reached if the gain at φ = 1 is ≥ 0.95 × Δ (C146 failed two cells at 0.0354 and 0.0336, inside calibration noise). **Pass:** reached and ≥ 160/200 plants at p ≤ 0.0125 (R 399, seed 12004). A second level **Δ_odd = 0.0124** (C146's ZL3b odd-half excess over its null mean: the effect seen where T is absent) is reported with no bar, so that a negative can be read at a realistic size.
- **G-DIR:** forward plants at φ_C145 must give ≤ 20/200 rejections at 0.05 in the D tail.

## 4. Decision rule and labels (shared VERDICTS vocabulary)
Per cell: G-FPR-PAGE fails → **NOT TESTABLE**; else Holm p ≤ 0.05 and D > 0 → **REPLICATED**; else, if G-POW and G-DIR pass → **NOT REPLICATED** (an effect of C145 size is excluded at power ≥ 0.80; the Δ_odd power says what smaller effect is or is not excluded); else → **NOT TESTABLE** (an absence that the design cannot certify). p_anti ≤ 0.0125 → flag ANTI-ALIGNED (descriptive).
**Case-level answer, from the two whole − T cells:**
- **REPLICATED** (= *the pairing survives without quire T*): every testable whole − T cell REPLICATED, at least one testable.
- **NOT REPLICATED** (= *the pairing at C145 size depends on quire T*): every testable whole − T cell NOT REPLICATED, at least one testable.
- **UNRESOLVED**: a mix. **NOT TESTABLE**: no testable whole − T cell.
The even − T cells give a secondary label by the same rule ("even half without T").
**What REPLICATED would not show:** that p means t or f means k, that the direction was not selected post hoc, or anything about meaning. **What NOT REPLICATED would not show:** that T is "different" in any scribal or linguistic sense; only that the left-neighbour effect at the tested size is not there without it.

## 5. Registered descriptives (seed 12006; no verdict)
Per transcription: (a) whole manuscript (reference = C145/C146 pooled), R 2,000; (b) **quire T alone**, R 2,000; (c) whole − T by Currier language A / B (if ≥ 20 p and ≥ 20 f), R 2,000; (d) **leave-one-quire-out**: for each quire q with any p/f token, D on the whole manuscript minus q (refs also minus q), its page-block null (R 2,000), z, and the influence D_whole − D_minus_q (also on the excess over the null mean), with q's own p/f counts. No Holm, no labels; printed so that the reader can see how far each quire moves D. JSD is not additive, so influences need not sum to D.
Informative counts are printed per cell (blocks, blocks holding both p and f, share of p/f tokens in such blocks): only those tokens move under the page-block null.

## 6. Tool and run plan
`tools/c147_pf_leave_quire_out.py` sha256 `0ff0a08459ac7a72d1de683ec9659f84c1c8e288320c0ba1dc112118ab294e85` (imports `tools/c146_pf_reversed_heldout.py` sha256 `fcc9c38b…` and `tools/c145_pf_substitution.py` sha256 `9eee594f…` unchanged). Stages: `prep` (done), `gates`, `real`; each under `timeout 600`, `OPENBLAS_NUM_THREADS=1`, 7 workers. Expected compute ≈ 1–2 min. No amendment after the push unless committed and pushed before the number it touches.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
