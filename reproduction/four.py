"""Four-step endpoint gap, independent Sylvester check.

All entries are explicit coefficients of the scalar quadratic form in
(e, q1, q2, q3, f). Uses leading principal minors and Laplace expansion.
No original project files, no numerical libraries or floating point.
"""
from fractions import Fraction as F
from itertools import product
from functools import reduce
S = [
    [-212907,-233946,-195484,-207318,-207317,-229918,-192693,-208520],
    [-52126,-52813,-53635,-51694,-60183,-55974,-58595,-48897],
    [3433,-908,3318,-2620,1561,-4744,-2085,-11847],
    [3123458,2231194,3191608,2536601,2465175,1443711,3373888,2681363],
]
D = [
    [1555405,2595153,4066028,6214987],
    [1644012,2732456,4231114,6165243],
    [1110532,1881557,2957617,4570399],
    [1199405,2026032,3165523,4489012],
    [1780039,2976375,4910894,6466217],
    [1869749,3115312,5082567,6404880],
    [1456816,2459681,4101130,5259948],
    [1547669,2603757,4323363,5155561],
    [1344737,2347202,3637435,5055378],
    [1431271,2488768,3799773,4987983],
    [833194,1528465,2386141,3157072],
    [920194,1679254,2607365,3041992],
    [2009609,3431166,5550133,6867099],
    [2102596,3559527,5707003,6800935],
    [1668410,2885133,4736944,5552152],
    [1764479,3018213,4971151,5422863],
]
def det(A):
    if len(A)==1:return A[0][0]
    return sum((-1)**k*e*det([r[:k]+r[k+1:] for r in A[1:]])
               for k,e in enumerate(A[0]) if e)

def matrix(bits):
    def number(bits):return reduce(lambda x,y:2*x+y,bits,0)
    C=F(1733,5000)
    L=[F(j,100) for j in (49,29,13,0)]
    A=L[0]**3
    W=A-L[0]**4
    sigma=A-F(3,4)+1/(2*C)+1/(4*C*C)
    T=[(F(83,100),F(63,50)),(F(37,50),F(24,5)),(F(37,50),F(12)),(F(1,3),C)]
    t=[p[b] for p,b in zip(T,bits)]
    beta=t[3]
    s=[F(S[i][number(bits[:i]+bits[i+1:])],10**7) for i in range(4)]
    d=[F(v,10**7) for v in D[number(bits)]]
    assert min(d)>=0 and F(31,270)*sigma>W
    # Constant and M-coefficient in the affine lower bound
    P=W*C/(1+C)-W*(C-beta)/(1+C)**2
    R=(A-F(3,4)+1/(4*C))/(1+C)+sigma*(C-beta)/(1+C)**2
    G=[[F(0) for j in range(5)] for i in range(5)]
    def add(i,j,x):
        G[i][j]+=x/2
        G[j][i]+=x/2
    add(0,0,P+sum(s[:3])+beta*s[3]-F(1,10**6))
    add(0,4,s[3]+sum(t[i]*s[i] for i in range(3)))
    for i in range(3):
        l=L[i]**3-L[i+1]**3
        w=l-L[i]**4+L[i+1]**4
        R-=l*t[i]
        add(i+1,4,w*t[i])
        add(0,i+1,-s[i]*t[i])
    add(3,4,F(31,30)*R)
    for i in range(4):
        add(i+1,i+1,d[i])
        add(i,i+1,-d[i])
    return G

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    rows=[]
    for bits in product((0,1),repeat=4):
        g=matrix(bits)
        minors=[det([r[:k] for r in g[:k]]) for k in range(1,6)]
        assert min(minors)>0
        rows.append(minors)
    for k,p in enumerate(zip(*rows),1):
        scale=[6,7,8,13,20][k-1]
        lower=min(p)*10**scale//1
        assert lower>0
        print(k,'minimum leading minor times 10^%d, rounded down:'%scale,lower)
    print('PASS 16 matrices, 80 positive leading minors')
