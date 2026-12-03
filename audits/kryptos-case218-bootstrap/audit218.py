#!/usr/bin/env python3
"""Voynich audit of Kryptos case 218 bootstrap (cycle 232 b1,b2,c,b(N); cycle 235 Hodges-Lehmann).
Half-sampling WITHOUT replacement vs her with-replacement bootstrap; planted-control coverage gate GC.
Stages:  controls232 | controls235 | real232 | real235 | compare | smoke
usage: audit218.py STAGE [--repo KCF_DIR] [--out OUTDIR] [--reps N] [--seedshift K]   (seeds fixed in prereg.md)
Seeds (prereg block 11954-11961): P1 11954, P2 11955, T(P1) 11956, T(P2) 11957, real232 11958, P3 11959, P4 11960, real235 11961."""
import sys, os, re, json, math, argparse
import numpy as np
from multiprocessing import Pool
FILES = ["direct_a", "direct_b", "bank_Q_r10", "all_Q_r10", "bank_V_a", "bank_V_b", "all_V_a", "all_V_b"]
YRE = re.compile(r"^Y model=(\w) p=(\d+) nq=(\d+) n=(\d+) pass=(\d+) max=(-?[\d.]+)")
CAL = list(range(209609, 209629)); NS = (10, 1e3, 1e5, 1e6)
STATS = ["b1", "b2", "c", "b(1e1)", "b(1e3)", "b(1e5)", "b(1e6)"]
SEED = dict(P1=11954, P2=11955, T1=11956, T2=11957, real232=11958, P3=11959, P4=11960, real235=11961)
B232, B235, REPS, NT = 1000, 2000, 200, 2000
GATE = 182

def units(prefix, d):  # verbatim logic of analyze232.units
    U = {}
    for f in FILES:
        fn = f"{d}/{prefix}_{f}.txt"
        if not os.path.exists(fn): raise SystemExit(f"missing {fn}")
        for l in open(fn):
            m = YRE.match(l)
            if not m: continue
            nq, n, mx = int(m[3]), int(m[4]), float(m[6])
            if nq < 10: continue
            u = U.setdefault(nq, [0, -99.0]); u[0] += n; u[1] = max(u[1], mx)
    return U
def load_arrays(repo):
    R = repo + "/data/cycle232/R"
    cal = [units(f"null{s}", R) for s in CAL]
    qs = sorted(set(q for U in cal for q in U)); K = len(qs); ix = {q: i for i, q in enumerate(qs)}
    N = np.zeros((20, K)); M = np.full((20, K), -99.0)
    for t, U in enumerate(cal):
        for q, (n, mx) in U.items(): N[t, ix[q]] = n; M[t, ix[q]] = mx
    return np.array(qs, float), N, M

def points(qs, N, M, order, levels):
    """design points for texts in `order`: singles then disjoint consecutive groups of g (pooled N=sum, max=max), n>=10"""
    Ns, Ms, Qs = [], [], []
    for g in levels:
        o = np.asarray(order); r = len(o) // g
        Ng = N[o[:r * g]].reshape(r, g, -1).sum(1); Mg = M[o[:r * g]].reshape(r, g, -1).max(1)
        m = Ng >= 10
        Ns.append(Ng[m]); Ms.append(Mg[m]); Qs.append(np.broadcast_to(qs, Ng.shape)[m])
    return np.concatenate(Ns), np.concatenate(Ms), np.concatenate(Qs)
def coefs(qs, N, M, order, levels):
    n, mx, q = points(qs, N, M, order, levels); x = np.log(n)
    b, *_ = np.linalg.lstsq(np.column_stack([np.ones_like(x), x, x * x, q]), mx, rcond=None)
    return np.array([b[1], b[2], b[3]] + [b[1] + 2 * b[2] * math.log(v) for v in NS])
