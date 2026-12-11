#!/usr/bin/env python3
"""K120 - KFG re-audit (README line 9 queue head): K032 verbatim on the pinned KFG data layer.
K032 = corpus-wide D5w scan with BH-FDR (F1 D5w on pop, F2 D5 on all, F3 D5w on all), 3 null corpora (per-stratum FPR gates at
alpha 0.05 + BH gate per family), BH-level planted power, per-stratum D5 vs D5w rule, silence rule; adaptive MC K0 1000 -> 10000.
Pre-registered in case-file/K120-kfg-k032-d5w-corpus-scan.md.
Engine: K032's functions imported VERBATIM from tools/k032_d5w_corpus_scan.py by AST extraction, and K032's stage code (from
'# Stage 1: real scan' up to the K003 comparison) exec'd VERBATIM as source text (sha256 of both recorded; the K032 tool is not edited).
The K032 post-hoc tail audit's pooled_minp is imported verbatim from tools/k032_posthoc_tail_audit.py; its loop is copied with the seed
replaced. KFG pendants + CordGroups spans: the K077/K099/K119 loader (no R5 mask, no duplicate flag).
Stages (run from expeditions/khipu):
  smoke  values shuffled (seed 1), scan of every 11th khipu: corpus shape and timing only, prints no rate; output outside the repo
  f0     runs the unedited K032 tool on the OKR in a scratch dir; every field of analysis/k032_results.json except secs must match
  main   KFG: K032 stages verbatim (scan 6608, null corpora 6609*10+r = 66090..66092, power 6610)
  tail   KFG: K032 post-hoc tail audit (asymmetric vs pooled min-p floor rate), pop[::6] x 60 copies, K 1000, seed 6611, 250 s cap
  decide recomputes gates, families, rule, silence from stored rows and applies the frozen labels
Seeds: 6608 scan, 6609 (-> 66090-66092) null corpora, 6610 power, 6611 tail; next free 6612."""
import sqlite3, sys, json, time, os, re, glob, hashlib, zipfile, ast, subprocess, shutil
import numpy as np, xml.etree.ElementTree as ET
from collections import defaultdict
from math import comb, lgamma, log, exp
T0 = time.time(); STAGE = sys.argv[1]
KFG_DB = '/workspace/kfg/kfg_20261111.db'; XLSX = '/workspace/kfg/xlsx'; OKR_DB = 'data/khipu.db'
KFG_SHA = '582e548d2bbf04402a01a8446d32268967afeb480330feb47c3a90756742994d'
OKR_SHA = '607913034a0f478c5c792025d0c3cab8a9a8f05223ed6bc9c2990122a8c1c4db'
K032_TOOL = 'tools/k032_d5w_corpus_scan.py'; TAIL_TOOL = 'tools/k032_posthoc_tail_audit.py'
SCRATCH = '/workspace/voynich/k120'
SEEDS = dict(scan=6608, null=6609, power=6610); TAIL_SEED = 6611; NEXT_FREE = 6612
TAIL_K, TAIL_COPIES, TAIL_CAP = 1000, 60, 250
HERE = os.getcwd()
OUT = dict(smoke=SCRATCH + '/k120_smoke.json', f0='analysis/k120_f0.json', main='analysis/k120_main.json',
           tail='analysis/k120_tail.json', decide='analysis/k120_decision.json')[STAGE]
OUT = os.path.join(HERE, OUT) if not OUT.startswith('/') else OUT
res = dict(stage=STAGE, design=dict(seeds=SEEDS, tail_seed=TAIL_SEED, null_corpus_seeds=[SEEDS['null'] * 10 + r for r in range(3)],
                                    next_free=NEXT_FREE, tail=dict(K=TAIL_K, copies=TAIL_COPIES, cap_s=TAIL_CAP, sel='pop[::6]')))
def dump(): res['secs'] = round(time.time() - T0, 1); json.dump(res, open(OUT, 'w'), indent=1, default=float)
def stop(why): res['stopped'] = why; dump(); print('STOP:', why, flush=True); sys.exit(1)
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

# ---------------- K032 engine, imported verbatim ----------------
NAMES = ['valid_masks', 'scores', 'colrank_p', 'null_scores', 'minp', 'adaptive_p', 'bh', 'binom_upper', 'mcnemar',
         'group_ranges', '_fill', 'plant_within', 'plant_unrestricted', 'run_scan', 'families']
def extract(path, names):
    src = open(path).read(); tree = ast.parse(src); out = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in names: out[node.name] = ast.get_source_segment(src, node)
    missing = [n for n in names if n not in out]
    if missing: sys.exit(f'verbatim import failed: {missing}')
    return [out[n] for n in names]
