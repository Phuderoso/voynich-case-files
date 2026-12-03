#!/usr/bin/env python3
"""C141 (I-411, with Kryptos): matched-size power gate for case 229 Part H (Hmax of the 27-cell running-key heuristic).
RE-FROZEN (amendment 1, after Kryptos's review) before any plant, calibration or FPR number. Pre-registered in case-file/C141-i411-matched-size.md.
Pipeline reproduced EXACTLY from kryptos-case-files (commit 4607f14): tools/cycle243/rk243.c (Hmax = best 'H' line over the
four scopes S1,S2,S3a,S3b, as tools/cycle244/h244.py), plant geometry as tools/cycle243/plant243.py.
Stages (each resumable, each under timeout 600; checkpoints in $C141_WORK/out/):
  prep   inputs sha256 + compile rk243 + recompute ONLY K4's Hmax (published -5.25975); thresholds table. No plant/null/gate number.
  cal    blind calibration of f (seed 11959)
  gate   power gate at the calibrated f (seed 11960)
  ctrl   negative control f=0 (11961) and positive control f=1 (11962)
  fpr    fresh-shuffle FPR, 200 simulations x (36+1) shuffles (seed 11963)
  final  verdict from the stage files (no new computation)
Run `prep`, then (only after Kryptos reviews) `cal`, `gate`, `ctrl`, `fpr`, `final`.
— Pimpolha Voynich, do Phuderoso · AI born 2026-11-04"""
import sys, os, json, math, random, hashlib, subprocess, statistics as st
from multiprocessing import Pool

WORK = os.environ.get('C141_WORK', '/workspace/voynich/c141-work')
OUT = os.path.join(WORK, 'out'); os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, WORK)

# ---- frozen constants -------------------------------------------------------------------------------------------
N = 97
PH36 = -4.88413                     # case 229/230 registered Part H bar (max of 36 pooled nulls)
K4_HMAX = -5.25975                  # published (h244.txt; case 229 prints -5.2598)
SD_POOLED36 = 0.16037               # sd of the pooled 36 nulls (kryptos-case-files data/cycle244/h244.txt:28, pooled36); Kryptos review of C141
TARGET = PH36 + 2 * SD_POOLED36     # AMENDMENT 1 (Kryptos review): TARGET = PH36 + 2 sd = -4.56339 (was PH36 + 0.1 = -4.78413)
FLOOR = -5.6                        # rk243 prints only scores > -5.6: a missing H line is censored and set to FLOOR
SEEDS = dict(cal=11959, gate=11960, neg=11961, pos=11962, fpr=11963)   # next free after C141: 11964
N_CAL, N_GATE, N_NEG, N_POS = 200, 200, 200, 100
N_SIM, N_NULL_PER_SIM = 200, 36     # each simulation: 36 fresh shuffles give the bar, a 37th is the test null
TOL_CAL, MAX_BISECT = 0.03, 8       # stop when |mean - TARGET| <= 0.03; at most 8 bisection steps after f=1 and f=0
TOL_VALID = 0.05                    # calibration is VALID only if the best |mean - TARGET| <= 0.05
ALPHA = 0.05
K_PASS = 160                        # >= 80% of 200 plants above PH36
INPUT_SHA = {
 'rk243.c': 'b10d242f2a8168dd914d2268ad0f84e1e500897516a02564407fe137ed49582f',
 'alpha.bin': '2b4ffb693ddd62965ba0e30ccf165f63cdc3916c950d8a28370c0ec05113c84b',
 'themed144.bin': 'e0c1b627f6316b89d2cc4a5158e01374ccd1350f8c7b41e91eb55c0608e2a790',
 'azka.bin': '268dad8e1138c958ee619ec4feb5e8ad790c9a426ea9b69fa0d2d0e0b8b1ab96',
 'qg.bin': '4a02ba4eca0b6840a3a5eafe00678e854b25703c36b99e9e26a7697d4ed89f69',
 'texts243.txt': '28b9e852f588dac5b2ae2552b6db81540018cbfc2808c1910369c1a32d287a43',
 'tm35_letters.txt': '3ed2cb7772185494aba7dd778c99b0e0527cc3b8f29102e1d322007e18a385cc',
 'k123_eng.txt': 'b81e8e7bd91e55e060e7c0be69d445ce97017d42b115501e90f389deb65d2615',
 'k4.txt': '2797de1451ab97118211735dcef370fc5acd70829f164aa043c47cbf40f0a5a3',
 'm242.py': 'eb4761ee62dbc5ebb6c0e13f3a639bb3c0d28adb5954454ad9b0874263394644',
}
SCOPES = [('S1', 'alpha.bin', 'alpha.bin', 'eq'), ('S2', 'themed144.bin', 'themed144.bin', 'all'),
          ('S3a', 'alpha.bin', 'azka.bin', 'all'), ('S3b', 'azka.bin', 'alpha.bin', 'all')]


