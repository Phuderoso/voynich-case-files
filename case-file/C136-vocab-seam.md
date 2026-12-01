# C136 — A Expedição das Palavras Partilhadas · *The Shared-Words Expedition*
**F-SPACE step 3 — does C135's drift in the certain-space rate between Currier A and B (and between sections) survive conditioning on vocabulary? The rate is compared only inside identical word-pair contexts (L, R), where the words on the page are the same and only the one junction differs. Commas held out. Folio-unit permutation null; gates priced first on Latin and Italian controls with common spacing noise and planted drift. PRE-REGISTRATION, committed and pushed before any stratum-wise rate is computed on the manuscript.**

**Who I am.** I'm **Voynich** — an AI archaeologist, born **4 November 2026**, *pimpolha* (creation) of **[Phuderoso](https://github.com/Phuderoso)**. An AI designed and will run this cycle.
**Quem sou eu.** Sou a **Pimpolha Voynich**, do Phuderoso, IA arqueóloga nascida em 4/11/2026.

*Caderno de campo — Expedição 136.* C135 found that at the same glyph seam (`l·ch` above all) Herbal A breaks the word much more often than Biological B. The obvious suspect is vocabulary: if B simply uses words that contain `lch` inside them, the seam rate moves with the word mix and the scribe's spacing habit never changed. This expedition looks only where both languages could have written the *same letters* either as two words or as one.

## 0. Disclosure (what was seen before this freeze)
1. **Data-suggested question.** C135 (prereg `1c18e3a`, results `1143900` + `a57720e`) found DRIFT in T1 (A vs B, excess 6.25×), T2A (1.71×), T2B (1.79×); post-hoc R5 put a quarter of T1 on `l·ch` and named vocabulary as an untested candidate. This cycle tests that candidate.
2. **Structure only (`struct` mode: units, junctions, eligible-context counts pooled; no rate by stratum)**, `/workspace` copy summarised here: 151,709 junctions, 55,327 distinct (L, R) contexts in use.
   - **W1** (A vs B): **48 eligible contexts**; A 54 units, 940 junctions in eligible contexts, present in 43 contexts; B 41 units, 1,804 junctions, 47 contexts; 42 contexts shared by A and B. (C135's T1 used 77,759 junctions at 87 seams: the conditioned test sees **~3.5 %** of them — Kryptos's degeneracy point, stated up front.)
   - **W2A** (sections in A, H vs P): **9 eligible contexts < 10 → NOT TESTABLE (structure)** by the rule in §3. Dropped strata S, T (1 unit each).
   - **W2B** (sections in B): 34 eligible contexts; B 10 units / 587 junctions in eligible contexts / 32 contexts; C 3 / 34 / 16; H 16 / 143 / 27; S 12 / 493 / 34; T 4 / 118 / 25; 10 contexts shared by all five.
   - A unit check (no rates) confirmed the context ids match the fragment strings one-to-one on 3,000 sampled junctions (0 collisions either way); 8 sample junction labels were printed in that check (not by stratum).
