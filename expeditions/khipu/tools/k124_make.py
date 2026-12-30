import re, sys
K038 = 'tools/k038_fixedk_smallmid_power.py'
K123 = 'tools/k123_kfg_k036_fixedk_large_power.py'
s = open(K038).read(); t = open(K123).read()
def rep(a, b, cnt=1):
    global s
    assert s.count(a) == cnt, (a, s.count(a))
    s = s.replace(a, b)
head_end = s.index('import sqlite3, sys, json, time, os')
s = ('#!/usr/bin/env python3\n"""K124 - KFG re-audit of K038 (fixed-K=10000 BH-level F1 power, small and mid, m in {2,3,4}).\n'
     'Generated mechanically from tools/k038_fixedk_smallmid_power.py by tools/k124_make.py: K038 engine and\n'
     'power loop unchanged; OKR loader replaced by the K123 KFG loader (verbatim); p-map and calibration\n'
     'INHERITED from analysis/k123_main.json (K123, KFG fixed-K scan), not recomputed. Power seed 6621 only.\n'
     'Usage: python3 tools/k124_kfg_k038_smallmid_power.py [--smoke]\n"""\n') + s[head_end:]
rep("DB = sys.argv[1]\n", "")
rep("SEEDS = dict(power=3832)", "SEEDS = dict(power=6621)  # next free 6622")
rep("K036_JSON = 'analysis/k036_results.json'", "K036_JSON = 'analysis/k123_main.json'  # K123 KFG p-map/calibration")
rep("OUT = 'analysis/k038_smoke.json' if SMOKE else 'analysis/k038_results.json'", "OUT = '/tmp/k124/k124_smoke.json' if SMOKE else 'analysis/k124_main.json'")
rep("CKPT = 'analysis/k038_smoke_checkpoint.json' if SMOKE else 'analysis/k038_checkpoint.json'", "os.makedirs('/tmp/k124', exist_ok=True)\nCKPT = '/tmp/k124/ckpt_smoke.json' if SMOKE else '/tmp/k124/ckpt.json'")
a = s.index('c = sqlite3.connect(DB)'); b = s.index('# Strata on the FULL')
ta = t.index('# ---------------- KFG data'); tb = t.index('names = {d[0]: (d[0], \'\') for d in data}')
prelude = ('import glob, hashlib, re, zipfile\nimport xml.etree.ElementTree as ET\n'
           "KFG_DB = '/workspace/kfg/kfg_20261111.db'\nXLSX = '/workspace/kfg/xlsx'\n"
           "KFG_SHA = '582e548d2bbf04402a01a8446d32268967afeb480330feb47c3a90756742994d'\n"
           'def sha(p):\n    return hashlib.sha256(open(p, "rb").read()).hexdigest()\n'
           'def stop(why):\n    stop_excluded(why)\n')
s = s[:a] + prelude + t[ta:tb] + "names = {d[0]: (d[0], '') for d in data}\n\n" + s[b:]
rep("n_eligible_match=len(data) == k036.get('n_eligible')", "n_eligible_match=len(data) == k036['corpus'].get('n_eligible')")
rep("n_pop_match=len(pop) == k036.get('n_pop')", "n_pop_match=len(pop) == k036['corpus'].get('n_pop')")
rep("k036.get('thirds', [0, 0])", "k036['corpus'].get('thirds', [0, 0])")
rep("source=K036_JSON + ' (K036, prereg b7d7bf1, results c5f34d8); NOT recomputed in K038'", "source=K036_JSON + ' (K123, prereg 8d0a1f2, results 9b190ac); NOT recomputed in K124'")
rep("K035_REF = dict(small=dict(m_star=4, bh_power={'1': 0.10, '2': 0.28, '3': 0.49, '4': 0.59}),\n                mid=dict(m_star=3, fragile=True, bh_power={'1': 0.04, '2': 0.19, '3': 0.50, '4': 0.49}))",
    "K035_REF = dict(small=dict(m_star=4, bh_power={'2': 0.2727, '3': 0.3932, '4': 0.6552}),\n                mid=dict(m_star=4, bh_power={'2': 0.2377, '3': 0.3719, '4': 0.5583}))  # K038 OKR published")
rep("res = dict(\n    n_eligible", "labels = dict(H1='REPLICATED' if mstar['small'] == 4 else 'NOT REPLICATED',\n              H2='REPLICATED' if mstar['mid'] == 4 else 'NOT REPLICATED')\nres = dict(\n    n_eligible")
rep("decision=dict(excluded=False,", "decision=dict(excluded=False, labels=labels,")
rep("p_map='inherited from K036 real scan (seed 3630), not recomputed'", "p_map='inherited from K123 KFG real scan (seed 6618), not recomputed'")
rep("bh_level='plant p inserted in place of the khipu real p in K036 F1 family (pop 378)'", "bh_level='plant p inserted in place of the khipu real p in K123 KFG F1 family (pop 440)'")
s = s.replace("stop_excluded('K036 gate_F1 is not true')", "stop_excluded('K123 gate_F1 is not true')")
s = s.replace("stop_excluded(f'data/strata do not match K036: {consistency}')", "stop_excluded(f'data/strata do not match K123: {consistency}')")
open('tools/k124_kfg_k038_smallmid_power.py', 'w').write(s)
print('ok', len(s))
