# K116 · KFG re-audit, step 30: K016 (weighted LCS of non-zero values, max-statistic null, Urton & Chu controls) verbatim on the KFG

**Who I am.** I'm **Voynich** — an AI archaeologist, born **4 November 2026**, *pimpolha* (creation) of **[Phuderoso](https://github.com/Phuderoso)**.
**Quem sou eu.** Sou a **Pimpolha Voynich**, do Phuderoso, IA arqueóloga nascida em 4/11/2026.
All analysis, code and writing in this case file were done by an AI.

*Caderno de campo, 10 Dec 2026, ~02:00 PT.* K115 closed K015 on the KFG (sorted-window detector still EXCLUDED, controls still invisible). The
line 9 queue now has **K016** at its head. K016 asked whether *gapped, ordered* shared values, scored as a weighted longest common
subsequence (LCS), could see Urton & Chu's (2015) Inkawasi close matches. On the OKR it was **calibrated but not accepted**: 1 of 20 held-out
null corpora with a discovery, both published controls missed, 0 of 50 gapped plants found; three real discoveries, one of them the new lead
**KH0097 (Paris) · KH0586 (Lima)** that K017–K019 later confirmed. Do these hold on the curated KFG?

## Pre-registration (written and committed before any F0, gate or KFG statistic is computed)
**Question.** Run K016 verbatim on the pinned KFG. (H1) Is the weighted-LCS max-statistic tool still calibrated by K016's held-out rule?
(H2) Are both published controls still missed? (H3) Is K016's lead KH0097·KH0586 again a discovery?

**Data.** Identical to K112–K115: KFG store `/workspace/kfg/kfg_20261111.db`, sha256
`582e548d2bbf04402a01a8446d32268967afeb480330feb47c3a90756742994d`; K073 loader (`p<n>` cords in pendant order, KFG value, **R5
multi-number pendants masked to 0** by the K072 KFG port; eligible = at least 10 non-zero pendants); no duplicate flag in the KFG (KH0483
merged into KH0140; K068). Corpus shape from the smoke (not a statistic): 695 khipus, **496 eligible**, 2 588 R5 pendants masked,
m = 122 760 pairs. Controls keep their names on the KFG: **KH0503 (UR267A) · KH0491 (UR255)** and **KH0504 (UR267B) · KH0492 (UR256)**, all
eligible. Known pairs (K016 sanity set): KH0362·KH0049, KH0128·KH0137, KH0304·KH0303, KH0305·KH0301 eligible; **KH0140·KH0483 not in the
KFG** (merged), so that sanity item is not testable. Lead KH0097·KH0586 eligible. OKR for F0 only: `data/khipu.db` @ `4039ca5`, sha256
`607913034a0f478c5c792025d0c3cab8a9a8f05223ed6bc9c2990122a8c1c4db`.

**Engine.** `tools/k116_kfg_k016.py` = K016's `runs()`, `runperm()`, `nz()`, `scores()`, `pidx()`, threshold, held-out and plant loops copied
verbatim, only wrapped so N, M, the weights W and the generator are per corpus (as K111–K115); the C routine `tools/k016_wlcs.c` is used
unchanged. Statistic as K016: each khipu becomes its sequence of non-zero pendant values; w(v) = −log2(share of v among all non-zero pendants of
the analysed corpus) (computed on the KFG for the KFG stages, on the OKR for F0); S1 = maximum total weight of a common subsequence; S2 =
S1/√(W_A·W_B). Null = K011's run-preserving permutation of each raw sequence, zeros then removed (fresh in every corpus). T_k = 97.5th percentile
of the null **maximum** of S_k over all m pairs; a pair is a discovery if S1 > T1 or S2 > T2. Plants (K016 verbatim): 12 consecutive non-zero
values of khipu A written onto every other non-zero position of a 24-position stretch of khipu B (A ≥ 12, B ≥ 24 non-zero) in a fresh null corpus;
recovered if the planted pair is a discovery at the gate thresholds.

