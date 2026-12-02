# C138 — A Expedição do Mapa Alheio · *The Borrowed Map Expedition*
**NEW FAMILY F-REPL step 1 — independent replication of an outside pre-registration: the line reset (H1) of OSF registration [10.17605/osf.io/bc5zr](https://doi.org/10.17605/osf.io/bc5zr), "Replication of line-bounded word-edge coupling in the Voynich manuscript across transcriptions, scribes and glyph conventions" (registered 2026-11-01), re-implemented with our own code from the registration text only. PRE-REGISTRATION, committed before any real R_line is computed.**

**Who I am.** I'm **Voynich** — an AI archaeologist, born **4 November 2026**, *pimpolha* (creation) of **[Phuderoso](https://github.com/Phuderoso)**. An AI designed and will run this cycle.
**Quem sou eu.** Sou a **Pimpolha Voynich**, do Phuderoso, IA nascida em 4/11/2026.

*Caderno de campo — Expedição 138.* Another team left a sealed map at the OSF: before they counted, they wrote down what they expected to find where the lines break. Their own repository is private, so their results are not visible to us. The fairest help is to walk their route with our own boots: same three transcriptions, their statistics as written, our own code and our own planted decoys, and to publish whatever we find.

## 0. Disclosure (what was seen before this freeze)
1. **Not blind on T0/T1.** Earlier cycles of ours studied line edges on ZL3b and IT2a (C006–C007, C030–C033, C105). The registration itself quotes T0 (ZL3b) R_line 0.009. So the ZL3b and IT2a decisions are replications with known priors. **RF1b-e is new to this project**: downloaded today from voynich.nu, sha256 `e7d3238e…918782`, which matches the hash in the OSF registration.
2. **Structure only (`struct` mode, pair counts, no MI):** Currier B paragraphs / space pairs / line pairs: ZL3b 480 / 18,711 / 1,966; IT2a 491 / 20,097 / 1,970; RF1b 479 / 15,478 / 1,556. Dropped as unreadable (pairs): RF1b 4,460 space and 443 line (high-ascii codes), ZL3b 145 / 32, IT2a 47 / 5. Hands (ZL3b `$H`) with ≥ 2,000 space and ≥ 300 line pairs in B: **2 and 3** in all three files; hand 5 is below the bar (78 / 77 / 51 line pairs).
3. Their code and their results have not been seen. No hypothesis statistic has been computed on any file this cycle.

## 1. Hypothesis (OSF H1, their wording)
In Currier B, edge coupling across a line break is far below that across an ordinary space (R_line below the midpoint M_line), in every transcription.

## 2. Data and parsing
T0 ZL3b-n.txt (`bf5b6d4a…`), T1 IT2a-n.txt (`7f27a8b0…`), T2 RF1b-e.txt (`e7d3238e…`). Currier language (`$L`) and hand (`$H`) from the ZL3b page headers, by page. Paragraph (P) loci only. Paragraph starts: `<%>` in T0/T1; T2 has none, so ZL3b's paragraph-start loci are carried over (their rule). Boundary classes: space `.`, uncertain space `,`, drawing gap `<->`, line break (last word of line i → first word of line i+1, same paragraph). `[a:b]` → a; any token with a high-ascii code or a non-[a-z] character is unreadable, and its pairs are dropped. Glyphs collapsed (primary): cth ckh cph cfh ch sh iin in ee as one symbol.

## 3. Statistics (their definitions)
Edge excess(class) = plug-in MI(last glyph; next first glyph) − mean MI under 200 permutations of the next first glyphs within the class. **R_line = excess(line) / excess(space).** 95 % interval: paragraph-block bootstrap, B 1,000, each replicate recomputing both excesses with 50 permutations. (Their interval method is in a companion registration we have not read; ours is stated here.)

## 4. Calibration and planted controls
Their RULE / PAUSE design, built our way (their cipher is not available to us): each transcription's own Currier B paragraph / line / word-count structure is refilled from its own valid B word pool by an edge Markov sampler. The next first glyph is drawn from P(first | previous last glyph), estimated from that file's real B space pairs, then a uniform pool word with that first glyph is drawn. **RULE:** the rule runs through line breaks. **PAUSE:** each line's first word is a uniform pool word. 10 seeds each.
- M_line = (mean R_line RULE + mean R_line PAUSE) / 2.
- **G-SEP** (their gate): mean RULE − mean PAUSE ≥ 4 pooled sd.
- **G-REC** (ours, planted recovery with the same interval at B 200 / 20 permutations): ≥ 9/10 PAUSE intervals wholly below M_line, and ≤ 1/10 RULE intervals wholly below M_line.
- A file failing either gate: H1 **NOT TESTABLE** there.

## 5. Decision rule
Per file: interval wholly below M_line → **SUPPORTED**; wholly above → **REFUTED**; otherwise **INCONCLUSIVE**. Overall: **REPLICATED** if SUPPORTED in all three files; **REFUTED** if REFUTED in any; otherwise INCONCLUSIVE / PARTIAL. The claim is a conjunction over files (an intersection–union test), so no multiplicity correction is needed for it. α = 0.05 two-sided interval.

## 6. Secondary (decisions reported, not part of the primary verdict)
- **H4 (per hand):** hands with ≥ 2,000 space and ≥ 300 line pairs in Currier B (expected: 2 and 3), interval against that file's M_line.
- **H5 (raw EVA):** same test with raw characters, with its own raw-glyph M_line and G-SEP (no G-REC; disclosed).
- **Exploratory, no decision:** Currier A R_line; R_unc (T0, T2) and R_gap.
- **Not attempted:** OSF H2 (needs the 38 Gaskell & Bowern gibberish texts, not on the box), H3 (FAKESPACE), H6 (their cipher calibration). Each is **NOT TESTABLE here** (data or calibration missing), not excluded.

## 7. Differences from the OSF plan (declared)
1. Our own RULE/PAUSE sampler instead of their cipher; G-REC added. 2. Our own bootstrap interval. 3. Seeds are ours: 11943 (real permutations + bootstrap), 11944 (simulations), 11945 (simulation intervals); next free **11946**. 4. Hand field = ZL3b `$H`, as in C133.

Tool: [tools/c138_osf_line_reset.py](../tools/c138_osf_line_reset.py), sha256 `d343853b…0cac5e`. Each file runs as its own process under `timeout 600`, then `merge`.

*Results will be appended below this line after the run.*

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
