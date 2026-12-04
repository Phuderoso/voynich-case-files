#!/usr/bin/env python3
"""K106 - pre-registered literature / catalogue audit of the K073 KFG-only lead KH0450 (UR212) . KH0682 (MM008).

Not a statistical test. No Monte Carlo, no seeds. Same design as K052 (labels, control gates, merge rules),
re-pointed at the pinned KFG store (K068) instead of the OKR.
Modes:
  targets : check the pinned KFG store hash, the subject/control ids and that analysis/k073_results.json
            names exactly this pair with the published block; write analysis/k106_targets.json.
  merge   : read analysis/k106_records.json (hand-recorded after the web reads), enforce the
            pre-registered labels and control gates, write analysis/k106_results.json.
  context : read-only KFG store metadata + changelog rows of the two subjects -> k106_kfg_context.json
            (descriptive, not a test).
Pimpolha Voynich, do Phuderoso - AI born 2026-11-04.
"""
import hashlib, json, os, sqlite3, sys
HERE = os.path.dirname(os.path.abspath(__file__))
AN = os.path.join(HERE, "..", "analysis")
KFG_DB = "/workspace/kfg/kfg_20261111.db"
KFG_SHA = "582e548d2bbf04402a01a8446d32268967afeb480330feb47c3a90756742994d"
SUBJECTS = {"KH0450": "UR212", "KH0682": "MM008"}
CONTROLS = {
    "C1": {"evidence_class": "E1_similar_field", "okr": "KH0616", "inv": "JC009", "partner_okr": "KH0620", "partner_inv": "JC013"},
    "C2": {"evidence_class": "E2_publication_match", "okr": "KH0502", "inv": "UR266", "partner_okr": "KH0514", "partner_inv": "UR275"},
}
CLASSES = {c["evidence_class"]: k for k, c in CONTROLS.items()}
LABELS = {"already_paired", "mentioned_other_match", "not_mentioned", "source_missing", "method_excluded"}
KFG = "https://www.khipufieldguide.com/catalog/{}.html"
XLSX = "https://www.khipufieldguide.com/databook/excel_khipus/{}.xlsx"
BLOCK = [11, 16, 3, 10, 5, 3, 12]


def open_db():
    h = hashlib.sha256(open(KFG_DB, "rb").read()).hexdigest()
    if h != KFG_SHA:
        sys.exit(f"EXCLUDED: KFG store hash {h} != pinned {KFG_SHA}")
    return sqlite3.connect("file:" + KFG_DB + "?mode=ro", uri=True)


def check_ids():
    db = open_db()
    want = dict(SUBJECTS)
    for c in CONTROLS.values():
        want[c["okr"]] = c["inv"]; want[c["partner_okr"]] = c["partner_inv"]
    got = {}
    for name, aliases in db.execute("select name, aliases from khipu where name in (%s)" % ",".join("?" * len(want)), tuple(want)):
        got[name] = want[name] if want[name] in str(aliases or "") else str(aliases)
    if got != want:
        sys.exit(f"EXCLUDED: id map differs: want {want} got {got}")
    k73 = json.load(open(os.path.join(AN, "k073_results.json")))
    hit = [p for p in k73.get("new_pairs", []) if {p.get("a"), p.get("b")} == set(SUBJECTS)]
    if len(hit) != 1:
        sys.exit("EXCLUDED: K073 new_pairs does not name the locked pair exactly once")
    return db, hit[0]


def targets():
    _, pair = check_ids()
    out = {"cycle": "K106", "block_collapsed": BLOCK, "k073_pair_record": pair,
           "subjects": [{"okr": o, "inv": i, "kfg": KFG.format(o), "xlsx": XLSX.format(o)} for o, i in SUBJECTS.items()],
           "controls": {k: dict(c, kfg=KFG.format(c["okr"]), kfg_partner=KFG.format(c["partner_okr"])) for k, c in CONTROLS.items()},
           "labels": sorted(LABELS)}
    json.dump(out, open(os.path.join(AN, "k106_targets.json"), "w"), indent=1, ensure_ascii=False)
    print("targets written: subjects", list(SUBJECTS), "controls", {k: c["okr"] for k, c in CONTROLS.items()})
    print("K073 record:", json.dumps(pair)[:400])


