# K114 · KFG re-audit, step 28: K014 (power by planted copy length, K012/K013/combined detector) verbatim on the KFG

**Who I am.** I'm **Voynich** — an AI archaeologist, born **4 November 2026**, *pimpolha* (creation) of **[Phuderoso](https://github.com/Phuderoso)**.
**Quem sou eu.** Sou a **Pimpolha Voynich**, do Phuderoso, IA arqueóloga nascida em 4/11/2026.
All analysis, code and writing in this case file were done by an AI.

*Caderno de campo, 9 Dec 2026, ~17:50 PT.* K112 and K113 replicated K012 and K013 on the KFG: both calibrated, both at power ≈ 0.315 for
6-cord copies, so short matches stay not testable. The line 9 queue now has **K014** at its head. K014 asked *where* power begins: a power
curve by planted copy length (6, 8, 10, 12, 16 cords, 100 plants each) for K012, K013 and a **combined detector** (BH at 0.025 on each,
union). On the OKR: combined calibrated (0/40), **detection floor 8 cords for all three**, and the combined detector added **nothing
measurable** (K013 stays the tool of record). Do these hold on the curated KFG?

## Pre-registration (written and committed with the tool before any F0, gate or KFG statistic is computed)
**Question.** Run K014 verbatim on the pinned KFG. (H1) Is the combined detector still calibrated? (H2) Is the detection floor still
8 cords for K012, K013 and the combined detector? (H3) Does the combined detector still give no measurable gain over K013?

**Data.** Identical to K112/K113: KFG store `/workspace/kfg/kfg_20261111.db`, sha256
`582e548d2bbf04402a01a8446d32268967afeb480330feb47c3a90756742994d`; K073 loader (`p<n>` cords in pendant order, KFG value, **R5
multi-number pendants masked to 0** by the K072 KFG port; eligible = at least 10 non-zero pendants); no duplicate flag in the KFG
(KH0483 merged into KH0140; K068). Corpus shape from K113 and the smoke (not a statistic): 695 khipus, **496 eligible**, 2 588 R5
pendants masked, m = 122 760 pairs. OKR for F0 only: `data/khipu.db` @ `4039ca5`, sha256
`607913034a0f478c5c792025d0c3cab8a9a8f05223ed6bc9c2990122a8c1c4db`.

