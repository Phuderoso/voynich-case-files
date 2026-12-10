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
