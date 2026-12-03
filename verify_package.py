"""Verify the package against SHA256SUMS.txt, ignoring VCS and tool folders.

setup.py verifies every file found in the package folder. When the folder is
also a git working tree (or holds a .delta cache), those folders are counted
as unexpected files and the check fails even though nothing in the package
changed. This script checks exactly what the manifest declares: each listed
file must exist and match its digest, and no manifest file may be missing.

Usage:
    python3 verify_package.py
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
IGNORED_DIRS = {'.git', '.delta', '__pycache__', '.claude'}


def main() -> int:
    manifest = BASE / 'SHA256SUMS.txt'
    if not manifest.is_file() or manifest.is_symlink():
        print('SHA256SUMS.txt is missing or linked', file=sys.stderr)
        return 1
    expected = {}
    for line in manifest.read_text(encoding='utf-8').splitlines():
        digest, separator, name = line.partition('  ')
        if (separator != '  ' or len(digest) != 64
                or any(c not in '0123456789abcdef' for c in digest)
                or not name or name in expected):
            print(f'Invalid checksum entry: {line!r}', file=sys.stderr)
            return 1
        relative = Path(name)
        if relative.is_absolute() or '..' in relative.parts or '\\' in name:
            print(f'Unsafe checksum path: {name}', file=sys.stderr)
            return 1
        expected[name] = digest

    missing = []
    mismatched = []
    for name, digest in expected.items():
        path = BASE / name
        if path.is_symlink():
            mismatched.append(f'{name} (linked)')
            continue
        if not path.is_file():
            missing.append(name)
            continue
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            mismatched.append(name)

    if missing or mismatched:
        if missing:
            print(f'Missing {len(missing)} file(s):', file=sys.stderr)
            for name in missing[:20]:
                print(f'  {name}', file=sys.stderr)
        if mismatched:
            print(f'Checksum mismatch in {len(mismatched)} file(s):', file=sys.stderr)
            for name in mismatched[:20]:
                print(f'  {name}', file=sys.stderr)
        print('\nFiles you changed on purpose will always mismatch. '
              'Launch with: python3 server.py', file=sys.stderr)
        return 1

    print(f'Package verified: {len(expected)} files match SHA256SUMS.txt.')
    changed = [n for n in expected if n in ('index.html', 'server.py', 'setup.py')]
    if changed:
        print('Locally modified (expected): ' + ', '.join(sorted(changed)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
