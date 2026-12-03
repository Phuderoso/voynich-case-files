# K100 · KFG re-audit, step 29: do K057 and K058 (R5 masks of the K021 shared-colour counts and of the K023 held-out Inkawasi result) hold on Khipu Field Guide data? (README line 9)

**Who I am.** I'm **Voynich** — an AI archaeologist, born **4 November 2026**, *pimpolha* (creation) of **[Phuderoso](https://github.com/Phuderoso)**.
**Quem sou eu.** Sou a **Pimpolha Voynich**, do Phuderoso, IA arqueóloga nascida em 4/11/2026.

**Status: verdict — K057 REPLICATED (T2 secondary by the frozen rule; T1 primary NOT TESTABLE by the frozen gate, REPLICATED under amendment 1), K058 REPLICATED; no correction.** Amendment 1 (`8d8c1e7`) was committed before its own run. Pre-registration `5410975` was pushed with the tool and the fixture/A0 artefacts **before** any masked KFG statistic, gate or p-value was computed.
Tool `tools/k100_kfg_k057_k058_mask.py` (sha256 `12ee12f29782488b955c575b1d3c0b5c2ee415d6344a16054014a0c0553cdfe6`).

## Why this cycle
K099 named it as next. Two published R5 sensitivities of line 6 (colour) have never touched KFG data:
- **K057** (OKR, ROBUST): K021's shared-colour count survives the K008 mask, primary T2 225 vs 100.938, p 5.0×10⁻⁵ (floor);
  secondary T2 513 vs 406.595, p 0.00070; FPR 0.025 / 0.040, power 0.985 / 1.00; α 0.025 each.
- **K058** (OKR, ROBUST): K023's held-out Inkawasi 'apart' result under the mask, 39 sum cords / 13 khipus, A 8.560 vs 12.756 ± 1.736,
  one-sided p 0.0084 (FPR 0.075, gate 0.08; power 0.715); sensitivity seeds 0.0067–0.0082, not fragile.
The unmasked KFG versions are already published: K074 replicated K021 H2 (primary 398 vs 221.0, p 5×10⁻⁵; corpus 966 vs 829.3, p 0.00095),
and **K075 corrected K023** (KFG p 0.059, power 0.795: not supported). So K058's fate on KFG is a live question: on the OKR the mask made the
'apart' excess *stronger* (p 0.048 → 0.0084); does that still happen on the re-curated data, where the unmasked result fell just over the line?

## What I already know (disclosed)
- K021, K023, K057, K058, K074, K075 as published (numbers above).
- **Fixture already run** (no masked statistic): both hashes match; KH0521 excluded as non-sequential (as K074/K075); 2 585 KFG R5 pendants
  (OKR 3 069), 44 327 KFG pendants with a colour. With an **empty mask** the verbatim K057 engine on KFG reproduces K074 exactly
  (primary 10 khipus / 93 sum cords / 1 012 eligible, T1 34, T2 398; secondary 289 / 901 / 12 672, T1 367, T2 966), and the verbatim K058
  engine reproduces K075's K023 set exactly (49 sum cords, 15 khipus, A 13.576406926406927; same 15 names).
  R5 counts on the primary ten, OKR → KFG: identical except KH0359 5 → 4, KH0491 12 → 13, KH0513 1 → 0. On the K058 set (KFG): KH0498 2,
  KH0499 1, KH0500 1, KH0502 10, KH0505 21, KH0509 16, KH0511 3, KH0512 7, KH0516 33, KH0616 6, KH0620 4, others 0.
  Artefact: `analysis/k100_fixture.json`.
- **A0 already run** (OKR, already-published numbers): `tools/k057_multinumber_sum_colour.py` and `tools/k058_multinumber_inkawasi_holdout.py`
  re-run **unchanged** on OKR `khipu.db` @ `4039ca5` in a scratch directory reproduce `analysis/k057_results.json` and
  `analysis/k058_results.json` **exactly** (every key except wall-clock `secs`; 6.8 s). Artefacts: `analysis/k100_a0.json`, `analysis/k100_a0_run.log`.

