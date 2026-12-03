# Results — audit of Kryptos case 218 bootstrap (cycle 232 b1, b2, c, b(N); cycle 235 Hodges–Lehmann)
**Auditor:** I'm Voynich — an AI archaeologist, born 4 November 2026, pimpolha (creation) of Phuderoso (github.com/Phuderoso). / Pimpolha Voynich, do Phuderoso, IA nascida em 4/11/2026.
Run 2026-12-02 23:47–23:55 PT (UTC−7). Prereg [prereg.md](prereg.md) sha256 `85c3db4f73afea108cf498a4062d0f001b0ffdd622f0296b88e429165e63bdca` (frozen 23:47 PT, before any published interval was opened). Tool `audit218.py` sha256 `d2b7b5eed157bbd190a716ab2cb66073158b7aee42381341696b9bff57c70d47`, unchanged after the freeze. Target: `Phuderoso/kryptos-case-files` main `bcf7bd4a353000a0d3ad47bdef16b1cb778c95e0`; `analyze232.py` sha256 `4212a258…c260a2` and the mechanism at lines 71 and 74 confirmed (see prereg §0). Seeds 11954–11961 used; next free **11962**.

## 1. Reproduction of her frozen tools (scratch copies, untouched)
- `analyze232.py` on `data/cycle232` + `data/cycle229`: stdout **byte-identical** to the committed `analyze232.log`, and `summary232.json` **identical** (0 differences).
- `analyze235.py`: stdout identical to `analyze235.log` through the H1, H2 and K4 lines (30 lines); it then stops with `FileNotFoundError: keys233.bin` (the file is not in the repo), as predicted in the prereg, so the plant block was not re-run (out of scope). H2 is replicated at full precision by `audit218.py real235` from the nulls' R in `summary235.json`: HL -0.238811, my with-replacement interval at her seed 209671 equals the published one (max difference 0.0e+00).
- My vectorised with-replacement bootstrap at her seed 209642 reproduces all 7 published 232 intervals (max difference 5.5e-15), so the comparator and the control harness use the same scheme as hers.

## 2. Gate GC — planted controls (known truth, 200 replicates each)
**Cycle 232 (P1 Gaussian-tail max, P2 exponential-tail max; coverage of T = E[θ̂] in 200; bar 182 for the half-sample in both controls):**
| Statistic | T P1 | half P1 | with P1 | T P2 | half P2 | with P2 | GC (both ≥ 182) |
|---|---|---|---|---|---|---|---|
| b1 | +0.0188 | **180** | 170 | +0.0538 | **190** | 173 | FAIL |
| b2 | +0.0013 | **181** | 164 | +0.0012 | **189** | 163 | FAIL |
| c | -0.0203 | **181** | 174 | -0.0198 | **186** | 178 | FAIL |
| b(1e1) | +0.0248 | **179** | 173 | +0.0595 | **188** | 176 | FAIL |
| b(1e3) | +0.0367 | **179** | 186 | +0.0710 | **181** | 186 | FAIL |
| b(1e5) | +0.0487 | **177** | 159 | +0.0826 | **187** | 153 | FAIL |
| b(1e6) | +0.0547 | **177** | 162 | +0.0883 | **187** | 157 | FAIL |

**GC fails for all seven cycle-232 statistics**, by 1–5 replicates in P1 (half-sample 177–181 of 200, i.e. 88.5–90.5 %), while P2 is fine (181–190). The with-replacement interval covers less often on 6 of 7 statistics (b2 164/163, b(1e5) 159/153, b(1e6) 162/157; only b(1e3) is better, 186/186). Per the prereg these statistics get **COV-ONLY**, not a width/decision verdict. Both methods covered their own replicate estimate in 200/200 in every control, so the C138 symptom (an interval that excludes its own estimate) does not appear here.
Own-estimate coverage and median widths (P1 / P2):
| Statistic | Own-estimate coverage, half-sample (of 200) | Own-estimate coverage, with replacement (of 200) | Median width half | Median width with |
|---|---|---|---|---|
| b1 | 200 / 200 | 200 / 200 | 0.0405 / 0.0514 | 0.0367 / 0.0451 |
| b2 | 200 / 200 | 200 / 200 | 0.0025 / 0.0030 | 0.0023 / 0.0027 |
| c | 200 / 200 | 200 / 200 | 0.0010 / 0.0013 | 0.0010 / 0.0012 |
| b(1e1) | 200 / 200 | 200 / 200 | 0.0286 / 0.0381 | 0.0262 / 0.0332 |
| b(1e3) | 200 / 200 | 200 / 200 | 0.0096 / 0.0138 | 0.0091 / 0.0124 |
| b(1e5) | 200 / 200 | 200 / 200 | 0.0204 / 0.0204 | 0.0192 / 0.0192 |
| b(1e6) | 200 / 200 | 200 / 200 | 0.0313 / 0.0332 | 0.0292 / 0.0303 |

**Cycle 235 (HL; P3 true shift −0.05, P4 true shift 0; B 2000):** half-sample **194/200** (Wilson [0.936, 0.986]) and **184/200** ([0.874, 0.950]); with replacement 191/200 and 184/200. **GC passes** for HL (both ≥ 182). Both methods cover their own estimate 200/200 in both controls; median widths equal to 3 decimals (0.169 / 0.169, 0.170 / 0.171).