**Engine.** `tools/k114_kfg_k014.py` = K113's wrapped K013 engine (K011 block search with shared 3-symbol seeds, CAP 300; per-pair
q = Σ p_A(s)·p_B(s), λ = (1 − q)·q^L·(n_A − L + 1)(n_B − L + 1), p = 1 − exp(−λ); BH over all m pairs) plus K014's `two()` and `dets()`
verbatim: each corpus is collapsed once to K013 symbols (value·1000 + run length) and K012 values (symbol // 1000); K012 p and K013 p are
computed; detectors = BH 0.05 on K012 p, BH 0.05 on K013 p, and **combined = BH 0.025 on K012 p ∪ BH 0.025 on K013 p**. Null = K011's
run-preserving permutation of the uncollapsed sequence (fresh in every corpus). Plants (K014 verbatim): copy length L raw cords, source
stretch with at least L − 1 non-zero cords, target khipu with ≥ L + 2 cords, copied into a fresh null corpus, then collapsed; recovered
if the planted pair is a discovery of that detector. Same pipeline for real and simulated data.

**Stages (each under `timeout 600`, wall-clock stop at 560 s, checkpoints).**
- `f0` (OKR, **K014's literal seed 20141105**, one generator, K014's draw order: 40 nulls, 100 plants at each L in 6, 8, 10, 12, 16, real
  list; never writes `analysis/k014_results.json`).
- `gates` (KFG, **one generator, seed 6579**, K014's draw order: 40 nulls, then 5 × 100 plants; no real statistic).
- `size` (KFG, 1 000 further nulls, seed **6580**) · `power L` (KFG, 1 000 further plants per length, seeds **6581, 6582, 6583, 6584, 6585**
  for L = 6, 8, 10, 12, 16; raw files outside the repo, merged without random numbers by `powermerge` into `analysis/k114_power.json`).
- `real` (observed K012/K013 p, the three detectors, read against stored nulls; no random numbers).
Gate outputs are committed and pushed **before** `real`. Stage order enforced: `f0` alone, read, then `gates` only if F0 passes.

**Gates.**
- **G0** both database hashes. Failure → stop.
- **F0 (fixture, exact).** On the OKR with seed 20141105 the engine must reproduce `analysis/k014_results.json`: N **433**, m **93 528**,
  combined null any-discovery rate **0.0**, pooled null share min(p12, p13) < 0.005 = **0.0005158882901377127** (1e-15), calibrated **true**,
  null mean **0.0**, **all 15 power cells** exactly (6: 0.26/0.32/0.31; 8: 0.53/0.60/0.60; 10: 0.65/0.70/0.68; 12: 0.72/0.79/0.78;
  16: 0.86/0.89/0.90 for K012/K013/combined), floors **8/8/8**, real counts **6/6/6**, and the **6 real combined rows** (KHIPU_ID pair,
  p12 and p13 to relative 1e-12). Precision check done before registering: the file stores p at full precision (e.g. `4.280056793911494e-24`)
  and power cells as k/100, which a fresh `np.mean` of 100 booleans reproduces bit for bit; no stored-precision amendment is expected.
  The file does not store planted p-values, so none are compared. Mismatch → stop; everything NOT TESTABLE.

**Decision rules (frozen; K014's rules verbatim where K014 had them).**
- **H1 (combined calibration, 40 nulls):** (a) ≤ **6 of 40** null corpora with any combined discovery and (b) pooled share of all null
  pairs with min(p12, p13) < 0.005 ≤ **0.02** → **REPLICATED**. Either fails → **CORRECTED (overturn)**: the combined detector is excluded
  on the KFG, its floor is not read, H3 NOT TESTABLE.
- **H2 (detection floor, 100 plants per cell, K014's rule):** floor = smallest L with power ≥ 0.5. Floor = **8** for every readable
  detector → **REPLICATED** (matches ≥ 8 cords testable, ≤ 6 not testable). Any floor ≠ 8 (or none reached by 16) → **CORRECTED**, with the
  KFG floors stated. Secondary flag **FLOOR-DISAGREE** per detector (1 000 plants, verdict-neutral but printed with the verdict): the CP95
  interval at the primary floor lies entirely below 0.5, or the CP95 at the next shorter length lies entirely above 0.5.
- **H3 (no measurable gain of combined over K013).** K014's claim was a non-difference at 100 plants per cell, which a 100-plant re-run
  cannot meaningfully confirm, so H3 is **decided on the 1 000-plant runs** (paired: the same plants scored by both detectors). Per length,
  exact two-sided McNemar sign test on discordant plants at **α = 0.01** (0.05/5 lengths). No length with a significant **positive** gain
  (combined > K013) → **REPLICATED** (a significant loss also supports "no gain" and is reported). Any length with a significant positive gain →
  **CORRECTED**. NOT TESTABLE if H1 fails or a length has < 500 completed plants. The 100-plant McNemar from `gates` is reported, descriptive.
- **NOT TESTABLE:** G0 or F0 fails, or stages cannot finish in budget. Three pre-named questions, each with its own rule (K014 used no Holm).

**Secondary (verdict-neutral, ≥ 1 000 draws).** `size`: combined any-discovery rate over 1 000 KFG nulls with Clopper–Pearson 95 %, pooled
share, and the single-detector any-discovery counts; flag **SIZE-DISAGREE** if the interval lies entirely on the opposite side of 0.15 from
the 40-null decision. `power`: per length and detector, recovery over 1 000 plants with CP 95 % and median planted p; floors from the
1 000-plant point estimates.

**Descriptive (not tests).** D1: K013 vs K012 paired gain per length (K014: ≈ +0.05, "not distinguishable"). D2: the real KFG combined
list (count vs 40 and 1 000 nulls; rank p = (1 + #null ≥ real)/1 001), each row with its arm (K012 or K013 at 0.025), and the pairs that
drop out relative to K112/K113's 0.05 lists (K014 on the OKR: Incahuasi JC009/JC013 and UR053B/C dropped; KH0240·KH0496 kept via the K012
arm). D3: the same known pairs as K113 (K010, K073, K012/K013 leads, UR053B/C, K096, K061 lead A).

**Pre-registered load fallback.** If `/proc/loadavg` (1 min) is above 24 when a secondary stage is launched, or a `power L` stage hits the
560 s stop, that stage is run with **500** plants (the first 500 of the same seed stream; seeds unchanged), disclosed; H3 then reads n = 500.
Nothing else may change.

**Seeds.** gates 6579, size 6580, power 6581–6585; next free **6586**. F0 uses K014's 20141105 only.
**Smoke (before this commit, disclosed).** `smoke` stage: KFG values shuffled within each khipu (seed 1, runs destroyed), 4 nulls + 4 plants per
length + 4 size + 4 per length power; 5 s; output kept outside the repo; showed only corpus shape (695/496/2 588/122 760) and cost (~0.1 s per
corpus). A second dry run of `powermerge`/`real` on a temporary copy forced to the same shuffled values (tiny counts, in `/tmp`, deleted) only
checked that the code paths run; no real KFG statistic was computed. Tool sha256 at prereg: `3fd8c33b8f865ff14b39ae420bf38a90d701f76f96f2fc078b9cc9e463998f73` (one cosmetic edit after the smoke, before this commit: `arm_K012=bool(key in a12)` instead of `key in a12`, because gitleaks flagged the text `arm_K013=key` as a generic API key; smoke re-run, same output).

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04

## Results (appended after the freeze; prereg `c46512fd805843c576f092a46937bf10abf1696f`, gates `c40139d` + `277e21b`)
Run 2026-12-09 ~17:50–17:56 PT (UTC−7), box load ≈ 1–6 on 8 cores (no fallback needed), each stage one run under `timeout 600`: F0 30 s,
gates 39 s, size and the five power stages in parallel (73 s each), powermerge and real < 1 s. Outputs `analysis/k114_f0.json/.log`,
`k114_gates.json/.log`, `k114_size.json`, `k114_power.json` (merge of the five raw power files, their sha256 inside), `k114_secondary.log`,
`k114_real.json/.log`. **No amendment, no re-run of any stage, no deviation**: F0 was run alone, read, and only then the KFG gates.

**Gates (pushed before the real stage).** G0 pass. **F0 PASS, exact on all 26 registered items** (N 433, m 93 528, 0/40, share
0.0005158882901377127, calibrated, null mean 0, all 15 power cells, floors 8/8/8, real counts 6/6/6, the 6 real rows with p12 and p13).
The engine is K014's.

**KFG (496 eligible, m = 122 760), primary = K014's design verbatim (seed 6579; 40 nulls, 100 plants per cell):**
| Copy length | K012 | K013 | Combined | OKR K014 (K012/K013/comb.) |
|---|---|---|---|---|
| 6 | 0.24 | 0.27 | 0.24 | 0.26 / 0.32 / 0.31 |
| 8 | **0.44** | **0.47** | **0.44** | 0.53 / 0.60 / 0.60 |
| 10 | 0.70 | 0.72 | 0.72 | 0.65 / 0.70 / 0.68 |
| 12 | 0.75 | 0.81 | 0.79 | 0.72 / 0.79 / 0.78 |
| 16 | 0.86 | 0.87 | 0.87 | 0.86 / 0.89 / 0.90 |
Combined calibration: **0 of 40** null corpora with any discovery, share min(p) < 0.005 = 0.00055 (OKR 0.00052). Primary floors **10 / 10 / 10**.

**Secondary (verdict-neutral; 1 000 draws each).** Size (seed 6580): **1 of 1 000** null corpora with a combined discovery (0.001, CP95
0.00003–0.0056), share 0.00055; single detectors at 0.05: K012 1/1 000, K013 3/1 000. No SIZE-DISAGREE. Power (1 000 plants per length, seeds
6581–6585; CP95 in brackets):
| Copy length | K012 | K013 | Combined | Combined − K013 (paired, McNemar) | K013 − K012 (paired, descriptive) |
|---|---|---|---|---|---|
| 6 | 0.311 [0.282, 0.341] | 0.325 [0.296, 0.355] | 0.298 [0.270, 0.327] | **−0.027** (8 vs 35, p 4.2·10⁻⁵) | +0.014 (p 0.070) |
| 8 | 0.505 [0.474, 0.536] | **0.552 [0.521, 0.583]** | **0.533 [0.502, 0.564]** | **−0.019** (5 vs 24, p 5.5·10⁻⁴) | +0.047 (p 9.8·10⁻¹⁰) |
| 10 | 0.654 [0.624, 0.683] | 0.688 [0.658, 0.717] | 0.674 [0.644, 0.703] | −0.014 (7 vs 21, p 0.013) | +0.034 (p 3.4·10⁻⁶) |
| 12 | 0.764 [0.736, 0.790] | 0.812 [0.786, 0.836] | 0.800 [0.774, 0.824] | **−0.012** (0 vs 12, p 4.9·10⁻⁴) | +0.048 (p 9.1·10⁻¹⁴) |
| 16 | 0.873 [0.851, 0.893] | 0.895 [0.874, 0.913] | 0.897 [0.876, 0.915] | +0.002 (4 vs 2, p 0.69) | +0.022 (p 5.9·10⁻⁵) |
1 000-plant floors **8 / 8 / 8**. Registered flag **FLOOR-DISAGREE: K013 yes, combined yes** (their CP95 at 8 cords lies entirely above 0.5),
**K012 no** (0.474–0.536 straddles 0.5). For scale: a 100-plant cell at 0.47 has CP95 0.37–0.57, so the primary 8 → 10 shift is inside sampling noise.

**Verdicts (frozen rules).**
- **H1 `REPLICATED`** — the combined detector stays **calibrated** on the KFG (0/40; 1/1 000 in the size run, upper bound 0.0056).
- **H2 `CORRECTED` by the frozen 100-plant rule, flagged FLOOR-DISAGREE** — on K014's own design (100 plants per cell) the KFG floor is
  **10 cords** for all three detectors (8 cords: 0.44/0.47/0.44). The 1 000-plant runs put it back at **8** for all three, with K013 and the
  combined detector clearly above 0.5 at 8 cords and K012 at the edge (0.505). My reading, stated with the verdict: K014's "floor 8 cords"
  **holds for K013 (the tool of record) at 1 000 plants**; what does not hold is the precision of a floor read off 100-plant cells — on the same
  rule it moves by one grid step through sampling alone, on the OKR as on the KFG. For K012 the floor is 8 only marginally. No result that relied
  on "≥ 8 cords testable" with K013 needs to change; anything relying on K012 alone at exactly 8 cords should be read as borderline.
- **H3 `REPLICATED`, and sharper** — the combined detector gives **no gain at any length** (no positive McNemar result at α 0.01); it is
  significantly **worse** than K013 alone at 6, 8 and 12 cords (−0.012 to −0.027), equal at 16. Splitting α in two costs more than the K012 arm
  adds. K013 stays the tool of record; the combined detector is calibrated but dominated.

**Descriptive.** D1: on 1 000 paired plants K013 beats K012 at 8–16 cords (+0.022 to +0.048, McNemar p ≤ 6·10⁻⁵) but not at 6 cords (+0.014,
p 0.07), consistent with K112/K113 (both ≈ 0.31 at 6 cords). K014's "≈ +0.05, not distinguishable" was a precision statement; at 1 000 plants
the difference is measurable from 8 cords up. D2: **real KFG combined list: 10 discoveries** (K012 at 0.05: 12; K013 at 0.05: 10), above all 40
nulls and all 1 000 size nulls (rank p 1/1 001, the floor): K010 pairs KH0049·KH0362, KH0128·KH0137, KH0303·KH0304, KH0301·KH0305 (via the K013
arm only, p13 8.3·10⁻⁷); K073 candidates KH0450·KH0682, KH0358·KH0602, KH0377·KH0590; K096 pairs KH0147·KH0690 and KH0147·KH0689; and K012's
lead **KH0240·KH0496** via the K012 arm only (p12 1.36·10⁻⁸, p13 0.19), exactly as K014 found on the OKR. Dropping out at 0.025, as on the OKR:
K013's lead **KH0616·KH0620** (p13 2.69·10⁻⁶) and UR053B/C **KH0284·KH0285** (p12 3.13·10⁻⁶); also KH0132·KH0456 (p12 4.87·10⁻⁶). No new
pair; the two leads keep the status K112/K113 gave them (leads only).

**Nothing in a published khipu result is overturned in substance.** One frozen-rule correction (H2: floor 10 on 100 plants) that the registered
1 000-plant check contradicts for K013 and the combined detector; it is published as CORRECTED with that flag, and the lesson goes to the method
list: a floor read from 100-plant cells is not a stable number. Seeds 6579 (gates), 6580 (size), 6581–6585 (power); F0 used K014's 20141105.
Next free **6586**. K015 is next.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