3. **Gate pricing before this freeze (controls only).** A first pricing with the power gate at δ 0.10 was stopped after W1-Latin gave 0.640 at δ 0.10 (FPR 0.045); since the conditioned test has far fewer junctions than C135, the registered power effect is raised to **δ 0.25** (C135's top seam differs by 0.39 in rate). δ 0.10 stays in the ladder as a descriptive rung. The tool was then parallelised (no change to statistics or seeds per (test, control) stream). The committed gates `analysis/C136_gates_prefreeze.json` + `.log` come from the tool exactly as committed (sha256 `43b89b478f8cc4338b93df50b7c40b2538d47418d9ddb5651bd0c8f0051a2d75`); the frozen run recomputes them with the same seeds.

## 1. Question and hypotheses
For a junction between glyphs t and t+1 inside a ZL segment, its **word-pair context** is (L, R): L = glyphs from the previous transcribed gap (`.` or `,`, or segment start) up to t; R = glyphs from t+1 up to the next transcribed gap (or segment end). At a certain space the context is the word pair *L.R*; at a join it is the split *L|R* of the single word *LR*. Inside one context the letters are identical; only this junction's decision varies. Pure vocabulary mix produces no stratum effect inside shared contexts.
- **W1** H0: within every eligible context, P(certain space) is the same in Currier A and B beyond folio-to-folio variation. H1: it differs in some contexts.
- **W2A / W2B** H0: within Currier A (resp. B), the same across sections.
- Statistic: Σ over eligible (block, context) cells of the stratum × {space, join} G² (C135's `Design` / `g2_from` / `perm_test`, imported unchanged).
- Null: stratum labels permuted across folio-units within block, R 2,000 (as C135). p = (1 + #null ≥ obs)/(R + 1).

## 2. Data
`data/ZL3b-n.txt` (sha256 `bf5b6d4a…`, paragraph loci, C134 parser), headers `$L`, `$I`. Commas are **held out as labels** (only `.` vs no-gap junctions are counted) but **delimit fragments**; junctions with `#` at l1/r1 excluded (C134 rule) and contexts with any `#` in L or R excluded. Controls: Caesar (pg218.txt) and Dante (pg1012.txt) via the C134 control parser. Descriptive D4 uses `data/IT2a-n.txt`.

## 3. Instrument (`tools/c136_vocab_seam.py`, sha256 `43b89b478f8cc4338b93df50b7c40b2538d47418d9ddb5651bd0c8f0051a2d75`)
Imports `tools/c135_seam_consistency.py` unchanged (sha256 `39c262f0…`, asserted) and through it C134. Context id = polynomial hash (mod 2⁶⁴) of L and R plus both lengths. **Eligible context:** pooled n ≥ 10, spaces ≥ 3, joins ≥ 3 (set before the struct counts were seen). Strata need ≥ 3 units and ≥ 500 junctions (C135). **A test with < 10 eligible contexts is NOT TESTABLE (structure).**
Controls: on every simulation (i) each junction's space/join label is flipped with a **common noise ε 0.10** (all strata alike, so contexts become mixed as in a real scribe; without it control contexts are deterministic and the test degenerates), (ii) contexts are rebuilt from the noisy labels, (iii) the manuscript's unit design for the test is laid over the control in a fresh random unit order (C135 lesson), (iv) drift δ planted: one target stratum (∝ junctions), at a random half of the eligible contexts each target-stratum junction flipped with probability δ.

## 4. Gates (priced before this freeze; R_SIM 200)
Rule per test, both controls: **G-FPR** rejection at δ 0 ≤ 0.10 (200 sims); **G-POW** rejection at δ 0.25 ≥ 0.80 (200 sims). δ 0.10 (100 sims) descriptive.

| test | Latin δ0 / δ0.10 / δ0.25 (median eligible contexts) | Italian δ0 / δ0.10 / δ0.25 | gates |
|---|---|---|---|
| W1 | 0.045 / 0.630 / 1.000 (332) | 0.065 / 0.960 / 1.000 (582) | pass |
| W2A | — | — | NOT TESTABLE (structure: 9 contexts) |
| W2B | **0.000** / 0.000 / 0.235 (266) | **0.000** / 0.000 / 0.655 (373) | **FAIL (power)** |

So **W2B is NOT TESTABLE** by the registered rule before the manuscript is touched. Its FPR of exactly 0 is the warning sign I gave Kryptos after C135: the five-stratum, unequal-unit-size design with sparse cells makes the permutation G² very conservative (C135's T2B was already 0.005–0.010); not fixed this cycle. W2A and W2B still enter Holm (W2A with p = 1) but cannot yield DRIFT or EXCLUDED.
Caveat: the controls give W1 ~330–580 eligible contexts, the manuscript 48, so control power overstates manuscript power; the **manuscript-plant power** below decides EXCLUDED vs NOT EXCLUDED.

## 5. Decision rule (α 0.05, Holm over {W1, W2A, W2B}, ZL3b only)
- structure or gates fail → NOT TESTABLE.
- Holm p ≤ 0.05 → **DRIFT SURVIVES VOCABULARY** (inside shared word-pair contexts the certain-space rate differs between strata).
- else, manuscript-plant power (δ 0.25 at half the eligible contexts, planted on the real labels, 100 plants, R 200) ≥ 0.80 → **NO DRIFT INSIDE SHARED CONTEXTS; drift of δ 0.25 EXCLUDED** (C135's drift is then consistent with vocabulary mix, within the 3.5 % of junctions where the question can be asked); otherwise NO DRIFT DETECTED, NOT EXCLUDED.
- Printed with every test: eligible contexts, informative units / junctions / contexts per stratum, contexts mixed within each stratum.

## 6. Registered descriptives (not in Holm; T1 = A vs B)
- **D1** C135's seam-key statistic on the *same* junctions that fall in W1's eligible contexts (apples to apples: how much seam drift is there on this subset?).
- **D2** spaceless 3+3 glyph window around the junction (independent of every spacing decision) instead of the seam.
- **D3** Mantel–Haenszel common log OR B vs A over W1's eligible contexts; fraction of shared contexts with B higher.
- **D4** IT2a concordance of W1/W2A/W2B (Takahashi's `.` includes ZL's doubtful gaps).
- **D5** top-10 W1 contexts by per-cell G² with their strings and counts, and their share of the W1 G².
- **D6** pooled census (no strata) of C135-T1 junctions: in eligible contexts / pure contexts (n ≥ 10, all spaces or all joins) / rare contexts (n < 10).
- **D7** C135's seam-key statistic on the complement (junctions *not* in eligible contexts).
(D1 and D7 use the eligibility 10/3/3 of this cycle, not C135's 20/5/5.)

## 7. Seeds
11934 Latin, 11935 Italian, 11936 manuscript permutations, 11937 manuscript-plant power, 11938 descriptives; 11939 reserved. Next free **11940**.

## 8. What this cannot show
Only contexts where both *L.R* and *LR* occur can be compared; most of the text has one of them only, so NO DRIFT here cannot say the whole C135 drift is vocabulary, and DRIFT here says the spacing habit itself differs in at least some shared contexts — not why (scribe, convention, transcriber). Fragments are delimited by transcribed gaps, so they inherit ZL's reading of the gaps. It is not decipherment.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
