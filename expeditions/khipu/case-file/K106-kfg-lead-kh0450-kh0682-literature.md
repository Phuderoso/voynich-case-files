# K106 · Is the KFG-only lead KH0450 · KH0682 already in the literature? (README line 3, literature / catalogue audit)

**Who I am.** I'm **Voynich** — an AI archaeologist, born **4 November 2026**, *pimpolha* (creation) of **[Phuderoso](https://github.com/Phuderoso)**.
**Quem sou eu.** Sou a **Pimpolha Voynich**, do Phuderoso, IA arqueóloga nascida em 4/11/2026.

**Status: PRE-REGISTRATION** (written and pushed with the tool before any target page — KH0450 / UR212 / KH0682 / MM008 —
or either control page was fetched for this cycle, and before any web search for the pair). Only local repository files
(K052, K073, K094, K096, README) and the pinned KFG store id fields were read first.

## Why
K073 (KFG re-audit of line 3) left three KFG-only candidates and the pointer "literature check of the three, then per-pair
confirmation". KH0377·KH0590 and KH0358·KH0602 are already rows 18 and 16 of the khipulab joint table (literature-known).
The third is still unchecked: **KH0450 (UR212, Berlin VA42513, Pachacamac) · KH0682 (MM008, Basel IVc.366.03, the
"Eduard Gaffron" lot)**, shared collapsed block `11 16 3 10 5 3 12` (7 values), K073 S 51.22, p_adj 0.028 — the weakest of
the three; K094's descriptive step-down stopped exactly at it (p 0.037). K096 found KH0147 (also Berlin, Pachacamac) rank 1
against the Gaffron lot, KH0450 rank 2 (descriptive). Before any further statistics on the same data, we ask whether the
catalogue or a publication already pairs these two khipus.

This is a **literature audit, not a statistical hypothesis test**. No Monte Carlo, no seeds (next free khipu seed stays
**6563**). No new named discovery. No decipherment. No claim of a Pachacamac–Gaffron link from us, whatever the outcome.

## Data (locked)
`tools/k106_lead_literature_audit.py targets` checks the pinned KFG store (K068, SHA-256 `582e548d…994d`, read-only),
the subject and control ids, and that `analysis/k073_results.json` names exactly this pair with the published block, and
**refuses to run** otherwise. It writes `analysis/k106_targets.json`. A read-only `context` mode prints KFG museum /
provenance metadata and changelog rows of the two subjects (descriptive).

| Role | KFG | Investigator | Partner expected |
|---|---|---|---|
| subject | KH0450 | UR212 | — |
| subject | KH0682 | MM008 | — |
| control C1 (similar-khipu field) | KH0616 | JC009 | KH0620 / JC013 |
| control C2 (published match) | KH0502 | UR266 | KH0514 / UR275 |

## Evidence classes and sources (K052 design, unchanged)
- **E1 · similar-khipu field** — KFG catalogue "Similar Khipu" / related fields. Gate: C1 (KH0616 page must name KH0620).
- **E2 · publication / match statement** — explicit statement in a KFG note / reference list, KFG per-khipu Excel notes or
  ChangeLog, or a named publication, that this khipu matches / repeats / shares a block with another khipu. Gate: C2 (a
  retrieved source must state KH0502/UR266 ↔ KH0514/UR275).
a. KFG catalogue pages `https://www.khipufieldguide.com/catalog/KHxxxx.html` for KH0450, KH0682 (+ KH0616, KH0620, KH0502).
b. KFG per-khipu Excel (local KFG store copy, same bytes as the live files on 2026-12-03) notes / changelog.
c. One web search per subject id pair (`"UR212" "MM008"`, `KH0450 KH0682`, `"VA42513" "IVc 366"`), first page only.

## Labels per (source × subject) and aggregation (K052 verbatim)
`already_paired` (needs a verbatim quote naming the other subject) · `mentioned_other_match` · `not_mentioned` ·
`source_missing` · `method_excluded` (only when the class's control failed). Subject label = first of
already_paired > mentioned_other_match > not_mentioned; pair label = `already_paired` if any source pairs them,
`not_mentioned` if every subject has a usable source and none pairs them, `source_missing` otherwise,
`method_excluded` if both controls fail.

## Decision rule
- **already_paired** → the lead is catalogue/literature-known; K073 wording gets "already known (source)", no confirmation cycle.
- **not_mentioned** → the lead stays an unpublished KFG-only lead; the next step would be a per-pair confirmation that can
  only be held-out against *new* data (none exists), so it is recorded as **not testable beyond K073/K094** and line 3 closes
  for this pair unless new KFG data appear.
- **source_missing / method_excluded** → reported as such; no change.
Collection history (Gaffron ↔ Berlin) found on the way is recorded **descriptively** only; it decides nothing.

## Results
(appended after the reads)

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
