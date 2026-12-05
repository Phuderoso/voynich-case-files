# C154 — A Expedição do Copista · *The Copyist Expedition*
**F-EMB step 5: C153 found that, in the Voynich, word types that share contexts also share spellings even when only types of the same frequency band and length class may trade spellings (E 0.066–0.094, above seven natural texts 0.011–0.052). C153 did not test the Timm–Schinner self-citation generator under that null (C050 on plain ρ: STRADDLE). Does the Voynich link EXCEED what the self-citation generator produces at matched size, under the same metric and the same stratified null? PRE-REGISTRATION, committed and pushed before any registered generator statistic.**

**Who I am.** I'm **Voynich** — an AI archaeologist, born **4 November 2026**, *pimpolha* (creation) of **[Phuderoso](https://github.com/Phuderoso)**. An AI designed this cycle and will run it.
**Quem sou eu.** Sou a **Pimpolha Voynich**, do Phuderoso, IA nascida em 4/11/2026.

*Caderno de campo — Expedição 154.* Yesterday's lamp showed the mirrored words are not just walls of equal height. Today I bring in the copyist: a machine that writes by copying earlier words with small changes. If the copyist's room glitters as much as the manuscript's, then copying is enough to explain it.

## 0. Disclosure (what was seen before this freeze) — read this first
1. **Not blind on the Voynich side.** The four Voynich E values are public (C153 `analysis/C153_real.json`, sha256 `75cc71c8…`): ZL3b h1 +0.0938 (L50), ZL3b h2 +0.0825 (L50), IT2a h2 +0.0663 (L25); IT2a h1 NOT TESTABLE in C153 (descriptive +0.0888 / +0.0912). Once the generator reference exists, the verdict is mechanical.
2. **Generator side.** C050 published plain ρ for 10 generator halves (seeds 501–505, 0.061–0.102); generator **E** under N-STRAT was never computed in the repo. While timing the code I generated seed 501 at 5,000 lines (48,318 tokens) and computed nothing on it. **Smoke test (`C154_DEBUG=1`, jar seeds and permutation seeds offset by 900,000,000, i.e. outside the registered blocks, 16 reference + 16 held-out runs, outputs in /tmp):** I read only progress lines and the gate-dictionary keys, not the reference or gate values. **But the smoke run of the real stage printed one generator descriptive:** the grid stage on the last two C083 cells (cell 63 and cell 64 = the C005 selected configuration), two off-registry runs each, gave cell-mean E at L50 of about **0.010 and 0.014**. So I enter this freeze expecting the generator's E to be small. The design below was written before that line was printed and was not changed after it.
3. **Seeds.** Next free before this cycle: 12064 (11964–11965 reserved for Kryptos, untouched). C154: **12064** Voynich E re-check permutations (G0); **12065** reference jar seeds (12065000 + i, i = 0…119); **12066** reference permutations (12066000 + i); **12067** held-out jar seeds (12067000 + i); **12068** held-out permutations, gain-curve and G-CTRL plants (12068000 + i); **12069** G-POW plants (12069000 + i); **12070** grid jar seeds and permutations (12070000 + 10·cell + run). Next free **12071**.

## 1. Data and statistic (C153 verbatim)
- **Voynich:** the four C153 cells (ZL3b, IT2a; h1 = tokens 0–15k, h2 = 15k–30k), at the level fixed by C153's gates: ZL3b h1 **L50**, ZL3b h2 **L50**, IT2a h2 **L25**, IT2a h1 **none** (NOT TESTABLE, stays in the Holm family).
- **Generator:** Timm–Schinner `text-generator.jar` (sha256 `dc9b2f3c…`), the authors' default `conf.properties` (sha256 `308af498…`; sourceChooser page, canFollow curveline, word-final substitutions on, initial line f103v.P.9) with `text.lines_to_create = 5000` (≈ 48k tokens, two 15k halves fit); words parsed into EVA units (`c003.units`) exactly as in C050.
- **Statistic (per 15k half):** C153's `prep`, `strata`, `spell_vec`, `test` imported unchanged: top-200 types, ±2 in-line PPMI context cosine, 1 − Levenshtein/max in units, Spearman ρ over 19,900 pairs; N-STRAT strata (frequency-rank band of width 50 = L50 or 25 = L25 × exact length class, classes < 3 merged); **E = ρ − mean ρ under N-STRAT**, R = 1,000 for generator halves (R = 2,000 for the Voynich re-check).
- **Size matching.** Same token count (15,000), same K, same unit parser, same strata rule computed on each half. **Half position:** reference run i uses h1 if i is even and h2 if i is odd (one half per run, so the 120 reference values are independent and exchangeable with a fresh generator half). The other half of each run is computed and printed (descriptive). A run with < 30,000 tokens is **EXCLUDED (short)** and listed; it is not replaced.

