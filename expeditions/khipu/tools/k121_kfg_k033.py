#!/usr/bin/env python3
"""K121 - KFG re-audit (README line 9 queue head): K033 verbatim on the pinned KFG data layer.
K033 = pooled exchangeable min-p rescan of D5/D5w with BH-FDR (F1 D5w on pop, F2 D5 on all, F3 D5w on all), 5 null corpora
(per-stratum FPR gates at alpha 0.05 + BH gate <= 1 of 5 per family), BH-level planted power, per-stratum D5 vs D5w rule, silence
rule, K003 list re-derivation; adaptive MC K0 1000 -> 10000.
Pre-registered in case-file/K121-kfg-k033-pooled-minp-rescan.md.
Engine: K033's functions imported VERBATIM from tools/k033_pooled_minp_rescan.py by AST extraction, and K033's stage code (from
'# Stage 1: real scan' up to the K003 comparison 'k003 = json.load(') exec'd VERBATIM as source text (sha256 of both recorded; the
K033 tool is not edited). The K003 re-derivation is recomputed in `decide` by KH number (KFG names are KH numbers).
KFG pendants + CordGroups spans: the K077/K099/K119/K120 loader (no R5 mask, no duplicate flag).
Stages (run from expeditions/khipu):
  gatecalc  G-SIZE-MATCH bar under the beta-binomial (overdispersion from K120's published KFG null rows); no K121 data read
  smoke     values shuffled (seed 1), scan of every 11th khipu: corpus shape, named-khipu eligibility and timing only; no rate
  f0        runs the unedited K033 tool on the OKR in a scratch dir; every field of analysis/k033_results.json except secs must match
  main      KFG: K033 stages verbatim (scan 6612, null corpora 6613*10+r = 66130..66134, power 6614)
  decide    recomputes gates, families, rule, silence, K003 re-derivation from stored rows and applies the frozen labels
Seeds: 6612 scan, 6613 (-> 66130-66134) null corpora, 6614 power; next free 6615."""
import sqlite3, sys, json, time, os, re, glob, hashlib, zipfile, ast, subprocess, shutil
import numpy as np, xml.etree.ElementTree as ET
from collections import defaultdict
from math import comb, lgamma, log, exp
T0 = time.time(); STAGE = sys.argv[1]
KFG_DB = '/workspace/kfg/kfg_20261111.db'; XLSX = '/workspace/kfg/xlsx'; OKR_DB = 'data/khipu.db'
KFG_SHA = '582e548d2bbf04402a01a8446d32268967afeb480330feb47c3a90756742994d'
OKR_SHA = '607913034a0f478c5c792025d0c3cab8a9a8f05223ed6bc9c2990122a8c1c4db'
K033_TOOL = 'tools/k033_pooled_minp_rescan.py'
SCRATCH = '/tmp/k121'
SEEDS = dict(scan=6612, null=6613, power=6614); NEXT_FREE = 6615
# Frozen pre-registered gate (from the gatecalc stage, committed with the pre-registration)
P0 = 50 / 1001            # P(pooled p <= 0.05) for an exact exchangeable rank test at K0 = 1000
SIZE_BAR = None           # filled below from analysis/k121_gatecalc.json (frozen with the prereg)
# Frozen claim lists (K033 published, analysis/k033_results.json)
K033_F1 = ['KH0322', 'KH0395', 'KH0420', 'KH0428', 'KH0491', 'KH0492', 'KH0504', 'KH0506', 'KH0507', 'KH0513', 'KH0514']
K033_F1_NEW = ['KH0322', 'KH0420']
K003_RETAINED = ['KH0027', 'KH0168', 'KH0218', 'KH0359', 'KH0385', 'KH0405', 'KH0424', 'KH0428', 'KH0491', 'KH0492', 'KH0503',
                 'KH0504', 'KH0506', 'KH0507', 'KH0514']
K003_WITHDRAWN = ['KH0143', 'KH0395', 'KH0447', 'KH0478', 'KH0513']
HERE = os.getcwd()
OUT = dict(gatecalc='analysis/k121_gatecalc.json', smoke=SCRATCH + '/k121_smoke.json', f0='analysis/k121_f0.json',
           main='analysis/k121_main.json', decide='analysis/k121_decision.json')[STAGE]
