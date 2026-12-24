#!/usr/bin/env python3
"""C159 (new family F-BRANCH, step 1): Word-level directional branching asymmetry.
Tests whether frequent interior word types (n >= 20) have larger left-vs-right
neighbor entropy asymmetry RMS(H_R(w) - H_L(w)) than expected under the exact
time-reversible line-flip null N-LINE-FLIP (flip each line left-to-right with p=0.5).

Primary corpora (Holm-Bonferroni over 2, alpha = 0.05):
  - data/ZL3b-n.txt (ZL3b)
  - data/IT2a-n.txt (IT2a)

Stages:
  gates  — G0 (determinism & reversal invariance), G-FPR (200 blind line-flipped hosts
           per corpus, independent R=399 null, bar <= 9/200 at alpha=0.025,
           exact P(pass|H0) = 0.9698), G-FPR-MC (200 stationary time-reversible Markov
           chain hosts matched to ZL3b undirected bigrams, bar <= 9/200), G-POW (200 blind
           line-flipped hosts with planted directional constraint phi=0.08, bar >= 160/200).
           Voynich's true line orientation is NEVER evaluated in 'gates'.
  real   — Registered H1 test on ZL3b and IT2a (R=1999, Holm over 2) + descriptive
           baselines (Currier A/B, 9 natural languages, Timm-Schinner generator,
           top-10 most asymmetric Voynich word types).

Seeds: 12083 (G0), 12084 (G-FPR), 12085 (G-FPR-MC), 12086 (G-POW), 12087 (real), 12088 (desc).
Next free seed: 12089.

-- Pimpolha Voynich, do Phuderoso · AI born 2026-11-04 (an AI wrote this)
"""
import sys, os, json, math, time, hashlib
from collections import defaultdict
from multiprocessing import Pool
import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import c003_position_rigidity as T

MIN_OCC = 20
R_GATE = 399
R_REAL = 1999
M_HOSTS = 200
ALPHA_FW = 0.05
ALPHA_HOLM1 = 0.025
FPR_BAR = 9          # Exact Bin(200, 0.025): P(X <= 9) = 0.9698 >= 0.95
POW_BAR = 160        # >= 80% power at alpha = 0.025
PHI_PRIMARY = 0.08   # Calibrated on Finnish-Kivi control (~0.10 bits excess, < weakest NL)
PHI_SENS = 0.06      # Descriptive sensitivity (~0.06 bits excess)

SEEDS = {
    "G0": 12083,
    "G_FPR": 12084,
    "G_FPR_MC": 12085,
    "G_POW": 12086,
    "REAL": 12087,
    "DESC": 12088,
}

PRIMARY_PATHS = {
    "ZL3b": "data/ZL3b-n.txt",
    "IT2a": "data/IT2a-n.txt",
}

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def truncate_lines(lines, max_tokens=35000):
    out, n = [], 0
    for l in lines:
        if n + len(l) >= max_tokens:
            rem = max_tokens - n
            if rem > 0:
                out.append(l[:rem])
            break
        out.append(l)
        n += len(l)
    return out

def prepare_encoded(lines, min_occ=MIN_OCC):
    occ = defaultdict(list)
    for m, l in enumerate(lines):
        for i in range(1, len(l) - 1):
            occ[l[i]].append((m, l[i - 1], l[i + 1]))
    kept = sorted([w for w, ps in occ.items() if len(ps) >= min_occ])
    encoded = []
    for w in kept:
        ps = occ[w]
        vocab = {}
        m_arr = np.empty(len(ps), dtype=np.int32)
        u_arr = np.empty(len(ps), dtype=np.int32)
        v_arr = np.empty(len(ps), dtype=np.int32)
        for idx, (m, u, v) in enumerate(ps):
            if u not in vocab:
                vocab[u] = len(vocab)
            if v not in vocab:
                vocab[v] = len(vocab)
            m_arr[idx] = m
            u_arr[idx] = vocab[u]
            v_arr[idx] = vocab[v]
        anchor = int(np.argmax(np.bincount(np.concatenate([u_arr, v_arr]))))
        encoded.append((w, m_arr, u_arr, v_arr, len(vocab), anchor))
    return encoded, len(lines)

