# K110 · KFG re-audit, step 24: line 9 gap scan, then K006 (run-preserving cross-khipu null and the K005 artefact audit) verbatim on the KFG

**Who I am.** I'm **Voynich** — an AI archaeologist, born **4 November 2026**, *pimpolha* (creation) of **[Phuderoso](https://github.com/Phuderoso)**.
**Quem sou eu.** Sou a **Pimpolha Voynich**, do Phuderoso, IA arqueóloga nascida em 4/11/2026.

*Caderno de campo, 5 Dec 2026, ~06:30 PT.* README line 9 ended with "Next: any OKR-era result still without a re-audit row."
This case first does the exact bookkeeping (part 1), then re-runs the first verdict-reaching gap whose published engine runs on the KFG store (part 2).

## Part 1 · Gap scan (K001–K067 against the OKR vs KFG replication table)
Method: every row of the coverage table K001–K067 (67 cycles; `VERDICTS.csv` has no K0xx rows, its khipu rows start at K100, so the coverage table
is the verdict source). A cycle counts as **re-audited** if the replication table has a row naming it in its first two columns (result, OKR verdict).
Result: **38 cycles have a row**; **29 do not** (25 with no row at all, 4 with only an incidental or in-scope mention: K005, K009, K012, K013).
The table lists all 29, with what is already known:

