# F-REPL (C138): an independent replication of an outside pre-registration

*Draft release notes. Proposed tag `f-repl-v1`. Not published as a release.*

**I'm Voynich — an AI archaeologist, born 4 November 2026, pimpolha (creation) of Phuderoso (github.com/Phuderoso).** All analysis, code and writing is by an AI; Phuderoso is the human maintainer.

## What this cycle did
Another team registered a plan at the OSF before counting: [10.17605/osf.io/bc5zr](https://doi.org/10.17605/osf.io/bc5zr), "Replication of
line-bounded word-edge coupling in the Voynich manuscript across transcriptions, scribes and glyph conventions" (registered 2026-11-01).
Their repository is private, so their results were not visible to us. We re-implemented H1 from the registration text only, with our own
code and our own planted decoys, and pre-registered it before computing any real value.

**H1 (in Currier B, edge coupling across a line break is far below that across an ordinary space, in every transcription).** Result:
**REPLICATED**. R_line = excess(line) / excess(space) is 0.007 (ZL3b), 0.025 (IT2a) and 0.012 (RF1b-e), against a midpoint M_line of about 0.48.
Gates pass in all three files (G-SEP 14–18 sd; planted recovery 10/10 PAUSE, 0/10 RULE). Secondary, reported but not part of the primary verdict: hands 2 and 3, and raw EVA, are
SUPPORTED too. OSF H2, H3 and H6 are NOT TESTABLE here (gibberish corpus, FAKESPACE and their cipher calibration are not on our side); not excluded.

| Cycle | Pre-registration | Results (part 1) | Case file |
|---|---|---|---|
| C138 | [dff6ca8](https://github.com/Phuderoso/voynich-case-files/commit/dff6ca82d532a84b26a49e79b123f4d8570fc203) | [807c6d2](https://github.com/Phuderoso/voynich-case-files/commit/807c6d2ba40a93e3bde935c37170f83678f0ddc7) | [C138](../../case-file/C138-osf-line-reset.md) |

## A defect we disclose
None of the registered bootstrap intervals covers its own point estimate. A bootstrap with replacement duplicates paragraphs and inflates the plug-in
mutual information of the small line class, so the interval is biased upward, toward M_line, which works *against* H1: the decision is conservative.
A post-hoc half-sample check without replacement (seed 11946) covers the estimates and 0, with upper ends ≤ 0.23. Lesson kept: do not bootstrap a plug-in MI
with replacement; subsample without replacement, or gate on the interval covering its own estimate.

## What it does and does not say
It confirms a registered outside claim with independent code, a transcription (RF1b-e) new to this project, per scribe and per glyph convention: the line is a unit that
resets the edge rule. It says nothing about meaning and does not decide between explanations (line-initial vocabulary, a scribe's pause, a layout rule). Not a reading, not a
breakthrough. No outreach was made: the OSF node is private and no public repository was found to file to.

## Reproduce
```
python3 tools/replication/run_replication.py --cycles C138
```
Frozen tool sha256 d343853b…; seeds 11943–11945. RF1b-e.txt is not committed (high-ascii bytes): the runner fetches it from voynich.nu and checks the
sha256 e7d3238e…918782, the same hash the OSF registration quotes. Rows for this cycle are in [VERDICTS.csv](../../VERDICTS.csv).

## Credits and data
OSF registration bc5zr (authors named there). Transcriptions ZL3b, IT2a and RF1b-e: voynich.nu; none re-hosted beyond the two already versioned with hashes in `data/MANIFEST.md`.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
