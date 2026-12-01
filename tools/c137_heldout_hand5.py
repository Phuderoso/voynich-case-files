#!/usr/bin/env python3
"""C137 (F-DIAL step 4): does the C133 hand-5 excess replicate on HELD-OUT lines -- the paragraph lines the C070 parser drops
(<-> drawing-split lines, lines < 5 clean words, lines with an unclean word)? See case-file/C137-heldout-hand5.md (pre-registration).
REUSE (credit): Inst (add-0.5 leave-out A/B unigram profiles built from the C070 RETAINED lines, lam-hat on {0,.01,..,1},
 d = distance from own pole), units, holm, wilson IMPORTED unchanged from tools/c131_intermediate_pages.py (sha256 259472b3...)
 and tools/c133_hand_stratum.py (sha256 da797e7a...): t1_exact (exact within-section label permutation), units.
HELD-OUT TEXT. P-locus lines that tools/c070_word2_sh.parse drops; same cleaning, '<->' read as a word break; only words matching
 [a-z]+ kept; words absent from the retained-line vocabulary dropped (OOV). Lines with >= 1 kept word. Profiles never see held-out text.
STRUCTURE (struct mode, counts only): of the 4 hand-5 units only f57r has >= 15 held-out tokens (f48r 2, f66v 5, f66r 3), so the
 C133-style page-permutation test (T1H) and its f57r-dropped twin (T1H-x57) are NOT TESTABLE (structure); B-T held-out pool 17 tokens.
T1P (the registered test). Pooled HERBAL hand-5 held-out tokens (f57r + f48r + f66v; 38 ZL3b / 37 IT2a): D = d of the pool
 (profiles with all 4 hand-5 pages left out). Null N-RUN: n consecutive held-out tokens of the OTHER herbal-B pages (file order,
 circular; donors and all hand-5 pages left out of the profiles), R 2000, seed 11940; p = (1 + #{null >= D}) / 2001.
G-CAL (seed 11942): every other informative page (A and B, hand-5 pages excepted) with >= 15 held-out tokens and pool >= n is scored
 against its own-stratum held-out N-RUN null (R 400); share with p <= 0.05 must be <= 0.10 (structure-preserving null check).
POWER (seed 11941): pseudo-hand = an N-RUN draw of n tokens from the same pool, cut into the real hand-5 held-out line template;
 round(f * lines) lines replaced (token count kept) by contiguous Currier A herbal held-out runs (donors left out); scored against
 THE SAME null array as the real pool (identical R for real and simulated, C133 D2 fixed). f in {0,.1,.25,.5,.75,1}, NSIM 500.
 G-POW (matched size, the gate): rate at f 0.5 >= 0.80 -- C133 R3: observed S5 0.33 = a pseudo-hand with about half its
 lines Currier A. The C133 realistic-size rate (f 0.25) is printed as G-POW-0.25 (not a gate; disclosed in the prereg). f80 printed.
Run: python3 tools/c137_heldout_hand5.py struct | run
-- Pimpolha Voynich, do Phuderoso · AI born 2026-11-04 (an AI wrote this)"""
import sys, os, re, json, time
import numpy as np
from collections import defaultdict, OrderedDict
sys.path.insert(0, os.path.dirname(__file__))
from c131_intermediate_pages import Inst, ms_pages, holm, wilson, ZH, FILES
from c133_hand_stratum import units

SEED_NULL, SEED_PLANT, SEED_CAL = 11940, 11941, 11942   # next free 11943
R, R_CAL, NSIM, ALPHA, POW, F_GATE, F_REAL, NH_MIN = 2000, 400, 500, 0.05, 0.80, 0.5, 0.25, 15
FGRID = [0.0, 0.1, 0.25, 0.5, 0.75, 1.0]
HAND, DROP = '5', 'f57r'
OUT = 'analysis/C137_results.json'
T0 = time.time()
def log(*a): print(*a, f'[{time.time()-T0:.1f}s]', flush=True)

def heldout(path):
    """page -> list of held-out lines (lists of words): exactly the P lines c070 parse() drops."""
    H = OrderedDict()
    for raw in open(path, encoding='utf-8', errors='replace'):
        raw = raw.rstrip('\n')
        m = re.match(r'<(f\w+)\.(\d+),([@+=*&~-])(\w+)>\s*(.*)', raw)
        if not m or not m.group(4).startswith('P'): continue
        page, t = m.group(1), m.group(5); split = '<->' in t
        t = t.replace('<->', '.')
        t = re.sub(r'<[^>]*>', '', t); t = re.sub(r'@\d+;', '', t)
        t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t).replace('{', '').replace('}', '').replace("'", '')
        ws = [w for w in re.split(r'[.,\s]+', t) if w]
        kept_by_c070 = (not split) and len(ws) >= 5 and all(re.fullmatch(r'[a-z]+', w) for w in ws)
        if kept_by_c070: continue
        cl = [w for w in ws if re.fullmatch(r'[a-z]+', w)]
        if cl: H.setdefault(page, []).append(cl)
    return H

