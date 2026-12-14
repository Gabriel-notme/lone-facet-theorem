"""Five two-arm obstructions. Run from the unpacked proof root, with assertions.

--check reads proofs of incidence and compares records. Only --full calls the
individual geometry programs. --full --group ... selects a subset of those.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

T=Path('tmp')
MASTER='59a9f20935d8ef674958f763178f1663742220ec1feddcadce1771fd408d3259'
TRACE='6314bf3ec38cc2f78b33f20e4597dff0c66d8f82e5dca882f7e123e110c2c805'
NAMES=(27,41,52,93,113)
CLOSERS=[f'a{i}close' for i in NAMES]
ARMS={7719:6,7509:5,7077:4,5888:2,6597:3}
TRIPLES=[(7719,6,40),(7509,11,208),(7509,12,273),(7077,11,239),
         (7077,12,274),(5888,10,193),(5888,11,279),(6597,10,192),
         (6597,11,267),(6597,12,298)]
JOBS={
    '66':['a27close --all'],
    '57':['a41close --all'],
    '48':['a52close --all'],
    '210':['s42seal --replay','a93close'],
    '39prefix':['a112prefix links first window'],
    '39L2a':['a108seal --all'],
    '39L2b':['z47Tiny','z47Side','z47Main','z47Check','z47Tail','z47Geo',
              'z47Plane','z47Replay A hlmnofr','z47Replay B hlmnofr',
              'z47Report','z47Manifest','s46tails','s46interface'],
    '39L3geometry':['h45guard','h45guard2','h49guard','h49outer','h49reverse',
                   'h49pos','h45grid','h46audit 3'],
    '39L3a':['h49wide 0 40 80','h49audit 0 40 80',
              'h49mid 0,11,13 40,11,13 80,11,13 0,10,11 40,10,11 80,10,11',
              'h49proof 0,11,13 40,11,13 80,11,13 0,10,11 40,10,11 80,10,11',
              'a63prefix','h49mid 0,8,10 40,8,10 80,8,10',
              'h49proof 0,8,10 40,8,10 80,8,10','h50fill 0 40 80',
              'h50proof 0 40 80','h50close 0 40 80','h50cover 0 40 80',
              'a60budget','h51bound','h51reverse','h49mid 0,0,8 40,0,8 80,0,8',
              'h49proof 0,0,8','h51proof --original 40 80','h51fill 0 40 80',
              'h51proof 0 40 80','h51pass 0 40 80','h51audit 0 40 80',
              'h52local 0 40 80','h52audit 0 40 80','h52finish 0 40 80',
              'h52proof 0 40 80','h52edge','h52check','h49seal','h50seal','h52seal'],
    '39L3b':['z47Window','h53grid --check','h53verify','h54guard','h54guard2',
              'h54edge','h54bound','h54reverse','h55front','h58edge','h60domain',
              'h54first 8 3 9 5 6 7 4 0 1 2','h54replay 8 3 9 5 6 7 4 0 1 2',
              'h55step 8 3 9 6 5 4 7 0 1 2','h55replay 5 8 9 6 4 3 7 0 1 2',
              'h56step 8 9 7 3 6 4 2 1 0','h56replay 5 8 9 7 3 6 4 2 1 0',
              'h57step 6 3 4 7 8 9 1 0 2','h57replay 5 8 9 7 3 6 4 1 0 2',
              'h58step 6 3','h58replay 6 3','h59step 4 7 0 8 9','h59old 1 2',
              'h59replay 0 1 4 7 8 2 9','h60step 8 9 2','h60replay 8 9 2',
              'h61final','h61replay','a112legacy']
}

def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def read(name):
    return json.loads((T/name).read_bytes())

def records():
    assert sha(T/'a228bind.json')==MASTER
    assert sha(T/'a223trace.json')==TRACE
    hashes=read('a228bind.json')['sha256']
    trace=read('a223trace.json')
    required={f for e in trace['events'] if Path(e['name']).stem in CLOSERS
              for f in e['reads']}
    assert len(required)==4150
    for f in sorted(required):
        assert sha(Path(f))==trace['sha256'][f]==hashes[f],f
    for group,items in JOBS.items():
        for item in items:
            name='tmp/'+item.split()[0]+'.py'
            assert name in required,(group,name)
    assert 'tmp/s45switch.py' in required
    # Reading the contemporaneous recipes also detects accidental omissions.
    for f in ('h49bands','h50bands','h52bands','h61bands','z47Full','s46review'):
        cmds=re.findall(r'^ *py .*?tmp/(\w+)\.py(.*)$',
                        (T/(f+'.md')).read_text('utf-8-sig'),re.M)
        assert cmds
        for job,args in cmds:
            q=(job+args).strip()
            if job=='h61seal':
                assert 'a112legacy' in JOBS['39L3b'] # original driver in a temporary folder
            else:
                assert any(q in items for items in JOBS.values()),q
    # Recover each marked path from the actual parents and the branch degrees.
    parent={k:p for k,p,_ in read('census_joint_single_ledgers/four_step_root_weight_wave_4_ledger.json')['trees']}
    paths={(k,m):p for k,m,p in read('true_282_max_first_parent_transfer.json')['open_paths']}
    prev='cohort281_333/verified_dec13_direct_10_3d1b2feb6b4900382fb1.json'
    rem=set(TRIPLES)
    assert set(map(tuple,read(prev)['maximizing_remaining']))==rem
    for i,tree in zip(NAMES,ARMS,strict=True):
        f=f'a{i}ledger.json'
        obj=read(f)
        assert obj['previous_sha256']==sha(T/prev)
        claims=[obj['new_exclusion']] if i==27 else obj['new_exclusions']
        assert set(map(tuple,claims))=={t for t in rem if t[0]==tree}
        p=parent[tree]
        assert len(p)==13 and p[0]==-1 and p.count(0)==2
        assert all(p.count(v)<=1 for v in range(1,13))
        def path(m):
            a=[m]
            while a[-1]!=0:
                v=p[a[-1]]
                assert v not in a and 0<=v<13
                a.append(v)
            return a
        arms=[path(i) for i in range(1,13) if i not in p]
        b=ARMS[tree]
        assert sorted(len(a)-1 for a in arms)==[b,12-b]
        assert set(arms[0])&set(arms[1])=={0}
        for k,m,r in claims:
            assert paths[k,m][r]==path(m)
            rem.remove((k,m,r))
        assert set(map(tuple,obj['remaining']))==rem and obj['excluded_total']==907-len(rem)
        prev=f
        print('incidence',tree,b,12-b,'removed',len(claims),'left',len(rem),flush=True)
    assert not rem
    return required

def run(cmd):
    start=time.monotonic()
    name,*args=cmd.split()
    print('BEGIN',cmd,flush=True)
    subprocess.run([sys.executable,'-B','-X','utf8','-u',str((Path(__file__).resolve().parent if name in ('six_weights','nine_cells') else T)/(name+'.py')),*args],
                   check=True,env=dict(os.environ,OPENBLAS_NUM_THREADS='1',
                   MKL_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONUTF8='1',
                   PYTHONDONTWRITEBYTECODE='1',PYTHONPATH='',PYTHONOPTIMIZE=''))
    print('END',cmd,'elapsed',int(time.monotonic()-start),flush=True)

def common(selected):
    if any(k in selected for k in ('66','57','48','39prefix')):
        yield 's45switch'
    if '66' in selected:
        yield 'six_weights'
    if '39L3b' in selected:
        yield 'nine_cells --check'

def main():
    if not __debug__ or sys.version_info<(3,12):
        raise RuntimeError('Use CPython 3.12 with assertions')
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group(required=True)
    for name in ('list','check','full'):
        g.add_argument('--'+name,action='store_true')
    p.add_argument('--group',help='Comma-separated subset. See --list.')
    args=p.parse_args()
    selected=args.group.split(',') if args.group else list(JOBS)
    if not selected or any(k not in JOBS for k in selected) or len(set(selected))!=len(selected):
        p.error('unknown or duplicate group')
    if args.list:
        for cmd in common(selected):print('common',cmd)
        for k in selected:
            print(k,len(JOBS[k]))
            for cmd in JOBS[k]:print('   ',cmd)
        return
    records()
    if args.check:
        for name in CLOSERS:run(name)
        print('PASS ten marks, incidence and stored evidence only')
        return
    for cmd in common(selected):run(cmd)
    for k in selected:
        for cmd in JOBS[k]:
            run(cmd)
    records()
    for name in CLOSERS:run(name)
    print('PASS two-arm calculation for',','.join(selected))

if __name__=='__main__':main()