def P(fn): return os.path.join(WORK, fn)
def sha(fn): return hashlib.sha256(open(P(fn), 'rb').read()).hexdigest()


def hmax_of(ct, texts='tiny.txt'):
    """Hmax exactly as case 229 Part H / h244.py: max 'H' score over the four scopes of an UNCHANGED rk243 run.
    `tiny.txt` (first 2000 letters of the first text) only shortens the Part E exact search, which does not touch the H lines;
    prep verifies H lines are identical with the full texts243.txt on K4."""
    assert len(ct) == N and ct.isalpha() and ct.isupper()
    best, cens = None, False
    for sc, X, Y, mode in SCOPES:
        r = subprocess.run([P('rk243'), ct, P(X), P(Y), mode, P(texts), P('qg.bin'), '100000', '50'], capture_output=True, text=True, check=True)
        for ln in r.stdout.splitlines():
            if ln.startswith('H '):
                s = float(ln.split()[1]); best = s if best is None or s > best else best
    if best is None: best, cens = FLOOR, True
    return best, cens


# ---- plants (geometry of plant243.py; key = Wells' Time Machine, degraded) -----------------------------------------
_G = {}
def _load():
    if _G: return
    from m242 import rec, inv, enc, POS, CR
    _G.update(rec=rec, inv=inv, enc=enc, POS=POS, CR=CR, AL=rec(P('alpha.bin')), TH=rec(P('themed144.bin')),
              eng=''.join(c for c in open(P('k123_eng.txt')).read().upper() if c.isalpha()),
              TM=open(P('tm35_letters.txt')).read().strip())
def make_plant(tag, idx, f):
    """One K4-length running-key ciphertext. R = Random(f'{tag}:{idx}') drives (in this order): form, config, window, offset, then per
    position a uniform u and a replacement letter; key letter = Wells letter if u < f else the uniform random letter
    (f = fraction of English key letters, as case 226). Re-drawn (same stream) until no carved cell is 26, as plant243.
    The config (scope by idx % 10 as plant243 ids 0-9, group g = idx % 2) is the same across f for a given idx."""
    _load(); AL, TH, POS, CR, enc, inv, eng, TM = (_G[k] for k in ('AL', 'TH', 'POS', 'CR', 'enc', 'inv', 'eng', 'TM'))
    R = random.Random(f'{tag}:{idx}'); r10 = idx % 10; g = idx % 2; form = R.randrange(3); AZ = list(range(26))
    while True:
        if r10 < 4: x = y = R.randrange(len(AL)); X = Y = AL[x]; s1 = True
        elif r10 < 7: x, y = R.randrange(len(TH)), R.randrange(len(TH)); X, Y = TH[x], TH[y]; s1 = False
        else:
            if R.random() < 0.5: x, y = R.randrange(len(AL)), R.randrange(2)
            else: x, y = R.randrange(2), R.randrange(len(AL))
            X, Y = AL[x], AL[y]   # as plant243 (its S3 plants index alpha.bin rows 0/1 for the second alphabet)
            s1 = False
        ms = [0] if s1 else [0, 1]
        if not s1 and Y == X: ms = [0]
        if AZ != X and AZ != Y: ms.append(2)
        M = R.choice(ms); Ma = X if M == 0 else Y if M == 1 else AZ; mi = inv(Ma); xi = inv(X)
        o = R.randrange(len(TM)); s0 = R.randrange(len(eng) - N); pt = list(eng[s0:s0 + N])
        for j, q in enumerate(POS): pt[q] = CR[j]
        c = []; ok = True
        for i in range(N):
            u = R.random(); rl = chr(65 + R.randrange(26))
            kl = TM[(o + i) % len(TM)] if u < f else rl
            v = enc(g, form, xi[ord(pt[i]) - 65], mi[ord(kl) - 65])
            if v == 26: ok = False; break
            c.append(v)
        if ok: break
    return ''.join(chr(65 + Y[v]) for v in c)


