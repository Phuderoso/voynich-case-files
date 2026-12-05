#!/usr/bin/env python3
"""K108 - pre-registered recorder-convention check of K105's (R, 6) layout (README line 9, K107 open follow-up).
Question: do khipus recorded by Marcia & Robert Ascher carry K105's (R, 6) line-2 leftover whole-group totals at a higher rate
than khipus recorded by other hands, within the same museum (and, if the KFG holds enough of them, on the same physical object)?
Pre-registered in case-file/K108-kfg-recorder-convention.md. Run from expeditions/khipu.
Modes:
  fixture : hash checks + F0 (K105 hit definition via the K107 tool / K092 engine verbatim reproduces
            analysis/k105_posthoc_per_khipu.json per khipu) + F1 (exact DP null distributions = brute-force enumeration on
            synthetic strata). Counts only; reads no museum / contributor / alias field. -> analysis/k108_fixture.json
  gates   : design margins (hand x museum strata, double-record pairs; no outcome), G-PC planted positive controls,
            G-SIZE (synthetic null, seed 6563), G-POW (matched-size carrier plant, seed 6564). -> analysis/k108_gates.json
  real    : refuses unless fixture passed and gates were written; P1, P2, D real statistics, exact p, Holm(3), labels,
            descriptives. -> analysis/k108_results.json
Hit definition: NOT redefined. K107 tool (sha 8b0a8af7...) executed as a module; it hash-checks the K092 engine (2bbaebc7...) and
the pinned KFG store (582e548d...) and exposes hits_of(e) and the forms; (R, 6) = forms[k][:2] == ('R', 6), exactly as K105/K107.
Seeds: 6563 G-SIZE, 6564 G-POW; next free 6565. Pimpolha Voynich, do Phuderoso - AI born 2026-11-04."""
import hashlib, json, re, sys, time
from collections import Counter, defaultdict
from itertools import combinations
from math import comb, lcm
import numpy as np
T0 = time.time(); MODE = sys.argv[1] if len(sys.argv) > 1 else 'fixture'
K107 = 'tools/k107_kfg_k105_six_provenance.py'; K107_SHA = '8b0a8af7b71f649896ee7387c15239f315e3c90d4e7fb71a995cb8b3e8fead65'
POST = 'analysis/k105_posthoc_per_khipu.json'; POST_SHA = 'a3ae78fd2fc5e4d879c73da1ddf4f64c7ed6e0f3ee585e7edec0c045c93cfe36'
ASCHER = 'Marcia & Robert Ascher'                      # hand A = this exact Contributors string
ALPHA = 0.05; HOLM_M = 3                               # family {P1, P2, D}, m fixed at 3 even if a member is not testable
A1 = ALPHA / HOLM_M                                    # first Holm step, used by G-PC and G-POW
SEEDS = dict(size=6563, power=6564); NEXT_FREE = 6565
N_SIZE = 1000; N_POW = 500
Q_A, Q_O, B_NC = 0.30, 0.05, 0.22                      # matched-size carrier plant (see case file)
D_MIN_PAIRS = 6                                        # 0.5**6 = 0.0156 <= 0.05/3
FX = 'analysis/k108_fixture.json'; GT = 'analysis/k108_gates.json'; OUT = 'analysis/k108_results.json'
def sha(b): return hashlib.sha256(b).hexdigest()
def log(*a): print(*a, round(time.time() - T0, 1), flush=True)

# ---------------- K105 hit definition, imported (K107 tool as a module, hash-checked) ----------------
raw = open(K107, 'rb').read(); assert sha(raw) == K107_SHA, 'K107 tool changed'
assert sha(open(POST, 'rb').read()) == POST_SHA, 'K105 post hoc file changed'
_argv = sys.argv; sys.argv = ['k107', 'import']; K = {'__name__': 'k107_import', '__file__': K107}
exec(compile(raw.decode(), K107, 'exec'), K); sys.argv = _argv
ho = K['ho']; hits_of = K['hits_of']; HO = K['HO']; holm = K['holm']; known = K['known']
assert K['ALPHA'] == ALPHA and K['HOLM_M'] == HOLM_M

def per_khipu():
    """(n_k, R6_k) for every holdout khipu, K105 definition."""
    out = {}
    for e in ho:
        hk = hits_of(e)
        out[e['name']] = (len(hk), sum(1 for k in hk if (e['forms'][k][0], e['forms'][k][1]) == ('R', 6)))
    return out

