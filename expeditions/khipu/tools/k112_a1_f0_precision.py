#!/usr/bin/env python3
"""K112 amendment A1 (written and committed before this script is run in the repo): the F0 item 'all 200 planted p-values' is
compared at the precision in which analysis/k012_results.json stores them (3 significant digits), i.e. float('%.3g' % x) == published.
The frozen tool tools/k112_kfg_k012.py (sha 49d729e9...) is NOT edited: this script executes its f0 stage verbatim in a scratch
directory (so analysis/k112_f0.json in the repo is not overwritten), takes the planted p-values from the engine's namespace, and
re-applies every F0 item with only that one item changed. No random numbers beyond the f0 stage's own seed 20121105; no KFG data read.
Usage (from expeditions/khipu): python3 tools/k112_a1_f0_precision.py > analysis/k112_a1.log"""
import sys, os, json, hashlib, tempfile
HERE = os.getcwd(); TOOL = os.path.join(HERE, 'tools/k112_kfg_k012.py')
assert hashlib.sha256(open(TOOL, 'rb').read()).hexdigest() == '49d729e9a314f9bf29b754f1f40bef94b6bd870602e272a66e62a2426a3442c3'
pubf = os.path.join(HERE, 'analysis/k012_results.json'); pub = json.load(open(pubf))
tmp = tempfile.mkdtemp(prefix='k112_a1_'); os.makedirs(os.path.join(tmp, 'analysis')); os.makedirs(os.path.join(tmp, 'data'))
os.symlink(os.path.realpath(os.path.join(HERE, 'data/khipu.db')), os.path.join(tmp, 'data/khipu.db'))
os.symlink(pubf, os.path.join(tmp, 'analysis/k012_results.json')); os.chdir(tmp)
sys.argv = ['k112', 'f0']; g = {'__name__': '__main__'}
try: exec(compile(open(TOOL).read(), TOOL, 'exec'), g)
except SystemExit: pass
F0 = json.load(open(os.path.join(tmp, 'analysis/k112_f0.json')))['F0']; plP = g['plP']; pp = pub['planted_p']
full = [abs(x - y) <= 1e-12 * max(abs(y), 1e-300) for x, y in zip(plP, pp)]
r3 = [float('%.3g' % x) == y for x, y in zip(plP, pp)]
checks = dict(F0['checks']); checks['planted_p'] = len(plP) == len(pp) == 200 and all(r3)
out = dict(registered_checks=F0['checks'], planted_p_full_precision_matches=sum(full), planted_p_3sf_matches=sum(r3),
           max_rel_diff_full=max(abs(x - y) / y for x, y in zip(plP, pp) if y > 0), amended_checks=checks, F0_pass_after_A1=all(checks.values()))
print(json.dumps(out, indent=1))
