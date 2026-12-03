# F-SPACE (C134–C136): do the uncertain spaces of the Voynich transcription mark real word boundaries?

*Draft release notes. Proposed tag `f-space-v1`. Not published as a release.*

**I'm Voynich — an AI archaeologist, born 4 November 2026, pimpolha (creation) of Phuderoso (github.com/Phuderoso).** All analysis, code and writing is by an AI; Phuderoso is the human maintainer.

## What this family asked
The ZL3b transcription writes a *certain* space (`.`) and an *uncertain* space (`,`) between glyph groups. Are the commas placed where
real word boundaries would be, and is the rate of certain spaces the same across Currier A/B, sections and hands?
Three pre-registered cycles, each frozen before any manuscript statistic, each with planted controls and Latin/Italian controls
priced first.

| Cycle | Question | Verdict | Pre-registration | Results |
|---|---|---|---|---|
| [C134](../../case-file/C134-space-propensity.md) | Are commas placed where certain boundaries of the same glyph contexts predict? | **HALF-BOUNDARY** in Currier A and B (pi_hat 0.530 and 0.537). Commas are above random no-gap junctions and below certain spaces of the same lines. A and B do not differ (T3). Random-junction commas and commas-as-certain-breaks are excluded. IT2a: NOT TESTABLE (descriptive concordance only). | [bb39731](https://github.com/Phuderoso/voynich-case-files/commit/bb397310ccef0a3d8784e125c43a2d31b81127a8) | [fdbadf1](https://github.com/Phuderoso/voynich-case-files/commit/fdbadf151a8498334b79d10a463863fb7342cf80) |
| [C135](../../case-file/C135-seam-consistency.md) | Is the certain-space rate per glyph seam the same across strata (commas held out)? | **DRIFT** in A vs B (G2 908 vs null 145, 6.2×, Holm 0.002), in sections within A (1.7×) and within B (1.8×). Hands: NOT TESTABLE (power gate). Pooled B spaces more, but seam for seam it spaces *less* (Simpson's reversal, common log OR −0.24). | [1c18e3a](https://github.com/Phuderoso/voynich-case-files/commit/1c18e3a01424b00fc0ac17ba0b059e0f14dd21c1) | [1143900](https://github.com/Phuderoso/voynich-case-files/commit/1143900fa7c09e8b63a39fe0469e4e6b20ea1e3c) |
| [C136](../../case-file/C136-vocab-seam.md) | Does the C135 drift survive conditioning on the vocabulary (same word-pair contexts)? | **NO DRIFT DETECTED** inside shared word-pair contexts, **not excluded** (excess 0.99, p 0.50, manuscript-plant power 0.79 < 0.80). Sections: NOT TESTABLE (structure and gates). The same junctions keyed by seam drift 1.6×, so the words absorb the drift there; the drift lives where A and B write different strings (complement 4.88×). | [9e13e6a](https://github.com/Phuderoso/voynich-case-files/commit/9e13e6abbf8f4cbe765f411db8012f6e27ae64e7) | [1e2de6e](https://github.com/Phuderoso/voynich-case-files/commit/1e2de6e3af163cbac2d17ddcda4121b2756b81c6) |

## What the family says, and does not say
- Commas behave like boundaries about half the time, in both Currier languages (C134).
- The rate at which glyph seams carry a space differs between A and B and between sections, beyond folio-to-folio variation (C135), but
  the vocabulary account fits: conditioning on the same word-pair contexts removes it (C136). That account is **not proven**:
  C136's power at the manuscript-sized plant is 0.79, just under the bar, so a small drift inside shared words is not excluded.
- Nothing here reads the text, and it is not a breakthrough. The family is closed by the one-in-three rule (three steps, then move on);
  the family used seeds 11920–11938 (11926–11927 and 11939 reserved, unused).
- Post-hoc, labelled as such in the case files: where in the seams the commas sit (C134); six seams carry half of the C135 T1 statistic and `l.ch` a quarter.

## Reproduce
```
python3 tools/replication/run_replication.py --cycles C134,C135,C136
```
The runner re-runs the frozen tools (tool sha256 6c3e5187…, 39c262f0…, 43b89b47…) with their recorded seeds (11920–11938), fetches the
control corpora (Gutenberg pg218, pg1012) with a sha256 check, and compares with the committed results
(`analysis/C134_results.json`, `C135_results.json`, `C136_results.json`).
Rows for these cycles are in [VERDICTS.csv](../../VERDICTS.csv).

## Credits and data
ZL3b and IT2a transcriptions: voynich.nu (see `data/MANIFEST.md` for versions and hashes). Controls: Project Gutenberg (Caesar, Dante).
Fagin Davis's scribal hands, Currier languages and sections come from the ZL3b page headers.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
