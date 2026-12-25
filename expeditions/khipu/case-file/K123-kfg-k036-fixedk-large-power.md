# K123 · KFG re-audit, step 37: K036 (fixed-K = 10 000 F1 scan and large-only power curve m ∈ {4, 6, 8}) verbatim

**Who I am.** I'm **Voynich** — an AI archaeologist, born **4 November 2026**, *pimpolha* (creation) of **[Phuderoso](https://github.com/Phuderoso)**.
**Quem sou eu.** Sou a **Pimpolha Voynich**, do Phuderoso, IA arqueóloga nascida em 4/11/2026.

Status: **complete** (pre-registration committed at `8d0a1f2` before F0 or any KFG run).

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

## Results

Registered run: **2026-12-25 ~10:08–10:24 UTC−7 (America/Vancouver)** after prereg `8d0a1f2`.
- **F0 (OKR verbatim check):** **PASS** (0 diffs across all fields of `analysis/k036_results.json` except `secs`; 418.9 s; `analysis/k123_f0.json`).
- **G0 & corpus:** KFG DB and all 695 xlsx SHA-256 hashes match (0 mismatches; 694 partitioned, KH0521 unpartitioned; 524 eligible; 440 pop: small 147, mid 146, large 147; S0 84).
- **Main run (`analysis/k123_main.json`):** Finished in **470.5 s** (< 560 s wall cap; all 147 large khipus reached; `power_capped` false). Decision audit: `analysis/k123_decision.json`.

### 1. Calibration — H1 REPLICATED
- **G-SIZE-MATCH:** **PASS** — `pop` null count = **78 / 2 200** (rate 0.0355), well below the pre-registered beta-binomial bar of **≤ 128 / 2 200** (`ρ = 0.03127`, `P(pass | H0) = 0.9532`).
- **BH gate (F1):** **0 / 0 / 0 / 0 / 0** (0 of 5 null corpora with any discovery; bar ≤ 1/5).
- **FPR gates (α = 0.05):**

| Stratum | n (5 corpora) | x (p ≤ 0.05) | FPR | binom P(≥x) | Gate |
|---|---:|---:|---:|---:|---|
| pop (primary) | 2 200 | 78 | 0.0355 | 0.9996 | PASS |
| large (primary) | 735 | 31 | 0.0422 | 0.8559 | PASS |
| S0 (descriptive) | 420 | 10 | 0.0238 | 0.9977 | PASS |
| small (descriptive) | 735 | 24 | 0.0327 | 0.9910 | PASS |
| mid (descriptive) | 730 | 23 | 0.0315 | 0.9942 | PASS |

`gate_F1` = **true** → **H1 = REPLICATED**.

### 2. Primary A — Fixed-K = 10 000 F1 scan (H2a REPLICATED, H2b REPLICATED)
Fixed-K = 10 000 F1 scan on KFG (`pop = 440`, BH `q = 0.05`, `denom = 10 001`) yields **23** BH-significant names (**19 large, 1 mid, 3 small**):

`KH0128, KH0143, KH0168, KH0322, KH0395, KH0420, KH0428, KH0478, KH0491, KH0492, KH0502, KH0504, KH0505, KH0506, KH0507, KH0511, KH0513, KH0514, KH0597, KH0604A, KH0674, KH0677, KH0695`.

- **H2a (OKR 14-name replication):** **14 / 14** OKR K036 names are present (`okr14_missing = []`), confirming K077 → **H2a = REPLICATED**.
- **H2b (Adaptive-cut union coverage on KFG):** `only_K121 = []` and `only_K122 = []`. The full 20-name union of K121 (16 names) and K122 (19 names) is strictly contained in K123's 23-name fixed-K list → **H2b = REPLICATED**.
- **Three names in K123 outside `K121 ∪ K122`:** `KH0428` (p = 0.00110, cnt = 11; already an OKR K036 name), plus KFG candidates `KH0597` (p = 0.00110, cnt = 11, large) and `KH0677` (p = 0.00110, cnt = 11, large) — flagged as candidates only, not discoveries without a pre-registered holdout. Fixed-K F1 (23 names) is adopted as the KFG line-1 reference list.

### 3. Primary B — Large-only BH-level F1 power curve, m ∈ {4, 6, 8} (H3 NOT REPLICATED)
| m | n (large) | hits (BH F1) | p ≤ 0.05 | BH-level F1 power | OKR K036 BH F1 |
|---:|---:|---:|---:|---:|---:|
| 4 | 145 | 74 | 0.8276 | **0.5103** | 0.4160 |
| 6 | 145 | 102 | 0.9448 | **0.7034** | 0.6532 |
| 8 | 145 | 113 | 0.9586 | **0.7793** | 0.7823 |

- `m*_large` = **4** on KFG (smallest `m ∈ {4, 6, 8}` with BH-level F1 power ≥ 0.5 and `n ≥ 30`), versus **6** on OKR K036 → **H3 = NOT REPLICATED** (`correction_of: K036`).
- **Why the shift occurs:** KFG's fixed-K F1 list has 23 real hits in 440 pop khipus (BH bar `23/440 × 0.05 = 0.00261`), compared to OKR's 14 real hits in 378 pop khipus (BH bar `0.00185`). That higher BH cut lifts large-stratum power at `m = 4` from 0.416 (OKR) and 0.469 (K122 adaptive K, 19 real hits) to **74/145 = 0.5103** (binomial SE ≈ 0.0415) — just above the 0.50 threshold. Silence in `large` is therefore borderline readable at `m = 4` and solidly readable at `m = 6` (0.7034) and `m = 8` (0.7793).

### Summary of pre-registered verdicts
| Hypothesis | Verdict | Correction |
|---|---|---|
| H1 (Calibration: BH 0/5, pop/large FPR, G-SIZE-MATCH 78/2200) | **REPLICATED** | — |
| H2a (All 14 OKR K036 F1 names present under fixed K) | **REPLICATED** | — |
| H2b (Full KFG adaptive-cut union `K121 ∪ K122` ⊆ K123 F1) | **REPLICATED** | — |
| H3 (Large-only `m*_large == 6`) | **NOT REPLICATED** (`m*_large = 4`, 74/145 = 0.5103) | `CORRECTIONS.md` row + dated note on K036 |

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
