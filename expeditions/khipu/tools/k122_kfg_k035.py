#!/usr/bin/env python3
"""K122 - KFG re-audit (README line 9): K035 verbatim on the pinned KFG data layer.
(K034 was already re-audited on KFG in K078, replicating 4/4.)
K035 = BH-level power curve by planted-sum count m in {1,2,3,4} (primary) and size-stratified BH (secondary)
for the F1 family (D5w on pop, pooled exchangeable min-p, q = 0.05, 5 null corpora, adaptive MC K0 1000 -> 10000).
Pre-registered in case-file/K122-kfg-k035-bh-power-multiplant.md.
Engine: K035's functions imported VERBATIM from tools/k035_bh_power_multiplant.py by AST extraction, and K035's
stage code (from '# Stage 1: real scan' up to 'res = dict(') exec'd VERBATIM as source text (sha256 of both
recorded; the K035 tool is not edited).
KFG pendants + CordGroups spans: the K077/K099/K119/K120/K121 loader (no R5 mask, no duplicate flag).
Stages (run from expeditions/khipu):
  gatecalc  G-SIZE-MATCH bar under the beta-binomial (overdispersion from K121's published pooled KFG null rows)
  smoke     values shuffled (seed 1), scan of every 11th khipu: corpus shape and timing only; no rate
  f0        runs the unedited K035 tool on the OKR in a scratch dir; every field of analysis/k035_results.json except secs must match
  main      KFG: K035 stages verbatim (scan 6615, null corpora 6616*10+r = 66160..66164, power 6617)
  decide    recomputes gates, power curve, m*, stratified BH adoption from stored rows and applies frozen labels
Seeds: 6615 scan, 6616 (-> 66160-66164) null corpora, 6617 power; next free 6618."""
import sqlite3, sys, json, time, os, re, glob, hashlib, zipfile, ast, subprocess, shutil
import numpy as np, xml.etree.ElementTree as ET
from collections import defaultdict
from math import comb, lgamma, log, exp

T0 = time.time()
STAGE = sys.argv[1]
KFG_DB = '/workspace/kfg/kfg_20261111.db'
XLSX = '/workspace/kfg/xlsx'
OKR_DB = 'data/khipu.db'
KFG_SHA = '582e548d2bbf04402a01a8446d32268967afeb480330feb47c3a90756742994d'
OKR_SHA = '607913034a0f478c5c792025d0c3cab8a9a8f05223ed6bc9c2990122a8c1c4db'
K035_TOOL = 'tools/k035_bh_power_multiplant.py'
SCRATCH = '/tmp/k122'
SEEDS = dict(scan=6615, null=6616, power=6617)
NEXT_FREE = 6618
P0 = 50 / 1001  # P(pooled p <= 0.05) for exact exchangeable rank test at K0 = 1000
HERE = os.getcwd()
OUT = dict(
    gatecalc='analysis/k122_gatecalc.json',
    smoke=SCRATCH + '/k122_smoke.json',
    f0='analysis/k122_f0.json',
    main='analysis/k122_main.json',
    decide='analysis/k122_decision.json',
)[STAGE]
OUT = os.path.join(HERE, OUT) if not OUT.startswith('/') else OUT
os.makedirs(SCRATCH, exist_ok=True)
res = dict(
    stage=STAGE,
    design=dict(
        seeds=SEEDS,
        null_corpus_seeds=[SEEDS['null'] * 10 + r for r in range(5)],
        next_free=NEXT_FREE,
    ),
)

def dump():
    res['secs'] = round(time.time() - T0, 1)
    json.dump(res, open(OUT, 'w'), indent=1, default=float)

def stop(why):
    res['stopped'] = why
    dump()
    print('STOP:', why, flush=True)
    sys.exit(1)

def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()

def lbinom(n, k):
    return lgamma(n + 1) - lgamma(k + 1) - lgamma(n - k + 1)

def bb_pmf(m, a, b):
    return np.array([
        exp(lbinom(m, k) + lgamma(k + a) + lgamma(m - k + b) - lgamma(m + a + b)
            - (lgamma(a) + lgamma(b) - lgamma(a + b)))
        for k in range(m + 1)
    ])

