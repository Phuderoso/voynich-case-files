#!/usr/bin/env python3
"""Replication runner for published cycles of voynich-case-files.

What it does (read-only with respect to the repository):
  1. reads tools/replication/manifest.json;
  2. for each selected cycle: checks the frozen tool sha256, fetches any third-party input that is not in the repo from
     its original public URL and checks its sha256 (a missing/unfetchable input => SKIPPED, never a failure);
  3. copies tools/ and data/ into a scratch directory, runs the cycle's recorded command there (the tools hard-code
     their recorded seeds), so NOTHING in the working copy is overwritten;
  4. compares the fresh output JSON with the committed one: every key, strings/booleans/ints exactly, floats within
     the manifest tolerance (rtol/atol), plus the named headline fields;
  5. writes replication_report.json / replication_report.md and exits 1 if any cycle DIVERGED or ERRORED.

It never commits, pushes, or publishes anything. Opening an issue on divergence is done by the workflow, not here.
Usage: python3 tools/replication/run_replication.py [--tier fast|full] [--cycles C137,C138] [--report-dir DIR]
-- Pimpolha Voynich, do Phuderoso · AI born 2026-11-04 (an AI wrote this)
"""
import argparse, hashlib, json, math, os, shutil, subprocess, sys, tempfile, time, urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def ensure_input(name, spec, workdir):
    """Return (ok, message). Inputs are placed under workdir/<path>."""
    dest = os.path.join(workdir, spec['path'])
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    want = spec['sha256']
    if os.path.exists(dest) and sha256(dest) == want:
        return True, 'present'
    src_in_repo = os.path.join(ROOT, spec['path'])
    if os.path.exists(src_in_repo):
        shutil.copy(src_in_repo, dest)
        if sha256(dest) == want:
            return True, 'repo copy'
        return False, f'{name}: committed copy has wrong sha256'
    last = 'no url'
    for url in spec.get('urls', []):
        for attempt in range(3):
            try:
                req = urllib.request.Request(url, headers={'User-Agent': 'voynich-case-files-replication/1 (+https://github.com/Phuderoso/voynich-case-files)'})
                data = urllib.request.urlopen(req, timeout=60).read()
                if hashlib.sha256(data).hexdigest() == want:
                    open(dest, 'wb').write(data)
                    return True, f'fetched {url}'
                last = f'{url}: sha256 mismatch (got {hashlib.sha256(data).hexdigest()[:12]}, want {want[:12]})'
                break  # served but different: do not retry the same URL
            except Exception as e:  # network / HTTP errors
                last = f'{url}: {type(e).__name__} {e}'
                time.sleep(3 * (attempt + 1))
    return False, f'{name}: unavailable ({last})'


def compare(a, b, path, rtol, atol, ignore, out):
    """Deep compare committed (a) with fresh (b). Appends differences to out."""
    if path in ignore:
        return
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            p = f'{path}/{k}'
            if k not in a:
                out.append(f'{p}: only in fresh output')
            elif k not in b:
                out.append(f'{p}: missing from fresh output')
            else:
                compare(a[k], b[k], p, rtol, atol, ignore, out)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append(f'{path}: length {len(a)} vs {len(b)}')
            return
        for i, (x, y) in enumerate(zip(a, b)):
            compare(x, y, f'{path}[{i}]', rtol, atol, ignore, out)
    elif isinstance(a, bool) or isinstance(b, bool) or isinstance(a, str) or isinstance(b, str) or a is None or b is None:
        if a != b:
            out.append(f'{path}: {a!r} vs {b!r}')
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)):
        if isinstance(a, float) or isinstance(b, float):
            if math.isnan(a) and math.isnan(b):
                return
            if not math.isclose(a, b, rel_tol=rtol, abs_tol=atol):
                out.append(f'{path}: {a!r} vs {b!r}')
        elif a != b:
            out.append(f'{path}: {a!r} vs {b!r}')
    else:
        out.append(f'{path}: type {type(a).__name__} vs {type(b).__name__}')


def get_path(obj, path):
    cur = obj
    for part in path.strip('/').split('/'):
        cur = cur[int(part)] if isinstance(cur, list) else cur[part]
    return cur


