"""Copy compatible user data into this new package, without editing the old one."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import shutil
import tempfile

BASE=Path(__file__).resolve().parent

def linked(path):
    return path.is_symlink() or (path.exists() and getattr(path.lstat(),'st_file_attributes',0) & 0x400)

NAMES=('brain.json','source.json','config.json','panels.json','branding.json')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('previous',type=Path,help='Previous extracted dashboard folder')
    parser.add_argument('--apply',action='store_true',help='Copy reviewed data into this new package')
    args=parser.parse_args()
    previous=args.previous.expanduser()
    if linked(previous):parser.error('Previous folder cannot be a symlink')
    previous=previous.resolve(strict=True)
    if previous==BASE:parser.error('Choose the previous package, not this folder')
    if not (previous/'VERSION.txt').is_file() or not (previous/'VERSION.txt').read_text().startswith('AI OS Dashboard'):
        parser.error('Previous folder is not an extracted AI OS Dashboard package')
    old=previous/'data/user';dest=BASE/'data/user'
    if linked(previous/'data') or linked(old) or not old.is_dir():parser.error('Previous user data is missing or linked')
    if linked(BASE/'data') or linked(dest):parser.error('New data directory is linked')
    if dest.exists() and any(dest.iterdir()):parser.error('New package already has user data. Use a fresh extraction; nothing was overwritten')
    chosen=[]
    for name in NAMES:
        source=old/name
        if linked(source):parser.error('Linked user data is not supported')
        if not source.exists():continue
        if not source.is_file() or source.stat().st_size>16*1024*1024:parser.error('Unsupported user data file')
        try:
            snapshot=source.read_bytes()
            value=json.loads(snapshot.decode('utf-8'))
        except (OSError,ValueError,UnicodeError):parser.error('Invalid user JSON; keep the old folder and repair before updating')
        if not isinstance(value,dict):parser.error('User JSON must contain an object')
        chosen.append((name,snapshot))
    if not any(name=='brain.json' for name,_ in chosen):parser.error('No imported graph found; import notes directly instead')
    print('Copy plan: '+', '.join(name for name,_ in chosen))
    print('Original notes and previous package remain unchanged.')
    if not args.apply:
        print('Preview only. Add --apply to copy into this fresh package.');return
    parent=BASE/'data';parent.mkdir(exist_ok=True)
    staging=Path(tempfile.mkdtemp(prefix='.update-',dir=parent))
    try:
        for name,snapshot in chosen:(staging/name).write_bytes(snapshot)
        if dest.exists():dest.rmdir()  # Only an empty destination is accepted.
        staging.rename(dest)
    finally:
        if staging.exists():shutil.rmtree(staging)
    print('User data copied. Run: python3 setup.py --user')
    print('Browser layout stays at its existing browser/origin. Keep the old folder for rollback.')


if __name__=='__main__':main()