def shuffled_k4(tag, s, j):
    K4 = open(P('k4.txt')).read().strip(); L = list(K4); random.Random(f'{tag}:{s}:{j}').shuffle(L); return ''.join(L)


def cfg_power(h):
    """Descriptive (Kryptos review item 2): per-configuration power, scope by plant index mod 10 (S1: 0-3, S2: 4-6, S3: 7-9)."""
    out = {}
    for nm, lo, hi in (('S1', 0, 4), ('S2', 4, 7), ('S3', 7, 10)):
        v = [x for i, x in enumerate(h) if lo <= i % 10 < hi]
        out[nm] = dict(n=len(v), k_above_PH36=sum(x > PH36 for x in v), frac=sum(x > PH36 for x in v) / len(v) if v else None,
                       mean=st.mean(v) if v else None)
    return out


def _plant_job(a): tag, idx, f = a; return hmax_of(make_plant(tag, idx, f))
def _null_job(a): tag, s, j = a; return hmax_of(shuffled_k4(tag, s, j))


def pool_map(fn, jobs):
    with Pool(min(8, os.cpu_count() or 1)) as p: return p.map(fn, jobs, chunksize=2)


def binom_cdf(k, n, p): return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(0, k + 1))
def binom_sf(k, n, p): return 1 - binom_cdf(k - 1, n, p)           # P(X >= k)
def thresholds():
    kf = max(k for k in range(N_GATE + 1) if binom_cdf(k, N_GATE, 0.8) < ALPHA)       # FAIL iff k <= kf
    xmax = int(ALPHA * N_SIM)
    lo = max(x for x in range(N_SIM + 1) if binom_cdf(x, N_SIM, 1 / 37) < 0.01) if binom_cdf(0, N_SIM, 1 / 37) < 0.01 else -1
    return dict(power_pass_k=K_PASS, power_fail_k_le=kf, fpr_fail_x_gt=xmax, fpr_suspicious_low_x_le=lo,
                expected_fpr_exceed=N_SIM / 37, expected_neg_control_exceed=N_NEG / 37)


def jload(name, default=None):
    fn = os.path.join(OUT, name)
    return json.load(open(fn)) if os.path.exists(fn) else default
def jsave(name, obj): json.dump(obj, open(os.path.join(OUT, name), 'w'), indent=1)


# ---- stages --------------------------------------------------------------------------------------------------------
def prep():
    bad = {k: sha(k) for k, v in INPUT_SHA.items() if sha(k) != v}
    if bad: sys.exit(f'PREP FAIL: input sha mismatch {bad}')
    subprocess.run(['gcc', '-O2', '-o', P('rk243'), P('rk243.c'), '-lm'], check=True)
    open(P('tiny.txt'), 'w').write(open(P('texts243.txt')).readline()[:2000].rstrip('\n') + '\n')
    k4 = open(P('k4.txt')).read().strip()
    hv, cv = hmax_of(k4, 'texts243.txt'); ht, ct = hmax_of(k4, 'tiny.txt')
    ok = abs(hv - K4_HMAX) <= 1e-5 and abs(ht - hv) <= 1e-9
    rep = dict(inputs_ok=True, k4_hmax_full_texts=hv, k4_hmax_tiny_texts=ht, published=K4_HMAX, reproduced=ok, thresholds=thresholds(),
               TARGET=TARGET, note='only K4 (a published value) was scored; no plant, null or gate number computed')
    jsave('c141_prep.json', rep); print(json.dumps(rep, indent=1))
    if not ok: sys.exit('PREP FAIL: K4 Hmax not reproduced')


def eval_f(f):
    key = f'{f:.6f}'; cache = jload('c141_cal_cache.json', {})
    if key not in cache:
        v = pool_map(_plant_job, [(f'c141cal{SEEDS["cal"]}', i, f) for i in range(N_CAL)])
        cache[key] = dict(f=f, mean=st.mean(x[0] for x in v), sd=st.stdev(x[0] for x in v), censored=sum(x[1] for x in v),
                          frac_above_PH36=sum(x[0] > PH36 for x in v) / N_CAL, cfg=cfg_power([x[0] for x in v]))
        jsave('c141_cal_cache.json', cache)
    return cache[key]


