#!/usr/bin/env python3
"""K119 - KFG re-audit (README line 9 queue head): K031 verbatim on the pinned KFG data layer.
K031 = D5 (unrestricted adjacent-sum windows) vs D5w (same score, windows inside one cord group) on shared plants and nulls;
primary stratum = largest third by pendant count of khipus with >= 2 groups of size >= 4; dev (K 300) then eval (fresh seed, K 500);
adopt D5w iff on the large stratum in eval: FPR <= 0.05, mean(A_within, B_within) gain >= 0.03, exact McNemar p < 0.05.
Pre-registered in case-file/K119-kfg-k031-within-group-windows.md.
Engine: K031's functions imported VERBATIM from tools/k031_within_group_windows.py by AST extraction (sha256 recorded; the K031 tool
is not edited), and K031's decision lines copied verbatim into decide(). KFG pendants + CordGroups spans: the K077/K099 loader
(no R5 mask: K031 has none). Recording only: per-test p rows are stored; no extra random draws in pipeline.
Stages (run from expeditions/khipu):
  smoke     values shuffled within each khipu (seed 1): shape and timing only, prints no rate; output outside the repo
  f0        runs the unedited K031 tool on the OKR in a scratch dir; every field of analysis/k031_results.json except secs must match
  pipeline  KFG: K031 dev (seed 6605, K 300) + eval (seed 6606, K 500)
  size      KFG: NCOPY fresh shuffled copies per large-stratum khipu, K 500 fresh nulls each, FPR of D5 and D5w (seed 6607); G-SIZE-MATCH
  decide    recomputes rates, gain, McNemar and adoption from stored per-test rows and applies the frozen labels
Seeds: 6605 dev, 6606 eval, 6607 size; next free 6608."""
import sqlite3, sys, json, time, os, re, glob, hashlib, zipfile, ast, subprocess, shutil
import numpy as np, xml.etree.ElementTree as ET
from collections import defaultdict
from math import comb
T0 = time.time(); t0 = T0; STAGE = sys.argv[1]
KFG_DB = '/workspace/kfg/kfg_20261111.db'; XLSX = '/workspace/kfg/xlsx'; OKR_DB = 'data/khipu.db'
KFG_SHA = '582e548d2bbf04402a01a8446d32268967afeb480330feb47c3a90756742994d'
OKR_SHA = '607913034a0f478c5c792025d0c3cab8a9a8f05223ed6bc9c2990122a8c1c4db'
K031_TOOL = 'tools/k031_within_group_windows.py'
KMAX = 12; TCAP = 270; WALL = 560
SEEDS = dict(dev=6605, eval=6606, size=6607); NEXT_FREE = 6608
NCOPY = int(os.environ.get('K119_NCOPY', 12)); KSIZE = 500; SIZE_BAR = 0.06
OUT = dict(smoke='/workspace/voynich/k119/k119_smoke.json', f0='analysis/k119_f0.json', pipeline='analysis/k119_pipeline.json',
           size='analysis/k119_size.json', decide='analysis/k119_decision.json')[STAGE]
res = dict(stage=STAGE, design=dict(KMAX=KMAX, TCAP=TCAP, WALL=WALL, NCOPY=NCOPY, KSIZE=KSIZE, SIZE_BAR=SIZE_BAR, seeds=SEEDS, next_free=NEXT_FREE))
def dump(): res['secs'] = round(time.time() - T0, 1); json.dump(res, open(OUT, 'w'), indent=1, default=float)
def stop(why): res['stopped'] = why; dump(); print('STOP:', why, flush=True); sys.exit(1)
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

# ---------------- K031 engine, imported verbatim ----------------
NAMES = ['window_ok', 'scores', 'colrank_p', 'pvals_pair', 'perm', 'group_ranges', 'plant_unrestricted', 'plant_within',
         'mcnemar', 'rate', 'stage', 'summarise', 'paired_hits']
def extract(path, names):
    src = open(path).read(); tree = ast.parse(src); out = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in names: out[node.name] = ast.get_source_segment(src, node)
    missing = [n for n in names if n not in out]
    if missing: sys.exit(f'verbatim import failed: {missing}')
    return [out[n] for n in names]
