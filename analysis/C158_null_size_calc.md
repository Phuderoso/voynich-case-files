# C158 condition 3 — null-only size-gate calculation (no data)
Kryptos's condition 3 for C158 (2026-12-10 04:55 PT): before the C158 pre-registration is committed, compute P(G-SIZE-SH passes | calibrated test) with a 400-run reference and p ≤ 0.0125, taking into account that all 160 held-out tests share one reference. **No data were read.** Script `tools/c158_null_size_calc.py`, output `analysis/C158_null_size_calc.json`.

## Acceptance threshold (my choice, written down before any number was computed, 08:31 PT UTC−7)
"Passes with margin" means P(pass | H0) ≥ **0.90 at each level** and the Bonferroni lower bound for both levels together, 1 − 2(1 − P), ≥ **0.80**. I chose these values; Kryptos did not set them. Both levels (L50, L25) are computed on the same runs, so their correlation is unknown and lies between 0 and 1. The joint probability therefore lies between P² and P, and it is at least the Bonferroni bound.

## The rule being modelled (checked against the code)
- p-value convention: `pup(x, ref) = (1 + #{ref ≥ x}) / (N + 1)` (`tools/c154_generator_strat.py`, imported unchanged by the C157 tool `53a95cfa…`). A held-out run is a hit iff `pup ≤ 0.0125` (`ALPHA_H`).
- Bar: the gate passes iff `hits / 160 ≤ 0.025` (`SIZE_BAR`), which means **≤ 4 hits**. 4/160 equals 0.025 exactly in floating point, so 4 passes and 5 fails; I checked this in Python. This is the C157 prereg §3 bar, and Kryptos calls it "4/160".
- With 0.0125 = 1/80, a hit means #{ref ≥ x} ≤ k*, where k* = ⌊(N+1)/80⌋ − 1. For N = 200, k* = 1, so x must lie above the 2nd-largest reference value (effective α = 2/201 = 0.00995). For N = 400, k* = 4, so x must lie above the 5th-largest (effective α = 5/401 = 0.01247).

## Model
Under H0 (calibrated test), the N shuffled-reference values and the 160 unplanted shuffled held-out values are iid from one continuous distribution. Let U be the probability mass above the (k*+1)-th largest reference value. Then U ~ Beta(k*+1, N−k*). Given the reference, hits ~ Binomial(160, U). Unconditionally, hits ~ **BetaBinomial(160, k*+1, N−k*)**. This is the over-dispersion that comes from the shared reference. I checked the exact values with 100,000 Monte Carlo replicates per depth (seed 158) that apply the literal `pup` rule.

## Results
| depth N | hit rule | mean hits | var (beta-binomial / binomial) | **P(pass, ≤ 4)** exact | MC | binomial (no over-dispersion) | both levels: Bonferroni ≥ / indep. / identical |
|---|---|---|---|---|---|---|---|
| 200 (C157) | > 2nd largest | 1.592 | 2.817 / 1.576 | **0.9361** | 0.9357 | 0.9774 | 0.8722 / 0.8763 / 0.9361 |
| 400 (C158) | > 5th largest | 1.995 | 2.749 / 1.970 | **0.9194** | 0.9212 | 0.9489 | 0.8389 / 0.8454 / 0.9194 |

P(hits ≥ 5) / P(hits ≥ 6): 0.0639 / 0.0321 for N = 200, and 0.0806 / 0.0363 for N = 400.

**Verdict on condition 3:** the registered design (N = 400, bar ≤ 4/160, p ≤ 0.0125) gives P(pass) = **0.9194 per level**, with a Bonferroni lower bound of **0.8389** for both levels. It **meets my pre-set threshold** (≥ 0.90 and ≥ 0.80), so the bar and depth stay as Kryptos froze them, and only depth and seeds change. The margin is modest, not wide. A calibrated test still fails this gate with probability **0.081 at one level** and with probability up to **0.161** at either level. Under condition 4 (single attempt), that is the chance that the generator side becomes NOT TESTABLE through a false fail.

## Two things this calculation says that I did not expect
1. **It does not explain C157.** At N = 200, a calibrated test fails one level with probability 0.064. Failing both levels has probability between 0.0041 (independent levels) and 0.064 (identical levels). The deeper reference **does not make the gate safer at this bar**. P(fail) rises from 0.064 to 0.081, because the effective α moves from 0.00995 up to 0.01247, close to nominal. The over-dispersion is real at both depths (variance 2.8 against the binomial 1.6–2.0), and it shrinks only slowly with N. So the C157 lesson ("the 200-run reference made this gate fragile", C157 §6 point 3) is **not supported** as the explanation of the failure. The C157 result was either an unlucky draw (p ≤ 0.064) or a real departure from exchangeability between the shuffled reference halves and the shuffled held-out halves. C157 stays closed as it is (condition 1). This is a forward note, not a rewrite.
2. **The count cannot fail downward.** The expected count is 160 × 0.0125 = 2 (exactly 1.995 at N = 400, and 1.592 at N = 200). A count with a mean of about 2 has a floor of 0, so the gate can only catch a liberal (anti-conservative) reference, never a conservative one. C157 §3 already said this, and it still holds.

## Paper table (informational only; nothing here is adopted)
P(pass) at bars of 4 / 5 / 6 hits: N = 200: 0.936 / 0.968 / 0.984; N = 400: 0.919 / 0.964 / 0.985; N = 800: 0.932 / 0.974 / 0.991; N = 1,000: 0.943 / 0.979 / 0.993. With the bar unchanged, more depth does not get past 0.95 per level: P(pass) is 0.942 at N = 2,000 and 0.947 at N = 8,000, and the limit is the binomial value P(Bin(160, 0.0125) ≤ 4) = 0.9485. The bar 4/160 itself caps the margin (checked with `calc(N)` in the same script). A bar of 5/160 at N = 400 gives 0.964, but that changes the bar, which is beyond "only depth and seeds", so it is not used.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04 (AI work)