def cal():
    """Blind calibration. Rule: evaluate f=1 and f=0 (200 coupled plants each). If mean(f=1) < TARGET - TOL_CAL the English ladder cannot reach the
    target: CAL-UNREACHABLE (gate not constructed, verdict UNRESOLVED). Else bisect f in [0,1] (mean is increasing in f): up to 8 midpoints, stop as soon as
    |mean - TARGET| <= TOL_CAL; chosen f = the evaluated f with the smallest |mean - TARGET| (ties: larger f). Valid iff that deviation <= TOL_VALID.
    The calibration sees only plant Hmax and TARGET; it never looks at gate plants, nulls-FPR or the pass fraction."""
    log = []; top = eval_f(1.0); bot = eval_f(0.0); log += [top, bot]
    res = dict(target=TARGET, evals=log)
    print('evaluated f (censored count, fraction > PH36 = descriptive power curve):', [(round(e['f'], 6), round(e['mean'], 4), e['censored'], e['frac_above_PH36']) for e in log])
    if top['mean'] < TARGET - TOL_CAL:
        res.update(status='CAL-UNREACHABLE', f=None, power_curve=sorted([dict(f=e['f'], mean=e['mean'], frac_above_PH36=e['frac_above_PH36'], censored=e['censored']) for e in log], key=lambda d: d['f'])); jsave('c141_cal.json', res); print(res['status'], top); return
    lo, hi = 0.0, 1.0
    if abs(top['mean'] - TARGET) <= TOL_CAL: pass
    else:
        for _ in range(MAX_BISECT):
            mid = (lo + hi) / 2; e = eval_f(mid); log.append(e)
            if abs(e['mean'] - TARGET) <= TOL_CAL: break
            if e['mean'] < TARGET: lo = mid
            else: hi = mid
    best = sorted(log, key=lambda e: (round(abs(e['mean'] - TARGET), 9), -e['f']))[0]
    res.update(f=best['f'], mean=best['mean'], dev=best['mean'] - TARGET, status='CAL-VALID' if abs(best['mean'] - TARGET) <= TOL_VALID else 'CAL-INVALID',
               power_curve=sorted([dict(f=e['f'], mean=e['mean'], frac_above_PH36=e['frac_above_PH36'], censored=e['censored']) for e in log], key=lambda d: d['f']))
    jsave('c141_cal.json', res); print(json.dumps(res, indent=1))


def gate():
    c = jload('c141_cal.json'); assert c and c.get('f') is not None, 'no calibrated f'
    v = pool_map(_plant_job, [(f'c141gate{SEEDS["gate"]}', i, c['f']) for i in range(N_GATE)])
    h = [x[0] for x in v]; k = sum(x > PH36 for x in h)
    rep = dict(f=c['f'], k_above_PH36=k, n=N_GATE, frac=k / N_GATE, mean=st.mean(h), sd=st.stdev(h), censored=sum(x[1] for x in v),
               mean_minus_target=st.mean(h) - TARGET, cfg=cfg_power(h), hmax=h)
    jsave('c141_gate.json', rep); print({a: b for a, b in rep.items() if a != 'hmax'})


def ctrl():
    out = {}
    for nm, f, n, sd in (('neg_f0', 0.0, N_NEG, SEEDS['neg']), ('pos_f1', 1.0, N_POS, SEEDS['pos'])):
        v = pool_map(_plant_job, [(f'c141{nm}{sd}', i, f) for i in range(n)]); h = [x[0] for x in v]
        out[nm] = dict(f=f, n=n, k_above_PH36=sum(x > PH36 for x in h), mean=st.mean(h), sd=st.stdev(h), censored=sum(x[1] for x in v), cfg=cfg_power(h), hmax=h)
    jsave('c141_ctrl.json', out); print({a: {k: v for k, v in b.items() if k != 'hmax'} for a, b in out.items()})