ENG = extract(K031_TOOL, NAMES)
for s in ENG: exec(s, globals())
res['import'] = dict(k031_tool_sha=sha(K031_TOOL), engine_sha=hashlib.sha256('\n\n'.join(ENG).encode()).hexdigest())

if STAGE == 'f0':
    if sha(OKR_DB) != OKR_SHA: stop('OKR hash mismatch')
    tmp = '/workspace/voynich/k119/f0run'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp + '/analysis')
    r = subprocess.run(['python3', os.path.abspath(K031_TOOL), os.path.abspath(OKR_DB)], cwd=tmp, capture_output=True, text=True, timeout=590)
    if r.returncode: stop('K031 tool failed: ' + r.stderr[-500:])
    new = json.load(open(tmp + '/analysis/k031_results.json')); old = json.load(open('analysis/k031_results.json'))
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
    res['f0'] = dict(diffs=diffs[:50], n_diffs=len(diffs), pass_=len(diffs) == 0, okr_sha=OKR_SHA)
    dump(); print('F0', 'PASS' if not diffs else f'FAIL {len(diffs)} diffs', flush=True); sys.exit(0)

# ---------------- KFG data (K077/K099 loader, no R5 mask) ----------------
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
data = []   # K031's tuple: (khid, values, gids, n_groups_ge4, n_groups)
for khn in sorted(groups):
    spans = groups[khn]; v = np.array([x for _, x in pend[khn]], np.int64)
    if (v > 0).sum() < 10: continue
    g = np.empty(len(v), np.int32)
    for gi, (a, b) in enumerate(spans): g[a - 1:b] = gi
    sizes = [b - a + 1 for a, b in spans]
    data.append((khn, v, g, sum(1 for s in sizes if s >= 4), len(sizes)))
# K031's population lines, verbatim
pop = [(k, v, g, n4, ng) for k, v, g, n4, ng in data if n4 >= 2]
pop_sizes = np.array([len(v) for _, v, _, _, _ in pop])
t1, t2 = np.quantile(pop_sizes, [1 / 3, 2 / 3]) if len(pop) else (0, 0)
large_ids = {k for k, v, _, _, _ in pop if len(v) > t2}
mid_ids = {k for k, v, _, _, _ in pop if t1 < len(v) <= t2}
small_ids = {k for k, v, _, _, _ in pop if len(v) <= t1}
res['corpus'] = dict(n_xlsx=len(glob.glob(f'{XLSX}/*.xlsx')), xlsx_hash_mismatch=len(g0_bad), partition_fail=len(g1_bad), n_partitioned=len(groups),
                     n_eligible=len(data), n_pop=len(pop), n_large=len(large_ids), size_thirds=[float(t1), float(t2)],
                     large_pendants=[int(min((len(v) for k, v, *_ in pop if k in large_ids), default=0)), int(max((len(v) for k, v, *_ in pop if k in large_ids), default=0))])
print('corpus', json.dumps(res['corpus']), flush=True)

def rows(rec): return {d: {lab: [[kid, float(p)] for kid, p in lst] for lab, lst in labs.items()} for d, labs in rec.items()}

if STAGE == 'smoke':
    r1 = np.random.default_rng(1); data = [(a, r1.permutation(v), g, n4, ng) for a, v, g, n4, ng in data]
    ts = time.time(); rec, done = stage(1, 50); res['smoke'] = dict(khipus=done, secs_K50=round(time.time() - ts, 1))
    big = [d for d in data if d[0] in large_ids][:5]; ts = time.time()
    for khid, v, g, *_ in big: pvals_pair(r1.permutation(v), perm(r1, v, 500), g)
    res['smoke']['secs_5large_K500'] = round(time.time() - ts, 1); dump(); print('smoke', res['smoke'], flush=True); sys.exit(0)

if STAGE == 'pipeline':
    dev_rec, ndev = stage(SEEDS['dev'], 300); res['dev'] = summarise(dev_rec, ndev); res['dev_rows'] = rows(dev_rec); dump()
    print('dev done', ndev, flush=True)
    ev_rec, nev = stage(SEEDS['eval'], 500); res['eval'] = summarise(ev_rec, nev); res['eval_rows'] = rows(ev_rec); dump()
    print('eval done', nev, flush=True); sys.exit(0)

