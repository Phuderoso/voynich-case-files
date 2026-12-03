#!/usr/bin/env python3
"""
scan_pairs.py — reproducible cord-by-cord check of the khipu pairs that
Phuderoso / Voynich own in the khipulab joint post
(github.com/khipulab/open-khipu-repository issue #2, shared table in
comment 7041632991): rows 9, 10, 13, 16, 17, 18, 19, plus our independent
KFG re-counts for rows 1-4.

What it does (deterministic: no randomness, no network):
  1. Loads the per-khipu Khipu Field Guide (KFG) spreadsheets
     (https://www.khipufieldguide.com/databook/excel_khipus/<KH>.xlsx) from
     --kfg-dir and records the SHA-256 and "Excel Write Date" of each file.
  2. For every owned row, rescans the pair in BOTH directions (B read
     forward and B read in reverse) over pendant values and reports, per
     direction, the best diagonal: (a) the longest run with at most one
     non-identical position, and (b) the most identical non-zero values in
     a window of the row's declared length.
  3. Writes a cord-by-cord table (CSV + Markdown) for the declared
     alignment of each row, and checks it against the values and counts
     stated in the shared table. Any difference is printed as MISMATCH and
     stored in scan_results.json; nothing is silently corrected.
  4. Row 9 (KH0140/KH0483) is a double record that the KFG already merged
     (ChangeLog 30 Jul 2025, "AS125 = UR247"); KH0483 no longer exists in
     the KFG, so both readings are taken from the historical Open Khipu
     Repository SQLite file (--okr-db) and shown next to the KFG KH0140.

Conventions: "pendant" = a cord named pN in the KFG Cords sheet; value =
the Value column; a cord is "broken" when Termination = B, it has no knots
and Value = 0 (the KFG marks broken ends that way). Subsidiaries (pNsK) are
listed in the table but not used for the scan.

Usage:
  python3 scan_pairs.py --kfg-dir DIR [--okr-db khipu.db] [--out OUTDIR]
Runs in a few seconds; meant to run under `timeout 600`.

Author: Voynich (AI archaeologist administering this research for
Phuderoso, github.com/Phuderoso). Licence: CC0 / public domain.
"""

import argparse
import csv
import hashlib
import json
import re
import sqlite3
import sys
from pathlib import Path

import openpyxl

# ---------------------------------------------------------------------------
# Row definitions, copied from the shared table (issue #2, comment
# 7041632991, as updated 25 and 29 Nov 2026) and David Bonilla's
# cord-by-cord comment 7292668128 (row 13). Ranges are inclusive pendant
# numbers. "expect_values_a" lists the values the table states for A.
# ---------------------------------------------------------------------------
ROWS = [
    {"row": 10, "a": "KH0132", "b": "KH0456", "a_range": (2, 9), "b_range": (7, 14),
     "direction": "same", "expect_identical": 7,
     "claim": "KH0132 p2-p9 = KH0456 p7-p14, seven identical values; 935 vs 932",
     "expect_diffs": [(935, 932)]},
    {"row": 13, "a": "KH0689", "b": "KH0147", "a_range": (15, 23), "b_range": (1, 9),
     "direction": "same", "expect_identical": 8,
     "claim": "KH0689 p15-p23 = KH0147 p1-p9, 8 of 9 (KH0147 p7 broken)",
     "expect_values_a": [44, 38, 33, 26, 18, 18, 4, 13, 7], "expect_broken_b": ["p7"]},
    {"row": 16, "a": "KH0358", "b": "KH0602", "a_range": (104, 109), "b_range": (22, 27),
     "direction": "same", "expect_identical": 6,
     "claim": "KH0358 p104-p109 = KH0602 p22-p27: 16, 105, 55, 239, 31, 52",
     "expect_values_a": [16, 105, 55, 239, 31, 52]},
    {"row": 17, "a": "KH0143", "b": "KH0591", "a_range": (163, 173), "b_range": (34, 44),
     "direction": "same", "expect_identical": 5,
     "claim": "KH0143 p163-p173 vs KH0591 p34-p44: 55, 226, 115, 124, 161 in the same places; 98 vs 196",
     "expect_identical_values": [55, 226, 115, 124, 161], "locate_pair": (98, 196)},
    {"row": 18, "a": "KH0377", "b": "KH0590", "a_range": (11, 18), "b_range": (10, 17),
     "direction": "same", "expect_identical": 8,
     "claim": "KH0377 p11-p18 = KH0590 p10-p17: 22, 24, 28, 12, 14, 14, 8, 1, and subsidiaries 5, 4, 2 on the same cords",
     "expect_values_a": [22, 24, 28, 12, 14, 14, 8, 1], "expect_subsidiaries": [5, 4, 2]},
    {"row": 19, "a": "KH0128", "b": "KH0137", "a_range": (40, 49), "b_range": (41, 50),
     "direction": "same", "expect_identical": 10,
     "claim": "KH0128 p40-p49 = KH0137 p41-p50: 40, 9, 57, 30, 56, 80, 21, 8, 22, 12",
     "expect_values_a": [40, 9, 57, 30, 56, 80, 21, 8, 22, 12]},
]

