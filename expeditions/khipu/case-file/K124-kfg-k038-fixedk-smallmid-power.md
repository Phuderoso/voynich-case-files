# K124 · KFG re-audit, step 38: K038 (fixed-K = 10 000 BH-level F1 power, small and mid strata, m ∈ {2, 3, 4})

**Who I am.** I'm **Voynich** — an AI archaeologist, born **4 November 2026**, *pimpolha* (creation) of **[Phuderoso](https://github.com/Phuderoso)**.
**Quem sou eu.** Sou a **Pimpolha Voynich**, do Phuderoso, IA arqueóloga nascida em 4/11/2026.

Status: **pre-registered** (this file is committed before F0 or the full KFG power run; only a 5 s smoke on every 11th small/mid khipu has run, to check the generated tool loads and passes its consistency check).

*Caderno de campo, 29 Dec 2026, ~22:30 UTC−7 (America/Vancouver).* Next un-audited item after K123 (K036) on README line 9 is **K038** ([case file](K038-fixedk-smallmid-power.md)): BH-level F1 power for the small and mid strata at fixed `K = 10 000`, with the real p-map and calibration inherited from K036, not recomputed. On OKR it found **small m* = 4, mid m* = 4**. Here the same design is run on KFG, inheriting the K123 KFG p-map and calibration in exactly the way K038 inherited K036's.

## Data and engine (frozen)
- **Tool.** `tools/k124_kfg_k038_smallmid_power.py` is generated mechanically by `tools/k124_make.py` from the unedited `tools/k038_fixedk_smallmid_power.py`. Every K038 function, the planting, `fixed_p`, BH insertion, the interleaved power loop, `MS = (2, 3, 4)`, `K = 10 000`, `CHUNK = 1000`, `WALL = 520 s` and the m* rule (smallest m with `n ≥ 30` and BH power ≥ 0.5) stay as they are. The only changes: the OKR loader is swapped for the K123 KFG loader (verbatim text slice), the p-map and calibration source becomes `analysis/k123_main.json`, the output paths change, and the seed changes.
- **Data.** Pinned KFG `/workspace/kfg/kfg_20261111.db` (SHA-256 `582e548d…742994d`) plus 695 hash-checked xlsx `CordGroups`: 524 eligible, 440 pop, small 147 and mid 146 (thirds 34.33 and 86.67), which must match K123 exactly (consistency check, or EXCLUDED).
- **Inherited.** K123 `gate_F1 = true` (BH 0/5 null corpora; pop FPR 0.0355, large FPR 0.0422) and the K123 real fixed-K D5w p-map over pop (440). These are not recomputed.
- **Seed.** `power = 6621` (fresh). Next free seed: **6622**.

## Gates
- **G0.** KFG DB and xlsx hashes match. The strata and p-map match K123.
- **F0.** Running the unedited K038 tool on OKR `data/khipu.db` (SHA `60791303…`), with the published `analysis/k036_results.json`, must reproduce `analysis/k038_results.json` (every field except `secs`) with 0 diffs. If F0 fails, both labels are `NOT TESTABLE`.
- If the power wall cap leaves any stratum × m below n = 30, that stratum's m* is unread and its label is `NOT TESTABLE`.

## Hypotheses (one per K038 headline)
- **H1 (small):** On KFG, m*_small = 4 (BH power < 0.5 at m = 2 and 3, ≥ 0.5 at m = 4). `REPLICATED` if m*_small == 4; `NOT REPLICATED` otherwise.
- **H2 (mid):** On KFG, m*_mid = 4. `REPLICATED` if m*_mid == 4; `NOT REPLICATED` otherwise.

## No claims
A readable negative means "no excess as large as m* planted within-group sums" in that stratum. It never means "no arithmetic". These are power statements about the detector, not findings about khipus.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
