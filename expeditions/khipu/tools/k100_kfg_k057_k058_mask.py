#!/usr/bin/env python3
"""K100 - KFG re-audit step 29 (README line 9): K057 (R5 mask of the frozen K021 shared-colour counts) and K058 (R5 mask of
the frozen K023 held-out Inkawasi 'apart' result) re-run on Khipu Field Guide data. Pre-registered in
case-file/K100-kfg-k057-k058-mask.md BEFORE any masked KFG statistic, gate or p-value was computed.
Engines IMPORTED VERBATIM by AST extraction (function source exec'd unchanged, sha256 of the extracted source recorded):
  K057: hits, build_units, pairs, stats, null, pv, run_pop      (tools/k057_multinumber_sum_colour.py)
  K058: bidx, block, score, build, null_draw, p_lo, planted, analyse (tools/k058_multinumber_inkawasi_holdout.py)
  KFG colour coding c_prim / c_sort + RNG (tools/k074_kfg_sum_cord_colour.py); R5 rule place, CLU, kfg_r5 (tools/k080_kfg_k008_r5_mask.py).
The OKR-shaped globals the engines read (kh, val, col, R5, names, sigk, ink) are filled from KFG: cord id = (khipu, pendant #).
KFG pendants: K074 loader (p# in idx order, non-sequential khipus excluded) + the knots column for kfg_r5.
Usage (from expeditions/khipu): python3 tools/k100_kfg_k057_k058_mask.py {fixture|a0|all}
  fixture = hashes, empty-mask KFG units == K074 P1/P3 and K075 H2 (already published), KFG R5 counts (no masked statistic)
  a0      = exact OKR anchor: tools/k057 and tools/k058 re-run unchanged on OKR khipu.db in a scratch dir vs the published JSON
  all     = fixture, A0 check, masked KFG K057 (T1 primary, T2 secondary) and K058, labels, Holm-3 column.
Seeds: K057 primary null/FPR/power 6521/6522/6523, secondary 6524/6525/6526; K058 null/FPR/power 6527/6528/6529,
sensitivity 6530-6534. Next free 6535."""
import sqlite3, sys, json, time, os, re, hashlib, shutil, subprocess, ast
import numpy as np
from collections import defaultdict, Counter
T0 = time.time(); MODE = sys.argv[1] if len(sys.argv) > 1 else 'fixture'
OKR_DB = '/workspace/khipu/khipu.db'; OKR_SHA = '607913034a0f478c5c792025d0c3cab8a9a8f05223ed6bc9c2990122a8c1c4db'
KFG_DB = '/workspace/kfg/kfg_20261111.db'; KFG_SHA = '582e548d2bbf04402a01a8446d32268967afeb480330feb47c3a90756742994d'
OUT = 'analysis/k100_results.json'; A0_OUT = 'analysis/k100_a0.json'; FX_OUT = 'analysis/k100_fixture.json'
S57 = dict(p_null=6521, p_fpr=6522, p_pow=6523, s_null=6524, s_fpr=6525, s_pow=6526)
S58 = dict(null=6527, fpr=6528, power=6529, sens=[6530, 6531, 6532, 6533, 6534]); NEXT_FREE = 6535
SIGK = ['KH0359', 'KH0405', 'KH0491', 'KH0492', 'KH0503', 'KH0504', 'KH0506', 'KH0507', 'KH0513', 'KH0514']

# ---------------- A0: exact OKR rebuild of K057 and K058 ----------------
if MODE == 'a0':
    d = '/tmp/k100_a0'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d + '/analysis'); os.makedirs(d + '/tools')
    shutil.copy('analysis/k001_results_K5000.json', d + '/analysis/')
    for t in ('k057_multinumber_sum_colour.py', 'k058_multinumber_inkawasi_holdout.py'): shutil.copy('tools/' + t, d + '/tools/')
    log = open('analysis/k100_a0_run.log', 'w'); res = {}
    for t, j in (('k057_multinumber_sum_colour.py', 'k057_results.json'), ('k058_multinumber_inkawasi_holdout.py', 'k058_results.json')):
        subprocess.run(['timeout', '600', 'python3', 'tools/' + t, OKR_DB], cwd=d, check=True, stdout=log, stderr=subprocess.STDOUT)
        A = json.load(open(d + '/analysis/' + j)); P = json.load(open('analysis/' + j))
        strip = lambda x: {k: v for k, v in x.items() if k != 'secs'}
        res[j] = dict(equal_except_secs=strip(A) == strip(P), keys=sorted(A))
    res['pass'] = all(v['equal_except_secs'] for v in res.values()); res['seconds'] = round(time.time() - T0, 1)
    json.dump(res, open(A0_OUT, 'w'), indent=1); print(json.dumps(res)); sys.exit(0 if res['pass'] else 1)