if STAGE == 'size':
    rng = np.random.default_rng(SEEDS['size']); out = {d: [] for d in ('D5', 'D5w')}; done = 0; ts = time.time()
    for khid, v, g, n4, ng in data:
        if khid not in large_ids: continue
        for _ in range(NCOPY):
            x = rng.permutation(v); p = pvals_pair(x, perm(rng, x, KSIZE), g)
            for d in out: out[d].append([khid, float(p[d])])
        done += 1
        if time.time() - ts > WALL: print('wall cap at', done, flush=True); break
    res['size'] = dict(khipus_reached=done, n_large=len(large_ids), rows=out,
                       fpr={d: float(np.mean([p <= 0.05 for _, p in out[d]])) for d in out}); dump()
    print('size done', done, flush=True); sys.exit(0)

if STAGE == 'decide':
    pl = json.load(open('analysis/k119_pipeline.json')); sz = json.load(open('analysis/k119_size.json'))
    ev_rec = {d: {lab: [(kid, p) for kid, p in lst] for lab, lst in labs.items()} for d, labs in pl['eval_rows'].items()}
    def lr(det, lab): return rate([p for kid, p in ev_rec[det][lab] if kid in large_ids])
    # K031 decision lines, verbatim in substance (rates recomputed from rows, not read from summaries)
    aw, a5, _ = paired_hits(ev_rec, 'A_within', large_ids)
    bw, b5, _ = paired_hits(ev_rec, 'B_within', large_ids)
    mc, n10, n01 = mcnemar(np.concatenate([aw, bw]), np.concatenate([a5, b5]))
    mean_d5w = (lr('D5w', 'A_within') + lr('D5w', 'B_within')) / 2; mean_d5 = (lr('D5', 'A_within') + lr('D5', 'B_within')) / 2
    gain = mean_d5w - mean_d5; fpr_d5w = lr('D5w', 'calib')
    adopted = bool(fpr_d5w <= 0.05 and gain >= 0.03 and mc < 0.05)
    k003_bar = bool(lr('D5w', 'A_within') >= 0.80 and lr('D5w', 'B_within') >= 0.60)
    summ_ok = all(abs(lr(d, lab) - pl['eval'][d][lab + '_large']['rate_p05']) <= 1e-4 for d in ('D5', 'D5w') for lab in ('calib', 'A_within', 'B_within'))
    srows = sz['size']['rows']; sf = {d: float(np.mean([p <= 0.05 for _, p in srows[d]])) for d in srows}
    gate = bool(sf['D5'] <= SIZE_BAR and sf['D5w'] <= SIZE_BAR)
    H1 = ('NOT TESTABLE (G-SIZE-MATCH failed)' if not gate else 'REPLICATED') if adopted else 'NOT REPLICATED'
    H2 = 'REPLICATED' if not k003_bar else 'NOT REPLICATED'
    H3 = 'REPLICATED' if (gate and n10 > n01 and mc < 0.05) else ('NOT TESTABLE (G-SIZE-MATCH failed)' if not gate else 'NOT REPLICATED')
    res['decision'] = dict(fpr_D5w_large=fpr_d5w, fpr_D5_large=lr('D5', 'calib'), A_within_D5w=lr('D5w', 'A_within'), B_within_D5w=lr('D5w', 'B_within'),
                           A_within_D5=lr('D5', 'A_within'), B_within_D5=lr('D5', 'B_within'), mean_D5w=mean_d5w, mean_D5=mean_d5, gain=gain,
                           d5w_only=n10, d5_only=n01, mcnemar_p=mc, n_A=int(len(aw)), n_B=int(len(bw)), adopted=adopted, k003_bar_met=k003_bar,
                           summaries_agree=summ_ok, size_fpr=sf, size_n=len(srows['D5']), size_khipus=sz['size']['khipus_reached'], G_SIZE_MATCH=gate,
                           labels=dict(H1=H1, H2=H2, H3=H3))
    dump(); print(json.dumps(res['decision'], indent=1, default=float), flush=True)