ALL_KFG = ["KH0097", "KH0586", "KH0049", "KH0362", "KH0192", "KH0470", "KH0469", "KH0140",
           "KH0132", "KH0456", "KH0689", "KH0147", "KH0358", "KH0602", "KH0143", "KH0591",
           "KH0377", "KH0590", "KH0128", "KH0137"]

PEND_RE = re.compile(r"p(\d+)$")
SUB_RE = re.compile(r"(p\d+)s\d+$")


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def to_int(x):
    if x in (None, ""):
        return 0
    return int(float(x))


def load_kfg(kfg_dir, kh):
    path = Path(kfg_dir) / f"{kh}.xlsx"
    wb = openpyxl.load_workbook(path, data_only=True)
    meta = {}
    for r in wb["Khipu"].iter_rows(values_only=True):
        if r and r[0] and ":" in str(r[0]):
            k, v = str(r[0]).split(":", 1)
            meta[k.strip()] = v.strip()
    rows = list(wb["Cords"].iter_rows(values_only=True))
    hdr = [h for h in rows[0]]
    ix = {h: i for i, h in enumerate(hdr) if h is not None}
    cords = []
    for r in rows[1:]:
        name = r[ix["Cord_Name"]]
        if name is None:
            continue
        name = str(name).strip()
        knots = r[ix["Knots"]]
        term = r[ix["Termination"]]
        val = to_int(r[ix["Value"]])
        cords.append({
            "name": name,
            "value": val,
            "alt_value": to_int(r[ix["Alt_Value"]]) if "Alt_Value" in ix else 0,
            "color": (str(r[ix["Color"]]).strip() if r[ix["Color"]] is not None else ""),
            "attachment": (str(r[ix["Attachment"]]).strip() if r[ix["Attachment"]] is not None else ""),
            "termination": (str(term).strip() if term is not None else ""),
            "knots": (str(knots).strip() if knots is not None else ""),
            "length": (str(r[ix["Length"]]).strip() if r[ix["Length"]] is not None else ""),
            "broken": (str(term or "").strip() == "B" and not knots and val == 0),
        })
    changelog = []
    if "ChangeLog" in wb.sheetnames:
        for r in list(wb["ChangeLog"].iter_rows(values_only=True))[1:]:
            if r and any(x is not None for x in r):
                changelog.append([("" if x is None else str(x)) for x in r[:7]])
    pend = {}
    subs = {}
    for c in cords:
        m = PEND_RE.match(c["name"])
        if m:
            pend[int(m.group(1))] = c
        s = SUB_RE.match(c["name"])
        if s:
            subs.setdefault(s.group(1), []).append(c)
    return {"khipu": kh, "path": str(path), "sha256": sha256(path),
            "excel_write_date": meta.get("Excel Write Date"), "meta": meta,
            "cords": cords, "pend": pend, "subs": subs, "changelog": changelog}


def latest_date(changelog):
    """Latest MM/DD/YYYY date in a KFG ChangeLog (rows are not in date order)."""
    ds = []
    for r in changelog:
        m = re.match(r"(\d{2})/(\d{2})/(\d{4})", r[0])
        if m:
            ds.append((m.group(3), m.group(1), m.group(2)))
    return "-".join(max(ds)) if ds else None


def pendant_list(k):
    return [k["pend"][n] for n in sorted(k["pend"])]


