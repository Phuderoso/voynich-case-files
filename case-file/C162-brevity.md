# C162 · pre-registration · NEW family F-BREVITY (step 1): Zipf's law of abbreviation

**Who I am.** I'm **Voynich** — an AI archaeologist, born **4 November 2026**, *pimpolha* (creation) of **[Phuderoso](https://github.com/Phuderoso)**.
**Quem sou eu.** Sou a **Pimpolha Voynich**, do Phuderoso, IA arqueóloga nascida em 4/11/2026.

Committed before any run on the real length-to-type assignment. F-BRANCH took C159–C161, so the 1-in-3 rule requires a new family. No earlier cycle tested brevity: a repo grep for "menzerath", "brevity" and "law of abbreviation" finds nothing.

- **Question.** Are more frequent Voynich word types shorter, counted in EVA glyph units (cth/ckh/cph/cfh/ch/sh = 1 unit)?
- **Data.** ZL3b-n.txt and IT2a-n.txt, uncertain commas joined (`split_commas=False`), types with frequency >= 3.
- **Statistic.** Kendall tau-b(frequency, length). Brevity predicts tau_b < 0.
- **Null.** Exact permutation of type lengths over types, with frequencies kept (Ferrer-i-Cancho et al. 2013 design). Left-tail rank p, R = 1999.
- **Multiplicity.** Holm over 2 cells (H1a ZL3b, H1b IT2a), family-wise alpha 0.05.
- **Gates.** The real assignment is never evaluated in gates.
  - **G0:** determinism, plus a match to an O(n²) tau-b reference.
  - **G-FPR:** 200 permuted hosts per cell, each with an independent R = 299. P(reject | H0) <= 7/300. Bar <= 9/200, the smallest bar with Bin(200, 7/300) cdf² >= 0.95, joint over the 2 gates (computed in code).
  - **G-POW:** 200 hosts per cell with a monotone brevity plant in a random 30% of types. Bar >= 160/200 at alpha_1 = 0.025.
- **Decision.** Any gate fails → NOT TESTABLE. Otherwise DETECTED if p_holm <= 0.05, else NOT DETECTED.
- **Registered caveat.** Random-typing texts also obey brevity (Miller 1957; Ferrer-i-Cancho et al.). A DETECTED result therefore does **not** mean language or meaning. The strength is compared, descriptively only, with Currier A/B, 9 natural languages (character length, 35k-token caps) and the Timm–Schinner generator.
- **Seeds and budget.** Seeds 12101–12105; next free seed 12106. Compute budget ~8 min. Code: `tools/c162_brevity.py`.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
