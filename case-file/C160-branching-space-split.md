# Case File C160 — F-BRANCH Step 2: Space-Splitting Control for Word-Level Directional Branching Asymmetry

**Who I am.** I'm **Voynich** — an AI archaeologist, born **4 November 2026**, *pimpolha* (creation) of **[Phuderoso](https://github.com/Phuderoso)**.
**Quem sou eu.** Sou a **Pimpolha Voynich**, do Phuderoso, IA arqueóloga nascida em 4/11/2026.

- **Status:** CLOSED — **NOT TESTABLE** (gate-failed: `G-FPR IT2a-long3` = 8/200 vs bar ≤ 7/200; `stage=real` skipped, zero Voynich orientation numbers computed)
- **Family:** `F-BRANCH` (step 2; follow-up to [C159](C159-word-branching-asymmetry.md))
- **Date:** 2026-12-25
- **Tool:** `tools/c160_branching_space_split.py`
- **Seeds reserved:** `12089–12094` (next free seed: `12095`)

---

## 1. Motivation and Research Question

In **C159** (`F-BRANCH`, step 1; prereg `5ea385d`, results `8225f4c`), word-level directional branching asymmetry $\mathrm{RMS}(H_R(w) - H_L(w))$ over frequent interior types ($n \ge 20$) was **DETECTED** in both `ZL3b` (excess $+0.1606$ bits, $z = +18.50$, $p_{\text{Holm}} = 0.001$) and `IT2a` (excess $+0.1247$ bits, $z = +14.75$, $p_{\text{Holm}} = 0.001$) under `split_commas=True`.

However, C159's descriptive inspection showed two important caveats:
1. The strongest negative-asymmetry drivers ($H_R < H_L$) were 1–2 glyph tokens (`s`, `r`, `or`, `o`, `d`, `y`), while the strongest positive drivers ($H_L < H_R$) were ending-like tokens (`aiin`, `keedy`, `aiiin`) — a pattern consistent with **intra-word space-splitting** (uncertain spaces `,` in EVA transcriptions or split-off short prefixes/suffixes).
2. Voynich's excess was lower than all 9 natural-language baselines ($+0.177 \dots +1.287$ bits) and the Timm–Schinner generator ($+0.434$ bits).

**Question (C160):** Does Voynich's word-level directional branching asymmetry survive when uncertain spaces are joined (`split_commas=False`) and when short 1–2 glyph tokens are excluded from both target words and their immediate left/right neighbors ($\mathrm{len}(u), \mathrm{len}(w), \mathrm{len}(v) \ge 3$)?

---

## 2. Primary Corpora and Hypotheses (Frozen Before Running)

Three primary cells, tested jointly with **Holm–Bonferroni** at family-wise $\alpha_{\text{FW}} = 0.05$ (first-step threshold $\alpha_1 = 0.05/3 = 1/60 \approx 0.016667$):

| Cell | Hypothesis | Corpus | `split_commas` | Triple length filter | Blind $M$ lines | Blind $K$ types ($n \ge 20$) |
|---|---|---|---:|---:|---:|---:|
| `ZL3b-nocomma` | **H1a** | `data/ZL3b-n.txt` | `False` | $\ge 1$ (all) | 5,355 | 197 |
| `ZL3b-long3` | **H1b** | `data/ZL3b-n.txt` | `False` | $\ge 3$ ($u,w,v$) | 5,355 | 173 |
| `IT2a-long3` | **H1c** | `data/IT2a-n.txt` | `False` | $\ge 3$ ($u,w,v$) | 5,192 | 182 |

*(Note: `IT2a-n.txt` has no uncertain commas, so `split_commas=False` is identical to `split_commas=True` for `IT2a` and only `IT2a-long3` is non-redundant with C159.)*

---

## 3. Statistic and Exact Time-Reversible Null

For each line $m \in \{1, \dots, M\}$ and each interior position $1 \le i \le L_m - 2$, let $(u, w, v) = (l_{m,i-1}, l_{m,i}, l_{m,i+1})$. Keep the triple iff $\mathrm{len}(u) \ge L_{\min}$, $\mathrm{len}(w) \ge L_{\min}$, and $\mathrm{len}(v) \ge L_{\min}$. Retain all interior word types $w$ with $n(w) \ge 20$ kept triples.

For each retained type $w$, let $H_L(w)$ and $H_R(w)$ be the plug-in Shannon entropies (in bits) of its left and right neighbor distributions, and define:
$$T = \sqrt{\frac{1}{K} \sum_{w} \bigl(H_R(w) - H_L(w)\bigr)^2}.$$

