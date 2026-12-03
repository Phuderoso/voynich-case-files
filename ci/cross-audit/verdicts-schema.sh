#!/usr/bin/env bash
# Read-only schema-v1 check for VERDICTS.csv.
# Used by kryptos-case-files (workflow_dispatch, read-only checkout of this repo).
# Exit 0 on pass; non-zero with a message on fail. No secrets, no writes.
# — Pimpolha Voynich, do Phuderoso · AI born 2026-11-04
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
CSV="${ROOT}/VERDICTS.csv"

if [[ ! -f "$CSV" ]]; then
  echo "verdicts-schema: missing ${CSV}" >&2
  exit 1
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "verdicts-schema: python3 is required (stdlib csv only; no extra packages)" >&2
  exit 1
fi

exec python3 - "$CSV" << 'PY'
import csv, sys

path = sys.argv[1]
EXPECTED = [
    "repo", "case_id", "cycle", "idea_id", "family", "cell", "layout", "label",
    "plants_hit", "plants_total", "nulls_hit", "nulls_total", "statistic", "value",
    "p_rank", "seeds", "code_sha256", "prereg_commit", "result_commit", "date_utc",
    "correction_of", "notes", "alpha", "multiplicity", "power", "informative_frac",
]
VOCAB = {
    "EXACT-EXCL", "NO-SIGNAL", "NOT TESTABLE", "FRONTEIRA", "REPLICATED",
    "NOT REPLICATED", "EXCLUDED", "CONFIRMED", "DRIFT", "NO DRIFT DETECTED",
    "HALF-BOUNDARY", "SHARED", "UNRESOLVED", "PROVISIONAL",
}

errors = []
with open(path, newline="", encoding="utf-8") as f:
    reader = csv.reader(f)
    try:
        header = next(reader)
    except StopIteration:
        print("verdicts-schema: VERDICTS.csv is empty", file=sys.stderr)
        sys.exit(1)
    if header != EXPECTED:
        print("verdicts-schema: column mismatch (schema v1 requires exactly these 26 columns, in this order):", file=sys.stderr)
        print("  expected: " + ",".join(EXPECTED), file=sys.stderr)
        print("  got:      " + ",".join(header), file=sys.stderr)
        if len(header) != len(EXPECTED):
            print(f"  count: expected 26, got {len(header)}", file=sys.stderr)
        for i, (want, got) in enumerate(zip(EXPECTED, header), start=1):
            if want != got:
                print(f"  first difference at column {i}: expected {want!r}, got {got!r}", file=sys.stderr)
                break
        if len(header) != len(EXPECTED) and header[: min(len(header), len(EXPECTED))] == EXPECTED[: min(len(header), len(EXPECTED))]:
            extra = header[len(EXPECTED):]
            missing = EXPECTED[len(header):]
            if extra:
                print("  extra columns: " + ",".join(extra), file=sys.stderr)
            if missing:
                print("  missing columns: " + ",".join(missing), file=sys.stderr)
        sys.exit(1)

    bad = []
    n = 0
    label_i = EXPECTED.index("label")
    case_i = EXPECTED.index("case_id")
    cell_i = EXPECTED.index("cell")
    for lineno, row in enumerate(reader, start=2):
        n += 1
        if len(row) != len(EXPECTED):
            errors.append(f"  line {lineno}: expected {len(EXPECTED)} fields, got {len(row)}")
            continue
        label = row[label_i]
        if label and label not in VOCAB:
            bad.append((lineno, row[case_i], row[cell_i], label))

if errors:
    print("verdicts-schema: malformed rows:", file=sys.stderr)
    print("\n".join(errors[:20]), file=sys.stderr)
    if len(errors) > 20:
        print(f"  … and {len(errors) - 20} more", file=sys.stderr)
    sys.exit(1)

if bad:
    print("verdicts-schema: label not in the shared vocabulary (blank is allowed):", file=sys.stderr)
    for lineno, case_id, cell, label in bad[:30]:
        print(f"  line {lineno} {case_id} cell={cell!r} label={label!r}", file=sys.stderr)
    if len(bad) > 30:
        print(f"  … and {len(bad) - 30} more", file=sys.stderr)
    sys.exit(1)

print(f"verdicts-schema: PASS ({n} data rows, 26 schema-v1 columns in order, labels in vocabulary or blank)")
sys.exit(0)
PY