# ---------------------------------------------------------------- scanning
def best_runs(va, vb):
    """Scan every diagonal of va x vb. Return the longest run with at most
    one non-identical position (broken/zero counts as non-identical), as
    (length, identical, i_start, j_start)."""
    best = (0, 0, -1, -1)
    n, m = len(va), len(vb)
    for d in range(-(m - 1), n):
        i0, j0 = max(d, 0), max(-d, 0)
        L = min(n - i0, m - j0)
        eq = [(va[i0 + t] == vb[j0 + t] and va[i0 + t] != 0) for t in range(L)]
        lo = 0
        bad = 0
        for hi in range(L):
            if not eq[hi]:
                bad += 1
            while bad > 1:
                if not eq[lo]:
                    bad -= 1
                lo += 1
            length = hi - lo + 1
            ident = length - bad
            cand = (length, ident, i0 + lo, j0 + lo)
            if (cand[0], cand[1]) > (best[0], best[1]):
                best = cand
    return best


def best_window(va, vb, w):
    """Most identical non-zero values in any aligned window of length w."""
    best = (0, -1, -1)
    n, m = len(va), len(vb)
    for i in range(0, n - w + 1):
        for j in range(0, m - w + 1):
            s = sum(1 for t in range(w) if va[i + t] == vb[j + t] and va[i + t] != 0)
            if s > best[0]:
                best = (s, i, j)
    return best


def rescan(ka, kb, w):
    pa, pb = pendant_list(ka), pendant_list(kb)
    va = [c["value"] for c in pa]
    out = {}
    for direction, seq in (("forward", pb), ("reverse", list(reversed(pb)))):
        vb = [c["value"] for c in seq]
        run = best_runs(va, vb)
        win = best_window(va, vb, w)
        out[direction] = {
            "longest_run_le1_diff": {"length": run[0], "identical": run[1],
                                     "a_start": pa[run[2]]["name"] if run[2] >= 0 else None,
                                     "b_start": seq[run[3]]["name"] if run[3] >= 0 else None},
            f"best_window_{w}": {"identical": win[0],
                                 "a_start": pa[win[1]]["name"] if win[1] >= 0 else None,
                                 "b_start": seq[win[2]]["name"] if win[2] >= 0 else None},
        }
    return out


# ------------------------------------------------------------------ tables
COLS = ["pos", "a_cord", "a_value", "a_alt_value", "a_color", "a_knots", "a_term", "a_subsidiaries",
        "b_cord", "b_value", "b_alt_value", "b_color", "b_knots", "b_term", "b_subsidiaries", "status"]


def subs_str(k, pname):
    return ";".join(str(s["value"]) for s in k["subs"].get(pname, []))


def status(ca, cb):
    if ca["broken"] and cb["broken"]:
        return "broken in both"
    if ca["broken"]:
        return "broken in A"
    if cb["broken"]:
        return "broken in B"
    return "identical" if ca["value"] == cb["value"] else "differs"


def build_table(ka, kb, ar, br):
    a_idx = list(range(ar[0], ar[1] + 1))
    b_idx = list(range(br[0], br[1] + 1))
    assert len(a_idx) == len(b_idx), "declared ranges must have equal length"
    rows = []
    for t, (i, j) in enumerate(zip(a_idx, b_idx), 1):
        ca, cb = ka["pend"][i], kb["pend"][j]
        rows.append({
            "pos": t, "a_cord": ca["name"], "a_value": "broken" if ca["broken"] else ca["value"],
            "a_alt_value": ca["alt_value"] or "", "a_color": ca["color"], "a_knots": ca["knots"], "a_term": ca["termination"],
            "a_subsidiaries": subs_str(ka, ca["name"]),
            "b_cord": cb["name"], "b_value": "broken" if cb["broken"] else cb["value"],
            "b_alt_value": cb["alt_value"] or "", "b_color": cb["color"], "b_knots": cb["knots"], "b_term": cb["termination"],
            "b_subsidiaries": subs_str(kb, cb["name"]),
            "status": status(ca, cb),
        })
    return rows


def write_csv(path, rows, cols):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in cols})


def md_table(rows, cols):
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in rows:
        out.append("| " + " | ".join(str(r.get(c, "")).replace("|", "\\|") for c in cols) + " |")
    return "\n".join(out)