OUT = os.path.join(HERE, OUT) if not OUT.startswith('/') else OUT
os.makedirs(SCRATCH, exist_ok=True)
res = dict(stage=STAGE, design=dict(seeds=SEEDS, null_corpus_seeds=[SEEDS['null'] * 10 + r for r in range(5)], next_free=NEXT_FREE))
def dump(): res['secs'] = round(time.time() - T0, 1); json.dump(res, open(OUT, 'w'), indent=1, default=float)
def stop(why): res['stopped'] = why; dump(); print('STOP:', why, flush=True); sys.exit(1)
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def lbinom(n, k): return lgamma(n + 1) - lgamma(k + 1) - lgamma(n - k + 1)

# ---------------- G-SIZE-MATCH bar under the beta-binomial (METHODS-LESSONS 15) ----------------
def bb_pmf(m, a, b):
    # beta-binomial pmf on 0..m
    return np.array([exp(lbinom(m, k) + lgamma(k + a) + lgamma(m - k + b) - lgamma(m + a + b) - (lgamma(a) + lgamma(b) - lgamma(a + b)))
                     for k in range(m + 1)])
def total_cdf(n_khipu, m, p, rho):
    # count T = sum over n_khipu khipus of BetaBinomial(m, p, rho) (rho = intra-khipu correlation); rho = 0 -> Binomial(n_khipu*m, p)
    if rho <= 0:
        pm = np.array([exp(lbinom(m, k) + k * log(p) + (m - k) * log(1 - p)) for k in range(m + 1)])
    else:
        s = 1 / rho - 1; pm = bb_pmf(m, p * s, (1 - p) * s)
    dist = np.array([1.0])
    for _ in range(n_khipu): dist = np.convolve(dist, pm)
    return np.cumsum(dist)
if STAGE == 'gatecalc':
    k120 = json.load(open('analysis/k120_main.json'))
    nulls = k120['null_rows']; ids = [r['khipu_id'] for r in nulls[0]]
    est = {}
    for det in ('D5', 'D5w'):
        c = np.array([sum(rows[i][f'p_{det}'] <= 0.05 for rows in nulls) for i in range(len(ids))], float)
        m = len(nulls); ph = c.mean() / m; s2 = c.var(ddof=1)
        rho = (s2 / (m * ph * (1 - ph)) - 1) / (m - 1)
        est[det] = dict(m=m, n=len(ids), mean_rate=ph, var=s2, rho_moment=rho)
    rho = max(0.0, max(e['rho_moment'] for e in est.values()))
    n_kh, m = len(ids), 5
    cdf = total_cdf(n_kh, m, P0, rho)
    bar = int(np.searchsorted(cdf, 0.95))   # smallest b with P(T <= b) >= 0.95
    cdf0 = total_cdf(n_kh, m, P0, 0.0); bar0 = int(np.searchsorted(cdf0, 0.95))
    res['gatecalc'] = dict(source='analysis/k120_main.json null_rows (3 KFG null corpora, asymmetric p; published K120)', source_sha=sha('analysis/k120_main.json'),
                           estimates=est, rho_used=rho, n_khipu=n_kh, copies_per_khipu=m, n=n_kh * m, p0=P0, bar_count=bar,
                           p_pass_H0_betabinomial=float(cdf[bar]), p_pass_H0_at_bar_minus_1=float(cdf[bar - 1]),
                           binomial_bar=bar0, p_pass_binomial_at_bar=float(cdf0[bar]), mean_count=n_kh * m * P0)
    dump(); print(json.dumps(res['gatecalc'], indent=1), flush=True); sys.exit(0)
GC = json.load(open('analysis/k121_gatecalc.json'))['gatecalc']; SIZE_BAR = GC['bar_count']

# ---------------- K033 engine, imported verbatim ----------------
NAMES = ['valid_masks', 'scores', 'colrank_p', 'null_scores', 'minp_asym', 'minp_pooled', 'adaptive_p', 'bh', 'binom_upper', 'mcnemar',
         'group_ranges', '_fill', 'plant_within', 'plant_unrestricted', 'run_scan', 'families']
def extract(path, names):
    src = open(path).read(); tree = ast.parse(src); out = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in names: out[node.name] = ast.get_source_segment(src, node)
    missing = [n for n in names if n not in out]
    if missing: sys.exit(f'verbatim import failed: {missing}')
    return [out[n] for n in names]