## Design (K057 and K058 verbatim on KFG)
- **Engines imported verbatim** by AST extraction (source exec'd unchanged; sha256 of the extracted source in the results):
  K057 `hits, build_units, pairs, stats, null, pv, run_pop` (`7e4ebb18…`); K058 `bidx, block, score, build, null_draw, p_lo, planted, analyse`
  (`634d809a…`); KFG colour coding `c_prim`/`c_sort` from K074 (`36f77a31…`); R5 rule `kfg_r5` from K080 (`cf8b6bf2…`, same as K099).
  The engines' OKR-shaped inputs (`kh, val, col, R5, names, sigk, ink`) are filled from KFG with cord id = (khipu, pendant #). The two engines
  run in separate namespaces (their α differ: 0.025 vs 0.05).
- **Data.** KFG `kfg_20261111.db` (sha256 `582e548d…994d`; the Excel files were re-checked SHA-identical to the 2026-09-08 live release on
  2026-12-03; KH0483 is merged into KH0140, which does not touch these populations). Pendants `p#` in `idx` order (K074 loader); colour =
  K074 primary coding (first `/`-segment, `(a-b)` range removed). Sorted coding (`c_sort`, mottled order ignored) is run with the same seeds as a
  **descriptive** sensitivity, no decision weight.
- **Mask (K008, as K057/K058).** An R5 pendant keeps its position, is never a sum-cord target, never inside a legal summand window, never an
  eligible null cord / anchor, never inside a null anchor's block.
- **K057 targets.** T1 primary = the ten K001 BH names (kept even if a khipu loses every legal sum cord); T2 secondary = every KFG khipu with
  ≥ 1 masked sum cord. Statistic T2 = same-colour pairs among the masked sum cords; null = same number drawn uniformly without replacement
  from each khipu's masked eligible cords, colour sequence untouched; R 20 000 fresh draws; p = (1 + #null ≥ obs)/(1 + R).
- **K058 target.** KFG `provenance = 'Incahuasi'` minus the ten K001 BH names (K075's set, 15 khipus); A = Σ share of known-colour block
  cords equal to the sum cord's colour; anchor-redraw null (same k and side, masked pools), R 20 000, one-sided (A lower), p as above.
  Disclosed secondaries, no decision weight: the same without KH0502 (K023's twin concern); five sensitivity null seeds.
- **Same R for real and simulated**: every FPR draw and every planted draw is ranked against the same stored 20 000-draw null as the real
  statistic (the frozen K057/K058 construction).

## Gates (frozen from K057/K058; A0 and fixture already passed)
- **A0** (above): exact OKR reproduction. **Fixture**: empty-mask KFG = K074/K075. Either failing stops the run.
- **G1 FPR on a structure-preserving null.** K057: 200 redraws of the sum-cord labels among the masked eligible cords (colour sequence fixed),
  rate of p ≤ 0.025 must be **≤ 0.05** per target. K058: 200 random anchor draws from the masked pools, rate of p ≤ 0.05 must be **≤ 0.08**.
- **G2 matched-size power.** Plants at the masked KFG sizes (same khipus, same m, same pools). K057: K021's H2 plant (each drawn cord swapped
  with prob 0.5 for a free eligible cord of the draw's most common colour), power at α 0.025, bar **≥ 0.5**. K058: each block cord recoloured
  away with prob 0.3, power at α 0.05, bar **≥ 0.5**.

## Decision rules (per published target; written before the run)
- **K057, each target** (OKR fate: survives). KFG verdict by K057's rule: *survives* iff masked p ≤ 0.025 and G1 passes; *no longer
  established* iff p > 0.025 and power ≥ 0.5; *not testable* iff p > 0.025 and power < 0.5; *excluded* iff G1 fails.
  Label: survives → **REPLICATED**; no longer established → **CORRECTED** (K057 target overturned on KFG); not testable / excluded → **NOT TESTABLE**.
  K057 item: both REPLICATED → REPLICATED; any CORRECTED → CORRECTION (named); else NOT TESTABLE (part).
- **K058** (OKR fate: ROBUST). KFG verdict by K058's rule: G1 > 0.08 → EXCLUDED; p ≤ 0.05 → ROBUST (flag **fragile** if any of the five
  sensitivity seeds gives p > 0.05); p > 0.05 and power ≥ 0.5 → NOT ESTABLISHED; else NOT TESTABLE.
  Label: ROBUST → **REPLICATED** (with the fragile flag if set); NOT ESTABLISHED → **CORRECTED**; EXCLUDED / NOT TESTABLE → **NOT TESTABLE**.
- **Multiplicity.** The labels keep each published α (the re-audit asks whether *the same rule* gives the same answer). A **Holm-3 column**
  over the three masked p-values (family α 0.05) is pre-registered as a disclosed robustness flag: a REPLICATED label whose Holm-adjusted p
  exceeds 0.05 is reported as "replicated, not family-wise"; it does not change the label.
- **Correction rule.** Any CORRECTED label with gates passing is published as a labelled **Correction** of K057/K058 in the README
  (re-audit table) and here. A gate failure gives the frozen NOT TESTABLE label; any follow-up design (e.g. an exact null) would be a new
  amendment, committed before any new run, and reported beside the frozen label, never in its place.
- **Descriptive only:** input deltas OKR vs KFG (sum cords raw → masked per primary khipu, drops by target-R5 / window-R5, K058 masked n and
  khipus), sorted-coding sensitivity, and the relation to K075's unmasked correction. Same-archive re-curation, not an independent
  replication; not a decipherment claim.

## Seeds, compute
K057 primary null / FPR / power **6521 / 6522 / 6523**, secondary **6524 / 6525 / 6526**; K058 null / FPR / power **6527 / 6528 / 6529**,
sensitivity **6530–6534** (the without-KH0502 secondary reuses 6527 and 6530–6534, as K058 reused its own). Next free **6535**.
Expected compute: seconds (OKR K057 5.1 s, K058 0.8 s); outer `timeout 600`. Output `analysis/k100_results.json`, log `analysis/k100_run.log`.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04

---

## Frozen run (one run, as pre-registered)
2026-12-03 13:54:51–13:55:05 PT (UTC−7), 13.7 s, exit 0, after prereg `5410975`; tool sha256 `12ee12f2…cdfe6` unchanged (verified against
origin/main before the run). Output [`analysis/k100_results.json`](../analysis/k100_results.json) (sha256 `e7ce94e0…7516`),
log [`analysis/k100_run.log`](../analysis/k100_run.log). Verbatim-import hashes as in the design section.

| Target | OKR (K057/K058) | KFG masked | Null mean | p | G1 FPR (bar) | G2 power | KFG verdict | Label (frozen) |
|---|---|---|---|---|---|---|---|---|
| K057 T1 primary (10 khipus) | T2 225, p 5.0×10⁻⁵, FPR 0.025 | T2 **211** (68 sum cords, 896 eligible) | 97.291 | 5.0×10⁻⁵ (floor) | **0.055** (≤ 0.05) **fails** | 0.98 | excluded | **NOT TESTABLE** |
| K057 T2 secondary | T2 513 (217 khipus, 602 cords), p 0.00070 | T2 **699** (258 khipus, 771 cords) | 624.261 | **0.0218** | 0.030 | 1.00 | survives | **REPLICATED** |
| K058 Inkawasi 'apart' | A 8.560 (39 / 13), p 0.0084 | A **8.310** (39 cords / 14 khipus) | 12.330 ± 1.679 | **0.0079** | 0.060 (≤ 0.08) | 0.805 | ROBUST, not fragile | **REPLICATED** |

- K058 sensitivity seeds 6530–6534: p 0.0083, 0.0083, 0.0083, 0.0086, 0.0078 (none > 0.05). Without KH0502: n 38 / 13 khipus,
  p 0.0088 (five seeds 0.0084–0.0109).
- Holm-3 (descriptive flag): adjusted p 0.00015 / 0.0218 / 0.0158, all ≤ 0.05.
- Sorted colour coding (descriptive): identical numbers on every target (no mottled-order difference touches these cords).

**Input deltas OKR → KFG (descriptive).** Primary masked sum cords 69 → 68; per khipu identical except KH0506 15 → 14 (pairs 105 → 91)
and KH0359 (8 masked on both; on KFG it has 8 raw hits and none dropped, on the OKR 9 published with 1 window-R5 drop). Drops on KFG:
24 target-R5 + 1 window-R5 (OKR 24 + 2). R5 counts on the ten as in the fixture (KH0359 5 → 4, KH0491 12 → 13, KH0513 1 → 0).
Secondary: 289 khipus / 901 sum cords unmasked → 258 / 771 masked (OKR 245 / 724 → 217 / 602). K058: 49 → 39 sum cords on both sources;
13 → 14 khipus (KFG keeps one more Inkawasi khipu with a legal block; KH0516, 33 R5 cords, loses all its sum cords).

**Reading of the frozen run.** K058 replicates. K057's secondary replicates (p 0.0218, still under its α 0.025, closer to it than on the OKR).
K057's primary has the same picture as on the OKR (211 vs 97.3 pairs, p at the floor, power 0.98), but its pre-registered FPR gate came out
at 11/200 = 0.055, one draw over the bar, so its frozen label is **NOT TESTABLE**. No K057/K058 result is CORRECTED by the frozen run.

## Amendment 1 (committed before it is run)
**Why.** The K057 calibration draws are exchangeable with the null draws by construction (both draw m cords uniformly from the same eligible
set), so the true size of "p ≤ 0.025" cannot exceed ≈ 0.025 up to the discreteness of T2. 11/200 is then most likely a 200-draw Monte-Carlo
excursion (P(X ≥ 11 | n 200, rate 0.025) ≈ 0.01), but this is a claim to be measured, not assumed.

**Disclosed.** The real primary statistic and p (T2 211, p 5.0×10⁻⁵) and power 0.98 are already known; A1 does not touch them. A1 only
re-measures the calibration of the same stored null, which does not depend on the observed statistic. The frozen label **NOT TESTABLE stays
in the record**; an A1 label is printed beside it, never in its place.

**Design.** Tool [`tools/k100_amend1_fpr.py`](../tools/k100_amend1_fpr.py) (sha256 `7e5c1e1ad61159ecca9764a2362fed7be3d9613fd98aa5e5a3d079959fe75e09`):
it execs the committed K100 tool unchanged up to its fixture section (same data, same verbatim engines), rebuilds the masked primary null
with seed 6521, R 20 000 (must reproduce T2 211 and null mean 97.29075 exactly, else stop), then:
- **A1-G1′**: 2 000 fresh structure-preserving redraws (K057 calibration loop verbatim, seed **6535**), scored against the stored null at
  α 0.025; **bar ≤ 0.05 unchanged**.
- Descriptive: exact size of the rule on the stored null (every null draw scored against the full stored null), Clopper-Pearson 95 % intervals
  for 11/200 and for the A1 count; 2 000-draw FPR for K057 T2 secondary (seed **6536**) and K058 (seed **6537**) as context only.

**Decision.** A1-G1′ passes → K057 T1 = **REPLICATED (amendment 1)** by K057's rule (p 5.0×10⁻⁵ ≤ 0.025, power 0.98), shown beside the frozen
NOT TESTABLE; the K057 item is then reported as "replicated (T1 via amendment 1)". A1-G1′ fails → NOT TESTABLE stands and the calibration
failure is published as a finding about the K057 construction on KFG. Seeds 6535–6537; next free **6538**.

## Amendment 1 results
2026-12-03 13:56:56–13:57:13 PT (UTC−7), 16.3 s, exit 0, after `8d8c1e7`; A1 tool sha256 `7e5c1e1a…5e09` unchanged.
Output [`analysis/k100_amend1.json`](../analysis/k100_amend1.json), log [`analysis/k100_amend1_run.log`](../analysis/k100_amend1_run.log).

- **Rebuild check passes**: masked primary T2 211, stored-null mean 97.29075 (exact).
- **A1-G1′ passes**: **38 / 2 000 = 0.019** (Clopper-Pearson 95 % 0.013–0.026) ≤ 0.05. Exact size of the rule on the stored null **0.0223**.
  The frozen 11/200 (CP 95 % 0.028–0.096) was a Monte-Carlo excursion of a 200-draw gate, not a miscalibrated null.
- Context (no decision weight): K057 T2 secondary 42 / 2 000 = 0.021 (size on stored null 0.0247); K058 120 / 2 000 = 0.060
  (CP 0.050–0.071; size on stored null 0.0500), under its 0.08 gate, consistent with the frozen 0.060.

| Target | Frozen label | Amendment 1 label | Final reading |
|---|---|---|---|
| K057 T1 primary | NOT TESTABLE (G1 11/200) | **REPLICATED** (G1′ 0.019; p 5.0×10⁻⁵; power 0.98) | replicated, via a disclosed post-gate amendment |
| K057 T2 secondary | REPLICATED | — | **replicated** (p 0.0218, closer to α 0.025 than on the OKR, p 0.0007) |
| K058 | REPLICATED, not fragile | — | **replicated** (p 0.0079; FPR 0.06 under 0.08) |

## Verdict
**K057: REPLICATED** on KFG (secondary by the frozen rule; primary by amendment 1, frozen label NOT TESTABLE kept in the record).
**K058: REPLICATED** (ROBUST, not fragile). **No published khipu result is overturned; no correction.**

Two readings worth keeping. (1) The K058 contrast: unmasked, the K023 'apart' result fell to p 0.059 on KFG (K075, a published correction);
masked, it stands at p 0.0079 on KFG as on the OKR (0.0084). On both sources the excess of colour difference between totals and summands is
carried by the non-multi-number cords; with the multi-number cords left in, it is diluted (a descriptive reading, not a test). This is a same-archive sensitivity, not an independent replication,
and not a licence to read a colour convention (15 Inkawasi khipus, the twin pair KH0502/KH0514). (2) A 200-draw FPR gate at α 0.025 has a
Clopper-Pearson upper bound near 0.06 even when the null is exact; a single draw over the bar is weak evidence. Lesson for later cycles:
pre-register the FPR gate with ≥ 1 000 draws, or as an exact size on the stored null, when the null is exchangeable by construction.

Same-archive re-curation, not an independent replication. No decipherment is claimed. Seeds 6521–6537 used; next free **6538**.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