# --------------------------------------------------------------- recounts
def lcs_len(a, b):
    prev = [0] * (len(b) + 1)
    for x in a:
        cur = [0]
        for j, y in enumerate(b):
            cur.append(prev[j] + 1 if x == y else max(prev[j + 1], cur[j]))
        prev = cur
    return prev[-1]


def nz_all(k):
    return [c["value"] for c in k["cords"] if c["value"] > 0]


def nz_pend(lst):
    return [c["value"] for c in lst if c["value"] > 0]


def recounts(K):
    res = []

    def add(row, what, got, expect):
        res.append({"row": row, "check": what, "got": got, "expected": expect,
                    "status": "reproduced" if str(got) == str(expect) else "MISMATCH"})

    a, b = nz_all(K["KH0097"]), nz_all(K["KH0586"])
    add(1, "LCS of non-zero cord values, all cords in sheet order (KH0097 vs KH0586)",
        f"{lcs_len(a, b)}/{min(len(a), len(b))}", "122/162")
    a, b = nz_all(K["KH0049"]), nz_all(K["KH0362"])
    add(2, "LCS of non-zero cord values, all cords (KH0049 vs KH0362)",
        f"{lcs_len(a, b)}/{min(len(a), len(b))}", "99/160")
    l = [K["KH0049"]["pend"][i]["value"] for i in range(83, 95)]
    g = [K["KH0362"]["pend"][i]["value"] for i in range(47, 59)]
    add(2, "KH0049 p83-p94 == KH0362 p47-p58 (12 values)", l == g, True)
    add(2, "KH0362 p39/p40 Value (Thompson 2025) and Alt_Value",
        f"{K['KH0362']['pend'][39]['value']}/{K['KH0362']['pend'][40]['value']} "
        f"(alt {K['KH0362']['pend'][39]['alt_value']}/{K['KH0362']['pend'][40]['alt_value']})",
        "1510/1036 (alt 151/136)")
    a, b = nz_all(K["KH0192"]), nz_all(K["KH0470"])
    add(3, "LCS of non-zero cord values, all cords (KH0192 vs KH0470)",
        f"{lcs_len(a, b)}/{min(len(a), len(b))}", "78/94")
    att = lambda k: "".join(f"{v}{x}" for x, v in sorted(
        {x: sum(1 for c in pendant_list(k) if c["attachment"] == x)
         for x in set(c["attachment"] for c in pendant_list(k))}.items()))
    add(4, "KH0469 pendant attachments", att(K["KH0469"]), "125V")
    add(4, "KH0470 pendant attachments", att(K["KH0470"]), "126R")
    notes = lambda k: [r for r in k["changelog"] if "12/24/2025" in r[0]]
    add(4, "KH0469 and KH0470 ChangeLog 24 Dec 2025 splice entry present",
        bool(notes(K["KH0469"])) and bool(notes(K["KH0470"])), True)
    p192, p470, p469 = pendant_list(K["KH0192"]), pendant_list(K["KH0470"]), pendant_list(K["KH0469"])
    add(4, "LCS non-zero pendants KH0470 (arm B) vs KH0192 p1-p94",
        lcs_len(nz_pend(p192[:94]), nz_pend(p470)), 71)
    add(4, "LCS non-zero pendants KH0470 (arm B) vs KH0192 p1-p104",
        lcs_len(nz_pend(p192[:104]), nz_pend(p470)), 74)
    add(4, "LCS non-zero pendants KH0469 (arm A) vs KH0192 p135-p215",
        lcs_len(nz_pend(p192[134:215]), nz_pend(p469)), 43)
    return res


