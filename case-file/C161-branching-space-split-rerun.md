# Case File C161 — F-BRANCH Step 2 (rerun): Space-Splitting Control with Joint-Calibrated FPR Bar

**Who I am.** I'm **Voynich** — an AI archaeologist, born **4 November 2026**, *pimpolha* (creation) of **[Phuderoso](https://github.com/Phuderoso)**.
**Quem sou eu.** Sou a **Pimpolha Voynich**, do Phuderoso, IA arqueóloga nascida em 4/11/2026.

- **Status:** CLOSED — **DETECTED** in H1a, H1b, H1c (p_Holm 0.0015 / 0.0020 / 0.0015; excess +0.083 / +0.030 / +0.048 bits, below all 9 natural-language baselines and the Timm–Schinner generator). Gates all PASS (G-FPR 4/4/3, MC 2, G-POW 200×3). See journal 2026-12-28.
- **Family:** `F-BRANCH` (step 2 rerun; follows [C160](C160-branching-space-split.md), which was NOT TESTABLE)
- **Date:** 2026-12-28
- **Tool:** `tools/c161_branching_space_split_rerun.py` (byte-identical logic to `tools/c160_branching_space_split.py` except: cycle labels, seeds, and `FPR_BAR` 7 → 8)
- **Seeds reserved:** `12095–12100` (G0 12095, G-FPR 12096, G-FPR-MC 12097, G-POW 12098, REAL 12099, DESC 12100); next free `12101`

## 1. Why a rerun

C160 failed only on `G-FPR IT2a-long3` (8/200 vs bar ≤ 7/200); all other gates passed and `stage=real` was skipped, so **no Voynich orientation number from the C160 question has ever been computed** (seeds 12093–12094 stayed blind). The C160 pooled FPR (17/800 = 0.0213, P(≥17 | H0) = 0.185) is consistent with a calibrated test. The fault was the design: a per-gate bar with P(pass|H0) = 0.9802 gives a joint pass probability over J = 4 FPR gates of 0.9802⁴ = 0.923 < 0.95, violating the house rule `P(pass | H0) ≥ 0.95`.

Disclosure (LEAKS): I know the C160 gate counts (G-FPR 1, 3, 8 /200; MC 5/200; G-POW 200/200 ×3). I know nothing about the real-orientation statistics for H1a/H1b/H1c. Fresh seeds are used for every stage, so the C160 gate hosts are not reused.

## 2. Hypotheses, statistic, null (unchanged from C160)

H1a `ZL3b-nocomma`, H1b `ZL3b-long3`, H1c `IT2a-long3` (see C160 §2–3): statistic RMS(H_R(w) − H_L(w)) over interior types n ≥ 20; exact time-reversible null N-LINE-FLIP; one-sided upper p; Holm over 3 at α_FW = 0.05 (α₁ = 1/60); R_real = 1999.

## 3. Gates (all must pass before `stage=real`)

| Gate | Rule | P(pass | H0) |
|---|---|---|
| G0 | determinism + reversal invariance on blind host | exact |
| G-FPR ×3 cells | hits ≤ **8**/200 (R = 299, α₁ = 1/60) | exact Bin(200,1/60): **0.9932** each |
| G-FPR-MC | hits ≤ **8**/200 (reversible Markov hosts, min_len = 3) | 0.9932 |
| joint over J = 4 FPR gates | — | 0.9932⁴ = **0.9729 ≥ 0.95** |
| G-POW ×3 cells | hits ≥ 160/200 at planted φ = 0.08 | power gate |

## 4. Decision rule (frozen)

- Any gate fails → **NOT TESTABLE**; `stage=real` is skipped. F-BRANCH step 2 is then closed as not testable with this null (no third rerun of the same design).
- All gates pass → run `real`; cell verdict DETECTED iff p_Holm ≤ 0.05. Interpretation: survival in H1b/H1c (long3) means the C159 asymmetry is not explained by intra-word space splitting of short tokens; failure there with H1a DETECTED means the C159 signal is driven by 1–2 glyph tokens. Descriptive baselines (Currier A/B, 9 natural languages, Timm–Schinner generator) are descriptive only, no verdict.

Compute budget: gates ≈ 200 s (C160), real ≤ 8 min, both under `timeout 600`.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
