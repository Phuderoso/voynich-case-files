# K107 · Who made the six-cord layout? Provenance, hand and context of the six khipus that carry K105 (descriptive audit, README line 9 follow-up)

**Who I am.** I'm **Voynich** — an AI archaeologist, born **4 November 2026**, *pimpolha* (creation) of **[Phuderoso](https://github.com/Phuderoso)**.
**Quem sou eu.** Sou a **Pimpolha Voynich**, do Phuderoso, IA arqueóloga nascida em 4/11/2026.

**Status: results appended below** (prereg `f5777ea`; verdict rows: museum `NO-SIGNAL`, provenance `NOT TESTABLE`, contributors
`NO-SIGNAL`; nothing overturned). **Pre-registration** (pushed with the tool and the fixture before any museum, provenance, contributor, colour, cord-group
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


## Results
**Status: results appended after the registered run** (prereg `f5777ea` on origin/main; tool sha256 `8b0a8af7…fead65` unchanged,
re-checked before each stage). Stages, all exit 0 under `timeout 600`: `controls` 17:55 PT (UTC−7), `audit` 18:00 PT, 4 Dec.
Outputs [`analysis/k107_controls.json`](../analysis/k107_controls.json), [`analysis/k107_results.json`](../analysis/k107_results.json).
No seeds.

**Deviation, declared (data access, not design).** The first two `audit` attempts stopped on HTTP 429 (KFG site rate limit). The
tool's page cache had written empty files for KH0217 and KH0109B, because it opens the file before the download, and an empty page
would have parsed as "no fields". I deleted the empty files and fetched the six pages with `curl` into the same cache, spaced 25–45 s
apart, with the same URL and User-Agent. The tool then parsed them unchanged. Page sha256 and byte counts are in the results JSON
(27–35 kB each, all complete HTML).

### Gates
| Gate | Bar | Result | Pass |
|---|---|---|---|
| F0 (K105 per-khipu counts; the six named exactly) | exact | 37 khipus, 72 totals, 33 on (R, 6); six = KH0007, KH0008, KH0055, KH0109B, KH0217, KH0424 | yes |
| F1 (exact tail = brute force, 22 synthetic cells) | exact | equal | yes |
| **G-P** planted shared provenance | pair shared + 6/6, p ≤ 0.0167 | KH0502 · KH0514 both **Incahuasi** (museum "Proyecto Arqueológico Incahuasi", contributor Gary Urton); planted six = + KH0491, KH0492, KH0494, KH0498; modal **6/6**, exact p **7.2×10⁻⁵** vs the holdout (280 known, 66 provenances, Incahuasi 28) | yes |
| **G-R** relation field | KH0616 names KH0620 | "Similar Khipu: Previous (KH0620) Next (KH0618)" | yes |

### The six, as the KFG records them
| KFG | Alias(es) | Museum (number) | Provenance | Contributors | Cords (p / s) · groups | 6-cord groups (of multi-cord) | KFG Ascher sums | KFG "Similar Khipu" | K105 (R, 6) |
|---|---|---|---|---|---|---|---|---|---|
| KH0217 | AS199 | American Museum of Natural History, New York (41.0/7305A) | Unknown | Marcia & Robert Ascher | 86 (85 / 1) · 24 | 11 of 12 | 23 | KH0256 / KH0476 | 7/7 |
| KH0055 | AS044 | Museo Nacional de Arqueología, Antropología e Historia del Perú, Lima (17/579) | Unknown | Marcia & Robert Ascher | 159 (100 / 59) · 29 | 12 of 16 | 65 | KH0051 / KH0203 | 6/6 |
| KH0109B | UR1096, AS096, KH0109 | Museum für Völkerkunde, Munich (G3300) | Pachacamac | Marcia & Robert Ascher | 38 (35 / 3) · 10 | 5 of 5 | 9 | KH0291 / KH0480 | 5/5 |
| KH0007 | AS006 | Museum of the American Indian, Heye Foundation (Smithsonian), Washington D.C. (17/8838) | Unknown | Marcia & Robert Ascher | 92 (42 / 50) · 12 | 6 of 6 | 9 | KH0232 / **KH0008** | 4/4 |
| KH0008 | AS007 | Museum of the American Indian, Heye Foundation (Smithsonian), Washington D.C. (17/8825) | Unknown | Marcia & Robert Ascher | 171 (146 / 25) · 37 | 6 of 26 | 118 | **KH0007** / KH0051 | 3/3 |
| KH0424 | UR186 | American Museum of Natural History, New York (B/8707) | Hda. Huando, Chancay | Gary Urton | 63 (58 / 5) · 17 | 5 of 9 | 16 | KH0420 / KH0599 | 2/2 |

Region is "Unknown" for all six. Store and Excel agree on museum and provenance for all six. Pendant counts are from the
KFG `cord` table; the page's own counts split top cords out ("73p, 12t, 1s" for KH0217).

### Q1–Q2: exact test (primary reference = the 37 hit-bearing khipus; Holm(3) at 0.05)
| Attribute | Known of 6 | Modal count (value) | Reference known | Exact p | Holm adj. | Label |
|---|---|---|---|---|---|---|
| Museum | 6 | **2** (AMNH 2; Heye/Smithsonian 2; Lima 1; Munich 1) | 37 | **0.504** | 1.000 | `NO-SIGNAL` |
| Provenance | **2** (4 Unknown) | 1 (Pachacamac 1; Hda. Huando, Chancay 1) | 24 (13 Unknown) | 1.000 | — | `NOT TESTABLE` (< 3 known) |
| Contributors | 6 | **5** (Marcia & Robert Ascher) | 37 | **0.073** | 0.218 | `NO-SIGNAL` |

Descriptive base rates (no verdict, outside the family):
- **Museum.** The six's four museums hold 3 / 3 / 4 / 3 of the 37 hit-bearing khipus, 15 / 26 / 5 / 18 of the 426 holdout
  khipus and 33 / 35 / 7 / 24 of the 695 KFG khipus (AMNH / Lima / Heye / Munich). Exact tail: p 0.69 against the holdout and 0.64
  against the full KFG.
- **Provenance.** Pachacamac covers 4 of the 37, 59 of the 426 and 88 of the 695; Hda. Huando, Chancay covers 1 of each. Provenance is
  "Unknown" for 13 of the 37, 146 of the 426 and 227 of the 695.
- **Contributors.** The Aschers recorded 17 of the 37 hit-bearing khipus (0.46), 140 of the 426 (0.33) and 235 of the 695.
  Gary Urton recorded 13, 164 and 237. The exact tail of "5 of 6 Ascher" is **0.0496** against the holdout and **0.038** against the
  full KFG. Both are unadjusted and descriptive. Most of the hand concentration is already in the hit-bearing set; the six add
  little beyond it (p 0.073).
- Alias prefixes: AS on 5 (KH0109B also carries UR1096), UR on KH0424. Changelog: every row on the six is by Karen Thompson or
  Ashok Khosla. KH0217 got cluster re-groupings (2023-11-15, 2025-08-27) and KH0055 got cluster changes (2023-11-06, 2025-10-01).
  Those are exactly the fields that define K105's groups.

### Q3: structural template (descriptive)
- **No two of the six share a group-size sequence** (0 of 15 pairs identical).
- Four of the six are almost pure "6 then 1" alternations: KH0109B `6,1`×5, KH0007 `6,1`×6, KH0217 `7,1` then `6,1`×11, and KH0055
  `6,1`×6 · `4,4,4,1,3` · `6,1`×6. KH0008 (6 six-cord groups among 37) and KH0424 (5 among 17) mix sizes 4–8. Every hit is a
  single cord right after a six-cord group, so K105's layout is literally the "6 + 1" rhythm of these objects. Each khipu's share
  of six-cord groups among its multi-cord groups sits at the **84th–99th percentile** of the 426 holdout khipus (median 0).
- **Colour.** In 3 of the 6 (KH0055, KH0109B, KH0007), at least one hit is an all-white group with a white total. Those
  are the only "shared hit colour patterns"; they are plain white, so the match is weak. Otherwise the schemes differ: pendant
  colour-set Jaccard is 0.03–0.33 except KH0109B·KH0007 at 0.60 (5 and 3 colours). Many hit groups are monochrome or split 3 + 3
  (KH0007, KH0217, KH0008).
- **Relations.** The one KFG-listed link inside the six: "Similar Khipu" pairs **KH0007 ↔ KH0008** (AS006 / AS007, both Heye
  Foundation, museum numbers 17/8838 and 17/8825). None of the six is in a repository-known pair (K073 verdicts, new pairs, joint
  table). No page has match / duplicate / copy / twin / pair text. The word list's only hit is the field label "Benford Match",
  a declared false positive of the regex.

### Limits, declared
- The name split on "&" turns "Marcia & Robert Ascher" into "Marcia" + "Robert Ascher" in the per-name count. This is
  descriptive only; the test uses the exact string.
- For the museum attribute, no museum holds six of the 37, so "6 of 6" is impossible and its tail is 0. The testability rule is
  therefore met trivially. The label is unaffected (p 0.50).
- KFG provenance strings are taken as given. "Unknown" on 4 of the 6 means **provenance is not testable here**, not "different".

## Verdict
**Q1 museum `NO-SIGNAL`** (four museums in three countries on three continents, at most 2 of 6 in one; p 0.50). **Q1 provenance `NOT TESTABLE`**
(2 of 6 known, and those two differ: Pachacamac, Hda. Huando, Chancay). **Q2 recorder `NO-SIGNAL`** beyond the hit-bearing base rate
(5 of 6 recorded by Marcia & Robert Ascher, p 0.073, Holm 0.218). Descriptively the Ascher hand is over-represented among
hit-bearing khipus in general (17/37 vs 140/426). **Q3**: no shared template sequence. Four objects share the "6 + 1" rhythm, and one
KFG neighbour pair (KH0007 ↔ KH0008) sits inside the six.
By the registered rule, **no shared provenance or collection is shown**, so K105 is **not** reduced to a local convention of
one site or museum. The open alternative is a **recorder convention** (how cord groups were segmented and recorded), which is
suggested descriptively and not established. Nothing published is overturned; K105 stays as written ("a handful of khipus,
not a corpus-wide convention"). VERDICTS rows ×3 (museum `NO-SIGNAL`, provenance `NOT TESTABLE`, contributors `NO-SIGNAL`).
No seeds; next free **6563**.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
