#!/usr/bin/env python3
"""K116b - registered SENSITIVITY ANALYSIS of K116 (not a new test, not a new verdict).
K116 set the weighted-LCS thresholds T1, T2 from the 97.5th percentile of only 100 null maxima and combined the two scores with
"or"; its 1 000-null secondary run put the realised family-wise rate at 0.082 (CP95 0.066-0.101), above the 0.05 design.
This script re-evaluates K116's H1, H2 and H3 with two ALTERNATIVE THRESHOLDS and changes nothing else: same KFG store, same
loader, same engine, same C routine, same seeds, same draw order. It does this by executing the part of the frozen K116 tool
that precedes its stage code (engine and loaders, sha256-checked), so no engine line is re-typed here.
Draws (all from the frozen seeds, no new seed): 1 000 null corpora with seed 6593 (K116's `size` stream) and 20 with seed 6591
(K116's held-out stream), here recording the per-corpus MAXIMUM of S1 and S2 (K116 stored only the discovery counts).
Reproduction gate: per-corpus discovery counts at the K116 gate thresholds must equal those stored in analysis/k116_size.json
(1 000) and analysis/k116_gates.json (20), and the observed scores must equal analysis/k116_real.json; otherwise the analysis is
NOT TESTABLE and no alternative-threshold reading is reported.
Thresholds (exactly as pre-registered in case-file/K116-kfg-k016-weighted-lcs.md, section "K116b"):
  (a) T1a, T2a = numpy.quantile(maxima, 0.975) over the 1 000 maxima of each score (the same estimator K116 used on 100).
  (b) smallest k in 1..1000 with T1b = k-th smallest S1 maximum, T2b = k-th smallest S2 maximum such that the number of the
      1 000 nulls with (S1max > T1b or S2max > T2b) is <= 50 (in-sample rate <= 0.05). The "or" is kept, one common rank k.
Usage (from expeditions/khipu):  K116B_KFG_DB=<path to kfg_20261111.db> python3 tools/k116b_sensitivity.py run|smoke
  smoke = KFG values shuffled within each khipu (seed 1), 4 + 4 draws, no comparison with stored files, output to K116B_OUT
Output: analysis/k116b_sensitivity.json (run) or K116B_OUT (smoke). Wall-clock stop 3 000 s (K116's was 560 s)."""
import sys, os, json, hashlib, time
import numpy as np
MODE = sys.argv[1]
assert MODE in ('run', 'smoke')
FROZEN = 'tools/k116_kfg_k016.py'; FROZEN_SHA = '7a09dcf847a76514d8920a3130d6f8500e9c8021b326f0a0a9302100b734640a'
src = open(FROZEN).read()
assert hashlib.sha256(src.encode()).hexdigest() == FROZEN_SHA, 'frozen K116 tool changed'
prefix = src[:src.index("if STAGE == 'f0':")]
_argv, _makedirs = sys.argv, os.makedirs
sys.argv = [FROZEN, 'real']; os.makedirs = lambda *a, **k: None      # the prefix only creates a scratch folder for the smoke stage
ns = {'__name__': 'k116_frozen_prefix'}; exec(compile(prefix, FROZEN, 'exec'), ns)
sys.argv, os.makedirs = _argv, _makedirs
KFG_DB = os.environ['K116B_KFG_DB']; ns['KFG_DB'] = KFG_DB
OUT = os.environ.get('K116B_OUT', 'analysis/k116b_sensitivity.json'); ns['OUT'] = OUT; ns['WALL'] = 3000
Engine, kfg_load, sha, cp95, pair_info = ns['Engine'], ns['kfg_load'], ns['sha'], ns['cp95'], ns['pair_info']
CTRL_KFG, LEAD, SEEDS = ns['CTRL_KFG'], ns['LEAD'], ns['SEEDS']
T0 = time.time()
if sha(KFG_DB) != ns['KFG_SHA']: sys.exit('G0 KFG hash')
ids, seqs, meta, nr5 = kfg_load()
NSIZE, NHO = (1000, 20) if MODE == 'run' else (4, 4)
if MODE == 'smoke':
    r0 = np.random.default_rng(1); seqs = [r0.permutation(s) for s in seqs]
gates = json.load(open('analysis/k116_gates.json'))['gates']; size_stored = json.load(open('analysis/k116_size.json'))['size']
real_stored = json.load(open('analysis/k116_real.json'))['real']
G1, G2 = gates['T1'], gates['T2']

def draw(seed, n, label):
    E = Engine(seqs, np.random.default_rng(seed)); m1, m2, nd = [], [], []
    for r in range(n):                       # same loop and draw order as Engine.heldout (K116 size / held-out stages)
        s1, s2 = E.scores([E.runperm(k) for k in range(E.N)]); d = (s1 > G1) | (s2 > G2)
        m1.append(float(s1.max())); m2.append(float(s2.max())); nd.append(int(d.sum()))
        if r % 50 == 49 or r == n - 1: print(label, r + 1, round(time.time() - T0, 1), flush=True)
        if time.time() - T0 > ns['WALL']: sys.exit('wall clock exceeded in ' + label)
    return m1, m2, nd
S1m, S2m, S_nd = draw(SEEDS['size'], NSIZE, 'size')
H1m, H2m, H_nd = draw(SEEDS['heldout'], NHO, 'heldout')
E = Engine(seqs, None); s1, s2 = E.scores(seqs)
ctrl = {k: pair_info(E, ids, s1, s2, G1, G2, *v) for k, v in CTRL_KFG.items()}; lead = pair_info(E, ids, s1, s2, G1, G2, *LEAD)

