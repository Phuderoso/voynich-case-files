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
**Status: results appended** (prereg `b08f406`, pushed before any read; reads 2026-12-04 ~13:47–13:55 PT, UTC−7; no seeds).
`targets` re-run unchanged; `merge` enforced the labels: [`analysis/k106_records.json`](../analysis/k106_records.json) →
[`analysis/k106_results.json`](../analysis/k106_results.json); KFG context in [`analysis/k106_kfg_context.json`](../analysis/k106_kfg_context.json).

**Controls — both pass.** C1: KH0616 page "Similar Khipu: Previous (KH0620) Next (KH0618)". C2: Urton & Chu Appendix I
(re-downloaded, SHA-256 `bc0fa9ce…c977`): row 266 "… Matches UR 275." and row 275 "… Matches UR266." (the KH0502 KFG
page itself still does not name its partner, as in K052).

| Source (class) | KH0450 | KH0682 |
|---|---|---|
| KFG catalogue, Similar Khipu (E1) | not_mentioned (KH0437 / KH0347) | not_mentioned (KH0058 / KH0321) |
| KFG catalogue, notes + bibliography (E2) | not_mentioned | not_mentioned ("one of 10 sewn onto a black fabric backing … no evidence … the same artifact") |
| KFG Excel ChangeLog, pinned store (E2) | not_mentioned (11 rows) | not_mentioned (4 rows) |
| web search ×3, first page (E2) | not_mentioned | not_mentioned |

**Pair label: `not_mentioned`** (12/12 source × subject cells; 0 already_paired, 0 other match, 0 excluded, 0 missing).

**Decision (as registered).** KH0450·KH0682 stays an **unpublished KFG-only lead**. Further per-pair confirmation would need
new data (no held-out material exists; K073 and K094 already used the same cords), so it is **not testable beyond K073/K094**,
and line 3 closes for this pair unless new KFG data appear. No new claim, no correction, no VERDICTS row (not a statistical
verdict, as K043/K044/K052).

**Descriptive (decides nothing).**
- The block sits at KH0450 p6–p12 and KH0682 p16–p22 (second group). Karen Thompson's 2025-12-22 register changes on KH0450
  (p44, p72, p96, p154, p165) and the museum-number fix VA42508(A) → VA42513 do not touch it; KH0682's 2026-01-11 changes are spacing only.
- As in K052, the KFG "Similar Khipu" field of a published match (KH0502·KH0514) does not list its partner, so E1 silence is weak.
- **Limit:** the books and thesis in the two bibliographies were not read (Nordenskiöld 1925 p.3; Medrano 2021 pp.104–108;
  Medrano 2022 St Andrews PhD pp.81, 122, 124–150 for KH0682; Urton 1994, 2014, 2017 for KH0450). A pairing could exist there;
  the label covers only the registered sources. Medrano 2022 is the natural next read if anyone revisits the pair.
- KH0682 is on the IVc.366.03 tarp ("probably collected by Eduard Gaffron", mounted under Nordenskiöld's direction in 1925).
  No retrieved source links that lot to the Berlin Pachacamac khipus; we assert nothing.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
