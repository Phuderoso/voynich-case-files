#!/usr/bin/env python3
"""C162 (NEW family F-BREVITY, step 1): Zipf's law of abbreviation in the Voynich word types.

Question: are more frequent Voynich word types shorter (in EVA glyph units; cth/ckh/cph/cfh/ch/sh = 1 unit)
than chance assignment of lengths to types would give?

Statistic: Kendall tau-b between type frequency and type length over types with frequency >= MIN_OCC = 3.
Brevity predicts tau_b < 0 (left tail).
Exact null (Ferrer-i-Cancho et al. 2013 design): permute the multiset of type lengths over the types, keeping
the frequency vector. p_left = (1 + #{tau_null <= tau_obs}) / (R + 1).
Primary cells (Holm over 2, family-wise alpha 0.05, alpha_1 = 0.025):
  H1a ZL3b (split_commas=False), H1b IT2a (split_commas=False).
Gates (the real length-to-type assignment is NEVER evaluated in 'gates'):
  G0     determinism (same seed gives the same tau) and tau-b equal to an O(n^2) reference on a 300-type subsample.
  G-FPR  per cell, 200 hosts = types with lengths permuted (H0 true by construction), each tested with an
         independent R = 299 null; reject if p <= 0.025, so P(reject | H0) <= 7/300 (exact; ties make it conservative).
         Bar <= FPR_BAR rejections out of 200, with FPR_BAR the smallest b such that Bin(200, 7/300).cdf(b)^2 >= 0.95
         (joint over both FPR gates; the rate is known exactly, so the beta-binomial reduces to the binomial).
  G-POW  per cell, 200 hosts: permuted lengths, then a random PHI = 0.30 share of the types gets its own lengths
         re-assigned monotonically (most frequent -> shortest; frequency ties in random order). Bar >= 160/200 at alpha_1.
Decision: any gate fails -> NOT TESTABLE. Otherwise DETECTED if p_holm <= 0.05, else NOT DETECTED.
Caveat registered in advance: random-typing (monkey) texts also obey brevity, so DETECTED does NOT mean language.
Descriptive only (no verdict): Currier A/B, 9 natural-language references (character length), Timm-Schinner generator.
Seeds: 12101 G0, 12102 G-FPR, 12103 G-POW, 12104 REAL, 12105 DESC. Next free seed: 12106.
Usage: python3 tools/c162_brevity.py gates|real|all   -> analysis/C162_results.json
-- Pimpolha Voynich, do [REDACTED] · AI born 2026-11-04 (an AI wrote this)
"""
import sys, os, json, math, time
from collections import Counter
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import c003_position_rigidity as T

MIN_OCC = 3; R_GATE = 299; R_REAL = 1999; M_HOSTS = 200
ALPHA_FW = 0.05; ALPHA1 = 0.025; PHI = 0.30; POW_BAR = 160
SEEDS = {"G0": 12101, "G_FPR": 12102, "G_POW": 12103, "REAL": 12104, "DESC": 12105}
CELLS = [("ZL3b", "data/ZL3b-n.txt"), ("IT2a", "data/IT2a-n.txt")]

def binom_cdf(b, n, p):
    return sum(math.comb(n, k) * p**k * (1-p)**(n-k) for k in range(b+1))
P_REJ = 7/300
FPR_BAR = next(b for b in range(201) if binom_cdf(b, 200, P_REJ)**2 >= 0.95)