# ---------------- verbatim imports (AST) ----------------
def extract(path, names):
    src = open(path).read(); tree = ast.parse(src); out = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in names: out[node.name] = ast.get_source_segment(src, node)
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) and node.targets[0].id in names:
            out[node.targets[0].id] = ast.get_source_segment(src, node)
    missing = [n for n in names if n not in out]
    if missing: sys.exit(f'verbatim import failed {path}: {missing}')
    return [out[n] for n in names]
N57 = ['hits', 'build_units', 'pairs', 'stats', 'null', 'pv', 'run_pop']
N58 = ['bidx', 'block', 'score', 'build', 'null_draw', 'p_lo', 'planted', 'analyse']
N74 = ['RNG', 'c_prim', 'c_sort']; N80 = ['place', 'CLU', 'kfg_r5']
src57 = extract('tools/k057_multinumber_sum_colour.py', N57); src58 = extract('tools/k058_multinumber_inkawasi_holdout.py', N58)
src74 = extract('tools/k074_kfg_sum_cord_colour.py', N74); src80 = extract('tools/k080_kfg_k008_r5_mask.py', N80)
IMPORT_SHA = {k: hashlib.sha256('\n\n'.join(s).encode()).hexdigest() for k, s in
              (('k057_engine', src57), ('k058_engine', src58), ('k074_colour', src74), ('k080_r5', src80))}
# separate namespaces: the two engines use different ALPHA (0.025 vs 0.05) and the same names for some globals
ns57 = dict(np=np, Counter=Counter, KMAX=12, R=20000, N_CAL=200, N_POW=200, ALPHA=0.025, GATE=0.05, POWER_BAR=0.5)
ns58 = dict(np=np, KMAX=12, R=20000, NC=200, ALPHA=0.05)
ns74 = dict(re=re); ns80 = dict(re=re)
for s in src57: exec(s, ns57)
for s in src58: exec(s, ns58)
for s in src74: exec(s, ns74)
for s in src80: exec(s, ns80)
res = dict(cycle='K100', mode=MODE, imports=IMPORT_SHA, design=dict(seeds_k057=S57, seeds_k058=S58, next_free_seed=NEXT_FREE,
           R=20000, N_CAL=200, N_POW=200, alpha_k057=0.025, gate_k057=0.05, alpha_k058=0.05, gate_k058=0.08, power_bar=0.5,
           colour='KFG primary coding c_prim (K074); c_sort descriptive', mask='K008 structure-preserving R5 (kfg_r5, K080)'))
def dump(path=OUT): res['secs'] = round(time.time() - T0, 1); json.dump(res, open(path, 'w'), indent=1, default=str)
def stop(r): res['stopped'] = r; dump(); print('STOP:', r, flush=True); sys.exit(1)

# ---------------- G0 hashes ----------------
G0 = dict(okr_sha_ok=hashlib.sha256(open(OKR_DB, 'rb').read()).hexdigest() == OKR_SHA,
          kfg_sha_ok=hashlib.sha256(open(KFG_DB, 'rb').read()).hexdigest() == KFG_SHA)
res['G0'] = G0
if not all(G0.values()): stop('hash mismatch')

# ---------------- KFG data: K074 loader + knots column ----------------
k = sqlite3.connect(KFG_DB); PEN = re.compile(r'^p(\d+)$'); raw = defaultdict(list)
for khn, nm, v, cl, kn in k.execute('select khipu, cord_name, value, color, knots from cord order by khipu, idx'):
    m = PEN.match(str(nm or ''))
    if not m: continue
    try: x = int(float(v)) if v not in (None, '') else 0
    except Exception: x = 0
    raw[khn].append((int(m.group(1)), x, cl, ns80['kfg_r5'](kn)))
kfg, nonseq = {}, []
for khn, L in raw.items():
    if [p for p, _, _, _ in L] != list(range(1, len(L) + 1)): nonseq.append(khn); continue
    kfg[khn] = [(x, cl, r) for _, x, cl, r in L]
kink = {r[0] for r in k.execute("select name from khipu where provenance='Incahuasi'")}

def fill(coder):
    """OKR-shaped globals for the verbatim engines; cord id = (khipu, pendant index)."""
    kh = {n: [(n, i) for i in range(len(L))] for n, L in kfg.items()}
    val = {(n, i): x for n, L in kfg.items() for i, (x, _, _) in enumerate(L)}
    col = {}
    for n, L in kfg.items():
        for i, (_, cl, _) in enumerate(L):
            c = coder(cl)
            if c is not None: col[(n, i)] = c
    R5 = {(n, i) for n, L in kfg.items() for i, (_, _, r) in enumerate(L) if r}
    for ns in (ns57, ns58):
        ns.update(kh=kh, val=val, col=col, R5=R5, sigk=set(SIGK))
    ns57['names'] = {n: (n, '') for n in kfg}; ns58['names'] = {n: n for n in kfg}; ns58['ink'] = kink