LV_FULL = (1, 2, 5, 10, 20)
def lv_half(m): return (1,) + tuple(g for g in (2, 5, 10, 20) if g <= m)
def theta_full(qs, N, M): return coefs(qs, N, M, np.arange(20), LV_FULL)

def boot_with(qs, N, M, rng, B):   # her scheme: pick = rng.integers(0,20,20), levels 1,2,5,10,20
    out = np.empty((B, 7))
    for b in range(B): out[b] = coefs(qs, N, M, rng.integers(0, 20, 20), LV_FULL)
    return out
def boot_half(qs, N, M, rng, B, m=10):   # without replacement, m of 20 texts, random order, levels 1,2,5,10
    out = np.empty((B, 7)); lv = lv_half(m)
    for b in range(B): out[b] = coefs(qs, N, M, rng.choice(20, m, replace=False), lv)
    return out
def ci_with(bt): return np.percentile(bt, 2.5, axis=0), np.percentile(bt, 97.5, axis=0)
def ci_half(bt, th, m=10, n=20):
    d = (bt - bt.mean(0)) * math.sqrt(m / (n - m))
    return th - np.percentile(d, 97.5, axis=0), th - np.percentile(d, 2.5, axis=0)

# ---------- synthetic known-truth calibration sets
def synth_M(rng, qvec, N, kind):
    eff = rng.normal(0, 0.10, (N.shape[0], 1)); mu = -6.0 - 0.0192 * qvec[None, :]
    u = rng.random(N.shape); Nn = np.where(N > 0, N, 1.0)
    one = -np.expm1(np.log(u) / Nn)   # 1 - u^(1/N)
    if kind == "P1":
        from scipy.stats import norm
        tail = 0.12 * norm.isf(one)
    else:
        tail = -0.07 * np.log(one)
    M = mu + eff + tail
    return np.where(N > 0, M, -99.0)

def one_rep232(args):
    kind, ss, r, qs, N, T = args
    rng = np.random.default_rng(ss)
    M = synth_M(rng, qs, N, kind); th = theta_full(qs, N, M)
    bw = boot_with(qs, N, M, rng, B232); bh = boot_half(qs, N, M, rng, B232)
    lw, hw = ci_with(bw); lh, hh = ci_half(bh, th)
    return dict(cov_with=((lw <= T) & (T <= hw)).tolist(), cov_half=((lh <= T) & (T <= hh)).tolist(),
                w_with=(hw - lw).tolist(), w_half=(hh - lh).tolist(), cov_own_with=((lw <= th) & (th <= hw)).tolist(), cov_own_half=((lh <= th) & (th <= hh)).tolist())
def target(kind, seed, qs, N, nt):
    rng = np.random.default_rng(seed); acc = np.zeros(7)
    for _ in range(nt): acc += theta_full(qs, N, synth_M(rng, qs, N, kind))
    return acc / nt
def wil(k, n, z=1.959964):
    ph = k / n; d = 1 + z * z / n; c = (ph + z * z / (2 * n)) / d; h = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / d
    return [round(max(0, c - h), 4), round(min(1, c + h), 4)]