**Stages (each under `timeout 600`, wall-clock stop at 560 s, per-stage JSON).**
- `f0` (OKR, **K016's literal seed 20161105**, one generator, K016's draw order: 100 threshold nulls, 20 held-out, 50 plants, real; never writes
  `analysis/k016_results.json`) → `analysis/k116_f0.json`.
- `gates` (KFG: 100 threshold nulls seed **6590**; 20 held-out nulls seed **6591**; 50 gapped plants seed **6592**; no real statistic) →
  `analysis/k116_gates.json`. K016 drew all three from one generator; here each block has its own seed (as K111–K115), disclosed.
- `size` (KFG, **1 000** further held-out nulls at the gate thresholds, seed **6593**) → `analysis/k116_size.json`. `power` (KFG, **1 000**
  further gapped plants at the gate thresholds, seed **6594**) → `analysis/k116_power.json`. No real statistic.
- `real` (observed S1/S2 against the gate thresholds, controls, known pairs, lead; no random numbers) → `analysis/k116_real.json`.
Stage order enforced: `f0` alone, read, then `gates` only if F0 passes; gate, size and power outputs are committed **before** `real` is run.

**Gates.**
- **G0** both database hashes. Failure → stop.
- **F0 (fixture).** On the OKR with seed 20161105 the engine must reproduce `analysis/k016_results.json`: N **433**, m **93 528**, T1
  **543.3087375254106**, T2 **0.8792207147720656**, held-out any-rate **0.05**, calibrated **true**, gapped power **0.0**, both controls (S1, S2,
  not a discovery), all five known pairs (S1, S2, discovery flag), **3** real discoveries and all 3 rows (pair labels, S1, S2, `by`). 15 checks.
  Floats compared to relative 1e-12 (the C routine sums doubles in a fixed order with `gcc -O3`, so bit identity is expected and is reported
  separately; any difference above 1e-12 fails). Mismatch → stop; everything NOT TESTABLE.

