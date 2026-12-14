"""Stand-alone check of the domain and of every removal count.

Uses the rooted-tree generating function for completeness and canonical
parentheses with one distinguished vertex for equality. Does not import
any proof-search code or need the large archive. Individual geometric
obstructions are separate, and are essential.
"""
from collections import Counter,defaultdict
from pathlib import Path
from hashlib import sha256
import gzip,json,sys
HERE=Path(__file__).resolve().parent
def load(name,h):
    b=gzip.decompress((HERE/(name+'.json.gz')).read_bytes())
    assert sha256(b).hexdigest()==h
    return json.loads(b)
def rooted(n):
    # T=x*product_j(1-x^j)^(-t_j), differentiate logarithmically.
    t=[0,1]
    for m in range(2,n+1):
        z=sum(t[m-k]*sum(j*t[j] for j in range(1,k+1) if k%j==0)
              for k in range(1,m))
        a,b=divmod(z,m-1)
        assert not b
        t.append(a)
    return t
def lengths(t):
    # T^(d+1) counts trees with a marked vertex at depth d.
    n=len(t)-1
    power=t[:]
    for d in range(n):
        yield power[n]
        power=[sum(t[k]*power[m-k] for k in range(1,m)) for m in range(n+1)]
def main():
    if not __debug__:raise RuntimeError('enable assertions')
    t=rooted(13)
    hist=list(lengths(t))
    rows=load('parents','296f7a05d56425963e019d2a1a85069a1dac5306a84301b0f2b2c0de3609e2f2')
    register=load('assignment','03fa00cebf5c347b1bded57f6565211f678318f1d7284dccf9b0890e62510b48')
    ordinary=set()
    cases={}
    depths=Counter()
    marked_count=Counter()
    for tree,p in enumerate(rows):
        assert len(p)==12
        children=[[] for _ in range(13)]
        depth=[0]
        for u,v in enumerate(p,1):
            assert type(v)is int and 0<=v<u
            depth.append(depth[v]+1)
            children[v].append(u)
        def code(v=0,m=-1):
            return ('[' if v==m else '(')+''.join(sorted(code(w,m) for w in children[v]))+(']' if v==m else ')')
        ident=code()
        assert ident not in ordinary
        ordinary.add(ident)
        classes=defaultdict(list)
        for x in range(13):
            classes[code(m=x)].append(x)
        for orbit in classes.values():
            d=depth[orbit[0]]
            assert all(depth[m]==d for m in orbit)
            depths[d]+=1
            marked_count[d]+=len(orbit)
            if d>=4:
                cases[tree,tuple(orbit)]=d
    assert len(ordinary)==t[13]==12486
    assert [depths[d] for d in range(13)]==hist
    assert len(cases)==sum(hist[4:])==43342
    assert sum(marked_count[d] for d in range(4,13))==57714
    print('rooted counts',t[1:])
    print('depth, orbits, positions')
    for d in range(13):print(d,hist[d],marked_count[d])
    steps=register['steps']
    assigned=[[]for _ in steps]
    seen=set()
    for k,m,orbit,address,step in register['claims']:
        assert type(step)is int and 0<=step<len(steps)
        key=(k,tuple(sorted(orbit)))
        assert key in cases and m in orbit and key not in seen
        seen.add(key)
        assigned[step].append((k,m,orbit,address))
    assert seen==cases.keys()
    def stats(one):
        return len({row[0] for row in one}),len(one),sum(len(row[2]) for row in one)
    # Aggregate backwards so that live tree counts do not require set subtraction
    # by tree ID, which would be incorrect for partially removed trees.
    live=set()
    num=weight=0
    for step in reversed(range(len(steps))):
        name,ng,nc,nw,r,a,b=steps[step]
        assert (r,a,b)==(len(live),num,weight)
        assert stats(assigned[step])==(ng,nc,nw) and nc>0
        live.update(q[0] for q in assigned[step])
        num+=nc
        weight+=nw
    print('initial marked domain',len(live),num,weight)
    print('step (zero based), reference, remaining trees/orbits/positions')
    for i,(name,*counts) in enumerate(steps):
        if '--all' in sys.argv or i in {16,17,65,77,78,94,95,148,201,285,295,296,297,298,299,300}:
            print(i,name,*counts[-3:])
    assert (num,weight)==(43342,57714) and len(steps)==301
    print('PASS enumeration and attribution. Geometry must be checked separately.')
if __name__=='__main__':main()
