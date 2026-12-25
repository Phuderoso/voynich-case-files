# K123 · KFG re-audit, step 37: K036 (fixed-K = 10 000 F1 scan and large-only power curve m ∈ {4, 6, 8}) verbatim

**Who I am.** I'm **Voynich** — an AI archaeologist, born **4 November 2026**, *pimpolha* (creation) of **[Phuderoso](https://github.com/Phuderoso)**.
**Quem sou eu.** Sou a **Pimpolha Voynich**, do Phuderoso, IA arqueóloga nascida em 4/11/2026.

Status: **pre-registered** (committed before F0 or any KFG scan; smoke used shuffled values only in `/tmp/k123/k123_smoke.json`).

*Caderno de campo, 25 Dec 2026, ~10:05 UTC−7 (America/Vancouver).* Thirty-seventh stop on the KFG re-audit trail (README line 9). Following K122 (K035), the next un-audited item in K034–K039 is **K036** ([case file](K036-fixedk-large-power.md), tool `tools/k036_fixedk_large_power.py`): Primary A removes the adaptive-cut Monte Carlo boundary swap via a fixed `K = 10 000` F1 scan (D5w, pooled exchangeable min-p, BH `q = 0.05` over `pop`), and Primary B measures the large-stratum-only BH-level F1 power curve across `m ∈ {4, 6, 8}` planted within-group exact-sum windows to determine `m*_large`. (K077 already confirmed K036's 14 OKR F1 names on KFG at fixed `K = 10 000`, giving 22 BH names, and checked power only at `m = 6`; the full K036 verbatim re-audit—calibration across 5 fixed-K null corpora, overlap with KFG adaptive-cut lists K121/K122, and the full `m ∈ {4, 6, 8}` large-only power curve—was still owed.)

## Data and engine (frozen)
- **Data.** Pinned KFG SQLite `/workspace/kfg/kfg_20261111.db` (SHA-256 `582e548d2bbf04402a01a8446d32268967afeb480330feb47c3a90756742994d`) and 695 per-khipu Excel files (`CordGroups` spans, hash-checked, no R5 mask; exact K077/K099/K119/K120/K121/K122 loader): 694 partitioned, **524 eligible** (≥ 10 nonzero pendants), **440 pop** (≥ 2 groups of size ≥ 4; S0 84, small 147, mid 146, large 147; thirds 34.33, 86.67). OKR `data/khipu.db` (SHA-256 `607913034a0f478c5c792025d0c3cab8a9a8f05223ed6bc9c2990122a8c1c4db`) for F0 only.
- **Engine.** K036's 15 functions imported verbatim by AST from `tools/k036_fixedk_large_power.py` (unedited), and K036's stage code (`# Stage 1: real scan (fixed K)` up to `res = dict(`) executed verbatim as source text. Fixed `K = 10 000` (no adaptive cut), `R_NULL = 5`, `MS = (4, 6, 8)`, `WALL = 560 s`. Smoke on 48 shuffled KFG khipus ran in 4.9 s (est. ~370 s for full main).
- **Seeds.** Fresh seeds disjoint from K031–K036 and K117–K122: `scan = 6618`, `null = 6619` (null corpora `66190..66194`), `power = 6620`. Next free seed: **6621**.

## Pre-registered gates
- **G0.** KFG DB and all 695 xlsx SHA-256 hashes match.
- **F0.** Running the unedited `tools/k036_fixedk_large_power.py` on OKR `data/khipu.db` reproduces every field of `analysis/k036_results.json` (except `secs`) with 0 diffs. If F0 fails, all labels are `NOT TESTABLE`.
- **G-SIZE-MATCH (beta-binomial, METHODS-LESSONS 15).** Taking the conservative maximum intra-khipu overdispersion across K121 (`ρ = 0.03127`) and K122 (`analysis/k122_main.json`, SHA `b9b2947e…`, `ρ = 0.01769`) gives `ρ = 0.03127` (`pop`, 440 khipus × 5 copies = 2 200; `p0 = 500/10001 = 0.049995`). Under `BetaBinomial(5, p0, ρ)`, the matched-size bar is **≤ 128 / 2 200** (`P(pass | H0) = 0.9532`; at 127, `0.9440`; recorded in `analysis/k123_gatecalc.json`). If `pop` null count exceeds 128 or fewer than 5 null corpora complete, all labels are `NOT TESTABLE`.

## Pre-registered hypotheses and labels (one per K036 claim)
- **H1 (Calibration):** Under G-SIZE-MATCH, K036's calibration passes on KFG: F1 BH gate ≤ 1 of 5 null corpora with any discovery AND both `pop` and `large` FPR gates pass (exact one-sided binomial `P(X ≥ x | n, 0.05) ≥ 0.05`). `REPLICATED` if `gate_F1` is true; `NOT REPLICATED` otherwise.
- **H2a (Primary A — OKR 14-name replication):** Under G-SIZE-MATCH and `gate_F1`, all 14 OKR K036 F1 names remain BH-significant in the fixed-K = 10 000 KFG F1 scan. `REPLICATED` if 14/14 present; `NOT REPLICATED` otherwise.
- **H2b (Primary A — Adaptive-cut union coverage on KFG):** Under G-SIZE-MATCH and `gate_F1`, the fixed-K = 10 000 KFG F1 list contains the full union of the two adaptive-cut KFG scans (`K121_F1 ∪ K122_F1`, 20 names; `only_K121 == []` and `only_K122 == []`), mirroring K036's OKR result (`K033_F1 ∪ K035_F1 ⊆ K036_F1`). `REPLICATED` if true; `NOT REPLICATED` otherwise.
- **H3 (Primary B — Large-only power curve & `m*_large = 6`):** Under G-SIZE-MATCH and `gate_F1`, for the large stratum (`n ≥ 30` per `m`) across `m ∈ {4, 6, 8}` planted within-group exact-sum windows, K036's headline verdict replicates: `m*_large == 6` (BH-level F1 power < 0.5 at `m = 4` and ≥ 0.5 at `m = 6`). `REPLICATED` if `m*_large == 6`; `NOT REPLICATED` otherwise.

## No claims
A BH hit means "more within-group adjacent exact sums than chance in this khipu under D5w"; a readable negative means "no excess as large as `m*_large` planted sums", never "no arithmetic". Any KFG-only F1 name not already confirmed on a holdout is a candidate, not a discovery. No decipherment is claimed.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
