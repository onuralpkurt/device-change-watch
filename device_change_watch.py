#!/usr/bin/env python3
"""Offline baseline and drift reporting for explicitly selected local paths."""
import argparse, hashlib, json, os, stat, sys
from pathlib import Path

def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024), b''): h.update(block)
    return h.hexdigest()

def collect(paths):
    """Return normalized relative path -> metadata/content record; skip symlinks."""
    result={}
    for supplied in paths:
        root=Path(supplied).expanduser().absolute()
        if root.is_symlink(): continue
        if not root.exists(): raise ValueError(f'Path does not exist: {root.name}')
        if root.is_file(): files=[root]; base=root.parent
        elif root.is_dir():
            base=root; files=[]
            for directory, dirs, names in os.walk(root, followlinks=False):
                dirs[:]=sorted(d for d in dirs if not (Path(directory)/d).is_symlink())
                for name in sorted(names):
                    p=Path(directory)/name
                    if not p.is_symlink() and p.is_file(): files.append(p)
        else: continue
        for p in files:
            rel=p.relative_to(base).as_posix()
            key=(root.name+'/'+rel) if root.is_dir() else rel
            st=p.stat(follow_symlinks=False)
            result[key]={'sha256':digest(p),'size':st.st_size,'mode':stat.S_IMODE(st.st_mode)}
    return result

def compare(old,new):
    return {'added':sorted(new.keys()-old.keys()),'removed':sorted(old.keys()-new.keys()),'changed':sorted(k for k in old.keys()&new.keys() if old[k]!=new[k])}

def main(argv=None):
    ap=argparse.ArgumentParser(description='Offline checker for changes in selected files and directories.')
    sub=ap.add_subparsers(dest='command',required=True)
    b=sub.add_parser('baseline',help='Create or replace a local baseline'); b.add_argument('--output',required=True); b.add_argument('paths',nargs='+')
    c=sub.add_parser('check',help='Compare selected paths with a baseline'); c.add_argument('--baseline',required=True); c.add_argument('paths',nargs='+')
    args=ap.parse_args(argv)
    try:
        current=collect(args.paths)
        if args.command=='baseline':
            target=Path(args.output).expanduser(); target.parent.mkdir(parents=True,exist_ok=True)
            payload={'format':1,'files':current}
            fd=os.open(str(target),os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
            with os.fdopen(fd,'w',encoding='utf-8') as f: json.dump(payload,f,indent=2,sort_keys=True); f.write('\n')
            try: target.chmod(0o600)
            except OSError: pass
            print(f'Baseline saved ({len(current)} files). Keep it private: {target.name}')
            return 0
        raw=json.loads(Path(args.baseline).expanduser().read_text(encoding='utf-8'))
        if raw.get('format')!=1 or not isinstance(raw.get('files'),dict): raise ValueError('Unsupported or invalid baseline format')
        changes=compare(raw['files'],current); total=sum(map(len,changes.values()))
        for kind in ('added','removed','changed'):
            print(f'{kind.title()} ({len(changes[kind])}):')
            for item in changes[kind]: print('  '+item)
        print(f'Total changes: {total}')
        return 1 if total else 0
    except (OSError,ValueError,json.JSONDecodeError) as e:
        print(f'Error: {e}',file=sys.stderr); return 2
if __name__=='__main__': raise SystemExit(main())