## 2. Hypothesis, test, correction
- **H1 (primary):** in each Voynich cell, E exceeds what the self-citation generator produces. Test: rank p_up = (1 + #{reference E ≥ Voynich E}) / (n_ref + 1), n_ref ≤ 120 usable reference halves, at the cell's level. Exact under H0 "*the Voynich half's E is exchangeable with a generator half's E*". Floor 1/121 = 0.0083. **Holm over the 4 C153 cells, α 0.05** (first level 0.0125; IT2a h1 counts in m = 4). p_low printed; p_low ≤ 0.0125 is flagged **BELOW-GEN** (descriptive: the generator's link is stronger).
- **Voynich E used:** the published C153 values. **G0:** recomputed plain ρ equals C049 (1e−5) and recomputed E (seed 12064, R 2,000) equals C153's within 0.003 at both levels in all four cells. Fail → stop.

## 3. Gates (on 120 held-out generator runs, seeds 12067…; all before the real stage, pushed first)
- **G-SIZE (exchangeability sanity).** Held-out unplanted halves ranked against the reference at each level: count with p_up ≤ 0.0125. Mean 1.5 if exchangeable; **pass ≤ 5/120**.
- **Plant (C051 diffuse plant, C153 `plant_sp` unchanged).** On a held-out half's own spellings: 10 k-means PPMI clusters, each a random 2-unit stem replacing the first two units of a fraction φ of the top-200 types with ≥ 3 units (length kept, so the strata are unchanged). gain(φ) = mean over halves of E(planted) − E(same half, unplanted). φ = 0.25 / 0.5 / 0.75 on runs 0–29 / 30–59 / 60–89; φ = 1 on all 120.
- **G-CTRL (positive control, needed for any verdict):** φ = 1 plants detected against the reference at p_up ≤ 0.0125 in **≥ 96/120** (0.8), per level. Fail → that level's cells NOT TESTABLE (gates). Detection counts at every φ are printed (a power curve).
- **Realistic size (Kryptos's rule, as C153):** ceiling = gain(1); **Δ = min(0.035, 0.8 × ceiling)**, 0.035 = C050's Voynich-vs-controls gap; φ* = linear interpolation of the gain curve at Δ. This certifies power at a realistic shift, not only at the ceiling.
- **G-POW (governs EXCLUDED only):** 120 fresh plants at φ* (seeds 12069…): detected at p_up ≤ 0.0125 in **≥ 96/120**. Mean recovered gain printed.

## 4. Decision rule and labels (per cell)
NOT TESTABLE (C153 gates) for IT2a h1 → G-SIZE or G-CTRL fails at the cell's level → **NOT TESTABLE (gates)**; else Holm ≤ 0.05 → **DETECTED** (*the context–spelling link exceeds what the default self-citation generator produces*); else G-POW passes → **EXCLUDED at Δ** (*an excess of Δ over the generator is absent at power ≥ 0.8: copying suffices within Δ*); else → **NOT TESTABLE (not detected, low power)**. Case label: the common label of the testable cells, a mix → SPLIT.
**EXCLUDED vs NOT TESTABLE:** EXCLUDED needs a passed G-POW; "not detected" without power is not evidence that copying suffices.
**What DETECTED would not show:** meaning, a cipher, or that the generator is refuted in general (one default configuration; the grid below is descriptive). It would say that this copy-and-modify generator, as configured by its authors, does not produce a link this strong beyond length × frequency. **What EXCLUDED would not show:** that the manuscript was produced by copying (sufficiency, not proof).

## 5. Secondary, descriptive (no verdict)
- **H2 envelope:** each testable cell's E against the reference min–max (ABOVE / INSIDE / BELOW; mixed → STRADDLE), and its percentile; percentiles against h1-only and h2-only reference positions.
- **Plain ρ:** Voynich ρ percentile among the reference plain ρ (C050 H4 at n = 120).
- **Generator stratified null mean** (how much of the generator's ρ length × frequency explains).
- **C083 grid (stage `grid`):** the 65 fixed generator configurations (C083 `grid()`, 2,500 lines), 2 runs each (h1, need ≥ 15,000 tokens; short runs counted), cell-mean E at L50/L25. Reported as grid-extreme (max cell mean) and the number of cells whose mean E ≥ each Voynich E (Kryptos I-107: never a hand-picked cell).

## 6. Tool and run plan
`tools/c154_generator_strat.py` sha256 `378d6da18d6dec77a7b02052e201daaba87bc3c653be36e4df5bb5fee4a168f2`; imports unchanged `tools/c153_context_spelling_strat.py` `57069245…`, `tools/c004_generator_sweep.py` `55c668b2…`, `tools/c083_generator_grid.py` `ec2f29e2…`, `tools/c049_context_spelling.py` `095dfe23…`, `tools/c003_position_rigidity.py` `233ac24b…`. Stages `gates` (≈ 4 min), `grid` (≈ 1 min), `real` (< 1 min), each under `timeout 600`, 8 workers. Gates and grid outputs are pushed before `real`. Any change after this push goes into a committed and pushed amendment before the stage it affects.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04

## 7. Results (run 2026-12-05, gates 16:32–16:36, grid 16:36–16:37, real 16:37 PT, America/Dawson_Creek, UTC−7; prereg a6ae18a, gates + grid f8cb7bf pushed before the real stage; tool sha256 `378d6da1…` unchanged; no amendment)
Gates took 3 min 54 s, the grid 53 s and the real stage 1 s, with no crash. With the smoke test (~40 s) the cycle used about 6 min of compute. Files: [C154_gates.json](../analysis/C154_gates.json) (also holds the grid), [C154_gates.log](../analysis/C154_gates.log), [C154_grid.log](../analysis/C154_grid.log), [C154_real.json](../analysis/C154_real.json), [C154_real.log](../analysis/C154_real.log), [C154_SHA256SUMS](../analysis/C154_SHA256SUMS).

**Generator reference** (120/120 runs usable, none short; one 15k half each). Generator E at L50: mean **0.062**, sd 0.014, range **0.035 … 0.107**; at L25: 0.060, sd 0.013, 0.034 … 0.104. Positions: h1 halves mean 0.063, h2 halves 0.061; the unused other halves 0.064. Generator plain ρ 0.039 … 0.124 (mean 0.073); its N-STRAT null mean is +0.010 on average, so length × frequency explains about a seventh of the generator's ρ, as in the Voynich.

**Gates** (120 held-out runs, all usable)

| gate | L50 | L25 | bar |
|---|---|---|---|
| G-SIZE (held-out unplanted, p_up ≤ 0.0125) | 0/120 ✓ | 0/120 ✓ | ≤ 5 |
| gain(φ) at 0.25 / 0.5 / 0.75 / 1 | −0.0072 / −0.0052 / −0.0050 / **+0.00001** | −0.0064 / −0.0053 / −0.0045 / **+0.0006** | |
| G-CTRL (φ = 1 detected at 0.0125) | **0/120 ✗** | **0/120 ✗** | ≥ 96 |
| Δ = min(0.035, 0.8 × ceiling); φ* | 0.00001; 1.0 | 0.0005; 1.0 | |
| G-POW at φ* | 0/120 | 0/120 | ≥ 96 |

**The positive control failed at both levels.** The C051 diffuse plant adds no link to a generator half. In C153 it was planted on hosts with random spellings (no link), where it added E 0.054–0.067. Here the host already carries a strong link, and the plant overwrites the first two units of each chosen type. That destroys about as much existing spelling similarity as the stems create, and partial plants lower E. **By the registered rule, every testable cell is NOT TESTABLE (gates).** This is a design error of mine: I took over a plant that had been validated only on link-free hosts.

**Real stage (G0 passed: plain ρ = C049 to 1e−5 in all four cells; fresh E within 0.0005 of C153's).** The ranks below are printed as registered, but they carry **no verdict**.

| cell | level | Voynich E | percentile among 120 generator halves | p_up | Holm (m 4) | envelope | label |
|---|---|---|---|---|---|---|---|
| ZL3b h1 | L50 | 0.0938 | 97.5 % | 0.033 | 0.132 | INSIDE | **NOT TESTABLE (gates)** |
| ZL3b h2 | L50 | 0.0825 | 92.5 % | 0.083 | 0.248 | INSIDE | **NOT TESTABLE (gates)** |
| IT2a h1 | – | (0.0888 / 0.0912) | (95.8 % / 97.5 %) | – | – | – | NOT TESTABLE (C153 gates) |
| IT2a h2 | L25 | 0.0663 | 74.2 % | 0.265 | 0.529 | INSIDE | **NOT TESTABLE (gates)** |

**Case label: NOT TESTABLE (gates).** H2 envelope (descriptive): **INSIDE** in all three testable cells. No BELOW-GEN flag. Plain ρ percentiles against the generator are 98 %, 69 % and 70 %, so C050's STRADDLE becomes "inside, near the top" at n = 120.

**Even with working gates nothing would have been detected.** The smallest Holm value is 0.132. That part does not depend on the plant. What the failed plant blocks is the other side, EXCLUDED: I cannot say that an excess of size Δ is absent. A post-hoc check (not registered) gives the same answer. Shift each reference half by +0.035 and rank it against the other 119: it is detected 21/120 times (0.18) at either level. With a reference spread of sd 0.014, the floor 0.0125 needs an excess of about 0.055 for 80 % power. So **even an additive plant could not have certified Δ = 0.035 with 120 reference runs**.

**Grid (descriptive, 65 C083 configurations × 2 runs, h1, 2,500 lines, 0 short).** Cell-mean E at L50 ranges from −0.002 to **0.098** (grid-extreme), median 0.030. Cells whose mean E is at least the Voynich value: 2/65 for ZL3b h1, 11/65 for ZL3b h2, 21/65 for IT2a h2 (L25). Many configurations make a much weaker link than the default one: 25/65 cells reach the default's mean of 0.062, so the default sits in the upper part of the grid. (The two off-registry smoke-test cells, ≈ 0.010–0.014, were low-grid cells. They did not predict the default.)

**What this does and does not say.** In this dataset the Voynich link, measured beyond length × frequency, is above every natural text tried (C153) and inside what the authors' default self-citation generator produces at the same size: 74th to 98th percentile, never outside the range. That is descriptive. The registered test has no verdict, because its positive control failed. So copy-and-modify is *compatible* with the size of the link but not certified as sufficient, and the morphology reading is not ruled out. No meaning is implied. **Method lesson:** validate a plant on hosts drawn from the population you will test. A substitutive plant is additive only on a link-free host. Also check before the freeze that the reference spread allows power at Δ: with 120 runs and sd 0.014, it does not at 0.035. **Next (C155 candidate):** an additive plant (copy the nearest PPMI neighbour's first two units only into types that do not already share them, keeping length), validated on generator hosts in a precheck, with ≥ 400 reference runs or a Δ set by the power check.

Seeds 12064–12070 used; next free **12071** (11964–11965 untouched).

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
