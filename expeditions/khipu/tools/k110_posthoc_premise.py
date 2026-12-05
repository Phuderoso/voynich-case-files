#!/usr/bin/env python3
"""K110 post hoc (disclosed, after the real stage; descriptive, no test): does the premise of K005's UR047/UR211 flag
(a long run of 10s in each khipu) still exist on the KFG? Counts of the value 10 and longest 10-run per khipu, OKR level-1
cords vs KFG p-cords, shared 3-grams on KFG, and for KH0449 the KFG cord `value` against the legacy knot-token value.
Usage: python3 tools/k110_posthoc_premise.py   (run from expeditions/khipu)"""
import sqlite3, re, json
from collections import defaultdict
c = sqlite3.connect('data/khipu.db'); k = sqlite3.connect('/workspace/kfg/kfg_20261111.db')
val = defaultdict(int)
for cid, v in c.execute("select CORD_ID, knot_value_type from knot"):
    if v is not None: val[cid] += int(v)
def mrun(s):
    m = r = 0
    for x in s: r = r + 1 if x == 10 else 0; m = max(m, r)
    return m
out = {}
kf = {}
for n in ('KH0277', 'KH0449'):
    kid = c.execute("select KHIPU_ID from khipu_main where OKR_NUM=?", (n,)).fetchone()[0]
    s = [val.get(cid, 0) for (cid,) in c.execute("select CORD_ID from cord where KHIPU_ID=? and CORD_LEVEL=1 order by CORD_ORDINAL", (kid,))]
    ps = []; legacy = 0; ex = []
    for idx, nm, v, kn in k.execute("select idx, cord_name, value, knots from cord where khipu=? order by idx", (n,)):
        if re.match(r'^p\d+$', nm or ''):
            try: x = int(float(v)) if v not in (None, '') else 0
            except Exception: x = 0
            ps.append(x)
            m = re.findall(r',(\d+)(?:;|$)', str(kn or ''))
            if m and sum(int(t) for t in m) != x:
                legacy += 1
                if len(ex) < 5: ex.append((nm, v, kn))
    kf[n] = ps
    out[n] = dict(okr_n=len(s), okr_count10=s.count(10), okr_max_run10=mrun(s), kfg_n=len(ps), kfg_count10=ps.count(10), kfg_max_run10=mrun(ps),
                  kfg_cords_value_differs_from_token_sum=legacy, examples=ex)
g = lambda s: {tuple(s[i:i + 3]) for i in range(len(s) - 2) if min(s[i:i + 3]) > 0}
out['kfg_shared_3grams_KH0277_KH0449'] = [list(x) for x in g(kf['KH0277']) & g(kf['KH0449'])]
json.dump(out, open('analysis/k110_posthoc_premise.json', 'w'), indent=1); print(json.dumps(out, indent=1))