# K032's constants, verbatim values (SEEDS replaced by K120's fresh seeds above)
K0, KTOT, ESC = 1000, 10000, 0.01
Q = 0.05
CHUNK = 1000
TCAP = 270
R_NULL = 3
SMOKE = False
_valid_cache = {}
ENG = extract(K032_TOOL, NAMES)
for s in ENG: exec(s, globals())
_src = open(K032_TOOL).read()
STAGE_SRC = '# Stage 1: real scan' + _src.split('# Stage 1: real scan')[1].split("k003 = json.load(")[0]
(POOLED,) = extract(TAIL_TOOL, ['pooled_minp']); exec(POOLED, globals())
res['import'] = dict(k032_tool_sha=sha(K032_TOOL), engine_sha=hashlib.sha256('\n\n'.join(ENG).encode()).hexdigest(),
                     stage_src_sha=hashlib.sha256(STAGE_SRC.encode()).hexdigest(), tail_tool_sha=sha(TAIL_TOOL),
                     pooled_minp_sha=hashlib.sha256(POOLED.encode()).hexdigest())

if STAGE == 'f0':
    if sha(OKR_DB) != OKR_SHA: stop('OKR hash mismatch')
    tmp = SCRATCH + '/f0run'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp + '/analysis')
    shutil.copy('analysis/k003_corpus.json', tmp + '/analysis/k003_corpus.json')
    r = subprocess.run(['python3', os.path.abspath(K032_TOOL), os.path.abspath(OKR_DB)], cwd=tmp, capture_output=True, text=True, timeout=590)
    if r.returncode: stop('K032 tool failed: ' + r.stderr[-500:])
    new = json.load(open(tmp + '/analysis/k032_results.json')); old = json.load(open('analysis/k032_results.json'))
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
data = []   # K032's tuple: (khid, values, gids, n_ge4, n_groups)
for khn in sorted(groups):
    spans = groups[khn]; v = np.array([x for _, x in pend[khn]], np.int64)
    if (v > 0).sum() < 10: continue
    g = np.empty(len(v), np.int32)
    for gi, (a, b) in enumerate(spans): g[a - 1:b] = gi
    sizes = [b - a + 1 for a, b in spans]
    data.append((khn, v, g, sum(1 for s in sizes if s >= 4), len(sizes)))
names = {d[0]: (d[0], '') for d in data}
# K032's population / strata lines, verbatim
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

if STAGE == 'smoke':
    t0 = time.time(); r1 = np.random.default_rng(1); sm = data[::11]
    full = data; data = sm
    run_scan(1, lambda rng, v: rng.permutation(v), 'smoke')
    data = full
    res['smoke'] = dict(khipus=len(sm), secs_scan=round(time.time() - t0, 1), est_secs_per_full_scan=round((time.time() - t0) * len(data) / len(sm), 1))
    dump(); print('smoke', res['smoke'], flush=True); sys.exit(0)

if STAGE == 'main':
    os.makedirs(SCRATCH + '/main/analysis', exist_ok=True); os.chdir(SCRATCH + '/main')   # K032's scan checkpoint lands in scratch
    t0 = time.time()   # K032's wall clock starts here (after the KFG load), so the 560 s power cap measures compute only
    exec(STAGE_SRC, globals())
    os.chdir(HERE)
    res.update(scan=dict(F1_D5w_pop=hits_F1, F2_D5_all=hits_F2, F3_D5w_all=hits_F3,
                         F1_by_stratum={s: sum(1 for h in hits_F1 if stratum[h.split('/')[0]] == s) for s in STRATA},
                         n_escalated=int(sum(r['esc'] for r in real))),
               calibration=dict(fpr=fpr, bh_hits_per_null_corpus=bh_calib, bh_gate_pass=bh_gate),
               power=power, rule=rule, silence=silence, power_khipus_reached=power_reached,
               rows=real, null_rows=[rep['rows'] for rep in null_reps], power_rows=power_rows, compute_secs=round(time.time() - t0, 1))
    dump(); print(json.dumps({k: res[k] for k in ('scan', 'calibration', 'rule', 'silence')}, indent=1, default=float), flush=True); sys.exit(0)

