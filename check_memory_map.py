"""Check the MAPS memory map, as Card 1 of the free guide prescribes.

Confirms that:
  - every path listed in the map still exists;
  - every signpost has the six fixed sections, in order;
  - the root map stays under 60 lines and each signpost under 80;
  - the root map points at every signpost, and every signpost is reachable.

Exits non-zero on any problem, so it can run unattended.

Usage:
    python3 check_memory_map.py [--map PATH]
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SECTIONS = ['Projects', 'State', 'Skills', 'Memory', 'Routines', 'Not here']
LINK = re.compile(r'^- \[([^\]]*)\]\(([^)]*)\):\s*(.*)$')


def main() -> int:
    parser = argparse.ArgumentParser(description='Validate the MAPS memory map.')
    parser.add_argument('--map', type=Path, default=None,
                        help='Folder holding index.md and areas/ (default data/user/maps)')
    args = parser.parse_args()

    base = args.map.expanduser() if args.map else \
        Path(__file__).resolve().parent / 'data' / 'user' / 'maps'
    base = base.resolve()
    root = base / 'index.md'
    problems = []

    if not root.is_file():
        print(f'Memory map root missing: {root}', file=sys.stderr)
        return 1

    root_text = root.read_text(encoding='utf-8')
    root_lines = root_text.rstrip('\n').split('\n')
    if len(root_lines) >= 60:
        problems.append(f'index.md has {len(root_lines)} lines (must stay under 60)')

    signposts = []
    for line in root_lines:
        match = LINK.match(line.strip())
        if not match:
            continue
        target = (base / match.group(2)).resolve()
        signposts.append(target)
        if not target.is_file():
            problems.append(f'signpost missing: {target}')

    areas_dir = base / 'areas'
    on_disk = sorted(areas_dir.glob('*.md')) if areas_dir.is_dir() else []
    for path in on_disk:
        if path.resolve() not in signposts:
            problems.append(f'signpost not listed in index.md: {path.name}')

    for path in signposts:
        if not path.is_file():
            continue
        text = path.read_text(encoding='utf-8')
        lines = text.rstrip('\n').split('\n')
        if len(lines) >= 80:
            problems.append(f'{path.name} has {len(lines)} lines (must stay under 80)')
        headings = [m.group(1).strip() for m in
                    (re.match(r'^##\s+(.+)$', line) for line in lines) if m]
        if headings != SECTIONS:
            problems.append(f'{path.name} sections wrong: {headings} (expected {SECTIONS})')
        for line in lines:
            match = LINK.match(line.strip())
            if not match:
                continue
            raw = match.group(2)
            if raw.startswith(('http://', 'https://')):
                continue
            target = Path(raw)
            if not target.is_absolute():
                target = (path.parent / raw).resolve()
            if not target.exists():
                problems.append(f'{path.name} lists a path that no longer exists: {raw}')

    if problems:
        print(f'{len(problems)} problem(s) in the memory map:', file=sys.stderr)
        for problem in problems:
            print(f'  {problem}', file=sys.stderr)
        return 1

    print(f'Memory map OK: {root} with {len(signposts)} signpost(s), '
          f'{len(on_disk)} on disk, all sections in order, all paths alive.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