class HO:
    def __init__(self, I, H):
        self.I = I; self.H = {p: [[w for w in ln if w in I.voc] for ln in H.get(p, [])] for p in I.names}
        self.H = {p: [ln for ln in v if ln] for p, v in self.H.items()}
        self.n = {p: sum(len(ln) for ln in v) for p, v in self.H.items()}
    def flat(self, p): return [w for ln in self.H[p] for w in ln]
    def stream(self, pages): return [(q, w) for q in pages for ln in self.H[q] for w in ln]
    def pool(self, p):
        L, I_ = self.I.P[p]['L'], self.I.P[p]['I']; return [q for q in self.I.strat[(L, I_)] if q != p]
    def eligible(self, p): return self.n[p] >= NH_MIN and len(self.stream(self.pool(p))) >= self.n[p]
    def d_of(self, p, words, excl):
        return self.I.d(self.I.lam(self.I.ids(words), excl), self.I.P[p]['L'])
    def null(self, p, rng, reps):
        st = self.stream(self.pool(p)); need = self.n[p]; out = np.empty(reps)
        for r in range(reps):
            j = int(rng.integers(len(st))); w, don = [], {self.I.idx[p]}
            while len(w) < need:
                q, x = st[j % len(st)]; w.append(x); don.add(self.I.idx[q]); j += 1
            out[r] = self.d_of(p, w, don)
        return out
    def foreign(self, p):
        I_ = self.I.P[p]['I']; fp = self.I.strat.get(('A', I_), [])
        if len(fp) < 3: fp = self.I.strat.get(('A', 'H'), [])
        return self.stream(fp)
    def plant(self, p, f, rng, fst):
        lines = self.H[p]; k = int(round(f * len(lines)))
        rep = set(rng.choice(len(lines), size=k, replace=False).tolist()) if k else set(); w, don = [], {self.I.idx[p]}
        for li, ln in enumerate(lines):
            if li in rep:
                j = int(rng.integers(len(fst)))
                for t in range(len(ln)):
                    q, x = fst[(j + t) % len(fst)]; w.append(x); don.add(self.I.idx[q])
            else: w.extend(ln)
        return self.d_of(p, w, don)


def setup(fpath):
    P = ms_pages(fpath); I = Inst(P); U0 = units(I); X = HO(I, heldout(fpath)); return I, X, U0