if STAGE == 'tail':
    # K032 post-hoc tail audit loop, copied (seed 32329 -> 6611; cap from this stage's start)
    t0 = time.time()
    rng = np.random.default_rng(TAIL_SEED)
    K, COPIES = TAIL_K, TAIL_COPIES
    sel = [d for d in data if d[0] in pop_ids]
    sel = sel[::6]
    cnt = dict(asym_D5w=0, pooled_D5w=0, asym_D5=0, pooled_D5=0)
    n = 0
    for khid, v, gids, n4, ng in sel:
        for _ in range(COPIES):
            x = rng.permutation(v)
            Wo, Wow = scores(x[None]), scores(x[None], gids, True)
            n5, n5w = null_scores(rng, x, gids, K)
            cnt['asym_D5'] += minp(Wo, n5) <= 1 / (K + 1) + 1e-12
            cnt['asym_D5w'] += minp(Wow, n5w) <= 1 / (K + 1) + 1e-12
            cnt['pooled_D5'] += pooled_minp(Wo, n5) <= 1 / (K + 1) + 1e-12
            cnt['pooled_D5w'] += pooled_minp(Wow, n5w) <= 1 / (K + 1) + 1e-12
            n += 1
        if time.time() - t0 > TAIL_CAP:
            print('time cap', flush=True)
            break
    res['tail'] = dict(n_copies=n, n_khipus=len(sel), khipus_reached=n // COPIES, K=K, expected_floor_rate=1 / (K + 1),
                       floor_counts={kk: int(c) for kk, c in cnt.items()}, floor_rates={kk: c / n for kk, c in cnt.items()})
    dump(); print(json.dumps(res['tail'], indent=1), flush=True); sys.exit(0)