fill(ns74['c_prim'])

# ---------------- fixture (already-published numbers only) ----------------
k074 = json.load(open('analysis/k074_results.json'))['results']['primary_coding']
k075 = json.load(open('analysis/k075_results.json'))['results']['primary_coding']['H2_K023_set']
emp, _ = ns57['build_units'](False)
def popsum(us):
    o1, o2 = ns57['stats'](us, [u['obs'] for u in us])
    return dict(n_khipus=len(us), n_sum=int(sum(u['m'] for u in us)), n_elig=int(sum(u['ne'] for u in us)), T1=o1, T2=o2)
fx57 = dict(primary=popsum([u for u in emp if u['prim']]), secondary=popsum(emp))
want57 = dict(primary={x: k074['P1_okr_bh_names'][x] for x in ('n_khipus', 'n_sum', 'n_elig', 'T1', 'T2')},
              secondary={x: k074['P3_all'][x] for x in ('n_khipus', 'n_sum', 'n_elig', 'T1', 'T2')})
raw58 = ns58['build'](False); A58 = sum(i['obs'] for i in raw58)
fx58 = dict(n_sum=len(raw58), n_khipus=len({i['okr'] for i in raw58}), A=A58, khipus=sorted({i['okr'] for i in raw58}))
want58 = dict(n_sum=k075['n_sum_cords'], n_khipus=k075['n_khipus'], A=k075['A'], khipus=k075['khipus'])
k057_okr = json.load(open('analysis/k057_results.json')); k058_okr = json.load(open('analysis/k058_results.json'))
r5_prim = {u['okr']: dict(n_r5_kfg=u['n_r5'], n_pend_kfg=len(kfg[u['okr']])) for u in emp if u['prim']}
for r in k057_okr['r5_load']['primary']: r5_prim.setdefault(r['okr'], {})['n_r5_okr'] = r['n_r5']
fx = dict(nonseq_excluded=nonseq, n_kfg_khipus=len(raw), n_R5_kfg_pendants=len(ns57['R5']), n_colour_cords_kfg=len(ns57['col']),
          k057_empty=fx57, k057_want_k074=want57, k058_empty=fx58, k058_want_k075=want58,
          r5_primary_okr_vs_kfg=r5_prim,
          r5_k058_set_kfg={n: sum(r for _, _, r in kfg[n]) for n in want58['khipus']})
fx['pass'] = bool(fx57 == want57 and fx58['n_sum'] == want58['n_sum'] and fx58['n_khipus'] == want58['n_khipus']
                  and abs(fx58['A'] - want58['A']) < 1e-9 and fx58['khipus'] == want58['khipus'])
res['fixture'] = fx; print('FIXTURE', json.dumps(fx, default=str), flush=True)
if MODE == 'fixture': dump(FX_OUT); sys.exit(0 if fx['pass'] else 1)
if not fx['pass']: stop('fixture failed')
a0 = json.load(open(A0_OUT)) if os.path.exists(A0_OUT) else {}
res['a0'] = a0
if not a0.get('pass'): stop('A0 not passed (run mode a0 first)')

# ---------------- K057 on KFG (verbatim masked run) ----------------
def k057_run(tag):
    mu, drop = ns57['build_units'](True, keep_primary_even_if_empty=True)
    prim = [u for u in mu if u['prim']]; sec = [u for u in mu if u['m'] > 0]
    if len(prim) != 10: stop(f'primary population {len(prim)} != 10')
    load = dict(primary=[dict(okr=u['okr'], raw_m=u['raw_m'], masked_m=u['m'], n_elig=u['ne'], n_r5=u['n_r5'],
                              drop_target_R5=u['n_drop_target'], drop_window_R5=u['n_drop_window'],
                              pairs_masked=ns57['pairs'](u['cl'][u['obs']]) if u['ne'] else 0) for u in prim],
                secondary_n_khipus_masked=len(sec), secondary_n_sum_masked=int(sum(u['m'] for u in sec)))
    P = ns57['run_pop'](prim, f'OKR K001 BH names on KFG (masked, {tag})', S57['p_null'], S57['p_fpr'], S57['p_pow'])
    print(tag, 'K057 primary', json.dumps(P), flush=True)
    S = ns57['run_pop'](sec, f'all KFG khipus with a masked sum cord ({tag})', S57['s_null'], S57['s_fpr'], S57['s_pow'])
    print(tag, 'K057 secondary', json.dumps(S), flush=True)
    return dict(r5_load=load, primary=P, secondary=S)
