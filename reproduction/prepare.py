"""Unpack the two proof archives to a NEW directory or verify a prior extraction.

This program has no network access requirement. It installs no packages.
See README.md for the Python and C environments needed to run the proofs.
"""
from pathlib import Path, PurePosixPath, PureWindowsPath
from hashlib import sha256, file_digest
import argparse
import json
import os
import shutil
import zipfile

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parent/'proof-data.zip'
EXTRA = HERE.parent/'proof-extra.zip'
MANIFESTS = {
    'front':'ca3d163bab055381827226140568f3bef7eaac187cebd76878e0b63e9e442356',
    'marked':'ca3d163bab055381827226140568f3bef7eaac187cebd76878e0b63e9e442356',
    'ordinary':'452e375f151f08da283571c9c6e67f1df8b29cf0dd8f9b7ed611fddd336cbfba'
}
def extras():
    d = {'tmp/a122guarded.log':'208551126e3448f4358003657d639abcd39ed61bd1238d8fc4e70ed33164a8f5'}
    for stem,h in MANIFESTS.items():
        b=(HERE/'replay'/(stem+'_inputs.json')).read_bytes()
        ensure(sha256(b).hexdigest()==h,'unrecognized input list '+stem)
        for k,v in json.loads(b).items():
            ensure(d.setdefault(k,v)==v,k)
    ensure(len(d)==403,'extra inputs')
    return d
INDEX = 'tmp/a228bind.json'
PIN = '59a9f20935d8ef674958f763178f1663742220ec1feddcadce1771fd408d3259'
LOGS = '59507e63739f87d5e5cd910da7de23cae491b90d635542a5d91f51bfbf797038'
EXCLUDE = {'tmp/census_ordinary_scope333_verify.exe',
           'tmp/census_ordinary_scope333initial_verify.exe',
           'tmp/height5_compiler/ziglang/zig.exe',
           'tmp/post301_generic333/10109/verify.exe'}
def ensure(x,detail):
    if not x:raise ValueError(detail)
def digest(p):
    with p.open('rb') as f:return file_digest(f,'sha256').hexdigest()
def manifest(raw):
    ensure(sha256(raw).hexdigest()==PIN,'unrecognized index')
    table=json.loads(raw)['sha256']
    ensure(len(table)==15607 and EXCLUDE=={k for k in table if k.endswith('.exe')},'scope')
    for k in EXCLUDE:del table[k]
    data=(HERE/'redacted.json').read_bytes()
    ensure(sha256(data).hexdigest()==LOGS,'log revision table')
    changes=json.loads(data)
    ensure(len(changes)==8 and all(k in table and k.endswith('.log') for k in changes),
           'redactions')
    table.update(changes)
    table[INDEX]=PIN
    return table

def safe(table):
    names=set()
    for p in table:
        n=PurePosixPath(p)
        ensure(not n.is_absolute() and '..' not in n.parts and p==n.as_posix()
               and not PureWindowsPath(p).drive and ':' not in p and '\\' not in p
               and all(part.rstrip(' .')==part for part in n.parts),p)
        ensure(p.casefold() not in names,p)
        names.add(p.casefold())

def unpack_one(archive,root,table):
    with zipfile.ZipFile(archive,'r')as z:
        safe(table)
        entries=z.infolist()
        ensure(len(entries)==len(table) and set(z.namelist())==set(table),'archive members')
        total=sum(e.file_size for e in entries)
        ensure(shutil.disk_usage(root).free>total+2**30,'need space for extraction')
        print('Extracting',len(entries),'files,',total,'bytes',flush=True)
        for i,e in enumerate(entries,1):
            p=root/e.filename
            p.parent.mkdir(parents=True,exist_ok=True)
            ensure(p.resolve().is_relative_to(root),e.filename)
            g=sha256()
            with z.open(e)as src,p.open('xb')as dst:
                while block:=src.read(1024**2):
                    dst.write(block)
                    g.update(block)
            ensure(g.hexdigest()==table[e.filename],e.filename)
            if i%1000==0:print('Unpacked and checked',i,flush=True)
    print('PASS',archive.name,len(table),'digests. No arithmetic run.')
    return table

def unpack(archive,extra,root):
    ensure(not root.exists(),'choose a fresh target directory')
    with zipfile.ZipFile(archive,'r') as z,zipfile.ZipFile(extra,'r')as x:
        first=manifest(z.read(INDEX))
        second=extras()
        ensure(not first.keys()&second.keys(),'overlap')
        safe({**first,**second})
        for a,b in ((z,first),(x,second)):
            ensure(len(a.infolist())==len(b) and set(a.namelist())==set(b),'archive members')
        total=sum(i.file_size for a in (z,x)for i in a.infolist())
        ensure(total==14208328901+970926843+1341,'total size')
    root.mkdir(parents=True,exist_ok=False)
    ensure(shutil.disk_usage(root).free>total+2**30,'need space for extraction')
    unpack_one(archive,root,first)
    unpack_one(extra,root,second)
    return {**first,**second}

def verify(root):
    table=manifest((root/INDEX).read_bytes())
    table.update(extras())
    safe(table)
    for i,(p,h)in enumerate(sorted(table.items()),1):
        f=(root/p).resolve(strict=True)
        ensure(f.is_relative_to(root) and digest(f)==h,p)
        if i%1000==0:print('Checked',i,flush=True)
    print('PASS extracted files,',len(table),'digests. No arithmetic run.')
    return table

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path,help='Target for unpacking, or existing tree with --verify')
    p.add_argument('--archive',type=Path,default=ARCHIVE)
    p.add_argument('--extra',type=Path,default=EXTRA)
    p.add_argument('--verify',action='store_true')
    args=p.parse_args()
    root=args.root.expanduser().absolute()
    if args.verify:verify(root.resolve(strict=True))
    else:
        ensure(not root.is_symlink() and not os.path.lexists(root),'target must be new')
        unpack(args.archive,args.extra,root.resolve())
if __name__=='__main__':main()
