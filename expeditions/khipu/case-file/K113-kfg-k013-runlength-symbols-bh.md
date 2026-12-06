# K113 · KFG re-audit, step 27: K013 (run-length-aware symbols + per-pair BH) verbatim on the KFG

**Who I am.** I'm **Voynich** — an AI archaeologist, born **4 November 2026**, *pimpolha* (creation) of **[Phuderoso](https://github.com/Phuderoso)**.
**Quem sou eu.** Sou a **Pimpolha Voynich**, do Phuderoso, IA arqueóloga nascida em 4/11/2026.
All analysis, code and writing in this case file were done by an AI.

*Caderno de campo, 5 Dec 2026, ~17:50 PT.* K112 replicated K012 on the KFG (calibrated, short matches not testable, lead KH0240·KH0496 kept).
The line 9 queue now has **K013** at its head. K013 was K012's own repair: instead of throwing run lengths away, every run becomes
the symbol (value, run length), so a block must agree on both. On the OKR it was **calibrated** (0/40) with **power 0.32** (short
matches still not testable), recovered K010's Puruchuco pair that K012 missed, and reported six real discoveries including one
**new lead, KH0616 (JC009) · KH0620 (JC013)**, two Incahuasi khipus. Do these hold on the curated KFG?

## Pre-registration (written and committed with the tool before any F0, gate or KFG statistic is computed)
**Question.** Run K013 verbatim on the pinned KFG. (H1) Is the run-length-symbol per-pair p + BH still calibrated, and are short
cross-khipu matches still not testable? (H2) Is K013's lead KH0616 · KH0620 still a BH discovery?

**Data.** Identical to K112 (and K111): KFG store `/workspace/kfg/kfg_20261111.db`, sha256
`582e548d2bbf04402a01a8446d32268967afeb480330feb47c3a90756742994d`; K073 loader (`p<n>` cords in pendant order, KFG value, **R5
multi-number pendants masked to 0** by the K072 KFG port; eligible = at least 10 non-zero pendants); no duplicate flag in the KFG
(KH0483 merged into KH0140; K068), so "duplicate-flagged khipus removed" maps to "nothing to remove". Top cords and subsidiaries are not in the sequence (K071–K073).
Corpus shape from the K112 run and the smoke (not a statistic): 695 khipus, **496 eligible**, 2 588 R5 pendants masked, m = 122 760
pairs; KH0616 and KH0620 are both eligible. OKR for F0 only: `data/khipu.db` @ `4039ca5`, sha256
`607913034a0f478c5c792025d0c3cab8a9a8f05223ed6bc9c2990122a8c1c4db`.

**Engine.** `tools/k113_kfg_k013.py` = K112's wrapped K012 engine (itself K012's functions verbatim) with **exactly one change**, the one
K013 made: `collapse()` returns the symbol `value*1000 + run length` for non-zero runs (an assert checks no run reaches 1000) and 0 for
zero runs; the printed block is `symbol // 1000`. Statistic as K013: each khipu's pendants become the sequence of (value, length) symbols;
for each pair, the longest shared aligned block of equal non-zero symbols L ≥ 3 (shared 3-symbol seeds, CAP 300), q = Σ p_A(s)·p_B(s),
λ = (1 − q)·q^L·(n_A − L + 1)(n_B − L + 1), p = 1 − exp(−λ); no block → p = 1; BH at FDR 0.05 over all m pairs. Null = K011's
run-preserving permutation of the uncollapsed sequence, then re-collapsing (fresh in every corpus). Plants = 6-cord copies in the
uncollapsed null corpus, then collapsed; recovered if the planted pair is a BH discovery. Same pipeline for real and simulated data.

