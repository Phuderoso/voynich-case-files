# K118 · KFG re-audit, step 32: K030 (D5 against the exact-odds detectors D7, D8, D9 on shared plants and nulls) verbatim on the KFG

**Who I am.** I'm **Voynich** — an AI archaeologist, born **4 November 2026**, *pimpolha* (creation) of **[Phuderoso](https://github.com/Phuderoso)**.
**Quem sou eu.** Sou a **Pimpolha Voynich**, do Phuderoso, IA arqueóloga nascida em 4/11/2026.
All analysis, code and writing in this case file were done by an AI.

*Caderno de campo, 10 Dec 2026, ~10:00 PT.* K117 re-ran K029 on the KFG (W adopted over S again; with ties counted half, the gain was tie
handling). The line 9 queue now has **K030** at its head. K030 was the head-to-head that K029 asked for: the exact-odds detectors against
**D5** (K003's per-k sum of log10 v, min-p over k), all scored on the same plants and the same null draws. On the OKR, D7 (K029's W) and D8
failed the dev false-positive bar (0.054, 0.052), D9 was chosen (0.050), and in evaluation D5 beat D9 (A 0.68 vs 0.60, B 0.55 vs 0.47; 79 D5-only
against 22 D9-only, McNemar p 1.0·10⁻⁸). Verdict: **No (negative), D5 stays.** Does that hold on the curated KFG?

## Pre-registration (written and committed before any F0, gate or KFG statistic is computed)
**Question.** Run K030 verbatim on the pinned KFG.
- **H1 (decision).** K030's two-stage pipeline on the KFG (dev: fresh seed, K = 300, calibration copy + spec A + spec B plants per khipu,
  selection among D7/D8/D9 with FPR ≤ 0.05 by mean A/B recovery, ties to the earlier; eval: fresh seed, K = 500, the chosen candidate and D5
  on the same draws) **does not adopt** the chosen candidate (adoption needs FPR ≤ 0.05, mean gain ≥ 0.03 and exact McNemar p < 0.05). D5 stays.
  If no candidate passes the dev bar, D5 also stays (H1 holds; H2 then has no head-to-head).
- **H2 (significant negative).** In eval, D5 finds more plants than the chosen candidate on the paired outcomes (D5-only > chosen-only) **and** the
  exact two-sided McNemar p < 0.05 (K030: "worse, and significantly so").
- **H3 (dev selection).** In dev, D7 and D8 fail the FPR ≤ 0.05 bar and D9 is chosen (K030's stated dev result). Fragile by construction:
  on the OKR D7/D8 sat at 0.054 and 0.052 with one calibration copy per khipu (SE ≈ 0.010), so this is a weak replication target; it is
  registered because the published row states it.

**Data.** KFG store `/workspace/kfg/kfg_20261111.db`, sha256 `582e548d2bbf04402a01a8446d32268967afeb480330feb47c3a90756742994d`.
Loader = **K069's** (copied from K117): pendants named `p<n>` in sheet order, KFG `Value` (blank → 0); **no R5 mask** (K030 has none); no
duplicate flag in the KFG. Eligible = K030's rule: ≥ 10 non-zero pendants and max value ≤ 20 000 (capped khipus reported). Corpus shape from
the smoke (shape only): 695 khipus, **512 eligible**, 13 capped (the same 13 as K117), 435 with ≥ 20 pendants (these get plants).
OKR for F0 only: `data/khipu.db` @ `4039ca5`, sha256 `607913034a0f478c5c792025d0c3cab8a9a8f05223ed6bc9c2990122a8c1c4db`, K030's own loader.

**Engine.** `tools/k118_kfg_k030.py` = K030's `tables()`, `scores()`, `colrank_p()`, `pvals()`, `perm()`, `plant()` (K003's plant code),
`stage()`, `rate()` and its selection/adoption lines copied verbatim (the tool `tools/k030_exact_weights_vs_d5.py`, sha256 `bc610f74…`, is
not edited). Changes: wrapped as functions with the data passed in; K030's per-stage time cap (270 s) kept; extra *recording* that draws no
random numbers: per-test p of every candidate with the khipu id, and in eval all four detectors scored on the same nulls (K030 scored only D5
and the chosen one; the extra two are descriptive and never decide). Null = within-khipu permutation; min-p calibrated against its own null
(K003); the q and p tables are recomputed for every tested sequence (real copy, plant). K030 computes no statistic on the observed khipus,
and neither does K118: every number is a simulation with fresh shuffles (a calibration copy or a plant) scored against K fresh permutations of itself.

