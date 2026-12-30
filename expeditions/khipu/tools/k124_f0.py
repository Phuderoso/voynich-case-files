#!/usr/bin/env python3
"""K124 F0: unedited tools/k038_fixedk_smallmid_power.py on OKR data/khipu.db must reproduce analysis/k038_results.json (all fields except secs)."""
import json, os, shutil, subprocess, hashlib
OKR_SHA = '607913034a0f478c5c792025d0c3cab8a9a8f05223ed6bc9c2990122a8c1c4db'
assert hashlib.sha256(open('data/khipu.db','rb').read()).hexdigest() == OKR_SHA
tmp = '/tmp/k124/f0run'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp + '/analysis')
shutil.copy('analysis/k036_results.json', tmp + '/analysis/')
r = subprocess.run(['python3', os.path.abspath('tools/k038_fixedk_smallmid_power.py'), os.path.abspath('data/khipu.db')], cwd=tmp, capture_output=True, text=True, timeout=590)
assert r.returncode == 0, r.stderr[-500:]
new = json.load(open(tmp + '/analysis/k038_results.json')); old = json.load(open('analysis/k038_results.json'))
diffs = []
def cmp(a, b, p):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in set(a) | set(b):
            if p == '' and k == 'secs': continue
            if k not in a or k not in b: diffs.append(p + '/' + k); continue
            cmp(a[k], b[k], p + '/' + k)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b): diffs.append(p); return
        for i, (x, y) in enumerate(zip(a, b)): cmp(x, y, p + f'[{i}]')
    elif isinstance(a, float) or isinstance(b, float):
        if not (a == b or abs(a - b) <= 1e-12 * max(abs(a), abs(b))): diffs.append(p)
    elif a != b: diffs.append(p)
cmp(new, old, '')
json.dump(dict(n_diffs=len(diffs), diffs=diffs[:50], pass_=not diffs, okr_sha=OKR_SHA, tool_secs=new.get('secs')), open('analysis/k124_f0.json', 'w'), indent=1)
print('F0', 'PASS' if not diffs else f'FAIL {len(diffs)}: {diffs[:5]}')