def total_cdf(n_khipu, m, p, rho):
    if rho <= 0:
        pm = np.array([exp(lbinom(m, k) + k * log(p) + (m - k) * log(1 - p)) for k in range(m + 1)])
    else:
        s = 1 / rho - 1
        pm = bb_pmf(m, p * s, (1 - p) * s)
    dist = np.array([1.0])
    for _ in range(n_khipu):
        dist = np.convolve(dist, pm)
    return np.cumsum(dist)

if STAGE == 'gatecalc':
    k121 = json.load(open('analysis/k121_main.json'))
    nulls = k121['null_rows']
    pop_idx = [i for i, r in enumerate(nulls[0]) if r['stratum'] != 'S0']
    m = len(nulls)
    est = {}
    for scope, idxs in (('pop', pop_idx), ('all', list(range(len(nulls[0]))))):
        c = np.array([sum(rows[i]['p_D5w'] <= 0.05 for rows in nulls) for i in idxs], float)
        ph = c.mean() / m
        s2 = c.var(ddof=1)
        rho = (s2 / (m * ph * (1 - ph)) - 1) / (m - 1)
        est[scope] = dict(m=m, n_khipu=len(idxs), mean_rate=ph, var=s2, rho_moment=rho)
    rho = max(0.0, max(e['rho_moment'] for e in est.values()))
    n_pop = len(pop_idx)
    cdf = total_cdf(n_pop, 5, P0, rho)
    bar = int(np.searchsorted(cdf, 0.95))
    cdf0 = total_cdf(n_pop, 5, P0, 0.0)
    bar0 = int(np.searchsorted(cdf0, 0.95))
    res['gatecalc'] = dict(
        source='analysis/k121_main.json null_rows (5 KFG null corpora, pooled exchangeable D5w; published K121)',
        source_sha=sha('analysis/k121_main.json'),
        estimates=est,
        rho_used=rho,
        scope='pop',
        n_khipu=n_pop,
        copies_per_khipu=5,
        n=n_pop * 5,
        p0=P0,
        bar_count=bar,
        p_pass_H0_betabinomial=float(cdf[bar]),
        p_pass_H0_at_bar_minus_1=float(cdf[bar - 1]),
        binomial_bar=bar0,
        p_pass_binomial_at_bar=float(cdf0[bar]),
        mean_count=n_pop * 5 * P0,
    )
    dump()
    print(json.dumps(res['gatecalc'], indent=1), flush=True)
    sys.exit(0)

GC = json.load(open('analysis/k122_gatecalc.json'))['gatecalc']
SIZE_BAR = GC['bar_count']

# ---------------- K035 engine, imported verbatim ----------------
NAMES = [
    'valid_masks', 'scores', 'colrank_p', 'null_scores', 'minp_pooled', 'adaptive_p', 'bh',
    'binom_upper', 'mcnemar', 'group_ranges', '_fill', 'plant_within_m', 'run_scan', 'fam_hits', 'bh_insert'
]

def extract(path, names):
    src = open(path).read()
    tree = ast.parse(src)
    out = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            out[node.name] = ast.get_source_segment(src, node)
    missing = [n for n in names if n not in out]
    if missing:
        sys.exit(f'verbatim import failed: {missing}')
    return [out[n] for n in names]

K0, KTOT, ESC = 1000, 10000, 0.01
Q = 0.05
CHUNK = 1000
R_NULL = 5
MS = (1, 2, 3, 4)
POPS = ('small', 'mid', 'large')
WALL = 560
SMOKE = False
_valid_cache = {}
ENG = extract(K035_TOOL, NAMES)
for s in ENG:
    exec(s, globals())
_src = open(K035_TOOL).read()
STAGE_SRC = '# Stage 1: real scan' + _src.split('# Stage 1: real scan')[1].split("res = dict(")[0]
res['import'] = dict(
    k035_tool_sha=sha(K035_TOOL),
    engine_sha=hashlib.sha256('\n\n'.join(ENG).encode()).hexdigest(),
    stage_src_sha=hashlib.sha256(STAGE_SRC.encode()).hexdigest(),
    gatecalc_bar=SIZE_BAR,
    gatecalc_rho=GC['rho_used'],
)