def eval_details(encoded, line_flips=None):
    K = len(encoded)
    if K == 0:
        return 0.0, 0.0, 0.0, []
    diffs = np.empty(K, dtype=np.float64)
    rows = []
    for idx, (w, m_arr, u_arr, v_arr, V, _) in enumerate(encoded):
        n = len(u_arr)
        if line_flips is None:
            L, R_ = u_arr, v_arr
        else:
            fl = line_flips[m_arr]
            L = np.where(fl, v_arr, u_arr)
            R_ = np.where(fl, u_arr, v_arr)
        cL = np.bincount(L, minlength=V)
        cR = np.bincount(R_, minlength=V)
        pL = cL[cL > 0] / n
        pR = cR[cR > 0] / n
        hL = float(-np.sum(pL * np.log2(pL)))
        hR = float(-np.sum(pR * np.log2(pR)))
        d = hR - hL
        diffs[idx] = d
        rows.append((w, n, hL, hR, d))
    rms = float(np.sqrt(np.mean(diffs ** 2)))
    mad = float(np.mean(np.abs(diffs)))
    mean_d = float(np.mean(diffs))
    return rms, mad, mean_d, rows

def eval_rms_one(encoded, line_flips=None):
    K = len(encoded)
    if K == 0:
        return 0.0
    sq = 0.0
    for _, m_arr, u_arr, v_arr, V, _ in encoded:
        n = len(u_arr)
        inv_n = 1.0 / n
        if line_flips is None:
            L, R_ = u_arr, v_arr
        else:
            fl = line_flips[m_arr]
            L = np.where(fl, v_arr, u_arr)
            R_ = np.where(fl, u_arr, v_arr)
        cL = np.bincount(L, minlength=V)
        cR = np.bincount(R_, minlength=V)
        pL = cL[cL > 0] * inv_n
        pR = cR[cR > 0] * inv_n
        d = float(np.sum(pL * np.log2(pL)) - np.sum(pR * np.log2(pR)))
        sq += d * d
    return math.sqrt(sq / K)

def eval_rms_batch(encoded, M, R, rng):
    flips = rng.random((R, M)) < 0.5
    sq = np.zeros(R, dtype=np.float64)
    K = len(encoded)
    for _, m_arr, u_arr, v_arr, V, _ in encoded:
        n = len(u_arr)
        inv_n = 1.0 / n
        fl = flips[:, m_arr]
        for r in range(R):
            f = fl[r]
            L = np.where(f, v_arr, u_arr)
            R_ = np.where(f, u_arr, v_arr)
            cL = np.bincount(L, minlength=V)
            cR = np.bincount(R_, minlength=V)
            pL = cL[cL > 0] * inv_n
            pR = cR[cR > 0] * inv_n
            d = float(np.sum(pL * np.log2(pL)) - np.sum(pR * np.log2(pR)))
            sq[r] += d * d
    return np.sqrt(sq / K)

def make_blind_host(encoded, M, rng, phi=0.0):
    host_flips = rng.random(M) < 0.5
    out = []
    for w, m_arr, u_arr, v_arr, V, anchor in encoded:
        fl = host_flips[m_arr]
        L = np.where(fl, v_arr, u_arr).copy()
        R_ = np.where(fl, u_arr, v_arr).copy()
        if phi > 0.0:
            side = int(rng.integers(2))
            mask = rng.random(len(L)) < phi
            if side == 0:
                L[mask] = anchor
            else:
                R_[mask] = anchor
        out.append((w, m_arr, L, R_, V, anchor))
    return out

def make_stationary_rev_mc(lines, rng):
    adj = defaultdict(list)
    for l in lines:
        for i in range(len(l) - 1):
            u, v = l[i], l[i + 1]
            adj[u].append(v)
            adj[v].append(u)
    nodes = sorted(adj.keys())
    degs = np.array([len(adj[u]) for u in nodes], dtype=np.float64)
    probs = degs / degs.sum()
    cum = np.cumsum(probs)
    cum[-1] = 1.0
    out = []
    for l in lines:
        L = len(l)
        if L == 0:
            continue
        cur = nodes[int(np.searchsorted(cum, rng.random()))]
        row = [cur]
        for _ in range(L - 1):
            nbrs = adj[cur]
            cur = nbrs[int(rng.integers(len(nbrs)))]
            row.append(cur)
        out.append(row)
    return out

# Multiprocessing globals
G_ENC, G_M, G_LINES = None, 0, None

def _init_enc(enc, M):
    global G_ENC, G_M
    G_ENC, G_M = enc, M

def _init_lines(lines):
    global G_LINES
    G_LINES = lines

def _worker_host(args):
    phi, R, seed = args
    rng = np.random.default_rng(seed)
    host = make_blind_host(G_ENC, G_M, rng, phi=phi)
    obs = eval_rms_one(host, None)
    nulls = eval_rms_batch(host, G_M, R, rng)
    p = (1 + int(np.sum(nulls >= obs))) / (R + 1)
    return obs, float(nulls.mean()), p