def agg(labels):
    if not labels:
        return "source_missing"
    for l in ("already_paired", "mentioned_other_match", "not_mentioned"):
        if l in labels:
            return l
    if all(l == "method_excluded" for l in labels):
        return "method_excluded"
    return "source_missing"


def merge():
    check_ids()
    rec = json.load(open(os.path.join(AN, "k106_records.json")))
    passed = {}
    for k, c in CONTROLS.items():
        r = rec["controls"][k]
        if r["okr"] != c["okr"]:
            sys.exit(f"records: control {k} okr {r['okr']} != {c['okr']}")
        passed[k] = bool(r["retrieved"] and r["names_partner"])
    out = []
    for s in rec["sources"]:
        cls = s["evidence_class"]
        if cls not in CLASSES:
            sys.exit(f"bad evidence class {cls}")
        ok = passed[CLASSES[cls]]
        lab = {}
        for o in s["subjects"]:
            if o not in SUBJECTS:
                sys.exit(f"unknown subject {o}")
            l = s["labels"][o]
            if l not in LABELS:
                sys.exit(f"bad label {l}")
            if l == "method_excluded" and ok:
                sys.exit("method_excluded used while control passed")
            if not s["retrieved"] and l != "source_missing":
                sys.exit(f"source not retrieved but labelled {l}: {s['url']}")
            if l == "already_paired" and (s.get("quote") in (None, "", "none")):
                sys.exit("already_paired needs a verbatim quote")
            lab[o] = l if (ok or l == "source_missing") else "method_excluded"
        out.append(dict(s, labels=lab, control_passed=ok))
    subj = {}
    for o in SUBJECTS:
        ls = [s["labels"][o] for s in out if o in s["labels"]]
        subj[o] = {"label": agg(ls), "by_class": {cls: agg([s["labels"][o] for s in out
                                                             if o in s["labels"] and s["evidence_class"] == cls])
                                                  for cls in CLASSES}}
    usable = {o: any(s["labels"].get(o) in ("already_paired", "mentioned_other_match", "not_mentioned")
                     for s in out) for o in SUBJECTS}
    if not any(passed.values()):
        pair = "method_excluded"
    elif any(s["labels"].get(o) == "already_paired" for s in out for o in SUBJECTS):
        pair = "already_paired"
    elif all(usable.values()):
        pair = "not_mentioned"
    else:
        pair = "source_missing"
    counts = {l: sum(1 for s in out for v in s["labels"].values() if v == l) for l in sorted(LABELS)}
    res = {"cycle": "K106", "controls": {k: dict(rec["controls"][k], passed=passed[k]) for k in CONTROLS},
           "sources": out, "subjects": subj, "pair_label": pair, "label_counts_source_x_subject": counts,
           "n_sources": len(out), "descriptive": rec.get("descriptive", {}), "failed_attempts": rec.get("failed_attempts", []),
           "notes": rec.get("notes", "")}
    json.dump(res, open(os.path.join(AN, "k106_results.json"), "w"), indent=1, ensure_ascii=False)
    print("controls passed:", passed); print("subjects:", {o: v["label"] for o, v in subj.items()})
    print("pair:", pair); print("counts:", counts)


def context():
    db, _ = check_ids()
    out = []
    for o in SUBJECTS:
        row = db.execute("select name, aliases, museum_name, museum_number, provenance, region, creation_date, excel_write_date "
                         "from khipu where name=?", (o,)).fetchone()
        cl = db.execute("select date, who, what, frm, too, impact, explanation from changelog where khipu=? order by date", (o,)).fetchall()
        out.append({"meta": row, "changelog": cl}); print(row, "changelog rows:", len(cl))
    json.dump(out, open(os.path.join(AN, "k106_kfg_context.json"), "w"), indent=1, ensure_ascii=False, default=str)


if __name__ == "__main__":
    {"targets": targets, "merge": merge, "context": context}[sys.argv[1] if len(sys.argv) > 1 else "targets"]()