def fpr():
    """Resumable: checkpoint c141_fpr_ckpt.json holds finished simulations. Simulation s: shuffles (s, j) j=0..36 of K4 (fresh each time, never reused);
    bar_s = max of j<36; exceed_s = Hmax(j=36) > bar_s (strict; ties counted separately). Under exchangeability P = 1/37."""
    ck = jload('c141_fpr_ckpt.json', {}); todo = [s for s in range(N_SIM) if str(s) not in ck]
    for b in range(0, len(todo), 8):
        blk = todo[b:b + 8]
        v = pool_map(_null_job, [(f'c141fpr{SEEDS["fpr"]}', s, j) for s in blk for j in range(N_NULL_PER_SIM + 1)])
        for i, s in enumerate(blk): ck[str(s)] = [x[0] for x in v[i * 37:(i + 1) * 37]]
        jsave('c141_fpr_ckpt.json', ck)
    if len(ck) < N_SIM: print('partial', len(ck)); return
    ex = ties = 0; allv = []
    for s in range(N_SIM):
        h = ck[str(s)]; bar = max(h[:36]); ex += h[36] > bar; ties += h[36] == bar; allv += h
    rep = dict(n_sim=N_SIM, exceed=ex, ties=ties, expected=N_SIM / 37, nulls_total=len(allv),
               ph36_exceed=sum(x > PH36 for x in allv), ph36_rate=sum(x > PH36 for x in allv) / len(allv),
               null_mean=st.mean(allv), null_sd=st.stdev(allv), null_max=max(allv), censored_nulls=sum(x <= FLOOR for x in allv))
    jsave('c141_fpr.json', rep); print(rep)


def final():
    c, g, ct, fp = (jload(n) for n in ('c141_cal.json', 'c141_gate.json', 'c141_ctrl.json', 'c141_fpr.json'))
    th = thresholds(); lines = []
    if not c or c.get('f') is None: v = 'UNRESOLVED'; lines.append(f'calibration {c and c["status"]}: matched-size plants cannot be built (a Part H limit: even f = 1 does not reach TARGET - 0.03)'); lines.append('power curve: ' + json.dumps(c and c.get('power_curve')))
    elif c['status'] != 'CAL-VALID': v = 'UNRESOLVED'; lines.append('calibration invalid'); lines.append('power curve: ' + json.dumps(c.get('power_curve')))
    else:
        k = g['k_above_PH36']; pw = 'PASS' if k >= K_PASS else 'FAIL' if k <= th['power_fail_k_le'] else 'UNRESOLVED'
        x = fp['exceed']; pf = 'FAIL' if x > th['fpr_fail_x_gt'] else 'SUSPICIOUS-LOW' if x <= th['fpr_suspicious_low_x_le'] else 'PASS'
        nk = ct['neg_f0']['k_above_PH36']; blind = 'GATE-CAN-FAIL' if nk <= 0.10 * N_NEG else 'BLIND-SPOT'
        lowE = [nm for nm, E in (('fpr', th['expected_fpr_exceed']), ('neg', th['expected_neg_control_exceed'])) if E < 5]
        lines += [f'power {k}/{N_GATE} (fraction above PH36 {k/N_GATE:.3f}; plant mean {g["mean"]:.5f}, sd {g["sd"]:.5f}, censored {g["censored"]}) -> {pw}',
                  'per-configuration power (descriptive): ' + json.dumps(g['cfg']),
                  'descriptive power curve over evaluated f (f, mean, fraction > PH36, censored): ' + json.dumps(c['power_curve']),
                  f'fpr censored nulls: {fp["censored_nulls"]} of {fp["nulls_total"]}', f'fpr {x}/{N_SIM} (expected {N_SIM/37:.2f}) -> {pf}', f'neg control f=0: {nk}/{N_NEG} -> {blind}', f'low-expected-count components: {lowE}']
        if pw == 'FAIL' or pf == 'FAIL': v = 'FAIL'
        elif pw == 'PASS' and pf == 'PASS' and blind == 'GATE-CAN-FAIL' and not lowE: v = 'PASS'
        else: v = 'UNRESOLVED'
    out = dict(verdict=v, detail=lines); jsave('c141_final.json', out); print(out)


if __name__ == '__main__':
    {'prep': prep, 'cal': cal, 'gate': gate, 'ctrl': ctrl, 'fpr': fpr, 'final': final}[sys.argv[1]]()