def controls232(a):
    qs, N, M0 = load_arrays(a.repo); res = {}
    for kind, sk, tk in (("P1", "P1", "T1"), ("P2", "P2", "T2")):
        T = target(kind, SEED[tk], qs, N, a.nt)
        ssq = np.random.SeedSequence(SEED[sk]).spawn(a.reps)
        with Pool(8) as p: R = p.map(one_rep232, [(kind, ssq[r], r, qs, N, T) for r in range(a.reps)])
        cw = np.array([r["cov_with"] for r in R]).sum(0); ch = np.array([r["cov_half"] for r in R]).sum(0)
        ww = np.median([r["w_with"] for r in R], 0); wh = np.median([r["w_half"] for r in R], 0)
        ow = np.array([r["cov_own_with"] for r in R]).sum(0); oh = np.array([r["cov_own_half"] for r in R]).sum(0)
        res[kind] = dict(seed=SEED[sk], seedT=SEED[tk], reps=a.reps, nT=a.nt, T=dict(zip(STATS, T.tolist())),
                         half={s: int(ch[i]) for i, s in enumerate(STATS)}, withrep={s: int(cw[i]) for i, s in enumerate(STATS)},
                         half_wilson={s: wil(int(ch[i]), a.reps) for i, s in enumerate(STATS)}, with_wilson={s: wil(int(cw[i]), a.reps) for i, s in enumerate(STATS)},
                         median_width_half={s: float(wh[i]) for i, s in enumerate(STATS)}, median_width_with={s: float(ww[i]) for i, s in enumerate(STATS)},
                         covers_own_estimate_half={s: int(oh[i]) for i, s in enumerate(STATS)}, covers_own_estimate_with={s: int(ow[i]) for i, s in enumerate(STATS)})
        print(kind, "half", res[kind]["half"], "with", res[kind]["withrep"], flush=True)
    gc = {s: all(res[k]["half"][s] >= GATE for k in res) for s in STATS}
    res["GC_pass"] = gc; json.dump(res, open(a.out + "/controls232.json", "w"), indent=1)

# ---------- HL (cycle 235)
def hl(x, y): return float(np.median(np.subtract.outer(x, y).ravel()))
def hl_ci_with(rng, Rn, Rc, B=B235):   # verbatim her scheme
    bs = [np.median(np.subtract.outer(rng.choice(Rn, len(Rn)), rng.choice(Rc, len(Rc))).ravel()) for _ in range(B)]
    return float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))
def hl_ci_half(rng, Rn, Rc, B=B235):
    n1, n2 = len(Rn), len(Rc); m1, m2 = n1 // 2, n2 // 2; th = hl(Rn, Rc)
    bs = np.array([hl(Rn[rng.choice(n1, m1, replace=False)], Rc[rng.choice(n2, m2, replace=False)]) for _ in range(B)])
    f = 0.5 * (math.sqrt(m1 / (n1 - m1)) + math.sqrt(m2 / (n2 - m2)))  # = 1 for even n
    d = (bs - bs.mean()) * f
    return th - float(np.percentile(d, 97.5)), th - float(np.percentile(d, 2.5))
def one_rep235(args):
    delta, ss = args; rng = np.random.default_rng(ss)
    Rn = delta + rng.gumbel(0, 0.12, 24); Rc = rng.gumbel(0, 0.12, 20); th = hl(Rn, Rc)
    lw, hw = hl_ci_with(rng, Rn, Rc); lh, hh = hl_ci_half(rng, Rn, Rc)
    return dict(cw=lw <= delta <= hw, ch=lh <= delta <= hh, ow=lw <= th <= hw, oh=lh <= th <= hh, ww=hw - lw, wh=hh - lh)
def controls235(a):
    res = {}
    for name, delta, sk in (("P3", -0.05, "P3"), ("P4", 0.0, "P4")):
        ssq = np.random.SeedSequence(SEED[sk]).spawn(a.reps)
        with Pool(8) as p: R = p.map(one_rep235, [(delta, s) for s in ssq])
        cw = sum(r["cw"] for r in R); ch = sum(r["ch"] for r in R)
        res[name] = dict(seed=SEED[sk], reps=a.reps, B=B235, T=delta, half=int(ch), withrep=int(cw), half_wilson=wil(int(ch), a.reps), with_wilson=wil(int(cw), a.reps),
                         covers_own_estimate_half=int(sum(r["oh"] for r in R)), covers_own_estimate_with=int(sum(r["ow"] for r in R)),
                         median_width_half=float(np.median([r["wh"] for r in R])), median_width_with=float(np.median([r["ww"] for r in R])))
        print(name, res[name]["half"], res[name]["withrep"], flush=True)
    res["GC_pass"] = all(res[k]["half"] >= GATE for k in ("P3", "P4"))
    json.dump(res, open(a.out + "/controls235.json", "w"), indent=1)