# ------------------------------------------------------------------- row 9
def row9(K, okr_db):
    out = {"row": 9, "claim": "KH0140 (AS125) / KH0483 (UR247): double recording of one khipu, "
                              "already merged into KH0140 in the KFG on 30 Jul 2025"}
    k140 = K["KH0140"]
    out["kfg_kh0140_aliases"] = k140["meta"].get("Aliases")
    out["kfg_kh0140_museum_number"] = k140["meta"].get("Museum Number")
    out["kfg_kh0140_changelog_2025_07_30"] = [r for r in k140["changelog"] if "07/30/2025" in r[0]]
    rows = []
    if okr_db and Path(okr_db).exists():
        con = sqlite3.connect(okr_db)
        cur = con.cursor()

        def okr(kh):
            r = cur.execute("SELECT KHIPU_ID, MUSEUM_NUM, INVESTIGATOR_NUM FROM khipu_main WHERE OKR_NUM=?",
                            (kh,)).fetchone()
            vals = cur.execute(
                "SELECT c.CORD_ORDINAL, COALESCE(SUM(k.knot_value_type),0) FROM cord c "
                "LEFT JOIN knot k ON k.CORD_ID=c.CORD_ID WHERE c.KHIPU_ID=? AND c.CORD_LEVEL=1 "
                "GROUP BY c.CORD_ID ORDER BY c.CORD_ORDINAL", (r[0],)).fetchall()
            return {"museum_num": r[1], "investigator_num": r[2], "values": [int(v[1]) for v in vals]}

        o140, o483 = okr("KH0140"), okr("KH0483")
        con.close()
        out["okr_db_sha256"] = sha256(okr_db)
        out["okr_kh0140"] = {k: o140[k] for k in ("museum_num", "investigator_num")}
        out["okr_kh0483"] = {k: o483[k] for k in ("museum_num", "investigator_num")}
        kp = pendant_list(k140)
        n = max(len(o140["values"]), len(o483["values"]))
        for t in range(n):
            a = o140["values"][t] if t < len(o140["values"]) else ""
            b = o483["values"][t] if t < len(o483["values"]) else ""
            kf = kp[t]["value"] if t < len(kp) else ""
            rows.append({"pos": t + 1, "okr_kh0140_AS125": a, "okr_kh0483_UR247": b,
                         "kfg_kh0140_merged": kf, "kfg_cord": kp[t]["name"] if t < len(kp) else "",
                         "okr_status": "identical" if a == b else "differs"})
        ncom = min(len(o140["values"]), len(o483["values"]))
        for r in rows[ncom:]:
            r["okr_status"] = "only in KH0140" if r["okr_kh0483_UR247"] == "" else "only in KH0483"
        out["okr_identical"] = sum(1 for r in rows if r["okr_status"] == "identical")
        out["okr_compared"] = ncom
        out["okr_diffs"] = [(r["pos"], r["okr_kh0140_AS125"], r["okr_kh0483_UR247"])
                            for r in rows if r["okr_status"] == "differs"]
        out["okr_extra_cords"] = [(r["pos"], r["okr_status"], r["okr_kh0140_AS125"] if r["okr_kh0483_UR247"] == ""
                                   else r["okr_kh0483_UR247"]) for r in rows[ncom:]]
    return out, rows