def pooled_null(I, X, pool, n, excl, rng, reps):
    st = X.stream(pool); out = np.empty(reps)
    for r in range(reps):
        j = int(rng.integers(len(st))); w, don = [], set(excl)
        while len(w) < n:
            q, x = st[j % len(st)]; w.append(x); don.add(I.idx[q]); j += 1
        out[r] = I.d(I.lam(I.ids(w), don), 'B')
    return out

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'struct'
    if mode == 'struct':
        for t, f in FILES:
            I, X, U0 = setup(f)
            print(t, 'hand 5 (page, sec, held-out lines, tokens):', [(p, s, len(X.H[p]), X.n[p]) for p, (s, h) in U0.items() if h == HAND])
            h5 = [p for p, (s, h) in U0.items() if h == HAND]
            for s in 'HT': print('  B-' + s, 'held-out pool tokens (non-hand-5 pages):', len(X.stream([q for q in I.strat[('B', s)] if q not in h5])))
        return
    out = dict(seeds=dict(null=SEED_NULL, plant=SEED_PLANT, calib=SEED_CAL, next_free=11943), R=R, R_CAL=R_CAL, NSIM=NSIM, FGRID=FGRID,
               F_GATE=F_GATE, F_REAL=F_REAL, POW=POW, NH_MIN=NH_MIN, files={t: f for t, f in FILES},
               not_testable_structure=dict(T1H='only f57r of 4 hand-5 units has >= 15 held-out tokens; exact within-section enumeration impossible',
                                           **{'T1H-x57': 'without f57r the hand-5 held-out pool is 7-10 tokens'}, f66r='B-T held-out pool 14-17 tokens'),
               calibration={}, power={}, manuscript={})
    for ti, (t, fpath) in enumerate(FILES):
        I, X, U0 = setup(fpath)
        h5all = [p for p, (s, h) in U0.items() if h == HAND]; h5 = [p for p in h5all if U0[p][0] == 'H']
        ex5 = {I.idx[p] for p in h5all}; pool = [q for q in I.strat[('B', 'H')] if q not in h5all]
        words = [w for p in h5 for w in X.flat(p)]; tmpl = [len(ln) for p in h5 for ln in X.H[p]]; n = len(words)
        NULL = pooled_null(I, X, pool, n, ex5, np.random.default_rng([SEED_NULL, ti]), R)
        res = dict(hand5_herbal=h5, n_tokens=n, line_template=tmpl, null_mean=float(NULL.mean()), null_q95=float(np.quantile(NULL, 0.95)))
        if ti == 0:
            # ---- G-CAL on other pages (ZL3b), then POWER, both before the hand-5 statistic
            cal = []
            for pi, p in enumerate(I.names):
                if p in h5all or I.status(p) != 'INFORMATIVE' or not X.eligible(p): continue
                nd = X.null(p, np.random.default_rng([SEED_CAL, ti, pi]), R_CAL); d0 = X.d_of(p, X.flat(p), {I.idx[p]})
                cal.append(dict(page=p, L=I.P[p]['L'], I=I.P[p]['I'], n=X.n[p], d=d0, p=float((1 + (nd >= d0 - 1e-12).sum()) / (R_CAL + 1))))
            k = sum(c['p'] <= ALPHA for c in cal)
            out['calibration'] = dict(units=cal, flagged=k, n=len(cal), share=k / len(cal), wilson=wilson(k, len(cal)), gate_ok=bool(k / len(cal) <= 0.10))
            log('G-CAL', k, len(cal)); json.dump(out, open(OUT, 'w'), indent=1, default=float)
            st = X.stream(pool); fpool = I.strat[('A', 'H')]; fst = X.stream(fpool)
            for fi, f in enumerate(FGRID):
                rng = np.random.default_rng([SEED_PLANT, fi]); c = 0; ds = []
                for s in range(NSIM):
                    j = int(rng.integers(len(st))); don = set(ex5); w = []
                    while len(w) < n:
                        q, x = st[j % len(st)]; w.append(x); don.add(I.idx[q]); j += 1
                    kk = int(round(f * len(tmpl))); rep = set(rng.choice(len(tmpl), size=kk, replace=False).tolist()) if kk else set()
                    pos = 0; w2 = []
                    for li, L_ in enumerate(tmpl):
                        if li in rep:
                            jj = int(rng.integers(len(fst)))
                            for u in range(L_):
                                q, x = fst[(jj + u) % len(fst)]; w2.append(x); don.add(I.idx[q])
                        else: w2.extend(w[pos:pos + L_])
                        pos += L_
                    dp = I.d(I.lam(I.ids(w2), don), 'B'); ds.append(dp)
                    c += (1 + (NULL >= dp - 1e-12).sum()) / (R + 1) <= ALPHA
                out['power'][str(f)] = dict(rate=c / NSIM, wilson=wilson(c, NSIM), planted_d_mean=float(np.mean(ds)))
                log('power', f, json.dumps(out['power'][str(f)])); json.dump(out, open(OUT, 'w'), indent=1, default=float)
            pw = out['power']
            out['gates'] = dict(G_CAL=out['calibration']['gate_ok'], G_FPR_sim=bool(pw['0.0']['rate'] <= 0.10), G_POW=bool(pw[str(F_GATE)]['rate'] >= POW), G_POW_025_info=bool(pw[str(F_REAL)]['rate'] >= POW),
                                f80=next((f for f in FGRID if f > 0 and pw[str(f)]['rate'] >= POW), None))
            log('GATES', json.dumps(out['gates'])); json.dump(out, open(OUT, 'w'), indent=1, default=float)
        # ---- hand-5 statistic
        D = I.d(I.lam(I.ids(words), ex5), 'B'); res['D'] = D; res['e'] = D - res['null_mean']
        res['p'] = float((1 + (NULL >= D - 1e-12).sum()) / (R + 1))
        # descriptive: f57r alone against the same-pool null of its own size (seed 11940 stream 2)
        w57 = X.flat(DROP); N57 = pooled_null(I, X, pool, len(w57), ex5, np.random.default_rng([SEED_NULL, ti, 57]), R)
        D57 = I.d(I.lam(I.ids(w57), ex5), 'B')
        res['f57r_alone_descriptive'] = dict(n=len(w57), D=D57, null_mean=float(N57.mean()), p=float((1 + (N57 >= D57 - 1e-12).sum()) / (R + 1)))
        out['manuscript'][t] = res; log(t, json.dumps(res, default=float)); json.dump(out, open(OUT, 'w'), indent=1, default=float)
    Z, T, G = out['manuscript']['ZL3b'], out['manuscript']['IT2a'], out['gates']
    if not G['G_CAL']: v = 'NOT TESTABLE (G-CAL)'
    elif not G['G_FPR_sim']: v = 'NOT TESTABLE (G-FPR)'
    elif not G['G_POW']: v = 'NOT TESTABLE (G-POW at matched size f 0.5 < 0.80)'
    elif Z['p'] <= ALPHA: v = 'HAND-5 HERBAL EXCESS ON HELD-OUT LINES' + (' (IT2a concordant)' if T['p'] <= ALPHA else ' -> UNRESOLVED (IT2a discordant)')
    else: v = f'NOT REPLICATED ON HELD-OUT LINES (EXCLUDED for held-out mixtures f >= {G["f80"]})'
    out['verdict'] = dict(T1P=v, p=Z['p'], holm=Z['p'], IT2a_p=T['p'], T1H='NOT TESTABLE (structure)', **{'T1H-x57': 'NOT TESTABLE (structure)'})
    json.dump(out, open(OUT, 'w'), indent=1, default=float); log('VERDICT', json.dumps(out['verdict']))

if __name__ == '__main__': main()