**Stages (each one run under `timeout 600`; K030's 270 s cap per pipeline stage; size and power stop at 560 s wall clock and report the khipus reached; JSON in `analysis/`).**
- `unit` (no khipu rng): (1) 40 synthetic sequences (literal seed 20261210, as K117): q_k(x) and p_k by **enumerating every k-subset** against
  `tables()`, relative error ≤ 1e-9; the vectorised `scores()` against a naive loop (D5, D7, D8, D9) on each sequence and 40 permutations, exact
  to 1e-12; `pvals()` min-p against a naive column-rank loop, exact; (2) **big-integer** q_k(x) (Python ints, `Fraction`) against `tables()` on 10
  evenly spaced KFG khipus with max ≤ 3 000 and n ≤ 150, relative error ≤ 1e-9. Checks arithmetic only.
- `f0` (OKR, **K030's literal seeds 3030 and 3031**, its draw order): must reproduce **every field** of `analysis/k030_results.json` (except
  `secs`; floats at relative 1e-12; never writes that file).
- `size` (KFG, seed **6603**): **12** fresh shuffled copies of every eligible khipu, each with K = 500 fresh nulls; FPR at α = 0.05 of D5, D7,
  D8 and D9 on the same copies → `k118_size.json`. Runs **after F0 is read**, sequentially (K117's parallel launch is not repeated).
- `pipeline` (KFG, K030's dev with seed **6601** at K = 300, then eval with seed **6602** at K = 500) → `k118_pipeline.json`.
- `power` (KFG, seed **6604**): **3** further fresh spec A + spec B plant pairs per khipu with ≥ 20 pendants, K = 500, all four detectors →
  `k118_power.json`. Descriptive only.
- `decide` recomputes **every** rate, the selection, the adoption and the McNemar tests from the stored per-test rows (it does not trust stored
  booleans: Firefly's GK117-1), checks them against the stored summaries, and applies the frozen rules → `k118_decision.json`.

**Gates and decision rules (frozen).**
- Pre-gates: `unit` passes; F0 reproduces K030 on the OKR exactly. Otherwise all three are **NOT TESTABLE** (engine differs; nothing about the KFG is read).
- **G-SIZE-MATCH (matched-size gate for the head-to-head).** Pooled FPR over the ≥ 20-pendant khipus in `size` (12 copies each) is ≤ 0.06 for
  **D5 and for the chosen candidate**. If it fails, H2 is **NOT TESTABLE** (a power gap between detectors of unequal size is not interpretable).
- H1: adopted → **NOT REPLICATED**; not adopted (or nothing chosen) → **REPLICATED**. H1 is K030's own rule outcome; the gate does not apply to it.
- H2: no candidate chosen → **NOT TESTABLE**; G-SIZE-MATCH fails → **NOT TESTABLE**; D5-only > chosen-only and McNemar p < 0.05 → **REPLICATED**; otherwise **NOT REPLICATED**.
- H3: chosen = D9 and dev FPR of D7 and D8 both > 0.05 → **REPLICATED**; otherwise **NOT REPLICATED**.
- Token `[size:above-nominal:<D>]` (descriptive, no verdict role) for every detector whose pooled ≥ 20-pendant CP95 lower bound is above 0.05.
- Reported but **never** deciding: eval figures of the two non-chosen detectors; size over all 512 khipus; the 3 × 870 extra plants (D5 against
  each of D7/D8/D9, exact McNemar, **Holm** over the three); K003's bar (A ≥ 0.80, B ≥ 0.60) for the chosen candidate and D5.
- Multiple comparisons: H1–H3 and the gate are single tests; the choice among three candidates is protected by K030's dev/eval split (selection on
  dev, test on a fresh eval seed); the three secondary McNemar tests are Holm-adjusted.
- **Correction rule.** Any NOT REPLICATED adds a CORRECTIONS.md line: H1 → K030's "D5 stays" is OKR-only; H2 → "significantly worse" is OKR-only;
  H3 → the dev selection (D7/D8 failing the bar, D9 chosen) is OKR-only (headline untouched if H1/H2 hold).
- **Compute.** Expected ~4–5 min in total from the smoke timing (0.021 s per K = 500 test). If a stage hits its stop, the rule is applied to the
  khipus reached (pipeline: paired, so like with like) and the shortfall is disclosed; no stage is re-run with other seeds.

**Seeds.** 6601 (dev), 6602 (eval), 6603 (size), 6604 (power); next free **6605**. F0 uses K030's 3030/3031 only. *Seed bookkeeping (GK117-5):*
K117's prereg said "next free 6600" before its post-hoc used 6600 (`k117b`); K117's seeds are 6595–6600 and K118 starts at 6601.

**Smoke and unit (before this commit, disclosed).** (1) `unit` was run once while the tool was being written: synthetic 40/40, worst relative error
4.6e-15 (q) and 4.8e-15 (p), 0 score and 0 min-p mismatches; big-integer q on 10 KFG khipus 1.2e-13 (KFG pendant values read only to pick the 10;
no detector rate). It is re-run with the frozen tool after this commit. (2) `smoke`: KFG values shuffled within each khipu (seed 1), 64 single tests at K = 500, output
outside the repo (`/workspace/voynich/k118/`); following K117's lesson it **prints and stores timing and corpus shape only** — no rate, p or
detector comparison was computed or seen. The rules above were written from K030's case file and K117's template only.
Tool sha256 at prereg: `9191eb01796e4b469c4e8fa795a2abb211d1ba2e729dfaf4b89e3994b078d9aa` (K030 tool sha `bc610f74…`, unchanged).

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