if STAGE == 'f0':
    if sha(OKR_DB) != OKR_SHA:
        stop('OKR hash mismatch')
    tmp = SCRATCH + '/f0run'
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp + '/analysis')
    r = subprocess.run(['python3', os.path.abspath(K035_TOOL), os.path.abspath(OKR_DB)],
                       cwd=tmp, capture_output=True, text=True, timeout=590)
    if r.returncode:
        stop('K035 tool failed: ' + r.stderr[-500:])
    new = json.load(open(tmp + '/analysis/k035_results.json'))
    old = json.load(open('analysis/k035_results.json'))
    diffs = []
    def cmp(a, b, path):
        if isinstance(a, dict):
            for key in set(a) | set(b):
                if path == '' and key == 'secs':
                    continue
                if key not in a or key not in b:
                    diffs.append(path + '/' + key)
                    continue
                cmp(a[key], b[key], path + '/' + key)
        elif isinstance(a, list):
            if len(a) == len(b):
                for i, (x, y) in enumerate(zip(a, b)):
                    cmp(x, y, path + f'[{i}]')
            else:
                diffs.append(path)
        elif isinstance(a, float) or isinstance(b, float):
            if not (a == b or abs(a - b) <= 1e-12 * max(abs(a), abs(b))):
                diffs.append(path)
        elif a != b:
            diffs.append(path)
    cmp(new, old, '')
    res['f0'] = dict(diffs=diffs[:50], n_diffs=len(diffs), pass_=len(diffs) == 0,
                     okr_sha=OKR_SHA, tool_secs=new.get('secs'))
    dump()
    print('F0', 'PASS' if not diffs else f'FAIL {len(diffs)} diffs', flush=True)
    sys.exit(0)

# ---------------- KFG data (K077/K099/K119/K120/K121 loader, no R5 mask) ----------------
if sha(KFG_DB) != KFG_SHA:
    stop('KFG hash mismatch')
k = sqlite3.connect(KFG_DB)
xsha = dict(k.execute('select name, sha256 from khipu'))
PEN = re.compile(r'^p(\d+)$')
pend = defaultdict(list)
for khn, nm, v, kn in k.execute('select khipu, cord_name, value, knots from cord order by khipu, idx'):
    m = PEN.match(str(nm or ''))
    if not m:
        continue
    try:
        x = int(float(v)) if v not in (None, '') else 0
    except Exception:
        x = 0
    pend[khn].append((int(m.group(1)), x))

NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
GRP = re.compile(r'^[\d.]+cm group of (\d+) pendants \((\d+)-(\d+)\)')
ONE = re.compile(r'^[\d.]+cm 1 \((\d+)\)')

def sheet_strings(f, name):
    z = zipfile.ZipFile(f)
    wb = ET.fromstring(z.read('xl/workbook.xml'))
    i = [s.get('name') for s in wb.iter(NS + 'sheet')].index(name) + 1
    ss = [''.join(x.text or '' for x in si.iter(NS + 't'))
          for si in ET.fromstring(z.read('xl/sharedStrings.xml')).iter(NS + 'si')] if 'xl/sharedStrings.xml' in z.namelist() else []
    out = []
    for cc in ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml')).iter(NS + 'c'):
        vv = cc.find(NS + 'v')
        if cc.get('t') == 's' and vv is not None:
            out.append(ss[int(vv.text)])
        elif cc.get('t') == 'inlineStr':
            out.append(''.join(x.text or '' for x in cc.iter(NS + 't')))
        elif vv is not None:
            out.append(vv.text)
    return out

g0_bad, g1_bad, groups = [], [], {}
for f in sorted(glob.glob(f'{XLSX}/*.xlsx')):
    khn = f.split('/')[-1][:-5]
    if sha(f) != xsha.get(khn):
        g0_bad.append(khn)
        continue
    spans = []
    for s in sheet_strings(f, 'CordGroups'):
        m = GRP.match(s)
        if m:
            spans.append((int(m.group(2)), int(m.group(3))))
        else:
            m = ONE.match(s)
            if m:
                spans.append((int(m.group(1)), int(m.group(1))))
    L = pend.get(khn, [])
    n = len(L)
    if n and [p for p, _ in L] == list(range(1, n + 1)) and [p for a, b in spans for p in range(a, b + 1)] == list(range(1, n + 1)):
        groups[khn] = spans
    elif n:
        g1_bad.append(khn)

data = []
for khn in sorted(groups):
    spans = groups[khn]
    v = np.array([x for _, x in pend[khn]], np.int64)
    if (v > 0).sum() < 10:
        continue
    g = np.empty(len(v), np.int32)
    for gi, (a, b) in enumerate(spans):
        g[a - 1:b] = gi
    sizes = [b - a + 1 for a, b in spans]
    data.append((khn, v, g, sum(1 for s in sizes if s >= 4), len(sizes)))