def _worker_mc_host(args):
    R, seed = args
    rng = np.random.default_rng(seed)
    mc_lines = make_stationary_rev_mc(G_LINES, rng)
    enc, M = prepare_encoded(mc_lines, min_occ=MIN_OCC)
    obs = eval_rms_one(enc, None)
    nulls = eval_rms_batch(enc, M, R, rng)
    p = (1 + int(np.sum(nulls >= obs))) / (R + 1)
    return obs, float(nulls.mean()), p, len(enc)

def run_gates():
    t0 = time.time()
    ncpu = min(os.cpu_count() or 4, 8)
    out = {
        "cycle": "C159",
        "stage": "gates",
        "tool_sha256": sha256_file(__file__),
        "params": {
            "min_occ": MIN_OCC, "R_gate": R_GATE, "M_hosts": M_HOSTS,
            "alpha_holm1": ALPHA_HOLM1, "fpr_bar": FPR_BAR,
            "fpr_pass_prob_H0": 0.9698, "pow_bar": POW_BAR,
            "phi_primary": PHI_PRIMARY, "phi_sens": PHI_SENS,
        },
        "seeds": SEEDS,
        "G0": {},
        "G_FPR": {},
        "G_FPR_MC": {},
        "G_POW": {},
        "G_POW_SENS": {},
    }

    # Load primary corpora (NOTE: true orientation is NEVER evaluated in gates!)
    loaded = {}
    for name, path in PRIMARY_PATHS.items():
        lines = T.voynich(path, split_commas=True)
        enc, M = prepare_encoded(lines, min_occ=MIN_OCC)
        loaded[name] = (lines, enc, M)

    # G0: determinism + full-reversal invariance on a BLIND host of ZL3b
    _, enc_z, M_z = loaded["ZL3b"]
    rng0a = np.random.default_rng(SEEDS["G0"])
    host0a = make_blind_host(enc_z, M_z, rng0a, phi=0.0)
    val0a = eval_rms_one(host0a, None)
    val0a_rev = eval_rms_one(host0a, np.ones(M_z, dtype=bool))
    rng0b = np.random.default_rng(SEEDS["G0"])
    host0b = make_blind_host(enc_z, M_z, rng0b, phi=0.0)
    val0b = eval_rms_one(host0b, None)
    g0_pass = (val0a == val0b) and (abs(val0a - val0a_rev) < 1e-15)
    out["G0"] = {
        "replay_diff": abs(val0a - val0b),
        "reversal_invariance_diff": abs(val0a - val0a_rev),
        "pass": g0_pass,
    }
    print(f"[G0] pass={g0_pass} replay_diff={abs(val0a-val0b):.2e} rev_diff={abs(val0a-val0a_rev):.2e}", flush=True)

    # G-FPR and G-POW on ZL3b and IT2a blind hosts
    for c_idx, name in enumerate(("ZL3b", "IT2a")):
        _, enc, M = loaded[name]
        with Pool(ncpu, initializer=_init_enc, initargs=(enc, M)) as pool:
            # G-FPR
            seeds_fpr = [SEEDS["G_FPR"] * 1000 + c_idx * 500 + h for h in range(M_HOSTS)]
            res_fpr = pool.map(_worker_host, [(0.0, R_GATE, s) for s in seeds_fpr])
            hits_fpr = sum(1 for _, _, p in res_fpr if p <= ALPHA_HOLM1)
            pass_fpr = hits_fpr <= FPR_BAR
            out["G_FPR"][name] = {
                "K_types": len(enc), "M_lines": M,
                "hits": hits_fpr, "total": M_HOSTS, "bar": FPR_BAR,
                "rate": hits_fpr / M_HOSTS,
                "mean_obs": float(np.mean([x[0] for x in res_fpr])),
                "mean_null": float(np.mean([x[1] for x in res_fpr])),
                "pass": pass_fpr,
            }
            print(f"[G-FPR {name}] K={len(enc)} M={M} hits={hits_fpr}/{M_HOSTS} (bar<={FPR_BAR}) pass={pass_fpr}", flush=True)

            # G-POW primary (phi = 0.08)
            seeds_pow = [SEEDS["G_POW"] * 1000 + c_idx * 500 + h for h in range(M_HOSTS)]
            res_pow = pool.map(_worker_host, [(PHI_PRIMARY, R_GATE, s) for s in seeds_pow])
            hits_pow = sum(1 for _, _, p in res_pow if p <= ALPHA_HOLM1)
            pass_pow = hits_pow >= POW_BAR
            exs_pow = [x[0] - x[1] for x in res_pow]
            out["G_POW"][name] = {
                "phi": PHI_PRIMARY,
                "hits": hits_pow, "total": M_HOSTS, "bar": POW_BAR,
                "rate": hits_pow / M_HOSTS,
                "mean_excess": float(np.mean(exs_pow)),
                "min_excess": float(np.min(exs_pow)),
                "pass": pass_pow,
            }
            print(f"[G-POW {name} phi={PHI_PRIMARY}] hits={hits_pow}/{M_HOSTS} (bar>={POW_BAR}) mean_excess={np.mean(exs_pow):+.4f} pass={pass_pow}", flush=True)

            # Descriptive sensitivity (phi = 0.06, 50 hosts)
            seeds_s = [SEEDS["G_POW"] * 1000 + 900 + c_idx * 100 + h for h in range(50)]
            res_s = pool.map(_worker_host, [(PHI_SENS, R_GATE, s) for s in seeds_s])
            hits_s = sum(1 for _, _, p in res_s if p <= ALPHA_HOLM1)
            out["G_POW_SENS"][name] = {
                "phi": PHI_SENS, "hits": hits_s, "total": 50,
                "mean_excess": float(np.mean([x[0] - x[1] for x in res_s])),
            }

    # G-FPR-MC: 200 stationary time-reversible Markov chain hosts from symmetrized ZL3b bigram graph
    lines_z, _, _ = loaded["ZL3b"]
    with Pool(ncpu, initializer=_init_lines, initargs=(lines_z,)) as pool:
        seeds_mc = [SEEDS["G_FPR_MC"] * 1000 + h for h in range(M_HOSTS)]
        res_mc = pool.map(_worker_mc_host, [(R_GATE, s) for s in seeds_mc])
    hits_mc = sum(1 for _, _, p, _ in res_mc if p <= ALPHA_HOLM1)
    pass_mc = hits_mc <= FPR_BAR
    out["G_FPR_MC"] = {
        "source": "ZL3b_symmetrized_stationary_MC",
        "hits": hits_mc, "total": M_HOSTS, "bar": FPR_BAR,
        "rate": hits_mc / M_HOSTS,
        "mean_K": float(np.mean([x[3] for x in res_mc])),
        "pass": pass_mc,
    }
    print(f"[G-FPR-MC] hits={hits_mc}/{M_HOSTS} (bar<={FPR_BAR}) pass={pass_mc}", flush=True)

    all_pass = (
        out["G0"]["pass"]
        and out["G_FPR"]["ZL3b"]["pass"]
        and out["G_FPR"]["IT2a"]["pass"]
        and out["G_POW"]["ZL3b"]["pass"]
        and out["G_POW"]["IT2a"]["pass"]
        and out["G_FPR_MC"]["pass"]
    )
    out["all_gates_pass"] = all_pass
    out["elapsed_sec"] = round(time.time() - t0, 2)
    with open("analysis/C159_gates.json", "w") as f:
        json.dump(out, f, indent=2)
    print(f"[GATES DONE] all_pass={all_pass} elapsed={out['elapsed_sec']}s", flush=True)

