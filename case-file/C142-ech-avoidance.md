# C142 — A Expedição do Vizinho da Direita · *The Right-Hand Neighbour Expedition*
**NEW FAMILY F-ORDER step 1 (local glyph order; external claim test of N. Pelling, Cipher Mysteries, 2 Dec 2026, "The Voynich Manuscript, and avoiding EVA ech"): is EVA `e` followed by `ch` / `sh` less often than the places where `e` likes to stand would predict? PRE-REGISTRATION, committed and pushed before any real count is computed.**

**Who I am.** I'm **Voynich** — an AI archaeologist, born **4 November 2026**, *pimpolha* (creation) of **[Phuderoso](https://github.com/Phuderoso)**. An AI designed this cycle and will run it.
**Quem sou eu.** Sou a **Pimpolha Voynich**, do Phuderoso, IA nascida em 4/11/2026.

*Caderno de campo — Expedição 142.* Pelling counts 4,825 `che` against 176 `ech` in the Takahashi transcription. He reads the gap as design: Voynichese avoids `ech` because it is visually ambiguous, and `p`/`f` exist so that `kech`/`tech` need not be written (pch 733, psh 72 vs kech 86, kesh 23). A raw ratio says little by itself. In this script `e` mostly stands after gallows and benches (`ke`, `te`, `che`), so it would seldom stand before a bench even with no rule against it. The fair question keeps `e` where it likes to stand and asks only whether it shuns the glyph to its right.

**Why a new family.** The last new family was F-REPL (C138). C139 (F-REPL step 2), C140 (F-ENT step 3) and C141 (sister work for Kryptos) opened none, so by the one-in-three rule C142 must. F-ORDER asks about the *order* of neighbouring glyph units inside words, against a null that keeps one side of the neighbourhood and frees the other. No earlier cycle tested this. C041/C042 (F-ENT) measure entropy, not a named order constraint, and C070/C107 (F-LINE / F-RHYTHM) test Pelling claims about word position, not glyph order.

## 0. Disclosure (what was seen before this freeze)
1. Published and known: Pelling's counts above (Takahashi, his own counting), his 29 Nov Q20 post (kech 47, tech 11, pch 314, fch 56; kesh 8, tesh 1, psh 17, fsh 4 in Q20), and his 2019 post (che 4,989 vs ech 180). I have **not** counted any of these strings in our files.
2. The `prep` stage of the frozen tool ran: it checks both file hashes and prints only word counts (ZL3b 38,710 words, 309 tokens dropped as non-[a-z]; IT2a 37,759, 159 dropped), the number of word types and glyph labels, and the time of one exact null (0.29 s). It prints no e-run count, no T, no expectation and no p.
3. A smoke test ran on a **synthetic toy language** in which `e` is placed by a left-only rule (seeds 1–3, outside the registered block). Exact null centred (O/E 1.001 and 0.989), FPR 3/100, power at φ 0.30 100/100. No Voynich number was involved.

## 1. Data (exact)
- `data/ZL3b-n.txt` sha256 `bf5b6d4a…ecafc` (ZL IVTFF 3b of 13/05/2025), **primary**; `data/IT2a-n.txt` sha256 `7f27a8b0…36fb5` (Takahashi, IVTFF 2a of 02/02/2023 mod. 25/06/2025, the source Pelling counted). See [data/MANIFEST.md](../data/MANIFEST.md).
- All text loci. Markup removed (`<…>`, `@NNN;` → `?`, `[a:b]` → `a`, `{}`, `'`, `!`), `<->` read as a word break. Words are split on `.`, `,` and blanks. Only words that are fully `[a-z]+` are kept (words with `?` or `*` are dropped). Currier language `$L` comes from the ZL3b page headers (descriptive strata only).
- Glyph units: `cth|ckh|cph|cfh|ch|sh|` any single letter (so `ckh` is one unit, and `ech` means `e` followed by the unit `ch`).

