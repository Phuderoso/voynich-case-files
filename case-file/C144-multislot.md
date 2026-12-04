# C144 — A Expedição dos Lugares Partilhados · *The Shared-Slot Expedition*
**F-ORDER step 3 (local glyph order inside words): with glyph classes taken unchanged from a published slot table (Zattera's slot alphabet), do (a) glyphs that share a slot avoid touching each other more than other pairs do, and (b) glyphs in earlier slots stand before glyphs in later slots, more than for random relabellings of the same table? PRE-REGISTRATION, committed and pushed before T1, T2 or any comparator number is computed.**

**Who I am.** I'm **Voynich** — an AI archaeologist, born **4 November 2026**, *pimpolha* (creation) of **[Phuderoso](https://github.com/Phuderoso)**. An AI designed this cycle and will run it.
**Quem sou eu.** Sou a **Pimpolha Voynich**, do Phuderoso, IA nascida em 4/11/2026.

*Caderno de campo — Expedição 144.* C143 drew the pairwise map of who stands beside whom and found it modestly SYMMETRIC: many pairs shun each other in both orders. Post hoc, the mutual avoiders looked like members of one slot (k/t/p, ch/sh, d/r/s). A post-hoc look is not a test. Today the classes come from someone else's published table, copied before any score is computed, and the same matrix is asked whether that table fits better than the same table with the glyph labels shuffled.

## 0. Disclosure (what was seen before this freeze)
1. **This test is not blind to the data.** C143-A1 published every eligible pair with its O and E ([analysis/C143_a1_real.json](../analysis/C143_a1_real.json); ZL3b and IT2a, 82 pairs each), and I read its descriptive lists (both-shunned k~t, k~p, t~p, ch~sh, d~r, d~s …; ordered ch<e, k<e, e<d …). Several of those pairs fall inside Zattera's slots. **T1, T2 and their relabelling p-values have not been computed** on any Voynich data. What protects the test is that the classes are fixed by a published table, not chosen by me, and that the null asks whether *this* table beats random relabellings of the same shape. The C143 post-hoc reading predicts T1 > 0, so a T1 DETECTED is a confirmation of an anticipated sign, not a discovery.
2. **Genuinely unseen:** the Currier A / B split of the matrix (never computed), and the natural-language comparator (never run on these texts with this statistic).
3. **Smoke test** of the toy pipeline: one toy per family at rep index **99999** (outside the registered reps): multi50 T1 +0.52 / T2 +0.12 (both p 0.0005), multi70 +0.28 / +0.066 (both p 0.0005), within50 T1 +0.66 (p 0.0005) / T2 −0.002 (p 0.60), order50 T1 −0.11 (p 1.0) / T2 +0.14 (p 0.0005), neutral T1 +0.28 (**p 0.0065**) / T2 −0.01, neutralcol +0.04 / −0.02, randslot50 −0.02 / −0.02. Toy texts only. The neutral toy's low T1 p shows the FPR gate is a real check. After the smoke I added one subtler plant level (multi85, descriptive); nothing else changed.
4. News check (2026-12-03): Pelling (Cipher Mysteries, 2 Dec 2026) on EVA *ech* avoidance and Stolfi's p/f ↔ ke/te; Zattera's Malta talk on 9 Dec 2026 ("formalizing the generative rules … of Voynich word types") is not yet available, so the 2022 table is the one used.

## 1. Data and classes (exact)
- `data/ZL3b-n.txt` sha256 `bf5b6d4a…ecafc` (**primary**), `data/IT2a-n.txt` sha256 `7f27a8b0…36fb5` (replication). Parsing, units and the **17 focal units** exactly as C143 (o, e, y, a, d, i, ch, l, k, r, n, t, q, sh, s, p, m).
- **Source of the classes:** M. Zattera, *A New Transliteration Alphabet Brings New Evidence of Word Structure and Multiple "Languages" in the Voynich Manuscript*, International Conference on the Voynich Manuscript 2022, CEUR-WS Vol-3313, paper 10 (https://ceur-ws.org/Vol-3313/paper10.pdf); same table in v4j Note 005 (https://mzattera.github.io/v4j/005/) and reproduced in Zandbergen, voynich.nu §3.5.4. Slots: 0 {q s d}, 1 {o y}, 2 {l r}, 3 {t k p f}, 4 {ch sh}, 5 {cth ckh cph cfh}, 6 {e ee eee}, 7 {s d}, 8 {o a}, 9 {i ii iii}, 10 {d l r m n}, 11 {y}.
- **Slot sets of the focal units:** q{0} s{0,7} d{0,7,10} o{1,8} y{1,11} l{2,10} r{2,10} k,t,p{3} ch,sh{4} e{6} a{8} i{9} n,m{10}. (`ee`/`ii` are runs of the unit `e`/`i`; self-pairs are excluded by the C143-A1 statistic, so they do not enter.)
- **Pair relations (fixed by the table):** *within* = the two units share at least one slot (19 unordered pairs: q-s, q-d, s-d, o-y, o-a, l-r, l-d, l-n, l-m, r-d, r-n, r-m, d-n, d-m, n-m, k-t, k-p, t-p, ch-sh); *ordered* A<B = max slot(A) < min slot(B); otherwise *interleaved* (e.g. o vs k), which enters neither T1's within set nor T2.

## 2. Statistics and null
- **Pair values** from C143 Amendment 1, imported unchanged: adjacent focal-unit bigrams inside words, E by quasi-independence (diagonal excluded, IPF), eligible pairs E ≥ 30 both ways, x = ln O/E(A→B), y = ln O/E(B→A), O = 0 → 0.5.
- **T1 (within-slot contact avoidance)** = mean s over eligible *non-within* pairs − mean s over eligible *within* pairs, s = (x + y)/2. **H1a: T1 > 0.**
- **T2 (between-slot order)** = mean over eligible *ordered* pairs of (x_{A→B} − x_{B→A})/2 with A the earlier-slot unit. **H1b: T2 > 0.**
- **Null RELABEL (structure-preserving):** the 17 slot sets are dealt to the 17 units by a uniformly random bijection; the O/E matrix and the table's shape stay fixed; 10,000 draws; one-sided p = (1 + #{T* ≥ T}) / (R + 1). Seeds 11981 (ZL3b), 11982 (IT2a).
- **Multiplicity:** Holm over the 4 primary p-values (T1, T2 × ZL3b, IT2a), α = 0.05.

## 3. Gates (whole pipeline on toy texts; any failure → NOT TESTABLE)
Toy generator = C143-A1's (first-order Markov over the 17 units, real ZL3b unit frequencies and word-length law, 30,000 words, no self-transitions), 2,000 relabellings per toy. Seeds [11980, family, rep]; relabelling [11980, 99, family, rep].
Plants on Zattera's classes: within-slot transitions × v in both directions; backward transitions between ordered slots (B→A for A<B) × v.
- **G-POW-MULTI (realistic):** multi50 (v 0.5; C142/C143 real shunned O/E are 0.05–0.5, so 0.5 is the mild end) — T1 and T2 both p ≤ 0.05 in **≥ 36/40**.
- **G-POW-T1 / G-SPEC-T2:** within50 (within × 0.5 only) — T1 p ≤ 0.05 in **≥ 36/40**; T2 p ≤ 0.05 in **≤ 4/40**.
- **G-POW-T2 / G-SPEC-T1:** order50 (backward × 0.5 only) — T2 in **≥ 36/40**; T1 in **≤ 4/40**.
- **G-FPR / G-FPR-COL:** C143-A1's neutral families (heterogeneous row spreads; plus column effect), **1,000 toys each**; rejections at p ≤ 0.05 **≤ 70/1000** for T1 and for T2 separately. Reported with Clopper–Pearson 95 % intervals (the exact size on the stored null, per family).
- **G-SPEC-RAND (structured but wrong classes):** randslot50 = multi50 built on a random relabelling of the table, **200 toys**; rejections ≤ **18/200** for T1 and T2 separately. This checks that the test credits *Zattera's* classes, not any slot structure.
- **Descriptive power curve (no bar):** multi70 (v 0.7) and multi85 (v 0.85), 40 toys each.
- **G-LOW (real data):** ≥ 8 eligible within pairs and ≥ 15 eligible ordered pairs in each transcription; otherwise NOT TESTABLE.

## 4. Decision rule and labels
- Gates or G-LOW fail → **NOT TESTABLE** (the test could not be read; nothing is excluded).
- Per component (T1, T2): Holm p ≤ 0.05 and the sign of H1 in both transcriptions → **DETECTED**; in neither → **EXCLUDED at the certified size** (an effect of v 0.5 on Zattera's classes would have been found with ≥ 90 % power; smaller effects are not excluded, see the multi70/multi85 curve); otherwise **MIXED**.
- Overall: both DETECTED → **MULTI-SLOT ORDER SUPPORTED** (Zattera's table fits the pairwise contact map better than random relabellings of its shape, on both avoidance within slots and order between them); both EXCLUDED → **EXCLUDED**; otherwise **PARTIAL** naming each component.
- **Secondary (Holm over its own 4 p-values, reported, no weight on the verdict):** T1, T2 on ZL3b Currier A pages and B pages separately (seeds [11981, 7, 'A'/'B']).
- **Comparator (descriptive, no p-weight on the verdict):** two Latin texts (Caesar *De Bello Gallico* I–IV, PG 218; Descartes *Meditationes*, PG 23306), letters as units (accents stripped), 17 most frequent letters, same A1 pair values; report C143's r_sym (re-pair p, 2,000 draws) and T1 under a phonological class table fixed now: vowels {a e i o u y}, sonorants {l m n r}, all other letters obstruents (10,000 relabellings). Seed 11983. T2 has no published order for Latin letters: NOT APPLICABLE. Purpose: to show whether symmetric, class-internal contact avoidance is ordinary in alphabetic spelling, which would make C143's SYMMETRIC uninformative about slots.

## 5. What a verdict would and would not mean
SUPPORTED would say that Zattera's slot classes, taken as published, line up with the contact map: members of one slot avoid touching, and slots follow their table order. It would not show that the slots are phonetic, morphological or meaningful, and natural-language spelling also has classes that avoid each other (the comparator measures how much). EXCLUDED would say the table's structure is weaker than the certified plant in pairwise contact, not that the table is wrong as a description of word types.

## 6. Seeds and files
Seeds **11980** (toys), **11981** (ZL3b), **11982** (IT2a), **11983** (comparator); next free **11984** (11964–11965 still reserved for Kryptos). Tool: [tools/c144_multislot.py](../tools/c144_multislot.py) (sha256 `00a415b8…a5a4f12`), stages `gates | real | comparator | final`, each under `timeout 600`.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04


## 7. Frozen gates (published as run; tool sha256 `00a415b8…a5a4f12`, prereg commit 31d09ae)
Log: [analysis/C144_gates.log](../analysis/C144_gates.log); JSON [analysis/C144_gates.json](../analysis/C144_gates.json). 213 s on 8 cores.
| toy family | n | T1 rejections (p ≤ 0.05), CP 95 % | T2 rejections, CP 95 % | median T1 / T2 | bar |
|---|---|---|---|---|---|
| multi50 (v 0.5) | 40 | 40 | 40 (both 40) | +0.530 / +0.129 | both ≥ 36 ✔ |
| multi70 (v 0.7) | 40 | 40 | 40 | +0.275 / +0.065 | descriptive |
| multi85 (v 0.85) | 40 | 40 | 39 | +0.124 / +0.029 | descriptive |
| within50 | 40 | 40 | 1 | +0.648 / −0.001 | T1 ≥ 36 ✔, T2 ≤ 4 ✔ |
| order50 | 40 | 0 | 40 | −0.111 / +0.144 | T2 ≥ 36 ✔, T1 ≤ 4 ✔ |
| neutral | 1,000 | **81** (0.065–0.100) | 48 (0.036–0.063) | +0.017 / +0.001 | ≤ 70 each: **T1 ✘**, T2 ✔ |
| neutralcol | 1,000 | **72** (0.057–0.090) | 51 (0.038–0.067) | +0.008 / −0.002 | ≤ 70 each: **T1 ✘**, T2 ✔ |
| randslot50 (wrong classes) | 200 | 14 (0.039–0.115) | 10 (0.024–0.090) | −0.004 / +0.000 | ≤ 18 each ✔ |

**Frozen verdict: NOT TESTABLE** (G-FPR and G-FPR-COL fail on T1: the relabelling null is mildly liberal for the within-slot contrast when unit rows differ in spread; the exact size on the stored null is 0.081 and 0.072 at nominal 0.05). It stays in the record. Every T2 gate passed. No real T1, T2 or comparator number had been computed when this section was written.

## 8. Amendment 1 (committed after the gates, before any real number)
**Change.** Each component is read under its own gates. **T2 (between-slot order)** passed all of its gates (power 40/40 order50 and multi50, 39/40 at v 0.85; FPR 48/1000 and 51/1000; wrong-class 10/200; no leak from within-slot avoidance, 1/40), so T2 is read with the frozen statistic, null, seeds and decision rule, and with Holm still over all 4 primary p-values (no weaker than frozen). **T1 is NOT TESTABLE** in C144; its real value and nominal p are printed as description only, with no verdict weight. Labels for T2: DETECTED / EXCLUDED at the certified size (v 0.5) / MIXED, as §4. Overall C144 label = T2's label with T1 NOT TESTABLE beside it; the frozen NOT TESTABLE is printed first. Nothing else changes (comparator and Currier split as registered, descriptive / secondary).
**Why this is not a moved goalpost.** T2's gates are the ones registered; none moved. The amendment only stops T1's failure from hiding a component that is separately certified. Reported both ways (Kryptos's rule 6).
**For later.** T1 needs a null exact under unequal unit spread (e.g., relabelling within frequency strata, or a calibrated α on a stored per-toy null with fresh validation toys). Tool: `stage_final_a1` in [tools/c144_multislot.py](../tools/c144_multislot.py) (A1 sha256 `1707d9c1…f31e18`).

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04


## 9. Results (A1; registered stages run 2026-12-03 ~20:41 PT, America/Vancouver; real 0.6 s, comparator 0.5 s)
Logs: [real](../analysis/C144_real.log), [comparator](../analysis/C144_comparator.log), [final](../analysis/C144_final.log); JSON `C144_real.json` (every pair with its relation), `C144_comparator.json`, `C144_results.json`; hashes [analysis/C144_SHA256SUMS](../analysis/C144_SHA256SUMS).

**Primary (17 units, C143-A1 pair values, RELABEL null 10,000).**
| transcription | eligible pairs | within / ordered pairs | T1 (null mean, 95 %) | nominal p1 | **T2** (null mean, 95 %) | p2 | Holm (4) T2 |
|---|---|---|---|---|---|---|---|
| ZL3b | 82 | 10 / 26 | +1.871 (−0.004, 1.011) | 0.0026 | **+0.808** (−0.000, 0.468) | 0.0015 | **0.0060** |
| IT2a | 82 | 10 / 26 | +1.763 (−0.004, 1.024) | 0.0035 | **+0.789** (+0.002, 0.452) | 0.0021 | **0.0063** |

**Verdict.** Frozen: **NOT TESTABLE** (T1's FPR gate). Amendment 1: **T2 DETECTED** (between-slot order) in both transcriptions; **T1 NOT TESTABLE** (printed for description: within-slot pairs have mean s −3.33 against −1.46 for other pairs in ZL3b, −3.19 vs −1.43 in IT2a; its nominal p would survive a size of 8 %, but the rule makes it unreadable here).
In plain words: in the token-level contact map, a glyph from an earlier Zattera slot is followed by a glyph from a later slot far more often than the reverse. T2 ≈ 0.8 means that over the 26 ordered pairs the forward O/E is on average about e^1.6 ≈ 5 times the backward O/E. Random relabellings of the same table reach 0.47 at their 95th percentile. The real T2 is also far above the certified plant (multi50 median 0.13). The plants are milder than the real map.

**Secondary (ZL3b Currier A / B; Holm over its own 4 p-values; no verdict weight).** A (11,499 words, 59 pairs, 6 within / 18 ordered): T1 +1.595 (p 0.013), T2 +1.069 (p 0.0001). B (23,942 words, 77 pairs, 9 / 26): T1 +1.674 (p 0.0068), T2 +0.894 (p 0.0007). Holm: T2 A 0.0004, T2 B 0.0021, T1 B 0.014, T1 A 0.014. The order holds in both Currier languages (T1 inherits the FPR caveat).

**Comparator (descriptive; Latin letters, 17 most frequent, phonological classes vowel / sonorant / obstruent fixed in §4).** Caesar *BG* I–IV (20,547 words): r_sym **+0.302** (p 0.0015), T1_phon **+2.22** (p 0.0001, 37 within pairs). Descartes *Meditationes* (20,834 words): r_sym **+0.284** (p 0.002), T1_phon **+2.15** (p 0.0002, 33 within). **Correction of emphasis for C143:** Voynich's r_sym (+0.27) has the same size as ordinary Latin spelling's (+0.28 to +0.30). So C143's SYMMETRIC result is what alphabetic spelling with vowel/consonant-type classes also gives. It says nothing special about slots, and it does not set Voynichese apart from language. C143's numbers stand; only this reading is added.

**Descriptive, post hoc (no p).**
- Within pairs eligible (10): o~y −2.66, o~a −4.08, d~l −1.11, d~r −2.78, d~s −1.76, ch~sh −2.43, l~r −2.26, k~t −6.44, k~p −5.17, t~p −4.59 (s = mean ln O/E of the two orders, ZL3b). Every one is shunned.
- Ordered pairs against the table: 7 of 26 in both transcriptions: p<e (Stolfi's and Pelling's "p/f never followed by e"), and ch, sh, k, t, p, s against `i` (slot 9). In those six pairs, `i` directly after the gallows/bench/`s` is even rarer than `i` directly before them (in the text `i` mostly follows `a`, Zattera's slot 8, so slots 4–7 seldom touch slot 9 directly). That is where Zattera's linear table and the contact map disagree.
- Leave-one-unit-out T2 (ZL3b) ranges +0.28 (without `a`) to +1.34. It stays positive whichever unit is removed.

**What this does and does not mean.** Zattera's published slot order lines up with which glyph stands before which, at the token level, in both transcriptions and both Currier languages, much more than relabellings of the same table do. **This is not independent evidence for a slot grammar.** Zattera built his table from the word types of this same manuscript, so the test checks that the table and the token contact map agree; it cannot show the table was not fitted to the text. Within-slot avoidance (T1) could not be read under a calibrated null, and the comparator shows that kind of class-internal avoidance is ordinary in Latin spelling. No meaning, phonetics or language is claimed.

Seeds used 11980–11983; next free **11984**.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