# K033's constants, verbatim values (SEEDS replaced by K121's fresh seeds above)
K0, KTOT, ESC = 1000, 10000, 0.01
Q = 0.05
CHUNK = 1000
R_NULL = 5
SMOKE = False
_valid_cache = {}
ENG = extract(K033_TOOL, NAMES)
for s in ENG: exec(s, globals())
_src = open(K033_TOOL).read()
STAGE_SRC = '# Stage 1: real scan' + _src.split('# Stage 1: real scan')[1].split("k003 = json.load(")[0]
res['import'] = dict(k033_tool_sha=sha(K033_TOOL), engine_sha=hashlib.sha256('\n\n'.join(ENG).encode()).hexdigest(),
                     stage_src_sha=hashlib.sha256(STAGE_SRC.encode()).hexdigest(), gatecalc_bar=SIZE_BAR, gatecalc_rho=GC['rho_used'])

if STAGE == 'f0':
    if sha(OKR_DB) != OKR_SHA: stop('OKR hash mismatch')
    tmp = SCRATCH + '/f0run'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp + '/analysis')
    shutil.copy('analysis/k003_corpus.json', tmp + '/analysis/k003_corpus.json')
    r = subprocess.run(['python3', os.path.abspath(K033_TOOL), os.path.abspath(OKR_DB)], cwd=tmp, capture_output=True, text=True, timeout=590)
    if r.returncode: stop('K033 tool failed: ' + r.stderr[-500:])
    new = json.load(open(tmp + '/analysis/k033_results.json')); old = json.load(open('analysis/k033_results.json'))
    diffs = []
    def cmp(a, b, path):
        if isinstance(a, dict):
            for key in set(a) | set(b):
                if path == '' and key == 'secs': continue
                if key not in a or key not in b: diffs.append(path + '/' + key); continue
                cmp(a[key], b[key], path + '/' + key)
        elif isinstance(a, list): [cmp(x, y, path + f'[{i}]') for i, (x, y) in enumerate(zip(a, b))] if len(a) == len(b) else diffs.append(path)
        elif isinstance(a, float) or isinstance(b, float):
            if not (a == b or abs(a - b) <= 1e-12 * max(abs(a), abs(b))): diffs.append(path)
        elif a != b: diffs.append(path)
    cmp(new, old, '')
    res['f0'] = dict(diffs=diffs[:50], n_diffs=len(diffs), pass_=len(diffs) == 0, okr_sha=OKR_SHA, tool_secs=new.get('secs'))
    dump(); print('F0', 'PASS' if not diffs else f'FAIL {len(diffs)} diffs', flush=True); sys.exit(0)

# ---------------- KFG data (K077/K099/K119 loader, no R5 mask) ----------------
if sha(KFG_DB) != KFG_SHA: stop('KFG hash mismatch')
k = sqlite3.connect(KFG_DB); xsha = dict(k.execute('select name, sha256 from khipu'))
PEN = re.compile(r'^p(\d+)$'); pend = defaultdict(list)
for khn, nm, v, kn in k.execute('select khipu, cord_name, value, knots from cord order by khipu, idx'):
    m = PEN.match(str(nm or ''))
    if not m: continue
    try: x = int(float(v)) if v not in (None, '') else 0
    except Exception: x = 0
    pend[khn].append((int(m.group(1)), x))
NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
GRP = re.compile(r'^[\d.]+cm group of (\d+) pendants \((\d+)-(\d+)\)'); ONE = re.compile(r'^[\d.]+cm 1 \((\d+)\)')
def sheet_strings(f, name):
    z = zipfile.ZipFile(f); wb = ET.fromstring(z.read('xl/workbook.xml'))
    i = [s.get('name') for s in wb.iter(NS + 'sheet')].index(name) + 1
    ss = [''.join(x.text or '' for x in si.iter(NS + 't')) for si in ET.fromstring(z.read('xl/sharedStrings.xml')).iter(NS + 'si')] if 'xl/sharedStrings.xml' in z.namelist() else []
    out = []
    for cc in ET.fromstring(z.read(f'xl/worksheets/sheet{i}.xml')).iter(NS + 'c'):
        vv = cc.find(NS + 'v')
        if cc.get('t') == 's' and vv is not None: out.append(ss[int(vv.text)])
        elif cc.get('t') == 'inlineStr': out.append(''.join(x.text or '' for x in cc.iter(NS + 't')))
        elif vv is not None: out.append(vv.text)
    return out
