#!/usr/bin/env python3
"""K123 · KFG re-audit of K036 (fixed-K=10000 F1 scan and large-only power curve m in {4,6,8}) verbatim.

Imports K036's 15 functions and stage logic verbatim from tools/k036_fixedk_large_power.py.
KFG data loader: K077/K099/K119/K120/K121/K122 exact CordGroups spans on pinned kfg_20261111.db (no R5 mask).
Stages: gatecalc | smoke | f0 | main | decide.
Seeds: scan=6618, null=6619 (null corpora 66190..66194), power=6620; next free 6621.
"""
import ast, glob, hashlib, json, os, re, shutil, sqlite3, subprocess, sys, time, zipfile
import xml.etree.ElementTree as ET
from collections import defaultdict
from math import exp, lgamma, log, sqrt
import numpy as np

T0 = time.time()
STAGE = sys.argv[1]
assert STAGE in ('gatecalc', 'smoke', 'f0', 'main', 'decide')

KFG_DB = '/workspace/kfg/kfg_20261111.db'
XLSX = '/workspace/kfg/xlsx'
OKR_DB = 'data/khipu.db'
KFG_SHA = '582e548d2bbf04402a01a8446d32268967afeb480330feb47c3a90756742994d'
OKR_SHA = '607913034a0f478c5c792025d0c3cab8a9a8f05223ed6bc9c2990122a8c1c4db'
K036_TOOL = 'tools/k036_fixedk_large_power.py'
SCRATCH = '/tmp/k123'
SEEDS = dict(scan=6618, null=6619, power=6620)
NEXT_FREE = 6621
P0 = 500 / 10001  # P(pooled p <= 0.05) for exact exchangeable rank test at fixed K = 10000
HERE = os.getcwd()
OUT = dict(
    gatecalc='analysis/k123_gatecalc.json',
    smoke=SCRATCH + '/k123_smoke.json',
    f0='analysis/k123_f0.json',
    main='analysis/k123_main.json',
    decide='analysis/k123_decision.json',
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

OKR_K036_14 = {
    'KH0322/', 'KH0395/', 'KH0420/', 'KH0428/', 'KH0478/', 'KH0491/', 'KH0492/',
    'KH0502/', 'KH0504/', 'KH0506/', 'KH0507/', 'KH0511/', 'KH0513/', 'KH0514/',
}
K121_F1 = {
    'KH0143/', 'KH0322/', 'KH0395/', 'KH0478/', 'KH0491/', 'KH0492/', 'KH0502/',
    'KH0504/', 'KH0505/', 'KH0506/', 'KH0507/', 'KH0513/', 'KH0514/', 'KH0604A/',
    'KH0674/', 'KH0695/',
}
K122_F1 = {
    'KH0128/', 'KH0143/', 'KH0168/', 'KH0322/', 'KH0395/', 'KH0420/', 'KH0478/',
    'KH0491/', 'KH0492/', 'KH0504/', 'KH0505/', 'KH0506/', 'KH0507/', 'KH0511/',
    'KH0513/', 'KH0514/', 'KH0604A/', 'KH0674/', 'KH0695/',
}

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
    k122 = json.load(open('analysis/k122_main.json'))
    nulls = k122['null_rows']
    pop_idx = [i for i, r in enumerate(nulls[0]) if r['stratum'] != 'S0']
    m = len(nulls)
    est = {}
    for scope, idxs in (('pop', pop_idx), ('all', list(range(len(nulls[0]))))):
        c = np.array([sum(rows[i]['p_D5w'] <= 0.05 for rows in nulls) for i in idxs], float)
        ph = c.mean() / m
        s2 = c.var(ddof=1)
        rho = (s2 / (m * ph * (1 - ph)) - 1) / (m - 1)
        est[scope] = dict(m=m, n_khipu=len(idxs), mean_rate=ph, var=s2, rho_moment=rho)
    # Also check K121's published rho (0.03127) and take the conservative max across K121 and K122
    k122_gc = json.load(open('analysis/k122_gatecalc.json'))['gatecalc']
    rho_k121 = float(k122_gc['rho_used'])
    rho_k122 = max(0.0, max(e['rho_moment'] for e in est.values()))
    rho = max(rho_k121, rho_k122)
    n_pop = len(pop_idx)
    cdf = total_cdf(n_pop, 5, P0, rho)
    bar = int(np.searchsorted(cdf, 0.95))
    cdf0 = total_cdf(n_pop, 5, P0, 0.0)
    bar0 = int(np.searchsorted(cdf0, 0.95))
    res['gatecalc'] = dict(
        source='analysis/k122_main.json null_rows (5 KFG null corpora, pooled exchangeable D5w; published K122) + conservative max with K121 rho_used',
        source_sha=sha('analysis/k122_main.json'),
        estimates_k122=est,
        rho_k121=rho_k121,
        rho_k122=rho_k122,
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

GC = json.load(open('analysis/k123_gatecalc.json'))['gatecalc']
SIZE_BAR = GC['bar_count']

# ---------------- K036 engine, imported verbatim ----------------
NAMES = [
    'valid_masks', 'scores_w', 'colrank_p', 'null_scores_w', 'minp_pooled_detail',
    'fixed_p', 'bh', 'binom_upper', 'group_ranges', '_fill', 'plant_within_m',
    'run_scan', 'fam_hits', 'bh_insert', 'mean'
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

K = 10000
Q = 0.05
CHUNK = 1000
R_NULL = 5
MS = (4, 6, 8)
WALL = 560
SMOKE = False
_valid_cache = {}
K033_F1 = K121_F1
K035_F1 = K122_F1

ENG = extract(K036_TOOL, NAMES)
for s in ENG:
    exec(s, globals())
_src = open(K036_TOOL).read()
STAGE_SRC = '# Stage 1: real scan (fixed K)' + _src.split('# Stage 1: real scan (fixed K)')[1].split("res = dict(")[0]
res['import'] = dict(
    k036_tool_sha=sha(K036_TOOL),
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
    r = subprocess.run(['python3', os.path.abspath(K036_TOOL), os.path.abspath(OKR_DB)],
                       cwd=tmp, capture_output=True, text=True, timeout=590)
    if r.returncode:
        stop('K036 tool failed: ' + r.stderr[-500:])
    new = json.load(open(tmp + '/analysis/k036_results.json'))
    old = json.load(open('analysis/k036_results.json'))
    diffs = []
    def cmp(a, b, path):
        if isinstance(a, dict):
            if not isinstance(b, dict):
                diffs.append(path)
                return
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

# ---------------- KFG data (K077/K099/K119/K120/K121/K122 loader, no R5 mask) ----------------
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
    s_per_scan = (time.time() - t0) * len(data) / len(sm)
    # 1 real + 5 null = 6 scans of 524 + 3*147/524 (~0.84) scans for power => ~6.84 scans
    res['smoke'] = dict(
        khipus=len(sm),
        secs_scan=round(time.time() - t0, 1),
        est_secs_per_full_scan=round(s_per_scan, 1),
        est_secs_full_main=round(s_per_scan * 6.84, 1),
    )
    dump()
    print('smoke', res['smoke'], flush=True)
    sys.exit(0)

if STAGE == 'main':
    os.makedirs(SCRATCH + '/main/analysis', exist_ok=True)
    os.chdir(SCRATCH + '/main')
    lab = lambda r: r['okr'] + '/' + r['inv']
    t0 = time.time()
    exec(STAGE_SRC, globals())
    os.chdir(HERE)
    res.update(
        real=dict(hits=real_h, overlap=overlap, boundary=boundary),
        calibration=dict(
            fpr=fpr,
            bh_hits_per_null_corpus=bh_calib,
            bh_gate_pass=bh_gate,
            n_null_corpora=len(null_reps),
            null_hit_lists=[rep['hits'] for rep in null_reps],
        ),
        power=power,
        power_khipus_reached=power_reached,
        power_capped=capped,
        decision=dict(
            gate_F1=gate_F1,
            m_star_large=mstar_large,
            verdict=verdict,
            reference_list_adopted=bool(gate_F1),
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
    f0 = json.load(open('analysis/k123_f0.json'))
    mn = json.load(open('analysis/k123_main.json'))
    if not f0['f0']['pass_']:
        stop('F0 failed: all labels NOT TESTABLE')
    real = mn['rows']
    nulls = mn['null_rows']
    prow = mn['power_rows']

    # Recompute calibration from stored null rows
    bh_calib = {'F1': [len(fam_hits(rows)['F1']) for rows in nulls]}
    bh_gate = {'F1': int(sum(x > 0 for x in bh_calib['F1'])) <= 1}

    fpr = {}
    for s in ('large', 'pop') + tuple(st for st in STRATA if st != 'large'):
        ps_ = [row['p_D5w'] for rows in nulls for row in rows
               if (s == 'pop' and row['khipu_id'] in pop_ids) or row['stratum'] == s]
        x = int(sum(p <= 0.05 for p in ps_))
        n = len(ps_)
        bu = binom_upper(x, n) if n else float('nan')
        fpr[s] = dict(n=n, x=x, fpr=round(x / n, 4) if n else None,
                      binom_p_above=bu, gate_pass=bool(n and bu >= 0.05))

    pop_x = fpr['pop']['x']
    pop_n = fpr['pop']['n']
    g_size_pass = bool(len(nulls) == R_NULL and pop_n == 5 * len(pop_ids) and pop_x <= SIZE_BAR)

    gate_F1 = bool(bh_gate['F1'] and fpr['pop']['gate_pass'] and fpr['large']['gate_pass']
                   and len(nulls) == R_NULL)

    real_h = fam_hits(real)
    f1_set = set(real_h['F1'])
    okr14_present = sorted(OKR_K036_14 & f1_set)
    okr14_missing = sorted(OKR_K036_14 - f1_set)
    union_adapt = K121_F1 | K122_F1
    only_k121 = sorted(K121_F1 - f1_set)
    only_k122 = sorted(K122_F1 - f1_set)
    only_k123 = sorted(f1_set - union_adapt)

    power = {'large': {}}
    for m in MS:
        rr = [r for r in prow if r['m'] == m]
        power['large'][str(m)] = dict(
            n=len(rr),
            hits_bh=int(sum(bool(r['bh_F1']) for r in rr)),
            p05=round(float(np.mean([r['p_D5w'] <= 0.05 for r in rr])), 4) if rr else None,
            bh_F1=round(float(np.mean([r['bh_F1'] for r in rr])), 4) if rr else None,
        )
    ok = [m for m in MS if power['large'][str(m)]['n'] >= 30 and (power['large'][str(m)]['bh_F1'] or 0) >= 0.5]
    mstar_large = min(ok) if ok else None

    if not g_size_pass:
        labels = dict(H1='NOT TESTABLE', H2a='NOT TESTABLE', H2b='NOT TESTABLE', H3='NOT TESTABLE')
    else:
        labels = dict(
            H1='REPLICATED' if gate_F1 else 'NOT REPLICATED',
            H2a='REPLICATED' if (gate_F1 and len(okr14_missing) == 0) else 'NOT REPLICATED',
            H2b='REPLICATED' if (gate_F1 and len(only_k121) == 0 and len(only_k122) == 0) else 'NOT REPLICATED',
            H3='REPLICATED' if (gate_F1 and mstar_large == 6) else 'NOT REPLICATED',
        )

    res['decision'] = dict(
        f0_pass=True,
        g_size_match=dict(pop_x=pop_x, pop_n=pop_n, bar=SIZE_BAR, pass_=g_size_pass),
        gate_F1=gate_F1,
        bh_calib=bh_calib,
        bh_gate=bh_gate,
        fpr=fpr,
        n_F1=len(f1_set),
        F1=sorted(f1_set),
        okr14_present=okr14_present,
        okr14_missing=okr14_missing,
        only_K121=only_k121,
        only_K122=only_k122,
        only_K123=only_k123,
        power=power,
        m_star_large=mstar_large,
        power_khipus_reached=mn['power_khipus_reached'],
        power_capped=mn['power_capped'],
        labels=labels,
    )
    dump()
    print(json.dumps(res['decision'], indent=1, default=float), flush=True)