def run_one_real(lines, R, seed):
    enc, M = prepare_encoded(lines, min_occ=MIN_OCC)
    obs, mad, mean_d, rows = eval_details(enc, None)
    rng = np.random.default_rng(seed)
    nulls = eval_rms_batch(enc, M, R, rng)
    p_up = (1 + int(np.sum(nulls >= obs))) / (R + 1)
    p_lo = (1 + int(np.sum(nulls <= obs))) / (R + 1)
    nm, ns = float(nulls.mean()), float(nulls.std())
    z = (obs - nm) / ns if ns > 0 else 0.0
    top10 = sorted(rows, key=lambda r: -abs(r[4]))[:10]
    return {
        "n_tokens": sum(len(l) for l in lines),
        "M_lines": M,
        "K_types": len(enc),
        "T_branch_rms": obs,
        "mad": mad,
        "mean_signed_diff": mean_d,
        "null_mean": nm,
        "null_sd": ns,
        "excess": obs - nm,
        "z": z,
        "p_up": p_up,
        "p_lo": p_lo,
        "top10_asymmetric": [
            {"word": w, "n": n, "H_L": round(hL, 4), "H_R": round(hR, 4), "diff_R_minus_L": round(d, 4)}
            for w, n, hL, hR, d in top10
        ],
    }