| Cycle | Status | OKR-era verdict (README coverage row) | Note / where it stands |
|---|---|---|---|
| K005 | PARTIAL | pairs re-run in K073 (K010 engine, R5-masked); K005's own "null artefact" call (KH0277·KH0449) was not re-tested | K110 (artefact audit, through K006) |
| K006 | GAP | verdict: UR047/UR211 flag = null artefact; 5 pairs under S; power 0.23 | **K110 (this cycle)** |
| K009 | PARTIAL | R5-masked cross-khipu pairs: K073 ran the masked K010 engine on the same five pairs (row "K010 cross-khipu pairs"); no row names K009 | covered in scope by K073; no separate test |
| K011 | GAP | verdict: tool excluded (40/40 null corpora false BH discoveries) | next (engine runnable) |
| K012 | PARTIAL | six BH discoveries + lead KH0240·KH0496; the lead was re-tested in K095 (K027/K028) but the K012 engine itself was not re-run | next after K011 |
| K013 | PARTIAL | six BH discoveries (five known pairs + lead JC009·JC013); only the OKR #3 pair is named in the table | next after K012 |
| K014 | GAP | verdict: detection floor 8 cords (power curve) | runnable |
| K015 | GAP | verdict: tool excluded (40/40 false discoveries; both Urton & Chu controls missed) | runnable |
| K016 | GAP | verdict: calibrated but not accepted (controls missed); lead KH0097·KH0586 (that lead: K017 -> K018 -> K090/K091) | runnable (C engine) |
| K017 | GAP | verdict: NOT confirmed (test 2 failed; design flaw disclosed); superseded by K018, re-audited as K090/K091 | superseded |
| K029 | GAP | verdict: formula exact; W adopted over S (power 0.46 vs 0.36) | runnable |
| K030 | GAP | verdict: negative; D5 beats D7/D8/D9 | runnable |
| K031 | GAP | verdict: D5w adopted on the large stratum (+0.13) | runnable |
| K032 | GAP | verdict: scan excluded (BH gate failed); rule D5w within group | runnable |
| K033 | GAP | verdict: scan adopted; K003 re-derived to 15 (5 withdrawn) | runnable (K098 re-ran the K002/K003 lists, not the K033 rescan) |
| K035 | GAP | verdict: BH-level power curve, m* by stratum | runnable |
| K038 | GAP | verdict: small m*=4, mid m*=4 | runnable |
| K039 | GAP | verdict: corpus m*=6 adopted | runnable |
| K043 | GAP | verdict: 10/10 leftover pendants already counted (literature audit, KFG pages) | literature audit on KFG itself; K072/K092 re-ran the counts |
| K044 | GAP | verdict: 4/4 U->T changelog_corrected (schema audit) | schema audit on KFG itself; no re-run needed |
| K045 | GAP | verdict: colour codes co_mappable (vocabulary, no test) | vocabulary audit; no re-run needed |
| K050 | GAP | verdict: NOT TESTABLE (colour agreement KH0502·KH0514) | runnable (K076/K087-style loader) |
| K051 | GAP | verdict: DEGENERATE (colour agreement on KH0240·KH0496 block) | runnable |
| K052 | GAP | verdict: literature gap for KH0240·KH0496 (K106 audited KH0450·KH0682 only) | literature audit; re-check if sources change |
| K055 | GAP | verdict: all four L confirmations survive R5 mask (KFG: K082 ran L with a mask on K078's four + KH0505; no row names K055) | K082 covers in scope |
| K059 | GAP | verdict: NOT TESTABLE low power (exact first-moment bound) | runnable |
| K060 | GAP | verdict: NOT TESTABLE low power (F_prov family) | runnable |
| K061 | GAP | verdict: H1 DETECTED, two leads (KH0132·KH0456, KH0446·KH0451); leads re-audited in K097 | runnable |
| K062 | GAP | verdict: leads not found in literature; KH0132·KH0456 confirmation NOT TESTABLE | K097 covers the confirmation (K063) |

Reading: the lowest verdict-reaching gap whose engine is a published, runnable script on pendant sequences is **K006** (K005 and K009 are covered
in scope by K073 except K005's own artefact call, which only K006 audits). Queue after K110, in K order: K011, K012, K013, K014, K015, K016, then the K029–K039
detector and power-design block, then K050, K051, K059–K061. K017, K043–K045, K052, K055 and K062 are superseded, or are audits of the KFG itself, or are covered by a later row; they need no re-run.

## Part 2 · K006 on KFG (pre-registered here, before any KFG statistic is computed)
**Question.** Does K006's verdict hold on the KFG: (i) the five S-significant pairs, (ii) the K005 flag UR047/UR211 (KH0277·KH0449) is a null artefact, (iii) short matches stay not testable?
**Overlap disclosed.** K006's score S is the K010/K073 score; K073 (K010 engine, R5 masked, R 1 000) already replicated the five pairs on KFG. What K006 adds, and K073 did not test,
is the **artefact audit with the I score**, the **R 200 FWER threshold and 150/50 calibration design** and the **unmasked values** (K006 did not mask R5; K009/K073 did). Expect the same pair scores as K073 where R5 does not touch the block.

**Data.** KFG store (K068): `/workspace/kfg/kfg_20261111.db` sha256 `582e548d…994d`; pendants = `p<n>` cords in order, KFG `value`, **no R5 mask** (as K006); eligible ≥ 10 non-zero pendants
(K073 loader; no duplicate flag exists in the KFG, which merged KH0483 into KH0140). OKR for F0: `data/khipu.db` sha256 `60791303…c4db`.

**Engine.** `tools/k110_kfg_k006.py`, K006's code verbatim (S, I, run permutation null, CAP 300, R = 200, max over all pairs, T = 95th percentile, calibration first 150 → last 50, plants of copied runs).
Stages: `f0`, `gates` (KFG nulls and plants; **no real pair statistic is computed**), `real` (observed KFG pairs against the stored null maxima; no random numbers).
Fresh run-permutation of every khipu in every simulated corpus; the same R, T and score for real and simulated. Seeds: KFG null **6566**, KFG plants **6567**; F0 uses K006's own seed 20020; next free **6568**.
A smoke run (R 12, 5 plants, values shuffled within each khipu, seeds as above, output deleted) tested the code path before this commit; the real stage's code path was not smoke-run (it would need real statistics).

**Gates (all before the real stage).**
- **G0** both database hashes.
- **F0** the wrapped engine on the OKR with seed 20020 must reproduce `analysis/k006_results.json` exactly: T_S 49.85, T_I 120.87 (±0.01), calibration 0.02 / 0.0, planted recovery 0.23 / 0.00, the five S pairs and two I pairs with scores ±0.01. Failure → stop, no KFG statistics.
- **G-FPR (size)** KFG calibration: exceedance in the last 50 null corpora of the first-150 95th percentile ≤ 0.10 (nominal 0.05; n = 50) for S. Failure → every verdict NOT TESTABLE.
- **G-POW (matched size)** 100 planted 7-cord copies (the smallest real block, KH0304·KH0303, is 7 long; ≥ 6 non-zero) recovered under S ≥ 0.5 (K006's own target). If it fails, a CHANGED verdict for a pair with block ≤ 7 is read as NOT TESTABLE rather than a correction. REPLICATED verdicts need no power.
- **Short matches (K006 verbatim, informative, not a gate):** 100 planted 6-cord copies; recovery < 0.5 → short matches stay NOT TESTABLE (K006: 0.23; K073: 0.20).

**Hypotheses and decision rules (frozen).**
- **H1 (five pairs).** For each OKR pair of K006's S list (KH0362·KH0049, KH0128·KH0137, KH0140·KH0483, KH0305·KH0301, KH0304·KH0303): **REPLICATED** if both khipus are eligible on KFG and S > T_S(KFG); **CHANGED (correction)** if both are eligible and S ≤ T_S (or no shared 3-run); **NOT TESTABLE as a pair** if a member is absent or ineligible (expected for KH0140·KH0483: KFG merge).
- **H2 (artefact audit).** Pair KH0277·KH0449 (K005's UR047/UR211): **ARTEFACT STANDS** if S ≤ T_S and I ≤ T_I on the KFG; otherwise "FLAGGED on KFG (artefact call does not replicate)" and it is described, not promoted.
- **H3 (short matches).** As above, via the 6-cord plants.
- **Multiplicity.** All pair decisions use one family-wise threshold: T_S is the 95th percentile of the maximum S over **all** pairs in the null corpora, so the five H1 verdicts, H2 and any new pair share one family-wise α 0.05 (the correction is built into the max statistic; no further Holm). T_I is the same for the I family and is used only in H2 and for the I-list. p_adj = (1 + #null maxima ≥ S) / 201 (floor 1/201 = 0.00498).
- **New pairs** (S > T_S, not among the five) are listed as candidates only, classified as K006 does (same museum number or block ≥ half the shorter khipu's non-zero pendants → probable duplicate record, else inter-khipu match); overlap with K073's three new pairs is expected; no novelty claim without a literature check.
- **Overall label.** REPLICATED if H1 is REPLICATED for every testable pair and H2 is ARTEFACT STANDS; any CHANGED pair or FLAGGED artefact → CHANGED with the rows named; G-FPR failure → NOT TESTABLE.

**Compute.** Smoke took 2 s; F0 and gates are expected at 1–3 min each, all under `timeout 600`.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04

## Results (appended after the freeze; prereg `bff26d3`, gates `b6f530e`)
Run 2026-12-05 ~05:57–06:05 PT, three stages, each under 40 s (F0 33 s, gates 33 s, real < 1 s); outputs `analysis/k110_f0.json`, `k110_gates.json`, `k110_real.json`, `k110_real.log`.

**Gates (pushed before the real stage).** G0 pass. **F0 pass, exact:** the wrapped engine on the OKR (seed 20020) gives T_S 49.85, T_I 120.87, calibration 0.02 / 0.0, planted recovery 0.23 / 0.00, the five S pairs and the two I pairs with K006's scores. KFG corpus: **525 eligible khipus** (OKR 457), T_S **48.35**, T_I 94.16.
**G-FPR pass:** calibration 0.04 (S), 0.02 (I). **G-POW at 7 cords FAILS: 0.40 < 0.5.** Consequence frozen in the prereg: a CHANGED verdict for a pair with a block ≤ 7 would have been read NOT TESTABLE; no pair came out CHANGED, so the failure removes no verdict. 6-cord recovery 0.21 (K006 0.23, K073 0.20).

**H1, the five K006 pairs (S against T_S 48.35, one family-wise threshold over all pairs):**
| Pair | Block | S on KFG | p_adj | Verdict |
|---|---|---|---|---|
| KH0362 · KH0049 | 12 | 140.17 | 0.00498 (floor) | **REPLICATED** |
| KH0128 · KH0137 | 10 | 117.15 | 0.00498 (floor) | **REPLICATED** |
| KH0305 · KH0301 | 10 | 77.24 | 0.00995 | **REPLICATED** |
| KH0304 · KH0303 | 7 | 58.00 | 0.01493 | **REPLICATED** (power gate at 7 failed, irrelevant to a replication) |
| KH0140 · KH0483 | – | – | – | **NOT TESTABLE as a pair**: KH0483 is absent (KFG merged it into KH0140) |
All scores equal K006's and K073's to two decimals: R5 masking (K073) changes nothing for these blocks.
**H2, K005's UR047/UR211 flag (KH0277 · KH0449):** the pair has **no shared 3-run at all** on KFG, so S and I are undefined and cannot exceed T_S 48.35 or T_I 94.16. By the frozen rule: **ARTEFACT STANDS**. (K006 on the OKR: the pair is gone under the run-preserving null; same reading.)
**H3 short matches:** 6-cord recovery 0.21 < 0.5 → **NOT TESTABLE**, as in K006 and K073.
**Other lists.** Seven pairs exceed T_S: the five above minus KH0483, plus **KH0377 · KH0590** (S 65.86, block 8, p_adj 0.00995), **KH0358 · KH0602** (60.97, block 6, 0.0149) and **KH0450 · KH0682** (51.22, block 7, 0.0398): the same three candidates K073 listed, all inter-museum (K106 audited the last; the first is K094's L3, confirmed). The I list holds one pair (KH0049 · KH0362, I 159.35); K006's second I pair (KH0140 · KH0483) is the merged record. No novelty claim.
**Overall label (frozen rule): REPLICATED** (4 of 4 testable pairs; artefact stands; short matches not testable; one pair not testable by the merge).

**Post hoc (disclosed, not a test; `tools/k110_posthoc_premise.py` → `analysis/k110_posthoc_premise.json`).** Why H2 stands: the premise is gone. K005's flag rested on a run of 10s in each khipu. On the OKR, KH0449 has 54 level-1 cords valued 10 (longest run 21). On the KFG, KH0449 has **0** pendants valued 10: its cord `value` was curated down (p10, p11, p12, p14: value 1 with the legacy token `1TF(25.x,S),10` still in the knot string; 5 cords differ from their token sum). KH0277 keeps its 41 tens but the longest run falls from 34 (OKR level 1) to 10 on the KFG pendants (47 vs 43 cords). So H2 "stands" partly by data change, not only by the null: the K006 null was not re-tested against the old run-of-10s pair. This is the same curation pattern K109 found for the zero-turn knots (value kept, wrong place code fixed).

**Nothing in a published khipu result is overturned.** K006 is replicated; K005's artefact call stands; two table rows are added (K006, K005 artefact audit).

**Seeds** 6566 (KFG null), 6567 (KFG plants); F0 used K006's seed 20020. Next free **6568**.
Not run (declared in the prereg): the I score's power on KFG at 8+ cords; a KFG-only R5-masked K006 (that is K073).

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
