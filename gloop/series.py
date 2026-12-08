#!/usr/bin/env python3
"""The patches Gloop applies to Chromium, in order.

1. ungoogled-chromium's patches, minus the ones in gloop/exclude.txt
2. ungoogled-chromium-windows' Windows patches (patches/series)
3. Gloop's own patches (gloop/patches/series)

Run directly to apply them to a source tree:
    python gloop/series.py <src> [--check]
--check applies every patch and keeps going after a failure, then lists all failures.
"""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _series(patch_dir):
    series = patch_dir / 'series'
    if not series.exists():
        return []
    out = []
    for line in series.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if line and not line.startswith('#'):
            out.append(line)
    return out


def excluded():
    return set(_series_like(ROOT / 'gloop' / 'exclude.txt'))


def _series_like(path):
    out = []
    for line in path.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if line and not line.startswith('#'):
            out.append(line)
    return out


def patch_list():
    """Ordered list of patch file paths."""
    skip = excluded()
    ug_dir = ROOT / 'ungoogled-chromium' / 'patches'
    ug = _series(ug_dir)
    missing = skip - set(ug)
    if missing:
        raise SystemExit('gloop: exclude.txt names patches that are not in the series: %s' % sorted(missing))
    out = [ug_dir / p for p in ug if p not in skip]
    win_dir = ROOT / 'patches'
    out += [win_dir / p for p in _series(win_dir)]
    gloop_dir = ROOT / 'gloop' / 'patches'
    out += [gloop_dir / p for p in _series(gloop_dir)]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--patch', default='patch')
    args = ap.parse_args()
    failed = []
    for p in patch_list():
        cmd = [args.patch, '-p1', '--ignore-whitespace', '--forward', '--no-backup-if-mismatch',
               '-r', '-', '-i', str(p), '-d', args.src]
        r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        name = str(p.relative_to(ROOT))
        if r.returncode != 0 and args.check and "can't find file to patch" in r.stdout:
            # The fast check only unpacks the source tarball; some files exist only in a full checkout
            print('skip', name, '(file not in the source tarball)')
            continue
        if r.returncode != 0:
            failed.append(name)
            print('FAIL', name)
            print(r.stdout)
            if not args.check:
                sys.exit(1)
        else:
            print('ok  ', name)
    print('%d patches, %d failed' % (len(patch_list()), len(failed)))
    for f in failed:
        print('FAILED:', f)
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