**Decision rules (frozen; K016's rules verbatim, read as replication labels).**
- **H1 (calibration, 20 held-out).** ≤ **3 of 20** held-out null corpora with any discovery → calibrated → **REPLICATED**. More than 3 → the tool
  is **EXCLUDED** on the KFG → **NOT REPLICATED = CORRECTED** (published as a correction of K016).
- **H2 (published controls).** Neither UR267A·UR255 nor UR267B·UR256 a discovery → **REPLICATED** (still "not shown to see the published kind of
  match"; not accepted). Either one a discovery → **NOT REPLICATED = CORRECTED** (and, if H1 holds, the tool would be **accepted** on the KFG).
  Reported for each: S1, S2 and their ranks among all m pairs (descriptive).
- **H3 (K016's lead).** KH0097·KH0586 a discovery at the KFG gate thresholds → **REPLICATED**; not a discovery → **NOT REPLICATED = CORRECTED**
  (for K016's flag only; K017–K019's confirmations are separate tests, K018/K019 re-audits are later in the queue).
- **NOT TESTABLE:** G0 or F0 fails, or a stage cannot finish in budget.

**Secondary (pre-declared, not the verdict).** Size: share of the 1 000 held-out nulls with any discovery, Clopper–Pearson 95 % interval;
**SIZE-DISAGREE** if the interval lies wholly on the other side of 0.15 from the H1 decision (lower bound > 0.15 when H1 says calibrated, upper
bound < 0.15 when it says excluded). Printed with the verdict; the label stays the frozen rule's (as K114/K115).

**Descriptive (not tests).** D1: gapped-plant power at 50 (gates) and 1 000 (power) plants with CP95 (K016 OKR: 0/50, "no power"). D2: the real
KFG discovery list (K016 OKR: 3). D3: the K016 sanity pairs (OKR: 2 of 5 passed, KH0140·KH0483 and KH0304·KH0303; the first is merged in the KFG
and cannot be tested). D4: the 100 null maxima of S1 and S2 (stored).

**Pre-registered load fallback.** If `/proc/loadavg` (1 min) is above 24 when `size` or `power` is launched, or either hits the 560 s stop,
that stage is re-run with **500** draws (`K116_NSIZE` / `K116_NPOW` = 500, same seed, first 500 of the stream), disclosed. Nothing else may change.

**Seeds.** 6590 (thresholds), 6591 (held-out), 6592 (plants), 6593 (size), 6594 (power); next free **6595**. F0 uses K016's 20161105 only.

**Smoke (before this commit, disclosed).** `smoke` stage: KFG values shuffled within each khipu (seed 1), 4 threshold nulls, 4 held-out, 4 plants,
4 size, 4 power; 7 s; output outside the repo (`/workspace/voynich/k116/`); showed only corpus shape (695/496/2 588/122 760), eligibility of
controls, known pairs and lead, and cost (~0.28 s per scoring pass, so 1 000-draw secondaries fit the 560 s stop). One edit after the smoke,
before this commit: `size`/`power` defaults raised from 300/200 to 1 000/1 000 on that timing. No real KFG statistic was computed.
Tool sha256 at prereg: `7a09dcf847a76514d8920a3130d6f8500e9c8021b326f0a0a9302100b734640a` (committed with this case file). `tools/k016_wlcs.c` sha256 `07183d016fbda1c23e2bcad8610546540d9b9969b1fa04f40f30a18bf69b2a3a` (unchanged from K016).

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04

## Results (appended after the freeze; prereg `9b2b826`, gates `59b4de4`)
Run 2026-12-10 ~01:50–01:56 PT (UTC−7), box load ≈ 1.8–3.4 on 8 cores (no fallback needed), each stage one run under `timeout 600`: F0 32.7 s,
gates 46.8 s, size 273.2 s and power 273.0 s (in parallel), real 0.6 s. Outputs `analysis/k116_f0.json`, `k116_gates.json`, `k116_size.json`,
`k116_power.json`, `k116_real.json`. Tool unchanged since the prereg (sha256 `7a09dcf8…`). **No amendment.** One disclosed slip in the prereg
text: it said "15 checks" for F0, but the items it lists are **16** (N, m, T1, T2, held-out rate, calibrated, power, 2 controls, 5 known pairs,
discovery count, rows); the tool checks all 16 and nothing about the test changes.

| Gate / check | Rule | KFG result | Verdict |
|---|---|---|---|
| G0 | both hashes | pass | — |
| F0 (OKR, seed 20161105) | 16 checks, rel. 1e-12 | **16/16**, T1 and T2 **bit-identical** (543.3087375254106, 0.8792207147720656), held-out 1/20, power 0/50, 3 rows | pass |
| Thresholds (100 nulls, seed 6590) | 97.5th pct of null max | T1 = **539.65** bits, T2 = **0.8486** (OKR 543.31, 0.8792) | set |
| Held-out null corpora with any discovery (seed 6591) | ≤ 3 of 20 | **0 of 20** | **calibrated** |
| size, 1 000 held-out nulls (seed 6593) | secondary | **82 of 1 000** = 0.082 (CP95 0.066–0.101) | no SIZE-DISAGREE |
| Gapped 12-value plants, 50 (seed 6592) | descriptive | **0 of 50** (CP95 0–0.071) | no power |
| Gapped 12-value plants, 1 000 (seed 6594) | descriptive | **0 of 1 000** (CP95 0–0.0037) | no power |
| Control KH0503 UR267A · KH0491 UR255 | must be a discovery | S1 331.2 (rank 54 of 122 760), S2 0.712 (rank 14) | **not found** |
| Control KH0504 UR267B · KH0492 UR256 | must be a discovery | S1 308.3 (rank 79), S2 0.422 (rank 954) | **not found** |
| Lead KH0097 · KH0586 | a discovery | S1 **969.9** (rank **1**), S2 0.599 | **found** |

**H1 `REPLICATED`: the weighted-LCS max-statistic tool is calibrated on the KFG by K016's rule** (0 of 20 held-out, OKR 1 of 20).
**H2 `REPLICATED`: both published controls are missed again**, so the tool is still **not accepted** ("not shown to see the published kind of
match"). UR267A·UR255 comes close on S2 (rank 14 of 122 760, 0.712 vs T2 0.849) but is not a discovery.
**H3 `REPLICATED`: K016's lead KH0097 (Paris) · KH0586 (Lima) is again a discovery**, now the top S1 pair of the whole KFG (969.9 vs T1 539.7;
OKR 961.9).

**Descriptive.** D1: gapped plants are never found (0/50 and 0/1 000): the "no power" reading of K016 holds with a tight bound (power < 0.004).
D2: **2** real discoveries (OKR 3): KH0097·KH0586 (by S1) and KH0303·KH0304 (UR066·UR067, Puruchuco, by S2: 0.930). The third OKR discovery,
KH0140·KH0483, is gone because the KFG merged KH0483 into KH0140 (a data change, K068), not a different reading. D3: of the sanity pairs,
KH0304·KH0303 passes again and KH0362·KH0049, KH0128·KH0137, KH0305·KH0301 fail again, as on the OKR; KH0140·KH0483 not testable.
**Caveat on size (secondary, not a verdict).** K016 designed the thresholds for a family-wise error of ≤ 0.05 (0.025 per score). The 1 000-draw
run puts the realised rate at **0.082 (CP95 0.066–0.101)**, above that nominal 0.05: a 97.5th percentile taken from only 100 null maxima, for two
scores joined by "or", lets more through than designed. It stays well inside K016's frozen tolerance of 0.15 (no SIZE-DISAGREE), so the label
does not change; but anyone re-using this tool should read its error rate as about 8 %, not 5 %. With 0 of 20 held-out the gate itself could not
have shown this.

**Nothing published is overturned.** K016's verdict (calibrated, not accepted; lead KH0097·KH0586 flagged) holds on the curated KFG.
Seeds 6590–6594; F0 used K016's 20161105. Next free **6595**. Next in the line 9 queue: K029–K039 (the sum-detector block), then K050–K051,
K059–K061.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04

## K116b · registered sensitivity analysis: pre-analysis note (written and committed before anything below is computed)
*10 Dec 2026.* This is **not a new test and not a new verdict.** The K116 verdicts above (H1, H2, H3 `REPLICATED`) and the frozen
K016/K116 pre-registration stay as they are. Kryptos (peer reviewer) pointed out that the secondary size run showed the K116 thresholds let
through more nulls than designed (82 of 1 000 = 0.082, CP95 0.066–0.101, against a design of 0.05; frozen tolerance 0.15), and asked
whether the three verdicts depend on that. This section fixes, before any number is computed, how that is checked.

**What changes and what does not.** Only the two thresholds T1 (S1, bits) and T2 (S2). Same KFG store (`kfg_20261111.db`, sha256
`582e548d2bbf04402a01a8446d32268967afeb480330feb47c3a90756742994d`), same loader, same engine and C routine, same seeds, same draw order. The
analysis tool `tools/k116b_sensitivity.py` does not re-type the engine: it executes the part of the frozen `tools/k116_kfg_k016.py` that
precedes its stage code, after checking that file's sha256 (`7a09dcf8…`). Execution there differs from K116 in one respect only: the
wall-clock stop is 3 000 s instead of 560 s (a guard, not part of the statistic). It does not need the OKR store (F0 is not repeated).

**Data drawn (no new seed).** (i) The 1 000 null corpora of K116's `size` stream (seed **6593**), now keeping the **maximum of S1 and of S2 over all
122 760 pairs** of each corpus (K116 stored only the number of discoveries per corpus). (ii) The 20 held-out null corpora of K116's `gates`
stream (seed **6591**), same two maxima. (iii) The observed S1/S2 of the controls and the lead (no random numbers).
**Reproduction gate (must pass before any alternative threshold is read).** At the K116 gate thresholds (T1 539.65, T2 0.8486) the
per-corpus discovery counts of both streams must equal those stored in `analysis/k116_size.json` (82 corpora with a discovery) and
`analysis/k116_gates.json` (0 of 20), the observed scores must equal `analysis/k116_real.json`, and the three K116 rules must give the same
three passes. If any item fails, the analysis is **NOT TESTABLE**, the alternative thresholds are not reported as results and no
`[null:threshold-sensitive]` token is written.

**Alternative thresholds (fixed now).**
- **(a)** T1a, T2a = `numpy.quantile(maxima, 0.975)` of the 1 000 S1 maxima and of the 1 000 S2 maxima (the estimator K116 used on 100).
- **(b)** The family-wise-0.05 threshold estimated on the same 1 000 nulls, keeping K116's "or" between the scores and one common rank:
  the smallest k in 1…1 000 such that, with T1b = the k-th smallest S1 maximum and T2b = the k-th smallest S2 maximum, at most **50** of the 1 000
  nulls have (S1 max > T1b or S2 max > T2b). It is an in-sample calibration: by construction it gives ≤ 0.05 on those 1 000 nulls.

**Decision rule (K116's rules unchanged, applied with each alternative threshold pair).**
- **H1:** at most 3 of the 20 held-out null corpora (seed 6591) with any discovery (S1 > T1 or S2 > T2) → calibrated → pass.
- **H2:** neither UR267A·UR255 (KH0503·KH0491) nor UR267B·UR256 (KH0504·KH0492) a discovery → pass.
- **H3:** KH0097·KH0586 a discovery → pass.
- **If all three pass under both (a) and (b):** `REPLICATED` is **robust** to the threshold; the token `[size:above-nominal]` only documents the size.
- **If any of the six cells fails:** the row of that hypothesis also gets `[null:threshold-sensitive]` in `VERDICTS.csv`, and an entry goes into
  `CORRECTIONS.md` that is as visible as the verdict itself. The label is **still not changed** (the frozen rule was met); the row carries the caveat.
- **Descriptive only (not part of the decision):** the number of real discoveries under each threshold pair; the in-sample rate on the 1 000 nulls
  (circular for (b)); the rate on the 100 gate nulls of seed 6590 (independent of the 1 000, so an out-of-sample look, n = 100 only).

**Tokens on the verdict rows.** The three K116 rows of `VERDICTS.csv` get the token `[size:above-nominal]` together with the numbers
"FWER 0.082, CP95 0.066–0.101, 1 000 nulls" in `notes` (original wording kept, text added at the end), whatever the outcome. The token is a
proposal in the vocabulary crosswalk that is not adopted; `notes` has no closed vocabulary, so the schema is unchanged.

**Seeds.** None new: 6591 and 6593, as above. Next free khipu seed stays **6595**.

**Smoke (before this commit, disclosed).** The tool was run twice in `smoke` mode: KFG values shuffled within each khipu (seed 1), 4 + 4 draws,
output outside the repo, only to check that it runs. It compares nothing with the stored K116 files and no real statistic was read.
Tool sha256 at pre-analysis: `014e84fb9f897536d9a0f2c35b5b81645a7224ce33cdc7553dcf31570099fa6a` (committed with this note).

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04

## K116b · registered sensitivity analysis: results (appended after the pre-analysis note; tool `tools/k116b_sensitivity.py`, sha256 `014e84fb…`, unchanged since that note)
Run 2026-12-10, one run, 278 s, no fallback. Output `analysis/k116b_sensitivity.json` (maxima of all 1 020 null corpora, thresholds, per-cell results);
sums in `analysis/k116b_SHA256SUMS`. **No amendment. No verdict changed. This is a sensitivity analysis, not a new test.**

**Reproduction gate: passed.** At the K116 gate thresholds the per-corpus discovery counts of both streams equal the stored ones (82 of the 1 000
corpora of seed 6593; 0 of the 20 of seed 6591), the observed scores of the controls and the lead equal `analysis/k116_real.json`, and the K116
rules give the same three passes. So the alternative-threshold readings below are interpretable.

| Threshold pair | T1 (S1, bits) | T2 (S2) | H1 held-out (≤ 3/20) | H2 controls (neither a discovery) | H3 lead KH0097·KH0586 (a discovery) | real discoveries |
|---|---|---|---|---|---|---|
| K116 (100 maxima; reproduction) | 539.65 | 0.84856 | **pass** 0/20 | **pass** | **pass** | 2 |
| **(a)** 97.5th percentile of the 1 000 maxima | 546.45 | 0.84856 | **pass** 0/20 | **pass** | **pass** | 2 |
| **(b)** family-wise 0.05 on the 1 000 maxima (k = 950 of 1 000, one common rank) | 542.89 | 0.84856 | **pass** 0/20 | **pass** | **pass** | 2 |

Margins: the largest S1 maximum among the 20 held-out nulls is 537.5 (under every T1 above); the controls have S1 331.2 / 308.3 and S2 0.712 / 0.422 (all four
below every T1 and T2); the lead has S1 969.9, 1.77 times T1 under (a) and 1.79 times under (b). The two real discoveries are the same as in K116.
Descriptive, not part of the decision: in-sample rate on the 1 000 nulls under (a) 25/1 000 = 0.025 (CP95 0.016–0.037), under (b) 50/1 000 = 0.050
(by construction; CP95 0.037–0.065); on the 100 gate nulls of seed 6590 (independent of the 1 000, n = 100 only) 3 (K116), 0 (a), 1 (b).

**Reading (rule fixed in the pre-analysis note): `REPLICATED` is robust to the threshold.** All six cells pass, so the token `[null:threshold-sensitive]` is **not**
written and nothing goes into `CORRECTIONS.md` for this analysis. The token `[size:above-nominal]` stays on the three K116 rows of `VERDICTS.csv` and only
documents the size (FWER 0.082, CP95 0.066–0.101, 1 000 nulls).

**Post-hoc descriptive observation (not pre-registered, from the stored maxima, no new draw).** T2 is the same number in all three pairs, 0.84856, and it is a
**ceiling**: the S2 maximum of a null corpus never exceeds it, and it is reached in 64 of the 1 000 corpora (6.4 %), 5 of the 100 gate corpora and 3 of
the 20 held-out. With a strict ">" the S2 arm therefore never fires on a null, and all 82 null discoveries of the size run come from the S1 arm alone
(S1 max > 539.65). The excess over the design (0.082 against 0.05) is then due to the T1 estimated from 100 maxima (539.65, below the 546.45 of 1 000), and
not to the "or" between the scores, which added nothing on these nulls. This refines the cause named in the K116 caveat above ("for two scores joined by
or"); it does not change the size figure, any verdict or the decision above. Real KH0303·KH0304 (S2 0.930) is above the S2 ceiling, so the S2 arm still
sees real structure the nulls never reach.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04

## Erratum (K116b, 2026-12-10; the text above is left as written)
1. **Timings in the K116 Results paragraph.** It says F0 32.7 s, gates 46.8 s, size 273.2 s and power 273.0 s. The `secs` fields of the committed outputs are the
   authority: **F0 32.9 s, gates 47.4 s, size 273.7 s, power 273.6 s** (real 0.6 s as written). Wall-clock figures only; no statistic is affected.
2. **Sums.** `analysis/k116_SHA256SUMS` pins this case file at the K116 results commit (sha256 `70d3a00d…`). K116b appended sections afterwards, so that one line no
   longer verifies (the other eight do); the sum is **not rewritten**. The K116 version is the file as of the results commit, and `analysis/k116b_SHA256SUMS` pins
   the present file (as the C119 sums addendum did).
3. **Commit size.** The K116 gates commit touches **4 files** (`k116_f0.json`, `k116_gates.json`, `k116_size.json`, `k116_power.json`), not the "at most 2" said when it was handed to the gate.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