g0_bad, g1_bad, groups = [], [], {}
for f in sorted(glob.glob(f'{XLSX}/*.xlsx')):
    khn = f.split('/')[-1][:-5]
    if sha(f) != xsha.get(khn): g0_bad.append(khn); continue
    spans = []
    for s in sheet_strings(f, 'CordGroups'):
        m = GRP.match(s)
        if m: spans.append((int(m.group(2)), int(m.group(3))))
        else:
            m = ONE.match(s)
            if m: spans.append((int(m.group(1)), int(m.group(1))))
    L = pend.get(khn, []); n = len(L)
    if n and [p for p, _ in L] == list(range(1, n + 1)) and [p for a, b in spans for p in range(a, b + 1)] == list(range(1, n + 1)):
        groups[khn] = spans
    elif n: g1_bad.append(khn)
data = []   # K033's tuple (= K032's): (khid, values, gids, n_ge4, n_groups)
for khn in sorted(groups):
    spans = groups[khn]; v = np.array([x for _, x in pend[khn]], np.int64)
    if (v > 0).sum() < 10: continue
    g = np.empty(len(v), np.int32)
    for gi, (a, b) in enumerate(spans): g[a - 1:b] = gi
    sizes = [b - a + 1 for a, b in spans]
    data.append((khn, v, g, sum(1 for s in sizes if s >= 4), len(sizes)))
names = {d[0]: (d[0], '') for d in data}
# K033's population / strata lines, verbatim (identical to K032's)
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
res['corpus'] = dict(n_xlsx=len(glob.glob(f'{XLSX}/*.xlsx')), xlsx_hash_mismatch=len(g0_bad), partition_fail=len(g1_bad), n_partitioned=len(groups),
                     n_eligible=len(data), n_pop=len(pop), thirds=[float(t1), float(t2)],
                     counts={s: sum(1 for v in stratum.values() if v == s) for s in STRATA})
print('corpus', json.dumps(res['corpus']), flush=True)

def kh(h): return h.split('/')[0]
if STAGE == 'smoke':
    named = sorted(set(K033_F1 + K003_RETAINED + K003_WITHDRAWN))
    res['named'] = {n: dict(eligible=n in stratum, pop=n in pop_ids, stratum=stratum.get(n)) for n in named}
    t0 = time.time(); sm = data[::11]
    full = data; data = sm
    run_scan(1, lambda rng, v: rng.permutation(v), 'smoke')
    data = full
    res['smoke'] = dict(khipus=len(sm), secs_scan=round(time.time() - t0, 1), est_secs_per_full_scan=round((time.time() - t0) * len(data) / len(sm), 1))
    dump(); print('smoke', res['smoke'], json.dumps(res['named']), flush=True); sys.exit(0)

if STAGE == 'main':
    os.makedirs(SCRATCH + '/main/analysis', exist_ok=True); os.chdir(SCRATCH + '/main')   # K033's checkpoints land in scratch
    t0 = time.time()   # K033's wall clock starts here (after the KFG load), so the 560 s power cap measures compute only
    exec(STAGE_SRC, globals())
    os.chdir(HERE)
    res.update(scan=dict(F1_D5w_pop=hits_F1, F2_D5_all=hits_F2, F3_D5w_all=hits_F3, F1_asym_descriptive=hits_F1_asym,
                         F2_asym_descriptive=hits_F2_asym,
                         F1_by_stratum={s: sum(1 for h in hits_F1 if stratum[kh(h)] == s) for s in STRATA},
                         n_escalated=int(sum(r['esc'] for r in real))),
               calibration=dict(fpr=fpr, bh_hits_per_null_corpus=bh_calib, bh_gate_pass=bh_gate),
               power=power, rule=rule, silence=silence, power_khipus_reached=power_reached,
               rows=real, null_rows=[rep['rows'] for rep in null_reps], power_rows=power_rows, compute_secs=round(time.time() - t0, 1))
    dump(); print(json.dumps({k: res[k] for k in ('scan', 'calibration', 'rule', 'silence')}, indent=1, default=float), flush=True); sys.exit(0)

