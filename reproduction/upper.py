"""Independent rational check of Reshetov's fourteen-plane example.

Input: A. Reshetov, A unistable polyhedron with 14 faces (2014),
Appendix A. A displayed triple n denotes n.X <= n.n, in that order.
Python >= 3.9, standard library. Run with --json to obtain all coordinates,
incidences, cone volumes, the centroid and every projection residual.
Rationals in JSON are integers or strings 'numerator/denominator'.
"""
from fractions import Fraction as F
from itertools import combinations
from math import gcd
import json
import sys

N = ((19,70,-410),(0,289,-186),(-26,-389,-2),(-6,207,-331),
     (13,-329,101),(1,-167,233),(-5,-263,181),(0,-73,253),
     (-27,-85,-443),(0,107,201),(0,181,103),(0,287,-27),
     (32,-394,-134),(0,18,244))
I = range(len(N))
J = range(3)

def require(test, message):
    if not test:
        raise ArithmeticError(message)

def dot(a,b):
    return sum(x*y for x,y in zip(a,b))

def cross(a,b):
    x,y,z = a
    u,v,w = b
    return y*w-z*v, z*u-x*w, x*v-y*u

def det(a,b,c):
    return dot(a,cross(b,c))

def sub(a,b):
    return tuple(x-y for x,y in zip(a,b))

def meet(A,B):
    """Solve A x = B by rational Gauss-Jordan elimination."""
    rows = [[F(x) for x in a]+[F(b)] for a,b in zip(A,B)]
    for r in J:
        p = next((i for i in range(r,3) if rows[i][r]), None)
        if p is None:
            return None
        rows[p], rows[r] = rows[r], rows[p]
        rows[r] = [x/rows[r][r] for x in rows[r]]
        for i in J:
            if i != r:
                rows[i] = [x-rows[i][r]*y for x,y in zip(rows[i],rows[r])]
    return tuple(row[-1] for row in rows)

def positive_spanning():
    for indices in combinations(I,4):
        four = [N[i] for i in indices]
        w = [(-1)**i*det(*(four[:i]+four[i+1:])) for i in range(4)]
        if min(w)>0 or max(w)<0:
            d = gcd(*w) * (1 if w[0]>0 else -1)
            w = [x//d for x in w]
            require(all(dot(w,col)==0 for col in zip(*four)) and min(w)>0,
                    'positive dependence')
            return [i+1 for i in indices], w
    raise ArithmeticError('no boundedness witness')

def check():
    bounded = positive_spanning()
    h = [dot(n,n) for n in N]
    require(min(h)>0 and len(set((tuple(F(x,t) for x in n))
                                  for n,t in zip(N,h)))==14, 'planes')
    vertices = set()
    nonsingular = 0
    for ids in combinations(I,3):
        x = meet([N[i] for i in ids], [h[i] for i in ids])
        nonsingular += x is not None
        if x is not None and all(dot(n,x)<=t for n,t in zip(N,h)):
            vertices.add(x)
    vertices = sorted(vertices)
    faces = [{k for k,x in enumerate(vertices) if dot(n,x)==t}
             for n,t in zip(N,h)]
    # Two facets of a 3-polytope meet in an edge, a point or the empty set.
    # Cone each edge first to its own facet barycentre, then to the origin.
    M = [F(0)]*3
    volume = F(0)
    incidence = []
    edges = set()
    for i,face in enumerate(faces):
        require(len(face)>=3, 'fewer than three vertices')
        o = tuple(F(sum(vertices[k][a] for k in face),len(face)) for a in J)
        ends = []
        for j in I:
            if j==i:
                continue
            pair = sorted(face & faces[j])
            require(len(pair)<=2, 'common vertices')
            if len(pair)==2:
                ends.append(tuple(pair))
                edges.add(tuple(pair))
        require(len(set(ends))==len(ends)==len(face) and
                all(sum(k in pair for pair in ends)==2 for k in face),'edge incidence')
        vols = []
        for j,k in ends:
            a,b = vertices[j],vertices[k]
            d = abs(det(o,a,b))/6
            require(d>0,'nonpositive tetrahedral volume')
            volume += d
            vols.append(d)
            for l in J:
                M[l] += d*(o[l]+a[l]+b[l])/4
        incidence.append(dict(facet=i+1,n=N[i],h=h[i],centre=o,
                              edges=[[j+1,k+1] for j,k in ends],volumes=vols))
    require((nonsingular,len(vertices),len(edges),len(faces))==(344,24,36,14),
            'facet, edge, vertex or nonsingular triple count')
    require(len(vertices)-len(edges)+len(faces)==2,'Euler')
    g = tuple(m/volume for m in M)
    distances = [h[i]-dot(N[i],g) for i in I]
    require(min(distances)>0,'centroid')
    q = [tuple(x/d for x in n) for n,d in zip(N,distances)]
    stable = []
    for i,n in enumerate(N):
        normal = q[i]
        foot = tuple(g[k]+distances[i]*n[k]/h[i] for k in J)
        delta = {j+1:dot(q[j],normal)/dot(normal,normal)-1 for j in I if j!=i}
        require(dot(foot,n)==h[i] and
                all(v==(dot(N[j-1],foot)-h[j-1])/distances[j-1]
                    for j,v in delta.items()), 'two computations of the foot')
        m = max(delta.values())
        require(m!=0, 'boundary foot')
        if m<0:
            stable.append(i+1)
        incidence[i].update(q=q[i],foot=foot,residuals=delta,m=m,
                            witness=max(delta,key=delta.get))
    require(stable==[11],'unique stable facet')
    require([r['m']*10**8//1 for r in incidence] ==
            [57260,214693,234926,127748,329572,70799,20735,180692,
             34273,45636,-28632194,496417,306096,359760], 'printed strict margins')
    require([len(r['edges']) for r in incidence] ==
            [6,3,8,4,6,3,4,5,6,4,6,5,7,5], 'printed polygon sizes')
    s=stable[0]-1
    parents=[]
    for i in I:
        vals=[dot(q[i],p) for p in q]
        require(vals.count(max(vals))==1, 'tied parent')
        parents.append(vals.index(max(vals))+1)
    axial=[-dot(q[s],p)/dot(q[s],q[s]) for p in q]
    require(axial.count(max(axial))==1, 'tied mark')
    marked=axial.index(max(axial))+1
    require(parents==[4,12,5,2,7,8,6,14,1,11,11,11,3,10] and marked==13,
            'two arms')
    return dict(parents=parents, mark=marked, H=max(axial), spanning=bounded,vertices=vertices,edges=len(edges),volume=volume,
                centroid=g,stable=stable,facets=incidence)

if __name__=='__main__':
    d = check()
    if sys.argv[1:]==['--json']:
        print(json.dumps(d,indent=2,default=str))
    else:
        print('boundedness',d['spanning'])
        print('f-vector',len(d['vertices']),d['edges'],len(d['facets']))
        print('volume',float(d['volume']),'centroid',*map(float,d['centroid']))
        print('facet degree witness   floor(10^8 m)   m (for display only)')
        for row in d['facets']:
            print('%3d %5d %5d %15d %22.12g' % (row['facet'],len(row['edges']),
                  row['witness'],row['m']*10**8//1,float(row['m'])))
        print('parents',d['parents'],'mark',d['mark'],'H',float(d['H']))
        print('PASS stable',d['stable'])