# ---------------- exact null distributions (no randomness) ----------------
def subset_sum_dist(vals, a):
    """{sum: number of a-subsets of the integer list vals with that sum}."""
    dp = [Counter() for _ in range(a + 1)]; dp[0][0] = 1
    for v in vals:
        for c in range(min(a, len(vals)) - 1, -1, -1):
            for s, n in dp[c].items(): dp[c + 1][s + v] += n
    return dp[a]
def convolve(d1, d2):
    out = Counter()
    for s1, n1 in d1.items():
        for s2, n2 in d2.items(): out[s1 + s2] += n1 * n2
    return out
def exact_upper(strata, t_obs):
    """strata: list of (integer outcome list, number of A labels). Null: within each stratum the A labels are a uniform subset
    of the stratum's khipus (independent across strata). Returns (P(T >= t_obs), E[T], total count)."""
    tot = Counter({0: 1})
    for vals, a in strata: tot = convolve(tot, subset_sum_dist(vals, a))
    N = sum(tot.values()); up = sum(n for s, n in tot.items() if s >= t_obs)
    return up / N, sum(s * n for s, n in tot.items()) / N, N
def sign_upper(diffs):
    nz = [d for d in diffs if d != 0]; pos = sum(1 for d in nz if d > 0); n = len(nz)
    return (sum(comb(n, j) for j in range(pos, n + 1)) / 2 ** n if n else 1.0), pos, n

def f1_check():
    """F1: exact_upper equals brute-force enumeration over all label assignments on synthetic strata."""
    rng_free = [([0, 1, 2, 5], 2), ([3, 3, 0], 1), ([1, 0, 0, 0, 4], 3)]; cases = []; ok = True
    for t in range(0, 16):
        p, _, _ = exact_upper(rng_free, t); bf_hit = bf_n = 0
        for c0 in combinations(range(4), 2):
            for c1 in combinations(range(3), 1):
                for c2 in combinations(range(5), 3):
                    s = sum(rng_free[0][0][i] for i in c0) + sum(rng_free[1][0][i] for i in c1) + sum(rng_free[2][0][i] for i in c2)
                    bf_n += 1; bf_hit += s >= t
        ok = ok and abs(p - bf_hit / bf_n) < 1e-12; cases.append([t, p, bf_hit / bf_n])
    sp = sign_upper([1, 1, 1, -1, 0, 1]); ok = ok and abs(sp[0] - 6 / 32) < 1e-12 and sp[1:] == (4, 5)
    return dict(pass_=ok, cases=cases, sign_check=sp)

def fixture():
    post = json.load(open(POST)); want = {r['khipu']: (r['n_hits'], r['R6_hits']) for r in post['rows']}
    pk = per_khipu(); got = {k: v for k, v in pk.items() if v[0]}
    f0 = dict(per_khipu_equal=got == want, n_khipus=len(got), n=sum(v[0] for v in got.values()), R6=sum(v[1] for v in got.values()),
              holdout=len(pk))
    f0['pass'] = bool(f0['per_khipu_equal'] and (f0['n_khipus'], f0['n'], f0['R6'], f0['holdout']) == (37, 72, 33, 426))
    f1 = f1_check()
    out = dict(cycle='K108', k107_tool_sha=K107_SHA, k105_posthoc_sha=POST_SHA, k092_sha=K['K092_SHA'], kfg_sha=K['KFG_SHA'],
               tool_sha=sha(open(__file__, 'rb').read()), F0=f0, F1=f1, passed=bool(f0['pass'] and f1['pass_']),
               seeds='none in this stage; registered 6563 (G-SIZE), 6564 (G-POW); next free 6565')
    json.dump(out, open(FX, 'w'), indent=1); log('F0', f0, 'F1', f1['pass_'])

# ---------------- design (hand, museum, double records; no outcome) ----------------
def hand(c):
    c = c.strip()
    if not known(c): return None
    if c == ASCHER: return 'A'
    if 'ascher' in c.casefold(): return 'MIXED'
    return 'O'
