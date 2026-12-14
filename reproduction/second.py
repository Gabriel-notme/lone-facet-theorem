"""Independent integer determinants for the corrected two second-step cases.
No dependency on the other verifier. Four corners per case.
"""
from itertools import permutations,combinations
if not __debug__:raise RuntimeError
# e,g in 1/10000. t in 1/100. beta numerator over 60.
# After beta, s,v and four comparison multipliers have scale 100000.
rows=[
(110,0,110,20,-3398,56223,24508,45239,67122,109198),
(110,0,110,21,-3266,56223,26292,46832,64337,103869),
(110,0,175,20,-3398,65791,31967,60051,77714,118668),
(110,0,175,21,-3266,65791,33964,61753,74869,113559),
(11,11,110,20,-3407,51319,21912,41346,61015,100008),
(11,11,110,21,-3120,51319,23634,42681,57987,94351),
(11,11,175,20,-3407,67160,32648,61205,79324,121196),
(11,11,175,21,-3120,67160,34678,62638,76296,115980)]
S=588*10**16
def q(n,m):
    z,r=divmod(n,m)
    assert not r
    return z
def matrix(e,g,t,b,s,v,x,y,z,f):
    assert min(x,y,z,f)>0
    x,y,z,f,s,v=[m*(S//100000)for m in (x,y,z,f,s,v)]
    w=6749184*(S//10**8)
    A=q(140608*(100-t)*S,10**8)-q(S,588 if b==20 else 28)
    C=2*(s+q(b*v,60)+q(e*A-g*z,10000))
    d=-x-q(s*t,100)
    u=v+q(s*(t-100),100)
    h=q(w*t,100)
    return [[C,d,0,-w,u],[d,2*x,-y,h,0],[0,-y,2*y,A-z,0],
            [-w,h,A-z,2*z,-f],[u,0,0,-f,2*f]]
def det(B,idx):
    d=0
    for p in permutations(idx):
        t=1
        for k,v in enumerate(p):
            t*=B[idx[k]][v]
            for u in p[:k]:
                if u>v:t=-t
        d+=t
    return d
def main():
    count=0
    assert len(rows)==8
    assert {(r[0],r[1]) for r in rows}=={(110,0),(11,11)}
    for a in (rows[:4],rows[4:]):
        assert {(r[2],r[3]) for r in a}=={(110,20),(110,21),(175,20),(175,21)}
        assert len({(r[3],r[4])for r in a})==2
        assert len({(r[2],r[5])for r in a})==2
    for r in rows:
        B=matrix(*r);lead=[]
        for n in range(1,6):
            vals=[det(B,t)for t in combinations(range(5),n)]
            assert min(vals)>0
            lead.append(vals[0]*10**14//S**n)
            count+=len(vals)
        print(*r[:4],*lead)
    assert count==248
    print('PASS 248 integer determinants. Leading minors of 2Q times 10^14, down.')
if __name__=='__main__':main()