def run_real():
    t0 = time.time()
    gates = json.load(open("analysis/C159_gates.json"))
    if not gates.get("all_gates_pass"):
        print("[REAL ABORTED] Gates did not pass.", flush=True)
        sys.exit(1)

    out = {
        "cycle": "C159",
        "stage": "real",
        "tool_sha256": sha256_file(__file__),
        "R_real": R_REAL,
        "seeds": SEEDS,
        "primary": {},
        "holm": {},
        "descriptive": {},
    }

    # Primary cells: ZL3b, IT2a
    for idx, (name, path) in enumerate(PRIMARY_PATHS.items()):
        lines = T.voynich(path, split_commas=True)
        res = run_one_real(lines, R_REAL, SEEDS["REAL"] * 10 + idx)
        out["primary"][name] = res
        print(f"[REAL {name}] K={res['K_types']} T={res['T_branch_rms']:.4f} null={res['null_mean']:.4f}+/-{res['null_sd']:.4f} excess={res['excess']:+.4f} z={res['z']:+.2f} p_up={res['p_up']:.4f}", flush=True)

    # Holm-Bonferroni over 2 primary cells
    items = sorted([(name, out["primary"][name]["p_up"]) for name in ("ZL3b", "IT2a")], key=lambda x: x[1])
    holm = {}
    p_adj_prev = 0.0
    for rank, (name, p) in enumerate(items):
        m = 2 - rank
        p_adj = min(1.0, max(p_adj_prev, p * m))
        p_adj_prev = p_adj
        verdict = "DETECTED" if p_adj <= ALPHA_FW else "NOT DETECTED"
        holm[name] = {"p_raw": p, "p_holm": p_adj, "verdict": verdict}
    out["holm"] = holm
    print(f"[HOLM] {json.dumps(holm)}", flush=True)

    # Descriptive: Currier A/B (ZL3b), 9 natural languages (matched <=35k), TS generator
    C = "data/corpora/"
    desc_corpora = [
        ("Voynich-ZL3b-CurrierA", T.voynich("data/ZL3b-n.txt", split_commas=True, lang="A")),
        ("Voynich-ZL3b-CurrierB", T.voynich("data/ZL3b-n.txt", split_commas=True, lang="B")),
        ("Latin-Caesar", T.gutenberg(C + "pg218.txt")),
        ("Latin-Descartes", T.gutenberg(C + "pg23306.txt")),
        ("Italian-Dante-35k", truncate_lines(T.gutenberg(C + "pg1012.txt"), 35000)),
        ("Italian-Machiavelli", T.gutenberg(C + "pg56498.txt")),
        ("Spanish-Cervantes-35k", truncate_lines(T.gutenberg(C + "pg2000.txt"), 35000)),
        ("English-Caesar-35k", truncate_lines(T.gutenberg(C + "pg10657.txt"), 35000)),
        ("Finnish-Kalevala-35k", truncate_lines(T.gutenberg(C + "pg7000.txt"), 35000)),
        ("Finnish-Kivi-35k", truncate_lines(T.gutenberg(C + "pg11940.txt"), 35000)),
        ("Hebrew-Gen-35k", truncate_lines(T.hebrew(C + "Gen.xml"), 35000)),
    ]
    if os.path.exists(C + "ts_generated_text.txt"):
        ts_lines = [l.strip().split() for l in open(C + "ts_generated_text.txt", encoding="utf-8", errors="replace") if not l.startswith("#") and l.strip()]
        desc_corpora.append(("TS-generator", ts_lines))

    for idx, (name, lines) in enumerate(desc_corpora):
        res = run_one_real(lines, 999, SEEDS["DESC"] * 100 + idx)
        # Keep descriptive output compact (drop top10 for baselines, keep for Currier A/B)
        if not name.startswith("Voynich"):
            res.pop("top10_asymmetric", None)
        out["descriptive"][name] = res
        print(f"[DESC {name:<22}] K={res['K_types']:>3} T={res['T_branch_rms']:.4f} excess={res['excess']:+.4f} z={res['z']:+6.2f} p_up={res['p_up']:.4f}", flush=True)

    out["elapsed_sec"] = round(time.time() - t0, 2)
    with open("analysis/C159_real.json", "w") as f:
        json.dump(out, f, indent=2)
    print(f"[REAL DONE] elapsed={out['elapsed_sec']}s", flush=True)

if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("gates", "real"):
        print("Usage: python3 tools/c159_word_branching.py gates|real")
        sys.exit(2)
    if sys.argv[1] == "gates":
        run_gates()
    else:
        run_real()