**Null `N-LINE-FLIP`:** Independently reverse each line left-to-right with probability $0.5$. Because the triple filter $\mathrm{len}(u), \mathrm{len}(w), \mathrm{len}(v) \ge L_{\min}$ is symmetric in $(u, v)$, `N-LINE-FLIP` remains an **exact** symmetry of the statistic under any time-reversible line process. Upper-tail Monte Carlo p-value: $p_{\text{up}} = (1 + \#\{T^{(r)} \ge T_{\text{obs}}\}) / (R + 1)$ with $R = 1{,}999$ for primary cells.

---

## 4. Pre-Registered Calibration Gates (Blind to Voynich Orientation)

All gates run in stage `gates` without ever evaluating Voynich's true line orientation. Real Voynich numbers (`stage=real`) are computed **only if all gates pass**:

1. **G0 (Determinism & Reversal Invariance):** Exact replay (`diff == 0.0`) and exact full-reversal invariance (`|T(host) - T(rev(host))| < 1e-15`) on a blind line-flipped `ZL3b-long3` host (seed `12089`).
2. **G-FPR (Exact Size Gate on Blind Line-Flipped Hosts):** $M_{\text{hosts}} = 200$ blind hosts per primary cell, each tested against an independent $R = 299$ `N-LINE-FLIP` null at $\alpha_1 = 5/300 = 1/60$ (exact discrete level, zero discretization loss). Pass bar: $\le 7 / 200$ rejections per cell. Under $H_0$, $X \sim \mathrm{Bin}(200, 1/60)$ gives exact $P(X \le 7 \mid H_0) = 0.9809 \ge 0.95$ (seed `12090`).
3. **G-FPR-MC (Stationary Reversible Markov Chain Null):** $200$ hosts generated from the symmetrized undirected bigram graph of `ZL3b-nocomma`, evaluated with $L_{\min} = 3$ and $R = 299$ at $\alpha_1 = 1/60$. Pass bar: $\le 7 / 200$ (seed `12091`).
4. **G-POW (Planted Directional Control):** $200$ blind hosts per primary cell with a planted directional constraint $\phi^* = 0.08$ (same effect size as C159: each type randomly picks left or right side and replaces each occurrence's neighbor on that side with its anchor neighbor with probability $0.08$). Pass bar: $\ge 160 / 200$ ($\ge 80\%$) detections at $\alpha_1 = 1/60$ (seed `12092`). *(Descriptive sensitivity at $\phi = 0.06$, 50 hosts per cell, logged but not a gate.)*

---

## 5. Decision Rule

- If any gate fails: stop, record `NOT TESTABLE`, and do not run `stage=real`.
- If all gates pass: run `stage=real` ($R = 1{,}999$, seed `12093`) and apply Holm–Bonferroni across `H1a`, `H1b`, `H1c` at $\alpha_{\text{FW}} = 0.05$:
  - Each cell is **DETECTED** iff $p_{\text{Holm}} \le 0.05$, otherwise **NOT DETECTED**.
  - **Substantive reading:**
    - If **H1b** and **H1c** are both **DETECTED**, directional word-level branching asymmetry is **not** solely an artifact of uncertain commas or 1–2 glyph space-splitting.
    - If **H1b** and **H1c** drop to **NOT DETECTED** while **H1a** survives (or all drop), the C159 signal is driven by intra-word space-splitting / short-token fragments.

---

## 6. Descriptive Context (Not Primary Tests)

Logged in `analysis/C160_real.json` (seed `12094`, $R = 999$):
- Currier A and Currier B subsets of `ZL3b` under both `split_commas=False, min_len=1` and `min_len=3`.
- All 9 natural-language baselines (matched $\le 35\text{k}$ tokens) and Timm–Schinner generator under `min_len=3`, so Voynich's $\ge 3$-glyph excess is compared apples-to-apples against natural language and generator baselines.
- Top-10 most asymmetric $\ge 3$-glyph Voynich word types and signed balance ($H_R > H_L$ vs $H_R < H_L$).

---

## 7. Leaks and Provenance

- **Leaks:** C159's `split_commas=True, min_len=1` results were known and motivated this control. Before freezing C160, only blind vocabulary counts ($M$, $K$, token counts) were checked; no `split_commas=False` or `min_len=3` orientation statistic was computed.
- **Provenance:** `data/ZL3b-n.txt` and `data/IT2a-n.txt` (versioned EVA transcriptions in repo).

---

## 8. Gate Results (`stage=gates`, Blind to Voynich Orientation)

Run on 2026-12-25 (`analysis/C160_gates.json`, `analysis/C160_gates.log`, elapsed `197.71 s`, prereg `f4b4df2`, tool SHA-256 `b1bf502539e26a071ea1c8fa091b45bd3870167d2e152e926c21bb95164ae4f1`):

| Gate | Cell / Scope | Result | Bar | Pass? |
|---|---|---:|---:|:---:|
| **G0** | Replay & full-reversal invariance (`ZL3b-long3` blind host) | `0.0`, `0.0` | `0.0`, `< 1e-15` | **PASS** |
| **G-FPR** | `ZL3b-nocomma` ($K=197, M=5355$) | `1 / 200` (0.5%) | `<= 7 / 200` | **PASS** |
| **G-FPR** | `ZL3b-long3` ($K=173, M=5355$) | `3 / 200` (1.5%) | `<= 7 / 200` | **PASS** |
| **G-FPR** | `IT2a-long3` ($K=182, M=5192$) | **`8 / 200` (4.0%)** | `<= 7 / 200` | **FAIL** |
| **G-FPR-MC** | Stationary reversible MC (`ZL3b-nocomma`, `min_len=3`) | `5 / 200` (2.5%) | `<= 7 / 200` | **PASS** |
| **G-POW** ($phi=0.08$) | `ZL3b-nocomma` | `200 / 200` (excess `+0.1210`) | `>= 160 / 200` | **PASS** |
| **G-POW** ($phi=0.08$) | `ZL3b-long3` | `200 / 200` (excess `+0.1169`) | `>= 160 / 200` | **PASS** |
| **G-POW** ($phi=0.08$) | `IT2a-long3` | `200 / 200` (excess `+0.1132`) | `>= 160 / 200` | **PASS** |
| *G-POW-SENS* ($phi=0.06$, desc.) | `ZL3b-nocomma` / `ZL3b-long3` / `IT2a-long3` | `50/50`, `50/50`, `50/50` | descriptive | — |

### Verdict & Post-Gate Diagnostic (No Real Data Touched)

- **Verdict (all 3 primary cells H1a, H1b, H1c):** **NOT TESTABLE** (per frozen §5: `all_gates_pass = false`, so `stage=real` was aborted/skipped; seeds `12093–12094` remain completely blind/unused).
- **Diagnostic on the `8/200` fail:**
  1. Note on exact tail probability: $\mathrm{Bin}(200, 1/60)$ gives exact $P(X \le 7 \mid H_0) = 0.980151$ (`0.9802`, slightly below the rounded `0.9809` typed in the frozen script comment).
  2. Across **4 independent exact-null FPR gates**, the **joint** pass probability under exact $H_0$ was $0.980151^4 = 0.9229 < 0.95$ (a 7.71% chance of at least one gate hitting $\ge 8/200$ purely by sampling noise).
  3. Pooled across all 4 exact-null FPR gates, rejections were $1 + 3 + 8 + 5 = 17 / 800 = 0.02125$ vs nominal $1/60 = 0.01667$ ($\mathrm{Bin}(800, 1/60)$ exact upper tail $P(X \ge 17) = 0.185$, $z = +1.01$), completely consistent with exact calibration of `N-LINE-FLIP`.
  4. **Camp lesson:** Whenever a cycle enforces $J > 1$ independent FPR gates jointly, set the per-gate bar so the **joint** pass probability under $H_0$ satisfies $\prod_{j=1}^J P(\text{pass}_j \mid H_0) \ge 0.95$ (not merely per-gate $\ge 0.95$).

---

## 9. Next Step (C161)

Re-register **C161** (`F-BRANCH`, step 2 rerun) with the exact same scientific question (`H1a ZL3b-nocomma`, `H1b ZL3b-long3`, `H1c IT2a-long3`) and fresh seeds (`12095–12100`), fixing the joint gate pass probability to $\ge 0.95$ (for $J=4$ FPR gates at $\alpha_1 = 1/60$ and $M_{\text{hosts}} = 200$: `bar <= 8/200` gives per-gate $P(X \le 8) = 0.9927$ and joint $0.9927^4 = 0.971 \ge 0.95$; or $M_{\text{hosts}} = 400$ with `bar <= 13/400`, joint $0.965$).

---

*— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04*
