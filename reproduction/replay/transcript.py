"""Independent, scratch-free binding of the computation trace to the
730 claims. This checks transcripts. It does not execute the geometry.
No imports of project modules. Run from the prepared data root."""
import json,re,sys,hashlib
from collections import Counter,defaultdict
from pathlib import Path
if not __debug__:raise SystemExit("assertions required")
# Public distribution: same trace tests, with the unpacked root as cwd.
T=(Path.cwd()/'tmp').resolve();H=T.parent
LOGS=Path(__file__).resolve().parents[1]/'redacted.json'
assert hashlib.sha256(LOGS.read_bytes()).hexdigest()=='59507e63739f87d5e5cd910da7de23cae491b90d635542a5d91f51bfbf797038'
NEW=json.loads(LOGS.read_bytes())
MASTER=json.loads((T/'a228bind.json').read_bytes())['sha256']
def expected(p,h):
    k=p.resolve().relative_to(H).as_posix()
    if k in NEW:
        assert MASTER[k]==h and k.endswith('.log')
        return NEW[k]
    return h
OUT=T/'a185mid.json'
def digest(f):
    with f.open('rb')as s:return hashlib.file_digest(s,'sha256').hexdigest()
def check(file=OUT):
    o=json.loads(file.read_bytes())
    fixed=o['fixed'];scripts=o['sources']
    for d in fixed,scripts:
        for x,h in d.items():
            p=H/x
            assert not Path(x).is_absolute() and '..'not in Path(x).parts
            assert p.resolve().is_relative_to(H) and digest(p)==expected(p,h),x
    mid=o['receipts']
    assert [i for i,*_ in mid]==list(range(54,138))
    assert len({v[4]for v in mid})==37
    A,B=o['parent'],o['ledger']
    a,b=H/A,H/B
    assert fixed[A]=='14b182f7644a46929630b41fbeffbd7805461be9b9c9120bf08ae49c5150f962'
    assert fixed[B]=='3d1b2feb6b4900382fb1b3921a4392ba466916e8a0d68d0bd14571d44f6bb1fc'
    ledger=json.loads(b.read_bytes());base=json.loads(a.read_bytes())
    known=set(map(tuple,base['maximizing_remaining']))
    assert len(known)==907 and len(ledger['full_receipts'])==147 and ledger['previous']==[a.name,fixed[A]]
    reports=defaultdict(set);cmds=o['commands'];passed=o['done']
    assert set(passed)=={x[0]for x in cmds} and len(cmds)==233 and sum(j<'77'for j in passed)==205
    assert sum(len(x[-1])for x in cmds if x[0]<'77')==214
    cnt=Counter();project=set()
    def children(v):
        total=0
        for cmd,args,ret,kids in v:
            assert ret==0
            total+=1+children(kids)
        return total
    for k,flags,script,args,items in cmds:
        assert '-B'in flags and not any('-O'in arg for arg in flags)
        assert passed[k]
        for name,h,n,m,nchild,builds in passed[k]:
            p=T/'a135trace'/name
            assert digest(p)==expected(p,h)
            body=p.read_text('utf-8-sig',errors='replace').splitlines()
            assert all('Traceback ('not in l for l in body)
            for l in body:
                v=re.fullmatch(r'verified (\S+) ([0-9a-f]{64})',l)
                if v:reports[v.groups()].add(k)
            inputs,=[json.loads(l[11:])for l in body if l.startswith('AUDIT_READ ')]
            writes,=[json.loads(l[12:])for l in body if l.startswith('AUDIT_WRITE ')]
            assert len(inputs)==n and len(writes)==m
            assert 'tmp\\'+script.lower()in inputs
            assert builds==[l for l in body if l.startswith('CHECKED_BUILD ')]
            assert nchild==sum(children(json.loads(l[9:]))for l in body if l.startswith('CHILDREN '))
            cnt['builds']+=len(builds);cnt['child']+=nchild
            for f in inputs:
                if '__pycache__' in f:continue
                if re.fullmatch('a137-child-[a-f0-9]{32}.json',f):
                    assert f in writes
                elif f.endswith('.dll'):
                    assert f in writes and builds
                else:project.add(f)
    assert project<=set(scripts)
    assert cnt['builds']==7
    rest=set(known);groups=Counter();index={v[0]:v for v in mid}
    for i,(fn,h)in enumerate(ledger['full_receipts'],1):
        f=b.parent/'crossing_meridian'/fn
        assert digest(f)==h
        raw=json.loads(f.read_bytes())
        z=set(map(tuple,raw['excluded']))
        assert z and z<=rest and len(z)==len(raw['excluded']) and raw['ref']==ledger['previous']
        rest-=z
        groups['early' if i<54 else 'mid' if i<=137 else 'late']+=len(z)
        if 54<=i<=137:
            _,_,receipt_name,d,_,ids,rows=index[i]
            assert fn==receipt_name and h==d
            assert z==set(map(tuple,rows)) and len(z)==len(rows)
            assert ids and set(ids)<=reports[fn,h]
    assert len(rest)==10 and groups['mid']==730 and known-rest==set(map(tuple,ledger['direct']))
    print('HASHED',len(fixed),len(scripts),'builds',cnt['builds'],'child invocations',cnt['child'])
    print('84 reports bound to their runs',dict(groups),'remaining',sorted(rest))
    print('PASS',digest(file))
if __name__=='__main__':check()