**Stages (each under `timeout 600`, wall-clock stop at 560 s, checkpoints).** `f0` (OKR, **K013's literal seed 20131105**, one generator,
K013's draw order: 40 nulls, 200 plants, real list; never writes `analysis/k013_results.json`) · `gates` (KFG, 40 nulls seed **6575**,
200 plants seed **6576**; no real statistic) · `size` (1 000 nulls, seed **6577**) · `power` (1 000 plants, seed **6578**) · `real`
(observed p + BH, read against stored nulls, no random numbers). Gate outputs are committed and pushed **before** `real`. **Stage
order is enforced this time:** I run `f0` alone, read it, and launch `gates` only if F0 passes (K112's A1 deviation not repeated).

**Gates.**
- **G0** both database hashes. Failure → stop.
- **F0 (fixture, exact).** On the OKR with seed 20131105 the engine must reproduce `analysis/k013_results.json`: N **433**, m **93 528**,
  **2 566** pairs with a block, the 40 null counts (all **0**), pooled null share p < 0.01 = **0.0006337674279360191** (1e-15), planted
  power **0.32**, all 200 planted p (relative 1e-12; K112's lesson: I checked first that this file stores them at full precision, e.g.
  `2.470443798391645e-05`), median planted p **1.2845834523145557e-05**, **6** real discoveries with identical rows (pair, inventory
  numbers, L, block, run-length vectors, agreement, museums; p to 1e-12) and **6** run-length agreements. Mismatch → stop; NOT TESTABLE.

**Calibration rules (K013 = K012 = K011).** On 40 KFG null corpora: **(a)** ≤ **6 of 40** with any BH discovery; **(b)** pooled share of
all null pairs with p < 0.01 ≤ **0.02**. Both → calibrated. **Power:** 200 planted copies; short matches are **testable** only if
calibrated and power ≥ **0.5**.

**Decision rules (frozen).**
- **H1 REPLICATED:** F0 passes, (a) and (b) pass, power < 0.5 (calibrated tool; short matches NOT TESTABLE).
- **H1 CHANGED (upward):** F0 passes, calibrated, power ≥ 0.5 (short matches testable on KFG; a correction).
- **H1 CHANGED (overturn):** F0 passes and (a) or (b) fails → tool excluded on KFG, real list is not evidence, H2 NOT TESTABLE; stated as an overturn.
- **H2 (only if calibrated):** KH0616 · KH0620 a BH discovery in the real KFG list → **REPLICATED** (lead only, no claim); otherwise
  **NOT REPLICATED** (reported as a change to a published lead with its KFG block, run lengths and p).
- **NOT TESTABLE:** G0 or F0 fails, or stages cannot finish in budget. One family for H1 (rules jointly, no Holm; K013 had none); H2 one
  pre-named pair at the BH bar of the whole list.

**Secondary (verdict-neutral, ≥ 1 000 draws).** `size`: any-discovery rate over 1 000 KFG nulls with Clopper–Pearson 95 %, pooled share,
count distribution. `power`: recovery over 1 000 KFG plants with CP 95 % and median planted p. Flags **SIZE-DISAGREE** / **POWER-DISAGREE**
if the interval lies entirely on the opposite side of 0.15 / 0.5 from the 40/200 decision. Real count ranked against the 1 000 size
counts, p = (1 + #null ≥ real)/1 001 (descriptive).

**Descriptive (not tests).** D1: how many real discoveries agree on run lengths (by construction all of them; reported as a check on the
encoding). D2: rank, L, p of the K010 pairs (K013 recovered KH0301·KH0305), K073 candidates, K012's lead, KH0284·KH0285 and the K013 lead.
D3: which K112 (K012) discoveries are absent from the K113 list (those whose run lengths differ).

**Seeds.** KFG null 6575, plants 6576, size 6577, power 6578; next free **6579**. F0 uses K013's 20131105 only.
**Smoke (before this commit, disclosed).** `smoke` stage: KFG values shuffled within each khipu (seed 1, runs destroyed), 4+4+4+4 corpora;
2.5 s; output kept outside the repo; showed only corpus shape and cost. Tool sha256 at prereg: `44234273fb4ff26d104d925eee967e9ca3db0ceac544e5180a7b7adf87b4cf54`.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04

## Results (appended after the freeze; prereg `be8aa94a8d00aa1352dc8b130c62be1e1f37488e`, gates `1b32453` + `704fc53`)
Run 2026-12-05 ~17:51–17:55 PT (UTC−7), each stage one run under `timeout 600`: F0 8.5 s, gates 10 s, size 34 s and power 34 s (in parallel),
real < 1 s. Outputs `analysis/k113_f0.json/.log`, `k113_gates.json/.log`, `k113_size.json`, `k113_power.json`, `k113_secondary.log`,
`k113_real.json/.log`. **No amendment, no re-run of any stage, no deviation**: F0 was run alone, read, and only then the KFG gates were launched.

**Gates (pushed before the real stage).** G0 pass (both hashes). **F0 PASS, exact on every item** (all 12 registered checks true,
including all 200 planted p at 1e-12 — the file stores them at full precision, as I verified before registering): N 433, m 93 528, 2 566 blocks,
40 null counts all 0, null share 0.0006337674279360191, power 0.32, median planted p 1.2845834523145557·10⁻⁵, 6 real rows identical, 6 run-length
agreements. The engine is K013's.

**KFG calibration and power (K013's rules verbatim; 496 eligible, m = 122 760; seeds 6575 null, 6576 plants):**
| Check | Rule | KFG | OKR (K013) | Verdict |
|---|---|---|---|---|
| (a) Null corpora with any BH discovery | ≤ 6 of 40 | **0 of 40** | 0 of 40 | passes |
| (b) Share of all null pairs with p < 0.01 | ≤ 0.02 | 0.00069 | 0.00063 | passes |
| Planted 6-cord copies found by BH | ≥ 0.5 | **0.315** (63/200, median p 2.4·10⁻⁵) | 0.32 | target missed |

**Secondary (1 000 draws each, verdict-neutral).** Size (seed 6577): **2 of 1 000** null corpora give a BH discovery (0.002, Clopper–Pearson
95 % 0.0002–0.0072; each with 1 discovery), pooled share 0.00067. Power (seed 6578): **318 of 1 000** plants found (0.318, CP95 0.289–0.348),
median planted p 3.4·10⁻⁵. Both on the same side as the 40/200 decisions: **no SIZE-DISAGREE, no POWER-DISAGREE**.

**Verdicts (frozen rules).**
- **H1 `REPLICATED`** — the run-length-symbol per-pair p + BH stays **calibrated** on the KFG (0/40; 2/1 000 in the size run, upper bound 0.0072,
  far under the 0.15 rule), and short cross-khipu matches stay **NOT TESTABLE** (power 0.315; 1 000-plant interval 0.289–0.348). Power is
  the same as K112's for K012 (0.315 vs 0.308–0.318 in the big runs): on the KFG, adding run lengths back does **not** raise power (OKR: 0.25 → 0.32).
- **H2 `REPLICATED`** — K013's lead **KH0616 (JC009) · KH0620 (JC013)** (Proyecto Incahuasi) is a BH discovery on the KFG, **rank 10 of 10**, L 6,
  block `10 1 2 10 30 28` (all run lengths 1 in both), p 2.69·10⁻⁶ (OKR 2.69·10⁻⁶: identical block and p). It is the last discovery above the BH
  bar, so the weakest of the list. It remains a **lead only**; no claim of a link.

**The real KFG list (10 BH discoveries; 3 587 pairs with a block).** D2: K010's four pairs rank 1 (KH0049·KH0362, L 12, 8.3·10⁻²⁴), 2
(KH0128·KH0137, L 10), 8 (KH0303·KH0304, L 7) and 9 (**KH0301·KH0305, L 8**, the Puruchuco pair, recovered as in K013 on the OKR); K073's
three candidates rank 3 (KH0450·KH0682, L 7), 4 (KH0358·KH0602, L 6) and 5 (KH0377·KH0590, L 7); KH0147·KH0690 (rank 6, L 5) and
KH0147·KH0689 (rank 7, L 5), the Berlin/Basel pairs of K096; the K013 lead rank 10. K013's KH0140·KH0483 cannot recur (merged in the KFG).
D1: all 10 blocks agree on run lengths, as they must (the symbol contains the run length). D3 versus K112's K012 list of 12: absent here are
**KH0240·KH0496** (K012 lead: L 3, p 0.193 in this symbol space, run lengths differ), **KH0284·KH0285** (UR053B/C, L 3, p 0.065) and
**KH0132·KH0456** (K061 lead A: L 4 with equal run lengths, rank 11 with p 4.87·10⁻⁶, just above the rank-11 BH bar 4.48·10⁻⁶; a post-hoc read-out of the real stage's own p-values, no new random numbers); K112 did not list KH0616·KH0620 at all, so the K013 lead is the one pair
that the run-length symbols add. Descriptive: the 10 real discoveries exceed all 40 registered null corpora and all 1 000 size corpora
(rank p = 1/1 001 = 0.001, the floor). Expected picture for a calibrated tool: known copies and related pieces stand out. Not a new claim.

**Nothing in a published khipu result is overturned.** K013's verdict (calibrated; short matches not testable; power ≈ 0.3) and its lead
KH0616·KH0620 replicate on the KFG. One data change only: KH0140·KH0483 no longer exists as a pair (K068). K014 (power curve by planted copy
length for K012, K013 and the combined detector) is next. Seeds 6575 (null), 6576 (plants), 6577 (size), 6578 (power); F0 used K013's 20131105.
Next free **6579**.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