def k058_run(tag, full=True):
    m = ns58['build'](True)
    if not m: return dict(verdict='NOT TESTABLE (no masked sum cords)')
    out = dict(masked_counts=dict(raw_sum=len(ns58['build'](False)), masked_sum=len(m), khipus=sorted({i['okr'] for i in m})))
    out['primary'] = ns58['analyse'](m, S58['null'], S58['fpr'], S58['power'])
    print(tag, 'K058', json.dumps(out['primary']), flush=True)
    if full:
        out['sens_p'] = [ns58['analyse'](m, s, s + 1000, s + 2000, controls=False)['p'] for s in S58['sens']]
        m2 = ns58['build'](True, drop=('KH0502',))
        out['without_KH0502'] = ns58['analyse'](m2, S58['null'], S58['fpr'], S58['power'], controls=False) if m2 else None
        out['without_KH0502_sens_p'] = [ns58['analyse'](m2, s, 0, 0, controls=False)['p'] for s in S58['sens']] if m2 else None
    pr = out['primary']
    out['verdict'] = ('EXCLUDED (FPR gate)' if pr['fpr'] > 0.08 else 'ROBUST' if pr['p'] <= 0.05
                      else 'NOT ESTABLISHED under the mask (powered)' if pr['power'] >= 0.5 else 'NOT TESTABLE under the mask (power < 0.5)')
    out['fragile'] = bool(any(p > 0.05 for p in out.get('sens_p', [])))
    return out
res['k057'] = k057_run('c_prim'); dump()
res['k058'] = k058_run('c_prim'); dump()
# descriptive sensitivity: sorted colour coding (same seeds, no decision weight)
fill(ns74['c_sort'])
res['descriptive_sorted_coding'] = dict(k057=k057_run('c_sort'), k058=k058_run('c_sort', full=False)); fill(ns74['c_prim']); dump()

# ---------------- labels (pre-registered) ----------------
def lab57(v): return {'survives': 'REPLICATED', 'no longer established': 'CORRECTED'}.get(v, 'NOT TESTABLE')
def lab58(v): return 'REPLICATED' if v == 'ROBUST' else 'CORRECTED' if v.startswith('NOT ESTABLISHED') else 'NOT TESTABLE'
P, S, Q = res['k057']['primary'], res['k057']['secondary'], res['k058']
ps = dict(K057_T1_primary=P['p2'], K057_T2_secondary=S['p2'], K058=Q['primary']['p'])
order = sorted(ps, key=ps.get); holm, run = {}, 0.0
for i, kk in enumerate(order): run = max(run, min(1.0, (3 - i) * ps[kk])); holm[kk] = run
labels = dict(
    K057_T1_primary=dict(okr='survives (T2 225 vs 100.938, p 5.0e-05)', kfg_verdict=P['verdict_H2'], label=lab57(P['verdict_H2'])),
    K057_T2_secondary=dict(okr='survives (T2 513 vs 406.595, p 0.00070)', kfg_verdict=S['verdict_H2'], label=lab57(S['verdict_H2'])),
    K058=dict(okr='ROBUST (A 8.560 vs 12.756, p 0.0084)', kfg_verdict=Q['verdict'], fragile=Q['fragile'], label=lab58(Q['verdict'])))
for kk in labels: labels[kk].update(p=ps[kk], holm3_adj=holm[kk], holm3_pass=bool(holm[kk] <= 0.05))
k057_item = ('REPLICATED' if all(labels[x]['label'] == 'REPLICATED' for x in ('K057_T1_primary', 'K057_T2_secondary'))
             else 'CORRECTION' if any(labels[x]['label'] == 'CORRECTED' for x in ('K057_T1_primary', 'K057_T2_secondary')) else 'NOT TESTABLE (part)')
res['labels'] = labels
res['summary'] = dict(K057=k057_item, K058=labels['K058']['label'] + (' (fragile)' if labels['K058']['fragile'] and labels['K058']['label'] == 'REPLICATED' else ''),
                      headline='REPLICATED' if k057_item == 'REPLICATED' and labels['K058']['label'] == 'REPLICATED' else 'SEE LABELS',
                      overturned=[x for x, v in labels.items() if v['label'] == 'CORRECTED'])
dump(); print('LABELS', json.dumps(labels)); print('SUMMARY', json.dumps(res['summary'])); print('seconds', round(time.time() - T0, 1), flush=True)