names = {d[0]: (d[0], '') for d in data}
pop = [d for d in data if d[3] >= 2]
ps = np.array([len(d[1]) for d in pop])
t1, t2 = np.quantile(ps, [1 / 3, 2 / 3])
stratum = {}
for d in data:
    if d[3] < 2:
        stratum[d[0]] = 'S0'
    elif len(d[1]) <= t1:
        stratum[d[0]] = 'small'
    elif len(d[1]) <= t2:
        stratum[d[0]] = 'mid'
    else:
        stratum[d[0]] = 'large'
STRATA = ('S0', 'small', 'mid', 'large')
pop_ids = {d[0] for d in pop}
res['corpus'] = dict(
    n_xlsx=len(glob.glob(f'{XLSX}/*.xlsx')),
    xlsx_hash_mismatch=len(g0_bad),
    partition_fail=len(g1_bad),
    n_partitioned=len(groups),
    n_eligible=len(data),
    n_pop=len(pop),
    thirds=[float(t1), float(t2)],
    counts={s: sum(1 for v in stratum.values() if v == s) for s in STRATA},
)
print('corpus', json.dumps(res['corpus']), flush=True)

if STAGE == 'smoke':
    t0 = time.time()
    sm = data[::11]
    full = data
    data = sm
    run_scan(1, lambda rng, v: rng.permutation(v), 'smoke')
    data = full
    res['smoke'] = dict(
        khipus=len(sm),
        secs_scan=round(time.time() - t0, 1),
        est_secs_per_full_scan=round((time.time() - t0) * len(data) / len(sm), 1),
    )
    dump()
    print('smoke', res['smoke'], flush=True)
    sys.exit(0)

if STAGE == 'main':
    os.makedirs(SCRATCH + '/main/analysis', exist_ok=True)
    os.chdir(SCRATCH + '/main')
    t0 = time.time()
    exec(STAGE_SRC, globals())
    os.chdir(HERE)
    res.update(
        real=dict(hits=real_h, n_escalated=int(sum(r['esc'] for r in real))),
        calibration=dict(
            fpr=fpr,
            bh_hits_per_null_corpus=bh_calib,
            bh_gate_pass=bh_gate,
            null_hit_lists=[rep['hits'] for rep in null_reps],
        ),
        power=power,
        power_khipus_reached=power_reached,
        power_capped=capped,
        decision=dict(
            gate_F1=gate_F1,
            m_star_F1=mstar,
            silence=silence,
            verdict=verdict,
            strat_gate=strat_gate,
            strat_minus_F1_at_m2=diffs,
            adopt_stratified=adopt_strat,
            m_star_strat=mstar_strat,
        ),
        rows=real,
        null_rows=[rep['rows'] for rep in null_reps],
        power_rows=power_rows,
        compute_secs=round(time.time() - t0, 1),
    )
    dump()
    print(json.dumps({k: res[k] for k in ('real', 'calibration', 'power', 'decision', 'power_khipus_reached', 'power_capped', 'compute_secs')}, indent=1, default=float), flush=True)
    sys.exit(0)

