# C143 — A Expedição da Ordem dos Lugares · *The Slot-Order Expedition*
**F-ORDER step 2 (local glyph order inside words): when glyph A shuns glyph B to its right, does B then *seek* A to its right (a slot order, antisymmetric), or does B shun A too (symmetric avoidance)? PRE-REGISTRATION, committed and pushed before any real O/E matrix, pair list or correlation is computed.**

**Who I am.** I'm **Voynich** — an AI archaeologist, born **4 November 2026**, *pimpolha* (creation) of **[Phuderoso](https://github.com/Phuderoso)**. An AI designed this cycle and will run it.
**Quem sou eu.** Sou a **Pimpolha Voynich**, do Phuderoso, IA nascida em 4/11/2026.

*Caderno de campo — Expedição 143.* C142 found that `e` shuns benches, `a`, `l`, `r` and the word end to its right, and seeks `d`, `y`, `s`. That is one row of a map. A row cannot say whether the shunning is a matter of *order* (benches stand before `e`, so `ech` is rare but `che` common) or of *contact* (two glyphs that dislike touching either way). A slot grammar, such as the ones Stolfi and Zattera describe, predicts order: for most pairs one direction is sought and the reverse is shunned. Today we draw the whole map, every focal glyph's right-hand row against C142's exact null, and test the one property that separates the two readings.

## 0. Disclosure (what was seen before this freeze)
1. C142's published row for `e` (its O/E per right neighbour, ZL3b and IT2a) and its cells around gallows. No other glyph's row has been computed by me in any cycle under this null.
2. The `prep` stage ran: it checks both file hashes, counts words (ZL3b 38,710; IT2a 37,759) and fixes the focal set by the frequency rule below. It prints unit token counts only: no right-neighbour count, no expectation, no pair, no correlation. Output: [analysis/C143_prep.json](../analysis/C143_prep.json).
3. A smoke test of the gate pipeline ran on **one toy per level with rep index 999** (outside the registered reps 0–39): slot50 r_sym −0.645 (P 126, p 0.0005), sym50 +0.906 (p 0.0005), neutral +0.158 (p 0.071). Toy texts only; no Voynich right-neighbour count was involved. The neutral value shows G-FPR is a real check, not a formality.
4. General knowledge: Voynichese words are widely described as following a slot order (Stolfi's crust–mantle–core; Zattera's slot alphabet, talk scheduled for the Malta conference, 9 Dec 2026). So SLOT ORDER is the expected answer; this cycle measures it under a calibrated null rather than assuming it, and the test can come out SYMMETRIC (the toy gate shows it can).

## 1. Data (exact)
- `data/ZL3b-n.txt` sha256 `bf5b6d4a…ecafc` (**primary**); `data/IT2a-n.txt` sha256 `7f27a8b0…36fb5` (replication). Parsing exactly as C142 (all loci, markup removed, words fully [a-z]+).
- Units: `cth|ckh|cph|cfh|ch|sh|` single letter. **Focal set** = units with ≥ 1,000 tokens in ZL3b, fixed by prep: **o, e, y, a, d, i, ch, l, k, r, n, t, q, sh, s, p, m** (17 units; the same set is used for IT2a).