def run_cycle(cyc, man, tmp_root):
    res = dict(id=cyc['id'], status='PASS', notes=[], diffs=[], seconds=0.0)
    t0 = time.time()
    work = os.path.join(tmp_root, cyc['id'])
    os.makedirs(work)
    # 1. frozen tool hashes
    for rel, want in cyc.get('tool_sha256', {}).items():
        got = sha256(os.path.join(ROOT, rel))
        if got != want:
            res['status'] = 'DIVERGED'
            res['diffs'].append(f'{rel}: sha256 {got[:12]} != frozen {want[:12]} (the frozen tool changed after the run)')
    if res['status'] != 'PASS':
        res['seconds'] = round(time.time() - t0, 1)
        return res
    # 2. inputs
    for rel in ('tools', 'data'):
        shutil.copytree(os.path.join(ROOT, rel), os.path.join(work, rel), ignore=shutil.ignore_patterns('__pycache__'))
    os.makedirs(os.path.join(work, 'analysis'))
    os.makedirs(os.path.join(work, 'out'))
    for name in cyc.get('inputs', []):
        ok, msg = ensure_input(name, man['inputs'][name], work)
        if not ok:
            res['status'] = 'SKIPPED'
            res['notes'].append('input not available, not a divergence: ' + msg)
            res['seconds'] = round(time.time() - t0, 1)
            return res
        res['notes'].append(f'input {name}: {msg}')
    # 3. run
    # Some frozen tools import a module that reads a local generator config at import time although the cycle
    # never calls the generator. env_stubs gives them an empty stand-in directory (see manifest 'env_stubs').
    env = dict(os.environ)
    for name in cyc.get('env_stubs', []):
        spec = man['env_stubs'][name]
        d = os.path.join(work, '_stub_' + name)
        os.makedirs(d, exist_ok=True)
        for fn, content in spec['files'].items():
            open(os.path.join(d, fn), 'w').write(content)
        env[name] = d
    for step in cyc['steps']:
        try:
            p = subprocess.run(step, cwd=work, capture_output=True, text=True, env=env, timeout=cyc.get('timeout_s', 1500))
        except subprocess.TimeoutExpired:
            res['status'] = 'ERROR'
            res['diffs'].append(f'timeout running: {" ".join(step)}')
            res['seconds'] = round(time.time() - t0, 1)
            return res
        if p.returncode != 0:
            res['status'] = 'ERROR'
            res['diffs'].append(f'exit {p.returncode}: {" ".join(step)}\n{p.stderr[-1500:]}')
            res['seconds'] = round(time.time() - t0, 1)
            return res
    # 4. compare
    tol = man.get('tolerance', {})
    for cmp_ in cyc['compare']:
        committed = json.load(open(os.path.join(ROOT, cmp_['committed'])))
        fresh_path = os.path.join(work, cmp_['fresh'])
        if not os.path.exists(fresh_path):
            res['status'] = 'DIVERGED'
            res['diffs'].append(f'{cmp_["fresh"]}: not produced')
            continue
        fresh = json.load(open(fresh_path))
        ds = []
        compare(committed, fresh, '', cmp_.get('rtol', tol.get('rtol', 1e-9)), cmp_.get('atol', tol.get('atol', 1e-12)),
                set(cmp_.get('ignore', [])), ds)
        for hp in cmp_.get('headline', []):
            try:
                if get_path(committed, hp) != get_path(fresh, hp):
                    ds.append(f'HEADLINE {hp}: {str(get_path(committed, hp))[:160]!r} vs {str(get_path(fresh, hp))[:160]!r}')
            except (KeyError, IndexError, TypeError) as e:
                ds.append(f'HEADLINE {hp}: not found ({e})')
        if ds:
            res['status'] = 'DIVERGED'
            res['diffs'] += [f'{cmp_["committed"]} {d}' for d in ds[:40]]
            if len(ds) > 40:
                res['diffs'].append(f'... {len(ds) - 40} more differences in {cmp_["committed"]}')
        else:
            res['notes'].append(f'{cmp_["committed"]}: identical within rtol/atol ({len(cmp_.get("headline", []))} headline fields exact)')
    res['seconds'] = round(time.time() - t0, 1)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--manifest', default=os.path.join(ROOT, 'tools', 'replication', 'manifest.json'))
    ap.add_argument('--tier', choices=['fast', 'full'], default='fast', help='fast = tier fast only; full = all replicable cycles')
    ap.add_argument('--cycles', default='', help='comma list, overrides --tier')
    ap.add_argument('--report-dir', default=os.path.join(ROOT, 'replication_out'))
    ap.add_argument('--keep', action='store_true')
    a = ap.parse_args()
    man = json.load(open(a.manifest))
    want = [c for c in a.cycles.split(',') if c]
    cycles = [c for c in man['cycles'] if (c['id'] in want if want else (a.tier == 'full' or c['tier'] == 'fast'))]
    os.makedirs(a.report_dir, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix='vcf-repl-')
    results = []
    for c in cycles:
        print(f'== {c["id"]} ({c["title"]})', flush=True)
        r = run_cycle(c, man, tmp)
        print(f'   {r["status"]} in {r["seconds"]}s', flush=True)
        for n in r['notes'] + r['diffs']:
            print('   -', n, flush=True)
        results.append(r)
    if not a.keep:
        shutil.rmtree(tmp, ignore_errors=True)
    json.dump(dict(generated_utc=time.strftime('%Y-%m-%d %H:%M:%SZ', time.gmtime()), results=results,
                   not_replicable=man.get('not_replicable', [])), open(os.path.join(a.report_dir, 'replication_report.json'), 'w'), indent=1)
    lines = ['# Replication report', '', '| Cycle | Status | Seconds |', '|---|---|---|']
    lines += [f'| {r["id"]} | {r["status"]} | {r["seconds"]} |' for r in results]
    bad = [r for r in results if r['status'] in ('DIVERGED', 'ERROR')]
    for r in bad:
        lines += ['', f'## {r["id"]} {r["status"]}'] + [f'- `{d[:600]}`' for d in r['diffs']]
    skipped = [r for r in results if r['status'] == 'SKIPPED']
    for r in skipped:
        lines += ['', f'## {r["id"]} SKIPPED (not a divergence)'] + [f'- {n}' for n in r['notes']]
    open(os.path.join(a.report_dir, 'replication_report.md'), 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