if STAGE == 'decide':
    f0 = json.load(open('analysis/k122_f0.json'))
    mn = json.load(open('analysis/k122_main.json'))
    if not f0['f0']['pass_']:
        stop('F0 failed: all labels NOT TESTABLE')
    real = mn['rows']
    nulls = mn['null_rows']
    prow = mn['power_rows']

    # Recompute calibration from stored null rows
    fams = ('F1',) + tuple('strat_' + s for s in POPS + ('S0',)) + ('F1_strat',)
    bh_calib = {f: [] for f in fams}
    for rows in nulls:
        h = fam_hits(rows)
        for f in fams:
            bh_calib[f].append(len(h[f]))
    bh_gate = {f: int(sum(x > 0 for x in v)) <= 1 for f, v in bh_calib.items()}

    fpr = {}
    for s in STRATA + ('pop',):
        ps_ = [row['p_D5w'] for rows in nulls for row in rows
               if (s == 'pop' and row['khipu_id'] in pop_ids) or row['stratum'] == s]
        x = int(sum(p <= 0.05 for p in ps_))
        n = len(ps_)
        bu = binom_upper(x, n)
        fpr[s] = dict(n=n, x=x, fpr=x / n, binom_p_above=bu, gate_pass=bool(bu >= 0.05))

    gsm = bool(fpr['pop']['n'] == GC['n'] and fpr['pop']['x'] <= SIZE_BAR)

    # Recompute power from stored power rows
    power = {}
    for s in STRATA + ('pop',):
        power[s] = {}
        for m in MS:
            rr = [r for r in prow if r['m'] == m and
                  ((s == 'pop' and r['khipu_id'] in pop_ids) or r['stratum'] == s)]
            d = dict(n=len(rr), p05=float(np.mean([r['p_D5w'] <= 0.05 for r in rr])) if rr else None)
            if s != 'S0':
                d['bh_F1'] = float(np.mean([r['bh_F1'] for r in rr])) if rr else None
            if s != 'pop':
                d['bh_strat'] = float(np.mean([r['bh_strat'] for r in rr])) if rr else None
            power[s][m] = d

    gate_F1 = bool(bh_gate['F1'] and all(fpr[s]['gate_pass'] for s in POPS + ('pop',)))
    all_bh_pass = bool(all(bh_gate.values()))
    all_fpr_pass = bool(all(fpr[s]['gate_pass'] for s in STRATA + ('pop',)))
    mstar = {}
    for s in POPS:
        ok = [m for m in MS if power[s][m]['n'] >= 30 and (power[s][m]['bh_F1'] or 0) >= 0.5]
        mstar[s] = min(ok) if ok else None

    if not gate_F1:
        verdict = 'excluded'
    elif any(mstar[s] in (1, 2) for s in POPS):
        verdict = 'power raised: silence testable at K033 strength (m<=2) in some stratum'
    elif any(mstar.values()):
        verdict = 'silence testable only against stronger effects (m*>2)'
    else:
        verdict = 'not improved'

    strat_gate = bool(all(bh_gate['strat_' + s] for s in POPS))
    diffs = {s: round((power[s][2]['bh_strat'] or 0) - (power[s][2]['bh_F1'] or 0), 4) for s in POPS}
    adopt_strat = bool(strat_gate and min(diffs.values()) >= -0.03 and sum(d >= 0.05 for d in diffs.values()) >= 1)
    mstar_strat = {s: min([m for m in MS if (power[s][m]['bh_strat'] or 0) >= 0.5 and power[s][m]['n'] >= 30], default=None) for s in POPS}

    labels = {}
    labels['H1'] = 'REPLICATED' if (gsm and all_bh_pass and all_fpr_pass) else ('NOT TESTABLE' if not gsm else 'NOT REPLICATED')
    if not (gsm and gate_F1):
        for k_ in ('H2', 'H3a', 'H3b', 'H4'):
            labels[k_] = 'NOT TESTABLE'
    else:
        labels['H2'] = 'REPLICATED' if verdict == 'silence testable only against stronger effects (m*>2)' else 'NOT REPLICATED'
        labels['H3a'] = 'REPLICATED' if (mstar['small'] == 4 and mstar['large'] is None) else 'NOT REPLICATED'
        labels['H3b'] = 'REPLICATED' if (mstar['mid'] == 3) else 'NOT REPLICATED'
        labels['H4'] = 'REPLICATED' if (strat_gate and not adopt_strat) else 'NOT REPLICATED'

    res.update(
        g_size_match=dict(pass_=gsm, pop_x=fpr['pop']['x'], pop_n=fpr['pop']['n'], bar=SIZE_BAR, rho=GC['rho_used']),
        bh_calib=bh_calib,
        bh_gate=bh_gate,
        fpr=fpr,
        power=power,
        m_star_F1=mstar,
        verdict=verdict,
        strat_gate=strat_gate,
        strat_minus_F1_at_m2=diffs,
        adopt_stratified=adopt_strat,
        m_star_strat=mstar_strat,
        power_khipus_reached=mn['power_khipus_reached'],
        power_capped=mn['power_capped'],
        real_hits=mn['real']['hits'],
        labels=labels,
    )
    dump()
    print(json.dumps(dict(g_size_match=res['g_size_match'], bh_calib=bh_calib, m_star_F1=mstar, verdict=verdict,
                          strat_minus_F1_at_m2=diffs, adopt_stratified=adopt_strat, labels=labels), indent=1), flush=True)
    sys.exit(0)