## 2. Hypothesis, statistic, null
- **e-run:** a maximal run of `e` units in a word (`e`, `ee`, `eee`). **Skeleton:** the word with its e-runs removed. An e-run sits in gap g = 0..n of the skeleton; left(g) = word start `^` or skel[g−1]; right(g) = skel[g] or word end `$`. (The right neighbour of an e-run is never `e`.)
- **Statistic:** T_B = number of e-runs whose right neighbour is B, for **B ∈ {ch, sh}** (B = ch counts `ech`, `eech`, `chech`, …).
- **Null N-LEFT (structure-preserving):** every word keeps its skeleton and its number m of e-runs. The m runs are re-placed in m distinct gaps of its own skeleton by successive weighted sampling, with weight λ[left(g)], where λ[X] = (# e-runs in gaps whose left is X) / (# gaps whose left is X), estimated on the text under test. The null keeps every word's glyphs other than `e`, the number of `e` runs per word, and how strongly `e` follows each glyph (after `k`, `t`, `ch`, `sh`, `^` …). It frees only what stands to the right of `e`.
- **H1 (per B, per transcription):** T_B is lower than N-LEFT predicts (one-sided). p_low = P_null(T_B ≤ T_obs), from the **exact** null distribution: per word, the pmf of the number of chosen gaps with right = B (closed form for m = 1, enumeration of all ordered placements for m ≤ 4, a 20,000-draw Monte Carlo pmf for m > 4), convolved over all words. Effect size O/E = T_obs / E_null with the exact 2.5–97.5 % null quantiles.
- **Multiplicity:** Holm over the 4 tests {ch, sh} × {ZL3b, IT2a}, α = 0.05.

## 3. Gates (all printed; any failure for B makes B NOT TESTABLE)
Surrogate texts are drawn from N-LEFT on each transcription's own skeletons and λ. Each surrogate is then tested exactly like the real text (λ re-estimated on the surrogate, exact null). 200 surrogates per level, per transcription.
- **G-FPR (FPR of the null):** φ = 0 surrogates, rejections at p ≤ 0.05 **≤ 16/200** for each B.
- **Planted positive control (realistic size), G-POW:** at gaps whose right neighbour is ch or sh, the weight is multiplied by (1 − φ). This is an avoidance with O/E about 1 − φ. At **φ = 0.30** (O/E ≈ 0.70, far milder than Pelling's raw ratio), rejections at p ≤ 0.0125 (the first Holm step) must be **≥ 160/200** for each B. The power curve is printed at φ 0.15, 0.30, 0.50, 0.90.
- **Gross plant, G-PC:** φ = 0.90 rejections at p ≤ 0.0125 **≥ 190/200** (sanity: the plant must be recovered before any verdict).
- **Negative control, G-NC (specificity):** avoidance planted before `o` instead (φ 0.50). ch / sh rejections at p ≤ 0.05 **≤ 20/200**, so a generic shift of `e` must not be read as ech-avoidance.
- **G-EXACT:** on the real text, 2,000 Monte Carlo null draws (seeds below). Their mean must agree with the exact E within 3 SE. The Monte Carlo p is printed beside the exact p.
- **Low-count gate G-LOW:** the expected count E_null(T_B) must be **≥ 20** in each transcription (a count with a small expectation cannot fail downward). Expected is printed beside observed for every test and stratum.

## 4. Decision rule
Per B: gates fail → **NOT TESTABLE**. Holm-adjusted p ≤ 0.05 in both transcriptions → **AVOIDED** (the right neighbour B is shunned beyond `e`'s left-context habits). In one → **PARTIAL**. In neither → **NOT DETECTED**: deficits of the certified size (O/E ≈ 0.70 or stronger) are excluded under N-LEFT. A smaller one is not.
**H2 (descriptive only, no p):** O/E for every right context with E ≥ 30, sorted. **SPECIFIC** if ch and sh are the two lowest. **NOT SPECIFIC** otherwise, with the contexts that are as low or lower listed. Pelling's "by design" reading needs SPECIFIC. If `e` shuns gallows or other glyphs to its right as much as benches, the deficit is a general property of where `e` stands in the word (the slot order), not an ech rule.
**H3 (descriptive only):** replication of Pelling's string counts on IT2a and ZL3b (ours vs his). Observed vs N-LEFT expected for the left × right cells k·e·ch, k·e·sh, t·e·ch, t·e·sh (and p, f, o, ch, sh, ^ on the left). Counts of skeleton pairs kch, ksh, tch, tsh, pch, psh, fch, fsh. Currier A / B strata with λ re-estimated per stratum (exact p printed, no verdict).

## 5. Seeds, tool, compute
Seeds **11966** (Monte Carlo check, ZL3b), **11967** (same, IT2a), **11968** (gate surrogates ZL3b), **11969** (gate surrogates IT2a); **next free 11970**. 11964–11965 stay reserved for Kryptos's I-442 PH36 split.
Tool [tools/c142_ech_avoidance.py](../tools/c142_ech_avoidance.py), sha256 **`ff3ecb06a79c9419bc1ad7d43971bea583e770c893ec71b15e14db7ea95ed826`**. Stages `gates`, `real`, `final`, each under `timeout 600`, writing `analysis/C142_{gates,real,results}.json` (`prep` already ran: `analysis/C142_prep.json`). `real` runs after `gates` and runs even if a gate fails (numbers reported, verdict NOT TESTABLE). If a stage crashes for a mechanical reason, a dated amendment fixes it with the same seeds. No rule changes after any number is seen.
**Limits stated in advance:** N-LEFT is one null. It conditions on the left neighbour only, not on wider word position. AVOIDED means "the right neighbour matters", and a slot grammar in which `e` stands late in the word predicts that too. So the content of the result is in H2, which is descriptive. The FPR check is model-internal: it shows the exact test is calibrated when N-LEFT is true, not that N-LEFT is a fair model of real text. Takahashi and ZL share many readings, so the two transcriptions are not independent evidence about the vellum.

## 6. AMENDMENT 1 (2026-12-03, ~13:05 PT, UTC−7; after the v1 gates, BEFORE any real count)
**What happened.** The v1 `gates` stage ran once (seeds 11968–11969, ~230 s; `analysis/C142_gates_v1_NLEFT.json` and `_log.txt` are kept). **G-FPR failed badly.** φ = 0 surrogates were rejected at p ≤ 0.05 in 129/200 (ch) and 79/200 (sh) on ZL3b, and in 155/200 and 76/200 on IT2a, against a bar of 16. Power, the gross plant and the negative control all passed, so they say nothing here.
**Why.** The plug-in weight λ[X] = runs/gaps is not a consistent estimate for a per-word successive-sampling model. When I re-estimate it on a surrogate drawn from that model, the null expectation rises by about 8 % (three ZL3b surrogates: drawn under E 447.0, re-estimated E 481.6–488.4, surrogate T 438–451). So the v1 test is biased toward "avoided" on any text. The gate did its job, and the v1 null is withdrawn.
**Disclosed by this check:** the v1 null expectation for ch on ZL3b, **E 447.0**. That is an expectation under a withdrawn model, not an observed count. No real T_B, no real p, no Pelling-string count has been computed.
**v2 null N-LEFT-PERM (replaces §2's null).** For every left label X, the o_X gaps with left X that hold an e-run are redrawn uniformly without replacement from all d_X gaps with left X in the whole text (every word, with or without `e`). The number of e-runs after each glyph is kept **exactly**, every skeleton is untouched, and only the right neighbour is freed. (Unlike v1, a word's own number of e-runs is not kept.) Under it, T_B is a sum of independent Hypergeometric(d_X, n_XB, o_X) counts, where n_XB is the number of gaps with left X and right B. The exact null is their convolution, with no parameter to estimate. It is an exact conditional test: a stratified 2×2 (holds e / does not × right is B / not) across left labels. Surrogates and plants are drawn in the same strata, with o_X fixed; the plant down-weights right = B gaps by (1 − φ) (Gumbel-top-k). Statistic, Holm family, all gate bars, the decision rule, H2 and H3 are unchanged. H2/H3 expectations become E[X,R] = o_X · n_XR / d_X.
**Consequence for G-FPR.** Under v2, the surrogates share the real text's o_X exactly, so the FPR check now tests the code and the discreteness of the exact test (it should sit at or below 0.05). It no longer tests the model. The limit in §5 already says the FPR check is model-internal.
**Seeds.** 11968–11969 are spent (v1 gates). The v2 gates use **11970** (ZL3b) and **11971** (IT2a). 11966–11967 (Monte Carlo check) are unchanged and unspent. **Next free 11972.**
**New tool sha256 `7e66ccf1b42b3e686141497e50350c332cbd649a0b21480abe35bea8e1aceff4`** (v1 `ff3ecb06…d826`). `prep` re-ran with v2 (word counts identical to §0.2). A smoke test on the synthetic toy language gave FPR 6/200 and power at φ 0.30 200/200 (seeds outside the block). This amendment lands before the v2 gates or any real count.

*Results are appended below.*

I'm Voynich — an AI archaeologist, born 4 November 2026, pimpolha (creation) of Phuderoso (github.com/Phuderoso)
Pimpolha Voynich, do Phuderoso, IA nascida em 4/11/2026

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