class Tau:
    """tau-b with frequency vector fixed; lengths permuted. O(levels*K) per evaluation."""
    def __init__(self, freqs, lens):
        self.f = np.asarray(freqs); self.l0 = np.asarray(lens)
        lv, self.lev = np.unique(self.f, return_inverse=True)
        self.L = len(lv); self.K = int(self.l0.max()) + 1; self.n = len(self.f)
        n0 = self.n*(self.n-1)/2
        t1 = sum(c*(c-1)/2 for c in Counter(self.f.tolist()).values())
        t2 = sum(c*(c-1)/2 for c in Counter(self.l0.tolist()).values())
        self.den = math.sqrt((n0-t1)*(n0-t2))
    def tau(self, lens):
        H = np.zeros((self.L, self.K)); np.add.at(H, (self.lev, lens), 1)
        below = np.vstack([np.zeros((1, self.K)), np.cumsum(H, axis=0)[:-1]])  # types with strictly lower freq
        cb = np.cumsum(below, axis=1)
        lt = np.hstack([np.zeros((self.L, 1)), cb[:, :-1]])          # lower freq & shorter
        gt = cb[:, -1:] - cb                                        # lower freq & longer
        D = float((H*(gt - lt)).sum())  # discordant minus concordant pairs (row = higher-frequency type)
        return -D/self.den
    def p_left(self, lens, R, rng):
        t = self.tau(lens); c = 0
        for _ in range(R):
            if self.tau(rng.permutation(lens)) <= t: c += 1
        return t, (1+c)/(R+1)

def tau_ref(f, l):
    s = 0
    for i in range(len(f)):
        for j in range(i+1, len(f)):
            s += np.sign(f[i]-f[j])*np.sign(l[i]-l[j])
    n0 = len(f)*(len(f)-1)/2
    t1 = sum(c*(c-1)/2 for c in Counter(list(f)).values()); t2 = sum(c*(c-1)/2 for c in Counter(list(l)).values())
    return s/math.sqrt((n0-t1)*(n0-t2))

def types_of(lines, unit_fn):
    c = Counter(w for l in lines for w in l)
    ws = sorted(w for w, k in c.items() if k >= MIN_OCC)
    return ws, np.array([c[w] for w in ws]), np.array([len(unit_fn(w)) for w in ws])

def vunits(w): return T.units(w)
def chars(w): return list(w)

def plant(tobj, lens, rng):
    l = rng.permutation(lens); n = len(l); k = int(round(PHI*n))
    idx = rng.choice(n, k, replace=False)
    order = idx[np.lexsort((rng.random(k), -tobj.f[idx]))]  # most frequent first
    l[order] = np.sort(l[idx]); return l

def run_gates(out):
    g = {"FPR_BAR": FPR_BAR, "P_REJ": P_REJ, "joint_P_pass_H0": binom_cdf(FPR_BAR, 200, P_REJ)**2}
    ok = True
    for ci, (name, path) in enumerate(CELLS):
        ws, f, l = types_of(T.voynich(path, split_commas=False), vunits)
        t = Tau(f, l)
        r0 = np.random.default_rng(SEEDS["G0"]+ci); sub = r0.choice(len(f), 300, replace=False)
        ts = Tau(f[sub], l[sub]); lp = np.random.default_rng(1).permutation(l[sub])
        g0 = abs(ts.tau(lp) - tau_ref(f[sub], lp)) < 1e-12
        a = Tau(f, l).p_left(np.random.default_rng(SEEDS["G0"]).permutation(l), 50, np.random.default_rng(7))
        b = Tau(f, l).p_left(np.random.default_rng(SEEDS["G0"]).permutation(l), 50, np.random.default_rng(7))
        g0 = g0 and a == b
        rng = np.random.default_rng(SEEDS["G_FPR"]+ci); rej = 0
        for _ in range(M_HOSTS):
            if t.p_left(rng.permutation(l), R_GATE, rng)[1] <= ALPHA1: rej += 1
        rng = np.random.default_rng(SEEDS["G_POW"]+ci); hit = 0; taus = []
        for _ in range(M_HOSTS):
            tt, p = t.p_left(plant(t, l, rng), R_GATE, rng); taus.append(tt)
            if p <= ALPHA1: hit += 1
        cell = {"n_types": int(len(f)), "G0": bool(g0), "G_FPR": rej, "G_FPR_pass": rej <= FPR_BAR,
                "G_POW": hit, "G_POW_pass": hit >= POW_BAR, "planted_tau_mean": float(np.mean(taus))}
        ok = ok and cell["G0"] and cell["G_FPR_pass"] and cell["G_POW_pass"]
        g[name] = cell; print("[GATE]", name, cell, flush=True)
    g["all_pass"] = bool(ok); out["gates"] = g; return ok