def kth(a, k): return float(np.sort(a)[k - 1])
def union_count(m1, m2, T1, T2): return int(sum((x > T1) or (y > T2) for x, y in zip(m1, m2)))
T1a, T2a = float(np.quantile(S1m, 0.975)), float(np.quantile(S2m, 0.975))
kb = next(k for k in range(1, NSIZE + 1) if union_count(S1m, S2m, kth(S1m, k), kth(S2m, k)) <= 0.05 * NSIZE)
T1b, T2b = kth(S1m, kb), kth(S2m, kb)
def evaluate(name, T1, T2, note):
    ho = int(sum((x > T1) or (y > T2) for x, y in zip(H1m, H2m)))
    cd = {k: bool(v['S1'] > T1 or v['S2'] > T2) for k, v in ctrl.items()}; ld = bool(lead['S1'] > T1 or lead['S2'] > T2)
    ins = union_count(S1m, S2m, T1, T2); g1, g2 = gates['null_max_S1'], gates['null_max_S2']; oos = union_count(g1, g2, T1, T2)
    hit = np.flatnonzero((s1 > T1) | (s2 > T2))
    H = dict(H1=dict(heldout_any=ho, heldout_n=NHO, rule='<= 3 of 20', passes=bool(ho <= 3)),
             H2=dict(controls_discovery=cd, rule='neither control a discovery', passes=bool(not any(cd.values()))),
             H3=dict(lead_S1=lead['S1'], lead_S2=lead['S2'], lead_discovery=ld, rule='lead a discovery', passes=ld))
    return dict(name=name, note=note, T1=T1, T2=T2, **H, all_pass=bool(all(h['passes'] for h in H.values())),
                real_discoveries=int(len(hit)),
                descriptive=dict(in_sample_rate_1000=ins / NSIZE, in_sample_count=ins, in_sample_cp95=cp95(ins, NSIZE),
                                 out_of_sample_gate_nulls_100=dict(count=oos, n=len(g1), rate=oos / len(g1))))
results = dict(k116_reproduction=evaluate('K116 thresholds (reproduction)', G1, G2, 'T from 100 maxima, seed 6590; must reproduce K116'),
               a=evaluate('(a) 97.5th percentile of the 1000 maxima', T1a, T2a, 'numpy.quantile(maxima, 0.975)'),
               b=evaluate('(b) rank k with in-sample family-wise rate <= 0.05', T1b, T2b, f'smallest k={kb} of {NSIZE} (level {kb/NSIZE})'))
repro = dict(size_discovery_counts_match=(S_nd == size_stored['discoveries']), size_any=int(sum(x > 0 for x in S_nd)),
             size_any_stored=size_stored['any'], heldout_discovery_counts_match=(H_nd == gates['heldout_discoveries']),
             real_scores_match=bool(abs(lead['S1'] - real_stored['lead']['S1']) == 0 and abs(lead['S2'] - real_stored['lead']['S2']) == 0
                                    and all(ctrl[k]['S1'] == real_stored['controls'][k]['S1'] and ctrl[k]['S2'] == real_stored['controls'][k]['S2'] for k in ctrl)))
repro['k116_rule_reproduces_all_pass'] = results['k116_reproduction']['all_pass']
repro['ok'] = bool(repro['size_discovery_counts_match'] and repro['heldout_discovery_counts_match'] and repro['real_scores_match'] and repro['k116_rule_reproduces_all_pass'])
if MODE == 'smoke': repro['ok'] = None
if MODE == 'run' and repro['ok']:
    robust = results['a']['all_pass'] and results['b']['all_pass']
    decision = dict(reading='ROBUST' if robust else 'THRESHOLD-SENSITIVE', robust=robust,
                    tokens=['[size:above-nominal]'] + ([] if robust else ['[null:threshold-sensitive]']),
                    failing=[f'{t}:{h}' for t in ('a', 'b') for h in ('H1', 'H2', 'H3') if not results[t][h]['passes']])
elif MODE == 'run': decision = dict(reading='NOT TESTABLE', robust=None, tokens=['[size:above-nominal]'], failing=[])
else: decision = dict(reading='SMOKE', robust=None, tokens=[], failing=[])
out = dict(stage='k116b_sensitivity', mode=MODE, label='REGISTERED SENSITIVITY ANALYSIS (not a new test; no verdict changed)',
           frozen_tool=dict(path=FROZEN, sha256=FROZEN_SHA), kfg_sha256=ns['KFG_SHA'],
           design=dict(size_nulls=NSIZE, size_seed=SEEDS['size'], heldout_nulls=NHO, heldout_seed=SEEDS['heldout'], q=0.975,
                       gate_T1=G1, gate_T2=G2, wall_s=3000, n_eligible=len(seqs)),
           reproduction=repro, thresholds=dict(a=dict(T1=T1a, T2=T2a), b=dict(T1=T1b, T2=T2b, k=kb, level=kb / NSIZE)),
           results=results, decision=decision,
           maxima=dict(size_S1=S1m, size_S2=S2m, heldout_S1=H1m, heldout_S2=H2m, size_discoveries=S_nd, heldout_discoveries=H_nd),
           real_scores=dict(controls=ctrl, lead=lead), secs=round(time.time() - T0, 1))
json.dump(out, open(OUT, 'w'), indent=1)
print(json.dumps(dict(repro=repro, thresholds=out['thresholds'], decision=decision,
                      summary={k: {h: v[h]['passes'] for h in ('H1', 'H2', 'H3')} for k, v in results.items()}), indent=1))