def real232(a):
    qs, N, M = load_arrays(a.repo); th = theta_full(qs, N, M); rng = np.random.default_rng(SEED["real232"])
    bh = boot_half(qs, N, M, rng, B232); lo, hi = ci_half(bh, th)
    # validation harness: my vectorised with-replacement bootstrap at her seed (209642)
    bw = boot_with(qs, N, M, np.random.default_rng(209642), B232); lw, hw = ci_with(bw)
    json.dump(dict(seed=SEED["real232"], B=B232, m=10, theta=dict(zip(STATS, th.tolist())), half={s: [float(lo[i]), float(hi[i])] for i, s in enumerate(STATS)},
                   my_with_replacement_at_her_seed_209642={s: [float(lw[i]), float(hw[i])] for i, s in enumerate(STATS)}), open(a.out + "/real232.json", "w"), indent=1)
    print("theta", th, "\nhalf", lo, hi, "\nmy-with", lw, hw)
def real235(a):
    S = json.load(open(a.repo + "/data/cycle235/summary235.json")); B = json.load(open(a.repo + "/data/cycle232/summary232.json"))
    Rn = np.array([r["R"] for r in S["nulls"]]); Rc = np.array(sorted(B["bar"]["Rcal"].values()))
    th = hl(Rn, Rc); rng = np.random.default_rng(SEED["real235"]); lo, hi = hl_ci_half(rng, Rn, Rc)
    rng2 = np.random.default_rng(209671); lw, hw = hl_ci_with(rng2, Rn, Rc, 2000)
    json.dump(dict(seed=SEED["real235"], B=B235, theta=th, half=[lo, hi], my_with_replacement_at_her_seed_209671=[lw, hw], published=dict(hl=S["H2"]["hl"], ci=S["H2"]["ci"])), open(a.out + "/real235.json", "w"), indent=1)
    print("HL", th, "half", lo, hi, "my-with", lw, hw, "published", S["H2"]["hl"], S["H2"]["ci"])

def cls(lo, hi): return "POS" if lo > 0 else "NEG" if hi < 0 else "ZERO"
def label(cov, wr, sh, changed):
    if (not cov) or changed: return "CORRECTION NEEDED"
    return "INTERVAL-ONLY" if (wr < 0.67 or wr > 1.5 or abs(sh) > 0.5) else "CLEAN"