def norm_num(x): return re.sub(r'\s+', '', x).casefold()
def design():
    db, M = K['meta_all']()
    H = {k: hand(M[k]['contributors']) for k in M}
    hosub = [k for k in HO if H[k] in ('A', 'O')]
    # double records: distinct KFG entries, both in the holdout, one A and one O, same object by (i) same known museum_name and
    # same known museum_number (normalised), or (ii) alias link (one's name or an alias token equals the other's name / alias token)
    def toks(k): return {k.casefold()} | {a.strip().casefold() for a in M[k]['aliases'].split(',') if a.strip()}
    cand = []
    names = sorted(M)
    for i, x in enumerate(names):
        for y in names[i + 1:]:
            why = []
            if known(M[x]['museum_number']) and known(M[x]['museum']) and M[x]['museum'] == M[y]['museum'] and \
               norm_num(M[x]['museum_number']) == norm_num(M[y]['museum_number']): why.append('museum+number')
            if toks(x) & toks(y): why.append('alias:' + ','.join(sorted(toks(x) & toks(y))))
            if why: cand.append(dict(a=x, b=y, why=why, hands=[H[x], H[y]], contributors=[M[x]['contributors'], M[y]['contributors']],
                                     in_holdout=[x in HO, y in HO]))
    used = set(); pairs = []
    for c in cand:   # usable pair: both in holdout, hands {A, O}; greedy by name order, each record used once
        if all(c['in_holdout']) and sorted(c['hands']) == ['A', 'O'] and not ({c['a'], c['b']} & used):
            A_ = c['a'] if c['hands'][0] == 'A' else c['b']; O_ = c['b'] if A_ == c['a'] else c['a']
            pairs.append((A_, O_)); used |= {A_, O_}
    return M, H, hosub, cand, pairs

def strata_of(keys, M, H):
    by = defaultdict(list)
    for k in keys:
        if known(M[k]['museum']): by[M[k]['museum']].append(k)
    inf = {m: v for m, v in by.items() if {H[k] for k in v} == {'A', 'O'}}
    return inf, by
