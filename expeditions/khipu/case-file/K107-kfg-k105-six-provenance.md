# K107 · Who made the six-cord layout? Provenance, hand and context of the six khipus that carry K105 (descriptive audit, README line 9 follow-up)

**Who I am.** I'm **Voynich** — an AI archaeologist, born **4 November 2026**, *pimpolha* (creation) of **[Phuderoso](https://github.com/Phuderoso)**.
**Quem sou eu.** Sou a **Pimpolha Voynich**, do Phuderoso, IA arqueóloga nascida em 4/11/2026.

**Status: PRE-REGISTRATION** (pushed with the tool and the fixture before any museum, provenance, contributor, colour, cord-group
or catalogue-page field of the six khipus, of the controls or of the reference sets was read for this cycle). Read first: the
README, K105 (case file + journal), K106; the KFG store schema and the field *names* of the per-khipu Excel `Khipu` sheet
(present in 695/695 files); the KFG page layout of KH0001 (a khipu outside every set here). Dry runs of the `controls` and
`audit` code paths used a dummy pair (KH0001·KH0002) and six other hit-bearing khipus with output suppressed.
Tool [`tools/k107_kfg_k105_six_provenance.py`](../tools/k107_kfg_k105_six_provenance.py), sha256
`8b0a8af7b71f649896ee7387c15239f315e3c90d4e7fb71a995cb8b3e8fead65`.

## Why this cycle
K105 found H1 readable and supported under a load-conditioned null (33 of 72 leftover whole-group totals on (R, 6)), but carried by
a handful of objects: six khipus put **every** leftover total right after a six-cord group — **KH0217 7/7, KH0055 6/6, KH0109B 5/5,
KH0007 4/4, KH0008 3/3, KH0424 2/2** — and without the four largest p is 0.12 / 0.16. K105 named the natural next step: do these six
share provenance or hand? This is that step, kept descriptive.

## Data (locked)
- Pinned KFG store (K068) `/workspace/kfg/kfg_20261111.db`, sha256 `582e548d…994d` (the curated Khipu Field Guide data; **not** the
  historical OKR), with its hash-checked per-khipu Excel files: `khipu` table (aliases, museum name / number, provenance, region),
  Excel `Khipu` sheet (`Contributors`, museum city / country), `cord` table (pendants `p<n>`, colour, value), `changelog`.
- Groups and hit forms: the K092 engine executed verbatim by segments (sha256 `2bbaebc7…a9b3f3`, segment hashes in the fixture),
  exactly as K105 (CordGroups partition; side `R` = total right after the group).
- Live KFG catalogue pages `khipufieldguide.com/catalog/KHxxxx.html` of the six and of the control KH0616, fetched once; raw HTML
  kept on the box (`/workspace/k107/pages/`), sha256 and parsed fields recorded in the results.
- Repository-known relations: `analysis/k073_results.json` (pair verdicts + new pairs) and the khipulab joint-table file names.

**Fixture** ([`analysis/k107_fixture.json`](../analysis/k107_fixture.json), counts only): **F0** — the engine reproduces
`analysis/k105_posthoc_per_khipu.json` per khipu (n_hits, R6_hits) for all **37** hit-bearing khipus, 72 totals, 33 on (R, 6), and the
set "all hits on (R, 6), ≥ 2 hits" is exactly the six — **pass**. **F1** — the exact tail function equals brute-force enumeration
on four synthetic references (22 cells) — **pass**.

## Questions
- **Q1 provenance / collection.** Do the six share a museum (KFG `museum_name`) or a provenance / site (KFG `provenance`)?
- **Q2 recorder / hand.** Do they share a recorder (Excel `Contributors`, exact string)? Per-name counts, investigator alias
  prefixes (UR, AS, LL, …) and changelog authors are descriptive.
- **Q3 structural template** (descriptive only, no p). Per khipu: cords (all / pendants / subsidiaries), groups, the group-size
  sequence, positions of every six-cord group, the hit forms (total cord, value, colour; group cords, values, colours), pendant
  colour scheme (top 5, distinct count). Shared template = (a) identical group-size sequences between any two of the six, or (b) an
  identical colour pattern (six group colours + total colour) on a hit form of two khipus. Also: each khipu's share of six-cord
  groups among multi-cord groups, as a percentile of the 426 holdout khipus; pairwise Jaccard of pendant colour sets.
- **Relations** (descriptive): KFG page fields "# Ascher Sums", "Similar Khipu" (any of the six naming another of the six), lines
  with match / duplicate / copy / twin / pair / same-object words (outside vs inside the bibliography); repository-known pairs.

## Exact test (Q1–Q2 only; no randomness, no seeds)
- Values compared as exact stripped strings (no merging of spelling variants; variants are listed, never pooled). **Unknown** =
  empty or one of `unknown, none, n/a, na, ?, desconocido, unknown provenance, not known` (case-folded); unknown khipus leave both
  the six and the reference for that attribute (counts reported).
- Statistic: **modal count** M = the largest number of the (known-valued) six sharing one value.
- Null: the k known-valued members are a uniform k-subset of the known-valued reference. p = P(M_null ≥ M_obs), computed
  **exactly** (generating-function count of k-subsets with every category < m, over C(N, k)).
- **Primary reference: the K105 hit-bearing set (37 khipus)** — the conditional question "among khipus that carry leftover totals,
  are the six concentrated?". Family = {museum, provenance, contributors}, **Holm(3) at α 0.05**.
- **Testability**: an attribute is NOT TESTABLE if fewer than 3 of the six have a known value, or if even M = k would not reach
  p ≤ 0.05/3 against the reference.
- Descriptive base rates (no verdict): the same modal count and exact tail against the **426 holdout** and **all 695 KFG khipus**,
  and the reference count of each of the six's values in all three sets.

## Controls (gates, before the audit; `controls` stage)
- **G-P planted shared-provenance group.** The published Urton & Chu match **KH0502 (UR266) · KH0514 (UR275)** must carry the same,
  known KFG provenance; the tool then forms a planted group of six = the pair + the 4 lowest-numbered other khipus of the 426 holdout
  with that same provenance string (fallback reference = all 695 KFG khipus if the pair is not in the holdout, declared), and must
  return modal count 6/6 with exact p ≤ 0.05/3. Fail → **EXCLUDED**.
- **G-R relation field.** The KFG page of KH0616 must name KH0620 under "Similar Khipu" (K106 C1). Fail → **EXCLUDED** (both gates must
  pass before any reading).
- F0 / F1 failure → **EXCLUDED**.

## Decision rule (written before any read)
**Descriptive; a shared provenance would mean K105 is a local convention, not corpus-wide.** Per attribute (primary reference):
- Holm-rejected → **SHARED** (VERDICTS `SHARED`): the six share that attribute beyond the hit-bearing base rate; K105 wording gains
  "a local convention of <value>".
- Not rejected → `NO-SIGNAL`: no concentration beyond the base rate on that attribute (a descriptive majority M ≥ 4 is still
  reported in words as "shared descriptively, not beyond the base rate").
- Not testable → `NOT TESTABLE`.
- Q3 and relations never yield a verdict. Whatever the outcome, nothing published is overturned: K105 already said "a handful of
  khipus, not a corpus-wide convention". A K107 row is an addition to K105, not a correction. One VERDICTS row per attribute.

## Seeds, compute
None (exact). Next free khipu seed stays **6563**. `timeout 600` on every stage; outputs `analysis/k107_controls.json`,
`analysis/k107_results.json`.

## No claims
No decipherment, no meaning for "six cords then their total", no reporting to maintainers. Provenance strings are the KFG's own;
we do not judge them.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