def compare(a):
    S232 = json.load(open(a.repo + "/data/cycle232/summary232.json")); S235 = json.load(open(a.repo + "/data/cycle235/summary235.json"))
    r232 = json.load(open(a.out + "/real232.json")); r235 = json.load(open(a.out + "/real235.json"))
    g232 = json.load(open(a.out + "/controls232.json")); g235 = json.load(open(a.out + "/controls235.json"))
    f = S232["fit"]; bt = f["boot"]; beta = f["beta"]
    pub_theta = {"b1": beta[1], "b2": beta[2], "c": beta[3]}; pub_ci = {"b1": bt["b1"], "b2": bt["b2"], "c": bt["c"]}
    for i, N in enumerate(NS):
        k = "b(1e%d)" % round(math.log10(N)); pub_theta[k] = f["slope"][str(N)] if str(N) in f["slope"] else f["slope"][str(float(N))]; pub_ci[k] = bt["slope"][str(N)] if str(N) in bt["slope"] else bt["slope"][str(float(N))]
    out = {"232": {}, "235": {}}
    for s in STATS:
        pl, ph = pub_ci[s]; hl_, hh_ = r232["half"][s]; th = pub_theta[s]
        cov = pl <= th <= ph; wr = (ph - pl) / (hh_ - hl_); sh = ((pl + ph) / 2 - (hl_ + hh_) / 2) / ((hh_ - hl_) / 2)
        ch = cls(pl, ph) != cls(hl_, hh_)
        out["232"][s] = dict(pub_theta=th, pub_ci=pub_ci[s], half_ci=[hl_, hh_], cover_own=cov, width_ratio=wr, shift_halfwidths=sh, class_pub=cls(pl, ph), class_half=cls(hl_, hh_), class_changed=ch,
                             theta_matches_recomputed=abs(th - r232["theta"][s]) < 1e-9, GC=g232["GC_pass"][s])
    decl_pub = cls(*pub_ci["b2"]) == "NEG"; decl_half = cls(*r232["half"]["b2"]) == "NEG"
    dis_pub = pub_ci["b(1e6)"][1] < pub_ci["b(1e1)"][0]; dis_half = r232["half"]["b(1e6)"][1] < r232["half"]["b(1e1)"][0]
    out["232_decisions"] = dict(b_decreases_with_N_pub=decl_pub, half=decl_half, b1e6_below_b10_disjoint_pub=bool(dis_pub), half_=bool(dis_half),
                                changed=bool(decl_pub != decl_half or dis_pub != dis_half))
    for s in STATS:
        o = out["232"][s]
        if not o["GC"]:
            o["label"] = "CORRECTION NEEDED (published-number basis)" if not o["cover_own"] else "COV-ONLY"
        else:
            o["label"] = label(o["cover_own"], o["width_ratio"], o["shift_halfwidths"], o["class_changed"] or (out["232_decisions"]["changed"] and s in ("b2", "b(1e1)", "b(1e6)")))
    order = {"CLEAN": 0, "COV-ONLY": 1, "INTERVAL-ONLY": 2, "CORRECTION NEEDED": 3}
    def worst(ls):
        k = lambda x: order.get(x.split(" (")[0], 3); return max(ls, key=k)
    out["232_family_bN"] = worst([out["232"][s]["label"] for s in STATS[3:]])
    th = S235["H2"]["hl"]; pl, ph = S235["H2"]["ci"]; hl_, hh_ = r235["half"]
    cov = pl <= th <= ph; wr = (ph - pl) / (hh_ - hl_); sh = ((pl + ph) / 2 - (hl_ + hh_) / 2) / ((hh_ - hl_) / 2); ch = cls(pl, ph) != cls(hl_, hh_)
    lab = label(cov, wr, sh, ch) if g235["GC_pass"] else ("CORRECTION NEEDED (published-number basis)" if not cov else "COV-ONLY")
    out["235"]["HL"] = dict(pub_theta=th, pub_ci=[pl, ph], half_ci=[hl_, hh_], cover_own=cov, width_ratio=wr, shift_halfwidths=sh, class_pub=cls(pl, ph), class_half=cls(hl_, hh_), class_changed=ch,
                            theta_matches_recomputed=abs(th - r235["theta"]) < 1e-9, GC=g235["GC_pass"], label=lab)
    json.dump(out, open(a.out + "/compare.json", "w"), indent=1, default=str); print(json.dumps(out, indent=1, default=str))

def smoke(a):
    qs, N, _ = load_arrays(a.repo); rng = np.random.default_rng(1)
    for kind in ("P1", "P2"):
        M = synth_M(rng, qs, N, kind); th = theta_full(qs, N, M); print(kind, th.round(4))
    a.reps = 2; a.out = "/tmp"; SEED.update(P1=1, P2=2, T1=3, T2=4, P3=5, P4=6)
    global B232, B235; B232, B235 = 50, 100; a.nt = 5
    controls232(a); controls235(a)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("stage"); ap.add_argument("--repo", default="/workspace/voynich/kryptos-audits/case218-bootstrap/kcf")
    ap.add_argument("--out", default="/workspace/voynich/kryptos-audits/case218-bootstrap/out"); ap.add_argument("--reps", type=int, default=REPS); ap.add_argument("--nt", type=int, default=NT)
    a = ap.parse_args(); globals()[a.stage](a)