def p1_strata(inf, H, NK, R6):
    L = 420   # lcm(1..7); shares R6/n as integers over 420
    assert all(L % NK[k] == 0 for v in inf.values() for k in v)
    st = [([R6[k] * (L // NK[k]) for k in v], sum(1 for k in v if H[k] == 'A')) for v in inf.values()]
    t = sum(R6[k] * (L // NK[k]) for v in inf.values() for k in v if H[k] == 'A')
    return st, t, L
def p2_strata(inf, H, R6):
    st = [([1 if R6[k] > 0 else 0 for k in v], sum(1 for k in v if H[k] == 'A')) for v in inf.values()]
    t = sum(1 for v in inf.values() for k in v if H[k] == 'A' and R6[k] > 0)
    return st, t
def run_tests(inf1, inf2, pairs, H, NK, R6):
    st1, t1, L = p1_strata(inf1, H, NK, R6); p1 = exact_upper(st1, t1) if st1 else (None, None, 0)
    st2, t2 = p2_strata(inf2, H, R6); p2 = exact_upper(st2, t2) if st2 else (None, None, 0)
    pd = sign_upper([R6[a] - R6[o] for a, o in pairs]) if pairs else (None, 0, 0)
    return dict(P1=dict(t=t1 / L, p=p1[0], mean_null=(p1[1] / L if p1[1] is not None else None)),
                P2=dict(t=t2, p=p2[0], mean_null=p2[1]), D=dict(p=pd[0], pos=pd[1], n_nonzero=pd[2]))

def plant(rng, keys, H, NK, qa, qo, b):
    R = {}
    for k in keys:
        n = NK[k]
        if n == 0: R[k] = 0; continue
        carrier = rng.random() < (qa if H[k] == 'A' else qo)
        R[k] = n if carrier else int(rng.binomial(n, b))
    return R

def gates():
    fx = json.load(open(FX)); assert fx['passed'], 'fixture failed'
    pk = per_khipu(); NK = {k: v[0] for k, v in pk.items()}
    M, H, hosub, cand, pairs = design()
    HB = [k for k in hosub if NK[k] > 0]
    inf1, by1 = strata_of(HB, M, H); inf2, by2 = strata_of(hosub, M, H)
    margins = dict(hand_counts_holdout=Counter(H[k] for k in HO), hand_counts_hit_bearing=Counter(H[k] for k in HO if NK[k] > 0),
                   P1_informative_strata={m: dict(n=len(v), A=sum(H[k] == 'A' for k in v)) for m, v in inf1.items()},
                   P1_khipus_in_informative=sum(len(v) for v in inf1.values()), P1_khipus_known_hand=len(HB),
                   P2_informative_strata={m: dict(n=len(v), A=sum(H[k] == 'A' for k in v)) for m, v in inf2.items()},
                   P2_khipus_in_informative=sum(len(v) for v in inf2.values()), P2_khipus_known_hand=len(hosub),
                   double_record_candidates=cand, D_pairs=pairs, D_n_pairs=len(pairs),
                   D_structurally_testable=len(pairs) >= D_MIN_PAIRS)
    log('margins', {k: v for k, v in margins.items() if k not in ('double_record_candidates',)})
    # G-PC: deterministic planted positive control (A carry every total on (R, 6), O none)
    R6pc = {k: (NK[k] if H.get(k) == 'A' else 0) for k in HO}
    pc = run_tests(inf1, inf2, pairs, H, NK, R6pc)
    pcpass = dict(P1=bool(pc['P1']['p'] is not None and pc['P1']['p'] <= A1), P2=bool(pc['P2']['p'] is not None and pc['P2']['p'] <= A1),
                  D=bool(len(pairs) >= D_MIN_PAIRS and pc['D']['p'] is not None and pc['D']['p'] <= A1))
    log('G-PC', pc, pcpass)
    # G-SIZE: synthetic null, carriers at the pooled rate for both hands (no hand effect), real loads / labels / strata
    keys = list(HO); nA = sum(1 for k in HB if H[k] == 'A'); qpool = (nA * Q_A + (len(HB) - nA) * Q_O) / len(HB)
    ss = np.random.SeedSequence(SEEDS['size']); rej = Counter(); cnt = Counter()
    for i, child in enumerate(ss.spawn(N_SIZE)):
        r = plant(np.random.default_rng(child), keys, H, NK, qpool, qpool, B_NC); t = run_tests(inf1, inf2, pairs, H, NK, r)
        for m in ('P1', 'P2', 'D'):
            if t[m]['p'] is not None: cnt[m] += 1; rej[m] += t[m]['p'] <= ALPHA
        if time.time() - T0 > 250: break
    size = {m: dict(rej=rej[m], n=cnt[m], rate=rej[m] / cnt[m] if cnt[m] else None, cp95=cp(rej[m], cnt[m])) for m in ('P1', 'P2', 'D')}
    sizepass = {m: bool(size[m]['n'] >= 0.9 * N_SIZE and size[m]['cp95'][0] <= ALPHA) if size[m]['n'] else None for m in size}
    log('G-SIZE', size, sizepass)
    # G-POW: matched-size carrier plant (A 0.30, O 0.05, non-carrier totals on (R, 6) w.p. 0.22), at the first Holm step 0.05/3
    ss = np.random.SeedSequence(SEEDS['power']); prej = Counter(); pcnt = Counter(); ncar = []
    for child in ss.spawn(N_POW):
        rng = np.random.default_rng(child); r = plant(rng, keys, H, NK, Q_A, Q_O, B_NC); t = run_tests(inf1, inf2, pairs, H, NK, r)
        ncar.append(sum(1 for k in HB if NK[k] >= 1 and r[k] == NK[k]))
        for m in ('P1', 'P2', 'D'):
            if t[m]['p'] is not None: pcnt[m] += 1; prej[m] += t[m]['p'] <= A1
        if time.time() - T0 > 520: break
    power = {m: dict(rej=prej[m], n=pcnt[m], rate=prej[m] / pcnt[m] if pcnt[m] else None, cp95=cp(prej[m], pcnt[m])) for m in ('P1', 'P2', 'D')}
    powpass = {m: bool(power[m]['n'] >= 0.9 * N_POW and power[m]['rate'] >= 0.80) if power[m]['n'] else False for m in power}
    log('G-POW', power, powpass)
    out = dict(cycle='K108', tool_sha=sha(open(__file__, 'rb').read()), margins=margins, G_PC=dict(result=pc, passed=pcpass),
               G_SIZE=dict(q_pool=qpool, b=B_NC, seed=SEEDS['size'], N=N_SIZE, result=size, passed=sizepass),
               G_POW=dict(q_A=Q_A, q_O=Q_O, b=B_NC, seed=SEEDS['power'], N=N_POW, alpha_step1=A1, result=power, passed=powpass,
                          mean_all_R6_khipus_hit_bearing=float(np.mean(ncar)) if ncar else None),
               seeds=dict(used=[SEEDS['size'], SEEDS['power']], next_free=NEXT_FREE), wall_s=round(time.time() - T0, 1))
    json.dump(out, open(GT, 'w'), indent=1, ensure_ascii=False, default=dict); log('gates written')

def cp(x, n):
    from scipy.stats import beta
    if not n: return [None, None]
    return [float(beta.ppf(0.025, x, n - x + 1)) if x else 0.0, float(beta.ppf(0.975, x + 1, n - x)) if x < n else 1.0]

def real():
    fx = json.load(open(FX)); gt = json.load(open(GT)); assert fx['passed'], 'fixture failed'
    assert gt['tool_sha'] == sha(open(__file__, 'rb').read()) == fx['tool_sha'], 'tool changed since gates'
    pk = per_khipu(); NK = {k: v[0] for k, v in pk.items()}; R6 = {k: v[1] for k, v in pk.items()}
    M, H, hosub, cand, pairs = design()
    assert [list(p) for p in pairs] == [list(p) for p in gt['margins']['D_pairs']]
    HB = [k for k in hosub if NK[k] > 0]
    inf1, _ = strata_of(HB, M, H); inf2, _ = strata_of(hosub, M, H)
    t = run_tests(inf1, inf2, pairs, H, NK, R6)
    excluded = {m: not (gt['G_SIZE']['passed'][m] in (True, None)) for m in ('P1', 'P2', 'D')}
    testable = {m: bool(gt['G_PC']['passed'][m] and gt['G_POW']['passed'][m] and t[m]['p'] is not None and not excluded[m]) for m in t}
    rej, adj = holm({m: t[m]['p'] if testable[m] else None for m in t})
    label = {m: ('EXCLUDED' if excluded[m] else 'NOT TESTABLE' if not testable[m] else 'SUPPORTED' if rej[m] else 'NO-SIGNAL') for m in t}
    # descriptives (no verdict)
    def rate(keys): n = sum(NK[k] for k in keys); r = sum(R6[k] for k in keys); return dict(khipus=len(keys), totals=n, R6=r, share=round(r / n, 4) if n else None,
                                                                                       carriers_ge1=sum(1 for k in keys if R6[k] > 0), all_R6_ge2=sum(1 for k in keys if NK[k] >= 2 and R6[k] == NK[k]))
    desc = dict(hit_bearing_by_hand={h: rate([k for k in HB if H[k] == h]) for h in ('A', 'O')},
                holdout_by_hand={h: rate([k for k in hosub if H[k] == h]) for h in ('A', 'O')},
                P1_strata_table={m: [dict(khipu=k, hand=H[k], n=NK[k], R6=R6[k]) for k in sorted(v)] for m, v in inf1.items()},
                P2_strata_table={m: dict(A=dict(n=sum(H[k] == 'A' for k in v), with_R6=sum(H[k] == 'A' and R6[k] > 0 for k in v)),
                                         O=dict(n=sum(H[k] == 'O' for k in v), with_R6=sum(H[k] == 'O' and R6[k] > 0 for k in v))) for m, v in inf2.items()},
                D_pairs=[dict(A=a, O=o, A_n=NK[a], A_R6=R6[a], O_n=NK[o], O_R6=R6[o]) for a, o in pairs],
                other_hands_hit_bearing=Counter(M[k]['contributors'] for k in HB if H[k] == 'O'))
    # unstratified exact (descriptive): one stratum = all known-hand khipus
    st1, t1, L = p1_strata({'all': HB}, H, NK, R6); st2, t2 = p2_strata({'all': hosub}, H, R6)
    desc['unstratified_P1_p'] = exact_upper(st1, t1)[0]; desc['unstratified_P2_p'] = exact_upper(st2, t2)[0]
    res = dict(cycle='K108', tests=t, testable=testable, excluded=excluded, holm_adj=adj, holm_reject=rej, label=label,
               verdicts_label={m: ('CONFIRMED' if l == 'SUPPORTED' else l) for m, l in label.items()}, alpha=ALPHA,
               multiplicity=f'Holm({HOLM_M})', descriptive=desc, seeds=dict(used=[SEEDS['size'], SEEDS['power']], next_free=NEXT_FREE),
               tool_sha=sha(open(__file__, 'rb').read()))
    json.dump(res, open(OUT, 'w'), indent=1, ensure_ascii=False, default=dict); log('labels', label, 'tests', t, 'adj', adj)

if __name__ == '__main__':
    {'fixture': fixture, 'gates': gates, 'real': real}[MODE]()