if STAGE == 'decide':
    f0 = json.load(open('analysis/k121_f0.json')); mn = json.load(open('analysis/k121_main.json'))
    if not f0['f0']['pass_']: stop('F0 failed: all labels NOT TESTABLE')
    real = mn['rows']; nulls = mn['null_rows']; prow = mn['power_rows']
    calib = {'F1': [], 'F2': [], 'F3': []}; null_disc = []
    for r, rows in enumerate(nulls):
        g1, n1, n2, n3 = families(rows)
        calib['F1'].append(int(n1.sum())); calib['F2'].append(int(n2.sum())); calib['F3'].append(int(n3.sum()))
        null_disc += [dict(rep=r, fam='F1', khipu=g1[i]['khipu_id'], stratum=g1[i]['stratum'], p_D5w=g1[i]['p_D5w']) for i in np.nonzero(n1)[0]]
        null_disc += [dict(rep=r, fam='F2', khipu=rows[i]['khipu_id'], stratum=rows[i]['stratum'], p_D5=rows[i]['p_D5']) for i in np.nonzero(n2)[0]]
        null_disc += [dict(rep=r, fam='F3', khipu=rows[i]['khipu_id'], stratum=rows[i]['stratum'], p_D5w=rows[i]['p_D5w']) for i in np.nonzero(n3)[0]]
    gate = {f: int(sum(h > 0 for h in v)) <= 1 for f, v in calib.items()}
    fpr = {}
    for det in ('D5', 'D5w'):
        fpr[det] = {}
        for s in STRATA + ('pop', 'all'):
            ps_ = [row[f'p_{det}'] for rows in nulls for row in rows if s == 'all' or (s == 'pop' and row['khipu_id'] in pop_ids) or row['stratum'] == s]
            x = int(sum(p <= 0.05 for p in ps_)); n = len(ps_); bu = binom_upper(x, n)
            fpr[det][s] = dict(n=n, x=x, fpr=x / n, binom_p_above=bu, gate_pass=bool(bu >= 0.05))
    all_gates = all(fpr[d][s]['gate_pass'] for d in fpr for s in fpr[d])
    nall = fpr['D5']['all']['n']
    gsm = bool(nall == GC['n'] and fpr['D5']['all']['x'] <= SIZE_BAR and fpr['D5w']['all']['x'] <= SIZE_BAR)
    # real families recomputed (K033's families/bh)
    f1, s1, s2, s3 = families(real)
    F1 = sorted(f1[i]['khipu_id'] for i in np.nonzero(s1)[0]); F2 = sorted(real[i]['khipu_id'] for i in np.nonzero(s2)[0])
    F3 = sorted(real[i]['khipu_id'] for i in np.nonzero(s3)[0])
    rule = {}
    for s in STRATA:
        rr = [r for r in prow if r['stratum'] == s and r['plant'].endswith('within')]
        a = [r['p_D5w'] <= 0.05 for r in rr]; b = [r['p_D5'] <= 0.05 for r in rr]
        mc, n10, n01 = mcnemar(a, b); gain = float(np.mean(a) - np.mean(b)) if rr else float('nan')
        testable = len(rr) >= 30
        pref = bool(testable and fpr['D5w'][s]['gate_pass'] and gain >= 0.03 and mc < 0.05)
        rule[s] = dict(n=len(rr), gain=gain, d5w_only=n10, d5_only=n01, mcnemar_p=mc, testable=testable,
                       prefer='D5w' if pref else ('not testable' if not testable else 'D5'))
    ordr = sorted(('small', 'mid', 'large'), key=lambda s: rule[s]['mcnemar_p']); run = 0.0
    for i, s in enumerate(ordr):
        run = max(run, min(1.0, (3 - i) * rule[s]['mcnemar_p'])); rule[s]['holm3_p'] = run
    silence = {}
    for s in STRATA:
        key = 'bh_D5w_pop' if s != 'S0' else 'bh_D5w_all'
        rr = [r for r in prow if r['stratum'] == s and r['plant'].endswith('within')]
        bp = float(np.mean([r[key] for r in rr])) if rr else None
        silence[s] = dict(bh_power_within=bp, n=len(rr), readable=bool((bp or 0) >= 0.5))
    agree = dict(bh_calib=calib == mn['calibration']['bh_hits_per_null_corpus'],
                 fpr=all(fpr[d][s]['x'] == mn['calibration']['fpr'][d][s]['x'] for d in fpr for s in fpr[d]),
                 rule=all(rule[s]['prefer'] == mn['rule'][s]['prefer'] for s in STRATA),
                 silence=all(abs(silence[s]['bh_power_within'] - mn['silence'][s]['bh_power_within']) <= 1e-4 for s in STRATA),
                 F1=F1 == sorted(kh(h) for h in mn['scan']['F1_D5w_pop']), F2=F2 == sorted(kh(h) for h in mn['scan']['F2_D5_all']))
    # K003 re-derivation by KH number; OKR-shared = khipus eligible in K033 (analysis/k033_results.json rows)
    okr = json.load(open('analysis/k033_results.json')); okr_elig = {r['okr'] for r in okr['rows']}
    k003 = json.load(open('analysis/k003_corpus.json')); k003_20 = sorted({r['okr'] for r in k003['rows'] if r['bh_sig']})
    elig = {r['khipu_id'] for r in real}
    pv = {r['khipu_id']: dict(p_D5=r['p_D5'], p_D5w=r['p_D5w'], stratum=r['stratum']) for r in real}
    F2_shared_outside_k003 = sorted(x for x in F2 if x in okr_elig and x not in k003_20)
    F2_kfg_only = sorted(x for x in F2 if x not in okr_elig)
    withdrawn_in_F2 = sorted(x for x in K003_WITHDRAWN if x in F2)
    ret_elig = [x for x in K003_RETAINED if x in elig]; ret_in = [x for x in ret_elig if x in F2]
    new_elig = [x for x in K033_F1_NEW if x in pop_ids]
    k033f1_pop = [x for x in K033_F1 if x in pop_ids]
    # frozen labels
    gt = 'NOT TESTABLE (G-SIZE-MATCH failed)'
    H1a = 'REPLICATED' if all(gate.values()) else 'NOT REPLICATED'
    H1b = 'REPLICATED' if all_gates else 'NOT REPLICATED'
    if not gsm: H2 = H3a = H3b = H4 = H5 = gt
    else:
        if not gate['F1']: H2 = 'NOT TESTABLE (F1 BH gate failed)'
        elif len(new_elig) < 2: H2 = 'NOT TESTABLE (named khipu not in KFG pop)'
        else: H2 = 'REPLICATED' if all(x in F1 for x in K033_F1_NEW) else 'NOT REPLICATED'
        if not gate['F2']: H3a = H3b = 'NOT TESTABLE (F2 BH gate failed)'
        else:
            H3a = 'REPLICATED' if (not withdrawn_in_F2 and not F2_shared_outside_k003) else 'NOT REPLICATED'
            H3b = 'REPLICATED' if len(ret_in) == len(ret_elig) and ret_elig else 'NOT REPLICATED'
        H4 = 'REPLICATED' if all(not silence[s]['readable'] for s in STRATA) else 'NOT REPLICATED'
        H5 = 'REPLICATED' if (all(rule[s]['prefer'] == 'D5w' for s in ('small', 'mid', 'large')) and rule['S0']['prefer'] == 'D5') else 'NOT REPLICATED'
    bp = [silence[s]['bh_power_within'] for s in STRATA]
    res['decision'] = dict(bh_hits_per_null_corpus=calib, bh_gate_pass=gate, null_discoveries=null_disc, fpr=fpr, all_fpr_gates_pass=all_gates,
                           G_SIZE_MATCH=dict(n=nall, bar_count=SIZE_BAR, p_pass_H0=GC['p_pass_H0_betabinomial'], x_D5=fpr['D5']['all']['x'],
                                             x_D5w=fpr['D5w']['all']['x'], pass_=gsm),
                           F1=F1, F2=F2, F3=F3, F1_by_stratum={s: sum(1 for x in F1 if pv[x]['stratum'] == s) for s in STRATA},
                           F1_vs_K033=dict(K033_in_KFG_pop=k033f1_pop, overlap=sorted(set(F1) & set(K033_F1)), K033_lost=sorted(set(k033f1_pop) - set(F1)),
                                           new_vs_K033=sorted(set(F1) - set(K033_F1)), named_new_in_F1={x: x in F1 for x in K033_F1_NEW}),
                           K003=dict(K003_20=k003_20, F2_in_K003=sorted(set(F2) & set(k003_20)), retained_eligible=ret_elig, retained_in_F2=ret_in,
                                     retained_missing=sorted(set(ret_elig) - set(ret_in)), withdrawn_in_F2=withdrawn_in_F2,
                                     F2_okr_shared_outside_K003=F2_shared_outside_k003, F2_kfg_only=F2_kfg_only),
                           named_p={x: pv.get(x) for x in sorted(set(K033_F1 + K003_RETAINED + K003_WITHDRAWN))},
                           rule=rule, silence=silence, bh_power_range=[min(bp), max(bp)],
                           power_khipus_reached=mn['power_khipus_reached'], n_eligible=len(data), n_escalated=mn['scan']['n_escalated'],
                           summaries_agree=agree, labels=dict(H1a=H1a, H1b=H1b, H2=H2, H3a=H3a, H3b=H3b, H4=H4, H5=H5))
    dump(); print(json.dumps({kk: v for kk, v in res['decision'].items() if kk not in ('null_discoveries', 'named_p')}, indent=1, default=float), flush=True)