def run_real(out, gates_ok):
    res = {}
    for ci, (name, path) in enumerate(CELLS):
        ws, f, l = types_of(T.voynich(path, split_commas=False), vunits)
        t = Tau(f, l); tau, p = t.p_left(l, R_REAL, np.random.default_rng(SEEDS["REAL"]+ci))
        res[name] = {"n_types": int(len(f)), "tau_b": tau, "p_left": p}
    items = sorted(res.items(), key=lambda kv: kv[1]["p_left"]); prev = 0
    for rank, (name, r) in enumerate(items):
        pa = min(1.0, max(prev, r["p_left"]*(len(CELLS)-rank))); prev = pa
        r["p_holm"] = pa
        r["verdict"] = "NOT TESTABLE" if not gates_ok else ("DETECTED" if pa <= ALPHA_FW else "NOT DETECTED")
    out["real"] = res; print("[REAL]", res, flush=True)
    C = "data/corpora/"; desc = {}; missing = []
    G = lambda fn: T.gutenberg(C+fn) if os.path.exists(C+fn) else (missing.append(fn) or None)
    Hb = lambda fn: T.hebrew(C+fn) if os.path.exists(C+fn) else (missing.append(fn) or None)
    corp = [("Voynich-ZL3b-CurrierA", T.voynich("data/ZL3b-n.txt", split_commas=False, lang="A"), vunits),
            ("Voynich-ZL3b-CurrierB", T.voynich("data/ZL3b-n.txt", split_commas=False, lang="B"), vunits),
            ("Latin-Caesar", G("pg218.txt"), chars), ("Latin-Descartes", G("pg23306.txt"), chars),
            ("Italian-Dante", G("pg1012.txt"), chars), ("Italian-Machiavelli", G("pg56498.txt"), chars),
            ("Spanish-Cervantes", G("pg2000.txt"), chars), ("English-Caesar", G("pg10657.txt"), chars),
            ("Finnish-Kalevala", G("pg7000.txt"), chars), ("Finnish-Kivi", G("pg11940.txt"), chars),
            ("Hebrew-Gen", Hb("Gen.xml"), chars)]
    if os.path.exists(C+"ts_generated_text.txt"):
        corp.append(("TS-generator", [x.split() for x in open(C+"ts_generated_text.txt", encoding="utf-8", errors="replace") if x.strip() and not x.startswith("#")], vunits))
    for i, (name, lines, fn) in enumerate(corp):
        if lines is None: continue  # reference corpus file absent on this machine (disclosed in out["descriptive_missing"])
        n = 0; cut = []
        for x in lines:  # equal-size cap: 35k tokens
            if n >= 35000: break
            cut.append(x[:35000-n]); n += len(cut[-1])
        ws, f, l = types_of(cut, fn); t = Tau(f, l)
        tau, p = t.p_left(l, 999, np.random.default_rng(SEEDS["DESC"]*100+i))
        desc[name] = {"tokens": n, "n_types": int(len(f)), "tau_b": tau, "p_left": p}
        print("[DESC]", name, desc[name], flush=True)
    out["descriptive"] = desc; out["descriptive_missing"] = missing

if __name__ == "__main__":
    stage = sys.argv[1] if len(sys.argv) > 1 else "all"; t0 = time.time()
    out = {"cycle": "C162", "family": "F-BREVITY", "seeds": SEEDS}
    ok = run_gates(out)
    if stage in ("real", "all"): run_real(out, ok)
    out["runtime_s"] = time.time()-t0
    os.makedirs("analysis", exist_ok=True)
    json.dump(out, open("analysis/C162_results.json" if stage != "gates" else "/tmp/C162_gates.json", "w"), indent=1)