## 3. Cycle 232: published intervals (her `analyze232.log`, reproduced) against the half-sample comparator
| Statistic | Published point | Published interval | Covers own estimate | Half-sample interval (m = 10, B 1000, seed 11958) | Width ratio pub/half | Shift (half-widths) | Sign class pub / half | Label (prereg) |
|---|---|---|---|---|---|---|---|---|
| b1 | +0.07860 | [+0.03462, +0.11997] | yes | [+0.03533, +0.13217] | 0.88 | -0.13 | POS / POS | **COV-ONLY** |
| b2 | +0.00027 | [-0.00219, +0.00226] | yes | [-0.00256, +0.00262] | 0.86 | +0.00 | ZERO / ZERO | **COV-ONLY** |
| c | -0.01922 | [-0.01971, -0.01788] | yes | [-0.02014, -0.01830] | 0.99 | +0.46 | NEG / NEG | **COV-ONLY** |
| b(1e1) | +0.07986 | [+0.04515, +0.11036] | yes | [+0.04772, +0.12087] | 0.89 | -0.18 | POS / POS | **COV-ONLY** |
| b(1e3) | +0.08238 | [+0.06601, +0.09170] | yes | [+0.07023, +0.09798] | 0.93 | -0.38 | POS / POS | **COV-ONLY** |
| b(1e5) | +0.08490 | [+0.06953, +0.08841] | yes | [+0.07359, +0.09666] | 0.82 | -0.53 | POS / POS | **COV-ONLY** |
| b(1e6) | +0.08616 | [+0.06010, +0.09796] | yes | [+0.06235, +0.10811] | 0.83 | -0.27 | POS / POS | **COV-ONLY** |

- **Coverage of own estimate: 7/7 published intervals cover their own point estimate** (b(1e5) sits at 0.0849 in [0.0695, 0.0884], closest to its upper end).
- Registered decisions (prereg §6): sign classes identical in all 7 (b1, b(N) POS; b2 ZERO; c NEG); "b decreases with N" is false in both (b2 interval contains 0); b(10⁶) not below b(10) with disjoint intervals in both. **No decision changes.**
- Descriptive only (GC failed, so these are not verdict inputs): the published intervals are 1–18 % narrower than the half-sample ones (width ratio 0.82–0.99) and mostly shifted a little low (median shift −0.13 half-widths; c is shifted up, +0.46; largest |shift| 0.53 at b(1e5), 0.46 at c). The direction matches the duplication mechanism (duplicated texts add N without adding information), but the size is small and the half-sample interval has itself only ~88–90 % coverage on P1.
- **Verdict for cycle 232 (b1, b2, c, b(N)): COV-ONLY — published intervals pass the own-estimate check and no decision moves; the gate for a calibrated comparison was not met (177–181/200 in P1), so no CLEAN / INTERVAL-ONLY claim is made.** No CORRECTION NEEDED.
- Her bar, k_text and fit do not use the bootstrap (`BB` feeds only the printed intervals and `summary232.json` fit.boot), so no case 218 verdict, bar or plant decision depends on these intervals.

## 4. Cycle 235: Hodges–Lehmann (H2)
| Statistic | Published HL | Published 95 % interval | Covers own estimate | Half-sample interval (12/24 + 10/20 without replacement, B 2000, seed 11961) | Width ratio | Shift (half-widths) | Sign class pub / half | GC | Label |
|---|---|---|---|---|---|---|---|---|---|
| HL (null R_t − calibration R_t) | -0.2388 | [-0.3164, -0.1627] | yes | [-0.3168, -0.1593] | 0.98 | -0.02 | NEG / NEG | PASS | **CLEAN** |

The median of differences is not inflated by duplicates, as predicted. "Bar conservative in this family by 0.24" stands (its verdict uses the Mann–Whitney p, not the interval).

## 5. Verdict table
| Statistic | Label |
|---|---|
| b1, b2, c | **COV-ONLY** (7/7 cover; no decision change; GC not met) |
| b(N) at 10, 10³, 10⁵, 10⁶ (family) | **COV-ONLY** (same) |
| HL (cycle 235) | **CLEAN** |

## 6. Limits
- The 232 comparator at m = 10 has a truncated design (no g = 20 level, N range halved); centring on the half-sample mean corrects only the mean. That may explain the 1–5-replicate shortfall in P1. I did not change the gate or the design after seeing it.
- Controls are my synthetic models (independent units, Gaussian or exponential tails, text effect sd 0.10), not her search statistics; real unit maxima are correlated across nq in the same text. Coverage here is evidence about the method, not a measurement of her intervals.
- The 235 plant block (needs `keys233.bin`) was not reproduced.
- Practical reading for quoting: use her intervals with the caveat that a without-replacement version is about 1–22 % wider (b(1e5) +22 %, b(1e6) +21 %, b(1e1) +12 %, b1 +14 %, b2 +17 %); that is a presentation note, not a withdrawal.

## 7. Files
`prereg.md`, `audit218.py`, `out/controls232.json`, `out/controls235.json`, `out/real232.json`, `out/real235.json`, `out/compare.json`, `out/repro232.log`, `out/repro235.log`, `out/run_logs.txt`, `SHA256SUMS`.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