if STAGE == 'decide':
    f0 = json.load(open('analysis/k120_f0.json')); mn = json.load(open('analysis/k120_main.json')); tl = json.load(open('analysis/k120_tail.json'))
    if not f0['f0']['pass_']: stop('F0 failed: H1-H4 NOT TESTABLE')
    real = mn['rows']; nulls = mn['null_rows']; prow = mn['power_rows']
    # BH gate per family, recomputed from stored null rows with K032's families()/bh()
    calib = {'F1': [], 'F2': [], 'F3': []}; null_disc = []
    for r, rows in enumerate(nulls):
        g1, n1, n2, n3 = families(rows)
        calib['F1'].append(int(n1.sum())); calib['F2'].append(int(n2.sum())); calib['F3'].append(int(n3.sum()))
        null_disc += [dict(rep=r, fam='F1', khipu=g1[i]['khipu_id'], stratum=g1[i]['stratum'], n_pend=g1[i]['n_pend'], p_D5w=g1[i]['p_D5w'],
                           at_floor=bool(g1[i]['p_D5w'] <= 1 / 10001 + 1e-12)) for i in np.nonzero(n1)[0]]
        null_disc += [dict(rep=r, fam='F2', khipu=rows[i]['khipu_id'], stratum=rows[i]['stratum'], p_D5=rows[i]['p_D5'],
                           at_floor=bool(rows[i]['p_D5'] <= 1 / 10001 + 1e-12)) for i in np.nonzero(n2)[0]]
        null_disc += [dict(rep=r, fam='F3', khipu=rows[i]['khipu_id'], stratum=rows[i]['stratum'], p_D5w=rows[i]['p_D5w'],
                           at_floor=bool(rows[i]['p_D5w'] <= 1 / 10001 + 1e-12)) for i in np.nonzero(n3)[0]]
    gate = {f: int(sum(h > 0 for h in v)) <= 1 for f, v in calib.items()}
    # per-stratum FPR gates (K032 lines, recomputed)
    fpr = {}
    for det in ('D5', 'D5w'):
        fpr[det] = {}
        for s in STRATA + ('pop', 'all'):
            ps_ = [row[f'p_{det}'] for rows in nulls for row in rows if s == 'all' or (s == 'pop' and row['khipu_id'] in pop_ids) or row['stratum'] == s]
            x = int(sum(p <= 0.05 for p in ps_)); n = len(ps_); bu = binom_upper(x, n)
            fpr[det][s] = dict(n=n, x=x, fpr=x / n, binom_p_above=bu, gate_pass=bool(bu >= 0.05))
    all_gates = all(fpr[d][s]['gate_pass'] for d in fpr for s in fpr[d])
    # G-SIZE-MATCH: pooled 'all' FPR of both detectors <= SIZE_BAR_COUNT / n (bar fixed in the prereg by P(pass|H0) >= 0.95)
    nall = fpr['D5']['all']['n']; p0 = 50 / 1001
    def bcdf(x, n, p): return sum(exp(lgamma(n + 1) - lgamma(i + 1) - lgamma(n - i + 1) + i * log(p) + (n - i) * log(1 - p)) for i in range(x + 1))
    bar = next(b for b in range(nall) if bcdf(b, nall, p0) >= 0.95)
    gsm = bool(fpr['D5']['all']['x'] <= bar and fpr['D5w']['all']['x'] <= bar)
    # rule per stratum (K032 lines, recomputed)
    rule = {}
    for s in STRATA:
        rr = [r for r in prow if r['stratum'] == s and r['plant'].endswith('within')]
        a = [r['p_D5w'] <= 0.05 for r in rr]; b = [r['p_D5'] <= 0.05 for r in rr]
        mc, n10, n01 = mcnemar(a, b); gain = float(np.mean(a) - np.mean(b)) if rr else float('nan')
        testable = len(rr) >= 30
        pref = bool(testable and fpr['D5w'][s]['gate_pass'] and gain >= 0.03 and mc < 0.05)
        rule[s] = dict(n=len(rr), gain=gain, d5w_only=n10, d5_only=n01, mcnemar_p=mc, testable=testable,
                       prefer='D5w' if pref else ('not testable' if not testable else 'D5'))
    ordr = sorted(STRATA, key=lambda s: rule[s]['mcnemar_p']); m = len(ordr); run = 0.0
    for i, s in enumerate(ordr):
        run = max(run, min(1.0, (m - i) * rule[s]['mcnemar_p'])); rule[s]['holm_p'] = run
    silence = {}
    for s in STRATA:
        key = 'bh_D5w_pop' if s != 'S0' else 'bh_D5w_all'
        rr = [r for r in prow if r['stratum'] == s and r['plant'].endswith('within')]
        bp = float(np.mean([r[key] for r in rr])) if rr else None
        silence[s] = dict(bh_power_within=bp, n=len(rr), readable=bool((bp or 0) >= 0.5))
    # agreement with main-stage summaries
    agree = dict(bh_calib=calib == mn['calibration']['bh_hits_per_null_corpus'],
                 fpr=all(fpr[d][s]['x'] == mn['calibration']['fpr'][d][s]['x'] for d in fpr for s in fpr[d]),
                 rule=all(rule[s]['prefer'] == mn['rule'][s]['prefer'] for s in STRATA),
                 silence=all(abs(silence[s]['bh_power_within'] - mn['silence'][s]['bh_power_within']) <= 1e-4 for s in STRATA))
    # tail audit
    tt = tl['tail']; nt = tt['n_copies']; pf = tt['expected_floor_rate']
    tail_p = {d: binom_upper(tt['floor_counts'][f'asym_{d}'], nt, pf) for d in ('D5', 'D5w')}
    o = sorted(tail_p, key=tail_p.get); holm_t = {}; run = 0.0
    for i, d in enumerate(o):
        run = max(run, min(1.0, (2 - i) * tail_p[d])); holm_t[d] = run
    tail_pooled_p = {d: binom_upper(tt['floor_counts'][f'pooled_{d}'], nt, pf) for d in ('D5', 'D5w')}
    # frozen labels
    H1a = 'REPLICATED' if not gate['F1'] else 'NOT REPLICATED'
    H1b = 'REPLICATED' if all(holm_t[d] < 0.05 for d in holm_t) else 'NOT REPLICATED'
    H2 = 'REPLICATED' if all_gates else 'NOT REPLICATED'
    if not gsm: H3 = H4 = 'NOT TESTABLE (G-SIZE-MATCH failed)'
    else:
        H3 = 'REPLICATED' if all(rule[s]['prefer'] == 'D5w' for s in STRATA) else 'NOT REPLICATED'
        H4 = 'REPLICATED' if all(not silence[s]['readable'] for s in STRATA) else 'NOT REPLICATED'
    bp = [silence[s]['bh_power_within'] for s in STRATA]
    res['decision'] = dict(bh_hits_per_null_corpus=calib, bh_gate_pass=gate, null_discoveries=null_disc, fpr=fpr, all_fpr_gates_pass=all_gates,
                           G_SIZE_MATCH=dict(n=nall, bar_count=bar, bar_rate=bar / nall, x_D5=fpr['D5']['all']['x'], x_D5w=fpr['D5w']['all']['x'], pass_=gsm),
                           rule=rule, holm_all_strata_lt_005=all(rule[s]['holm_p'] < 0.05 for s in STRATA), silence=silence,
                           bh_power_range=[min(bp), max(bp)], tail=dict(n=nt, counts=tt['floor_counts'], binom_p_asym=tail_p, holm_asym=holm_t,
                           binom_p_pooled=tail_pooled_p, inflation={d: tt['floor_rates'][f'asym_{d}'] / pf for d in ('D5', 'D5w')}),
                           real_hits=mn['scan'], power_khipus_reached=mn['power_khipus_reached'], n_eligible=len(data), summaries_agree=agree,
                           labels=dict(H1a=H1a, H1b=H1b, H2=H2, H3=H3, H4=H4))
    dump(); print(json.dumps({kk: v for kk, v in res['decision'].items() if kk not in ('null_discoveries',)}, indent=1, default=float), flush=True)
