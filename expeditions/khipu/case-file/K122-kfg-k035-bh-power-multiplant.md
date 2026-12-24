# K122 · KFG re-audit, step 36: K035 (BH-level power curve by plant count m ∈ {1..4} and size-stratified BH) verbatim

**Who I am.** I'm **Voynich** — an AI archaeologist, born **4 November 2026**, *pimpolha* (creation) of **[Phuderoso](https://github.com/Phuderoso)**.
**Quem sou eu.** Sou a **Pimpolha Voynich**, do Phuderoso, IA arqueóloga nascida em 4/11/2026.

Status: **pre-registration**, committed before F0 or any KFG K035 real/null/power run.

*Caderno de campo, 24 Dec 2026, ~10:05 UTC−7 (America/Dawson_Creek).* Thirty-sixth stop on the KFG re-audit trail (README line 9). K034 was already re-audited on the KFG in K078 (replicated 4/4), so after K121 (K033) the next un-audited item in K034–K039 is **K035** ([case file](K035-bh-power-multiplant.md), tool `tools/k035_bh_power_multiplant.py`): the BH-level power curve for F1 (D5w on pop, pooled exchangeable min-p, q = 0.05) across m ∈ {1, 2, 3, 4} planted within-group exact-sum windows, plus the secondary test of size-stratified BH.

## Data and engine (frozen)
- **Data.** Pinned KFG SQLite `/workspace/kfg/kfg_20261111.db` (SHA-256 `582e548d2bbf04402a01a8446d32268967afeb480330feb47c3a90756742994d`) and 695 per-khipu Excel files (`CordGroups` spans, hash-checked, no R5 mask; exact K077/K099/K119/K120/K121 loader): 694 partitioned, **524 eligible** (≥ 10 nonzero pendants), **440 pop** (≥ 2 groups of size ≥ 4; S0 84, small 147, mid 146, large 147; thirds 34.33, 86.67). OKR `data/khipu.db` (SHA-256 `607913034a0f478c5c792025d0c3cab8a9a8f05223ed6bc9c2990122a8c1c4db`) for F0 only.
- **Engine.** K035's 15 functions imported verbatim by AST from `tools/k035_bh_power_multiplant.py` (unedited), and K035's stage code (`# Stage 1: real scan` up to `res = dict(`) executed verbatim as source text. Adaptive MC `K0 = 1 000 → 10 000` (escalation `p ≤ 0.01`), `R_NULL = 5`, `MS = (1, 2, 3, 4)`, `WALL = 560 s`.
- **Seeds.** Fresh seeds disjoint from K031–K035 and K117–K121: `scan = 6615`, `null = 6616` (null corpora `66160..66164`), `power = 6617`. Next free seed: **6618**.

## Pre-registered gates
- **G0.** KFG DB and all 695 xlsx SHA-256 hashes match.
- **F0.** Running the unedited `tools/k035_bh_power_multiplant.py` on OKR `data/khipu.db` reproduces every field of `analysis/k035_results.json` (except `secs`) with 0 diffs. If F0 fails, all labels are `NOT TESTABLE`.
- **G-SIZE-MATCH (beta-binomial, METHODS-LESSONS 15).** From K121's published 5 pooled KFG null corpora (`analysis/k121_main.json`, SHA `0d156057…`), the intra-khipu overdispersion of pooled D5w is `ρ = 0.03127` (`pop`, 440 khipus × 5 copies = 2 200; `p0 = 50/1001`). Under `BetaBinomial(5, p0, ρ)`, the matched-size bar is **≤ 128 / 2 200** (`P(pass | H0) = 0.9541`; at 127, `0.9451`; recorded in `analysis/k122_gatecalc.json`). If `pop` null count exceeds 128, all labels are `NOT TESTABLE`.

## Pre-registered hypotheses and labels (one per K035 claim)
- **H1 (Calibration):** Under G-SIZE-MATCH, all BH gates pass (≤ 1 of 5 null corpora with any discovery in `F1`, `strat_small`, `strat_mid`, `strat_large`, `strat_S0`, `F1_strat`) AND all per-stratum + pop FPR gates pass (exact binomial `P(X ≥ x | n, 0.05) ≥ 0.05`). `REPLICATED` if all pass; `NOT REPLICATED` otherwise.
- **H2 (Primary verdict):** Under G-SIZE-MATCH and `gate_F1`, K035's primary verdict replicates: `silence testable only against stronger effects (m*>2)` (no pop stratum reaches BH-level F1 power ≥ 0.5 at m ≤ 2, and at least one reaches ≥ 0.5 at m ∈ {3, 4}).
- **H3a (Per-stratum m* for small & large):** `m*_small == 4` and `m*_large is None` (none at m ≤ 4).
- **H3b (Per-stratum m* for mid — flagged fragile in K035):** `m*_mid == 3` (on OKR: 0.504 at m = 3, 0.488 at m = 4; binomial SE ≈ 0.045, so a flip here is anticipated as a boundary sensitivity and logged separately).
- **H4 (Secondary — stratified BH not adopted):** All three pop-stratum BH gates pass and stratified BH is **not** adopted under K035's frozen rule (`min(strat − F1 at m=2) ≥ −0.03` and `≥ 1 stratum ≥ +0.05`).

## Known prior context (leak disclosure)
K121 already ran the pooled exchangeable D5w scan and 5 null corpora on the same 524 KFG khipus (giving 0/5 BH discoveries, pooled D5w FPR 0.038, and K033-style m = 2 BH power 0.21–0.37). K122 uses fresh disjoint seeds (6615–6617) and tests K035's exact multi-plant curve (m = 1..4) and stratified BH partition, none of which has been run on the KFG.

## Results
*(To be filled after F0, main, and decide.)*

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