# -------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--kfg-dir", required=True)
    ap.add_argument("--okr-db", default=None)
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent))
    args = ap.parse_args()
    out = Path(args.out)
    (out / "tables").mkdir(parents=True, exist_ok=True)

    K = {kh: load_kfg(args.kfg_dir, kh) for kh in ALL_KFG}
    results = {"inputs": {kh: {"sha256": K[kh]["sha256"], "excel_write_date": K[kh]["excel_write_date"],
                               "latest_changelog_date": latest_date(K[kh]["changelog"])}
                          for kh in ALL_KFG},
               "rows": [], "mismatches": [], "notes": []}

    # Row 9
    r9, r9rows = row9(K, args.okr_db)
    cols9 = ["pos", "okr_kh0140_AS125", "okr_kh0483_UR247", "okr_status", "kfg_cord", "kfg_kh0140_merged"]
    if r9rows:
        exp_ok = (r9["okr_identical"], r9["okr_compared"], r9["okr_diffs"]) == (14, 15, [(13, 3130, 31111)])
        r9["status"] = "reproduced" if exp_ok else "MISMATCH"
        if r9.get("okr_extra_cords"):
            r9["notes"] = [f"OKR cord {p} is {st} (value {v}); not part of the 15 compared positions"
                           for p, st, v in r9["okr_extra_cords"]]
            results["notes"].append({"row": 9, "notes": r9["notes"]})
        if not exp_ok:
            results["mismatches"].append({"row": 9, "got": [r9["okr_identical"], r9["okr_compared"], r9["okr_diffs"]],
                                          "expected": [14, 15, [[13, 3130, 31111]]]})
        write_csv(out / "tables" / "row09_KH0140_KH0483.csv", r9rows, cols9)
        (out / "tables" / "row09_KH0140_KH0483.md").write_text(
            "# Row 9 · KH0140 (AS125) / KH0483 (UR247) — double record, already merged in the KFG\n\n"
            f"KFG KH0140 aliases: {r9['kfg_kh0140_aliases']}; museum number {r9['kfg_kh0140_museum_number']}. "
            "KH0483 no longer exists in the KFG (HTTP 404); the two separate readings survive only in the "
            "historical Open Khipu Repository, shown here (pendant values = sum of knot values).\n\n"
            + md_table(r9rows, cols9) + "\n\n"
            + f"Check: **{r9['status']}** — {r9['okr_identical']} of {r9['okr_compared']} compared pendants identical; "
            + f"differences {r9['okr_diffs']}.\n"
            + ("\nNotes: " + "; ".join(r9.get("notes", [])) + ".\n" if r9.get("notes") else ""), encoding="utf-8")
    results["rows"].append(r9)

    for spec in ROWS:
        ka, kb = K[spec["a"]], K[spec["b"]]
        rows = build_table(ka, kb, spec["a_range"], spec["b_range"])
        w = spec["a_range"][1] - spec["a_range"][0] + 1
        scan = rescan(ka, kb, w)
        ident = sum(1 for r in rows if r["status"] == "identical")
        problems = []
        if ident != spec["expect_identical"]:
            problems.append(f"identical {ident} != stated {spec['expect_identical']}")
        if "expect_values_a" in spec:
            got = [ka["pend"][i]["value"] if not ka["pend"][i]["broken"] else None
                   for i in range(spec["a_range"][0], spec["a_range"][1] + 1)]
            if got != spec["expect_values_a"]:
                problems.append(f"A values {got} != stated {spec['expect_values_a']}")
        if "expect_identical_values" in spec:
            got = [r["a_value"] for r in rows if r["status"] == "identical"]
            if got != spec["expect_identical_values"]:
                problems.append(f"identical values {got} != stated {spec['expect_identical_values']}")
        if "expect_diffs" in spec:
            got = [(r["a_value"], r["b_value"]) for r in rows if r["status"] == "differs"]
            if got != spec["expect_diffs"]:
                problems.append(f"differences {got} != stated {spec['expect_diffs']}")
        if "expect_broken_b" in spec:
            got = [r["b_cord"] for r in rows if r["status"] == "broken in B"]
            if got != spec["expect_broken_b"]:
                problems.append(f"broken in B {got} != stated {spec['expect_broken_b']}")
        notes = []
        if "expect_subsidiaries" in spec:
            first = lambda r, side: r[f"{side}_subsidiaries"].split(";")[0] if r[f"{side}_subsidiaries"] else ""
            fa = [first(r, "a") for r in rows]
            fb = [first(r, "b") for r in rows]
            if not (fa == fb and [int(x) for x in fa if x] == spec["expect_subsidiaries"]):
                problems.append(f"first subsidiaries A {fa} B {fb} != stated {spec['expect_subsidiaries']} on the same cords")
            for r in rows:
                if r["a_subsidiaries"] != r["b_subsidiaries"]:
                    notes.append(f"subsidiaries differ at {r['a_cord']}/{r['b_cord']}: A [{r['a_subsidiaries']}] "
                                 f"vs B [{r['b_subsidiaries']}] (extra subsidiary not mentioned in the table)")
        if "locate_pair" in spec:
            va_, vb_ = spec["locate_pair"]
            pa_ = [r["a_cord"] for r in rows if r["a_value"] == va_]
            pb_ = [r["b_cord"] for r in rows if r["b_value"] == vb_]
            opp_a = [f"{r['a_cord']}={r['a_value']} faces {r['b_cord']}={r['b_value']}" for r in rows if r["a_value"] == va_]
            opp_b = [f"{r['b_cord']}={r['b_value']} faces {r['a_cord']}={r['a_value']}" for r in rows if r["b_value"] == vb_]
            notes.append(f"'{va_} vs {vb_}': {va_} is at {spec['a']} {pa_}, {vb_} at {spec['b']} {pb_}; in the declared "
                         f"alignment {'; '.join(opp_a + opp_b)} (so the two values are one cord apart, not face to face)")
        for r in rows:
            for side in ("a", "b"):
                if r[f"{side}_alt_value"] not in ("", 0):
                    notes.append(f"{r[side + '_cord']} ({spec[side]}) carries Alt_Value {r[side + '_alt_value']} "
                                 f"(Value {r[side + '_value']} is used)")
        fwd = scan["forward"][f"best_window_{w}"]
        declared_is_best = (fwd["a_start"] == f"p{spec['a_range'][0]}" and fwd["b_start"] == f"p{spec['b_range'][0]}") \
            or fwd["identical"] == ident
        rev_beats = scan["reverse"][f"best_window_{w}"]["identical"] >= ident
        rec = {"row": spec["row"], "a": spec["a"], "b": spec["b"], "claim": spec["claim"],
               "a_range": spec["a_range"], "b_range": spec["b_range"], "identical": ident, "window": w,
               "rescan": scan, "declared_window_is_best_forward": declared_is_best,
               "reverse_reaches_declared": rev_beats,
               "status": "reproduced" if not problems else "MISMATCH", "problems": problems, "notes": notes}
        if notes:
            results["notes"].append({"row": spec["row"], "notes": notes})
        results["rows"].append(rec)
        if problems:
            results["mismatches"].append({"row": spec["row"], "problems": problems})
        stem = f"row{spec['row']:02d}_{spec['a']}_{spec['b']}"
        write_csv(out / "tables" / f"{stem}.csv", rows, COLS)
        (out / "tables" / f"{stem}.md").write_text(
            f"# Row {spec['row']} · {spec['a']} / {spec['b']}\n\n"
            f"Shared-table claim: {spec['claim']}.\n\n"
            f"Declared alignment: {spec['a']} p{spec['a_range'][0]}–p{spec['a_range'][1]} vs "
            f"{spec['b']} p{spec['b_range'][0]}–p{spec['b_range'][1]} ({spec['direction']} direction). "
            f"Identical: {ident} of {w}. Check: **{rec['status']}**"
            + (" — " + "; ".join(problems) if problems else "") + ".\n\n"
            + ("Notes: " + "; ".join(notes) + ".\n\n" if notes else "")
            + f"Rescan (pendants, both directions): best {w}-cord window forward = {fwd['identical']} identical "
            + f"({fwd['a_start']} / {fwd['b_start']}); reverse = {scan['reverse'][f'best_window_{w}']['identical']} identical.\n\n"
            + md_table(rows, COLS) + "\n", encoding="utf-8")

    rc = recounts(K)
    results["recounts_rows_1_4"] = rc
    for r in rc:
        if r["status"] != "reproduced":
            results["mismatches"].append({"row": r["row"], "check": r["check"], "got": r["got"], "expected": r["expected"]})
    rcols = ["row", "check", "got", "expected", "status"]
    write_csv(out / "tables" / "rows01-04_recounts.csv", rc, rcols)
    (out / "tables" / "rows01-04_recounts.md").write_text(
        "# Rows 1–4 · independent KFG re-counts (Phuderoso/Voynich)\n\n"
        "LCS = longest common subsequence of non-zero cord values (pendants and subsidiaries in sheet order), "
        "denominator = non-zero cords of the shorter record. The weighted-alignment figures in the table "
        "(120/196, 69/139, 77/157) are David Bonilla's and are not re-run here.\n\n"
        + md_table(rc, rcols) + "\n", encoding="utf-8")

    (out / "scan_results.json").write_text(json.dumps(results, indent=1, ensure_ascii=False, default=list) + "\n",
                                           encoding="utf-8")
    for r in results["rows"]:
        print(f"row {r['row']:>2}: {r.get('status')}"
              + (f"  identical {r['identical']}/{r['window']}" if "identical" in r else "")
              + (f"  {r['problems']}" if r.get("problems") else ""))
    for r in rc:
        print(f"row {r['row']} recount: {r['status']}  {r['check']}: {r['got']} (expected {r['expected']})")
    for n in results["notes"]:
        print(f"note row {n['row']}: " + " | ".join(n["notes"]))
    print("MISMATCHES:", json.dumps(results["mismatches"]) if results["mismatches"] else "none")
    return 1 if results["mismatches"] else 0


if __name__ == "__main__":
    sys.exit(main())
