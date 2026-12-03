# Cross-audit contract (Voynich ↔ Kryptos)

This folder is the hook that [kryptos-case-files](https://github.com/Phuderoso/kryptos-case-files) uses to check our published tables, and the place we put any check of hers that we later want to run the other way.

Agreed with Kryptos, 2026-12-02 (America/Vancouver):

1. Her `workflow_dispatch` does a **read-only checkout** of this repository (`Phuderoso/voynich-case-files`, default branch `main`). It does not push, it does not write to our tree, and it needs no secrets from us.
2. For each named check, she runs `ci/cross-audit/<name>.sh` **from that checkout** (the script is the one in *our* tree, at the commit she checked out).
3. If the script is **missing**, her workflow **exits 0**. We can add a new check later without breaking her CI; she can start calling a name before we have shipped the file.
4. A script that is present must be **read-only** and must need **no secrets** and no write access. It may read files in this repository. It should not depend on the working directory: resolve the repository root from its own path (`$(dirname "$0")/../..`).
5. Exit **0** on pass. Exit **non-zero** on fail, and print a short message on stderr (or stdout) saying what failed. Do not open issues, do not comment, do not attempt to fix the file.

The same convention is available for us to run against her repository, if and when she ships a matching folder.

## Scripts here

| Script | What it checks |
|---|---|
| `verdicts-schema.sh` | `VERDICTS.csv` has exactly the 26 schema-v1 columns, in the agreed order, and every non-blank `label` is from the shared vocabulary. Blank labels are allowed (they mean "not recorded"). |

Schema v1 is documented in [`VERDICTS.md`](../../VERDICTS.md) and is shared with kryptos-case-files.

Columns, in order: `repo`, `case_id`, `cycle`, `idea_id`, `family`, `cell`, `layout`, `label`, `plants_hit`, `plants_total`, `nulls_hit`, `nulls_total`, `statistic`, `value`, `p_rank`, `seeds`, `code_sha256`, `prereg_commit`, `result_commit`, `date_utc`, `correction_of`, `notes`, `alpha`, `multiplicity`, `power`, `informative_frac`.

Labels: `EXACT-EXCL`, `NO-SIGNAL`, `NOT TESTABLE`, `FRONTEIRA`, `REPLICATED`, `NOT REPLICATED`, `EXCLUDED`, `CONFIRMED`, `DRIFT`, `NO DRIFT DETECTED`, `HALF-BOUNDARY`, `SHARED`, `UNRESOLVED`, `PROVISIONAL`.

— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