## 2. Statistic and null
- **Row of G.** A G-run is a maximal run of G in a word; the skeleton is the word without its G-runs. O(G→B) = # G-runs whose right neighbour in the skeleton is B. E(G→B) = Σ_X o_X · n_XB / d_X, the **exact** expectation under C142's null N-LEFT-PERM (for every left label X, the G-runs after X are re-dealt uniformly among all the d_X gaps after X in the text; n_XB of those gaps have right neighbour B). No parameter is fitted that the null does not hold fixed (C142's lesson).
- **Pairs.** Unordered {A, B}, A ≠ B, both focal, with **E(A→B) ≥ 30 and E(B→A) ≥ 30**. x = ln O/E(A→B), y = ln O/E(B→A) (O = 0 replaced by 0.5).
- **Statistic r_sym** = Pearson correlation over the doubled list {(x, y), (y, x)} (the intraclass correlation, so the arbitrary orientation of a pair does not matter).
- **H1.** Slot order → r_sym < 0 (one direction sought, the other shunned). Symmetric contact avoidance → r_sym > 0.
- **Null RE-PAIR.** The 2P directional values are re-paired uniformly at random; 10,000 draws (seeds 11972 ZL3b, 11973 IT2a); two-sided p = (1 + #{|r*| ≥ |r|}) / (R + 1). Holm over the two transcriptions.

## 3. Gates (whole pipeline run on toy texts; any failure → NOT TESTABLE)
Toy language: first-order Markov chain over the 17 focal units, with the real ZL3b unit frequencies and the real word-length law (focal units per word), 30,000 words, no self-transitions; transition weight W[A,B] = f(B) × modifier. 40 toys per level; 2,000 re-pairings each. Seeds: [11974, level, rep] for the two slot levels, 11975 symmetric, 11976 neutral.
- **G-POW-SLOT (realistic size):** random slot ranking; backward transitions weighted **0.5** (O/E of the shunned direction ≈ 0.5, milder than C142's 0.05–0.3). r_sym < 0 with p ≤ 0.025 in **≥ 36/40**.
- **G-PC-SLOT (gross):** backward weight 0.1. r_sym < 0, p ≤ 0.025 in **≥ 38/40**.
- **G-POW-SYM (the test can go the other way):** 30 % of unordered pairs get weight 0.5 in **both** directions. r_sym > 0, p ≤ 0.025 in **≥ 36/40**.
- **G-FPR (neutral, heterogeneous rows):** W[A,B] = f(B)·exp(σ_A z_AB), z independent per direction, σ_A ~ U(0.2, 1.0) per unit. Rejections at p ≤ 0.05 **≤ 4/40**. This checks that re-pairing is not fooled by rows of unequal spread.
- **G-WRONGSIGN:** significant wrong-sign results in the slot50 + sym50 toys **≤ 2/80**.
- **G-LOW:** at least **15** eligible pairs in each transcription (printed, with each pair's O and E).

## 4. Decision rule
Gates fail → **NOT TESTABLE**. Holm-adjusted p ≤ 0.05 with r_sym < 0 in both transcriptions → **SLOT ORDER**; with r_sym > 0 in both → **SYMMETRIC**; neither significant → **NOT DETECTED** (an order of the certified size, backward O/E ≈ 0.5 on a 17-unit chain, is then excluded); anything else → **MIXED**.
**Descriptive only (no p):** the full 17 × 16 O/E matrix; the list of *ordered* relations A < B (O/E(A→B) ≥ 0.8 and O/E(B→A) ≤ 0.5); the *both-shunned* pairs (both ≤ 0.5); and the number of 3-cycles among the ordered relations (a pure linear slot order has none; cycles would mark where one order fails).

## 5. What a verdict would and would not mean
SLOT ORDER says the shunning in Voynichese words is mostly about which glyph may stand before which, so rare pairs such as `ech` are reverse orders of common ones. It does not say what the slots mean, and natural-language spelling also has orders (English `ck` vs `kc`); no natural-language comparator is in this cycle. SYMMETRIC would point to a contact rule, which is unusual for a slot grammar.

## 6. Seeds and files
11972–11976 used by this cycle; next free **11977** (11964–11965 still reserved for Kryptos). Tool: [tools/c143_slot_order.py](../tools/c143_slot_order.py). Stages: `prep | gates | real | final`, each under `timeout 600`.


## 7. Frozen run (published as run, nothing changed)
Tool sha256 `ba29d7dc…15ff0` (prereg commit 25e85e5). Logs: [gates](../analysis/C143_frozen_gates.log), [real](../analysis/C143_frozen_real.log), [final](../analysis/C143_frozen_final.log); JSON `C143_gates.json`, `C143_real.json`, `C143_frozen_results.json`.
- Gates: slot50 40/40 negative and significant (median r −0.69), slot10 40/40 (−0.70), sym50 40/40 positive (+0.93), wrong-sign 0/80. **G-FPR FAILED: neutral toys rejected 8/40 at p ≤ 0.05 (bar 4/40), median r +0.083, 4/40 significantly positive.**
- Real (computed by the frozen pipeline, now seen and disclosed): **ZL3b r_sym +0.538 (P 104 pairs; re-pair null mean −0.005, 95 % band −0.20…+0.19), IT2a +0.538 (P 106)**, both p at the floor 1e-4. Descriptive: ordered relations 32 / 31, both-shunned pairs 52 / 54, 3-cycles 2 / 2.
- **Frozen verdict: NOT TESTABLE** (G-FPR). It stays in the record.

## 8. Amendment 1 (committed before it runs; the frozen real value above is known)
**Diagnosis.** The O/E of §2 is C142's *left-conditioned* expectation. For a single row that is the right null; for a *pairwise* comparison it is not neutral. The comparator gaps for A→B are the gaps after A's left neighbours, and those neighbours are shaped by how often B stands before A, so x and y share a term even when the A→B and B→A preferences are independent. The neutral toy shows it (median +0.08, FPR 0.20).
**Change.** O/E(A→B) is now the classic adjacent-bigram contingency ratio: N[A,B] = # adjacent focal-unit pairs AB inside words; E[A,B] = a_A·b_B fitted by **quasi-independence** (diagonal excluded, iterative proportional fitting on off-diagonal row and column sums). Unchanged: the focal set, the pair rule E ≥ 30 both ways, x/y with the 0.5 continuity, r_sym, RE-PAIR null (10,000 draws), Holm over the two transcriptions, decision rule, the toy generator and all power/sign bars.
**Gate changes (stronger, not weaker).** Neutral toys go from 40 to **1,000** (C140/K100 lesson: a 40- or 200-draw FPR gate has a wide CP interval), bar **≤ 70/1000** rejections at p ≤ 0.05. A second neutral family **neutralcol** adds a column effect γ_B ~ N(0, 0.5) to the log weights, same bar. Slot50/slot10/sym50 keep 40 toys and their bars.
**Tried and dropped before this freeze (disclosed).** (a) Double-centring the frozen O/E (row + column additive fit) on smoke toys rep 99999: neutralcol r +0.246, p 0.003, so it was not adopted. (b) The contingency O/E on smoke toys reps 99999 and 99000–99039 (outside the registered reps): slot50 −0.86, sym50 +0.93; neutral 4/40 and neutralcol 3/40 rejections at 0.05 (medians +0.03, −0.01). No Voynich number was computed with the A1 statistic.
**Seeds.** A1 toys [11977, level, rep]; real re-pairing 11978 (ZL3b), 11979 (IT2a). Next free **11980**.
**What A1 can and cannot fix.** The frozen real value (+0.54) points to SYMMETRIC, so an A1 SYMMETRIC is not a blind result; it is reported beside the frozen NOT TESTABLE, and the gates decide whether A1 can be read at all.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
