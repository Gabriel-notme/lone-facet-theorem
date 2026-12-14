"""Cross-check the actual TeX tables without importing the verification code.

Usage: python audit_tables.py PATH_TO_ARTICLE_DIRECTORY
For the source archive this directory is ../article when run from reproduction.
For an unpacked arXiv source it is ../.. from anc/reproduction.

This checks the displayed example and the combinatorial differences in the
tables. The numerical obstructions for the thirteen-facet problem are separate.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, permutations
from pathlib import Path
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent


def rows(source):
    """Read table cells, ignoring TeX line endings and spacing outside tables."""
    inside = False
    for line in source.splitlines():
        line = line.strip()
        if line.startswith(r'\begin{tabular}'):
            inside = True
        elif line.startswith(r'\end{tabular}'):
            inside = False
        elif inside and '&' in line:
            yield [x.strip() for x in line.removesuffix('\\\\').split('&')]


def number(cell):
    txt = cell.replace('$', '').replace(r'\boldsymbol', '').replace(r'\textbf', '')
    return int(txt.strip('{}'))


def dot(p, q):
    return sum(a*b for a, b in zip(p, q, strict=True))


def sub(p, q):
    return tuple(a-b for a, b in zip(p, q, strict=True))


def det(a, b, c):
    return sum(a[i]*(b[(i+1)%3]*c[(i+2)%3]-c[(i+1)%3]*b[(i+2)%3])
               for i in range(3))


def example(source):
    # Recover the normals from the printed table, before opening upper.json.
    cells = {}
    for row in rows(source):
        if len(row) != 14 or not row[0].isdecimal():
            continue
        for half in (row[:7], row[7:]):
            i, a, b, c, degree, witness, margin = map(number, half)
            assert i not in cells
            cells[i] = ((a,b,c), degree, witness, margin)
    assert sorted(cells) == list(range(1,15))
    n = {i: cells[i][0] for i in cells}
    h = {i: dot(n[i], n[i]) for i in n}
    assert min(h.values()) > 0
    assert len({tuple(F(x,h[i]) for x in n[i]) for i in n}) == 14
    assert det(n[1], n[2], n[3]) != 0
    for j in range(3):
        assert dot((870218,3244239,794695,4127928), [n[i][j] for i in (1,2,3,6)]) == 0
    # Cramer's rule and the full set of supporting inequalities.
    vertices = set()
    independent = 0
    for triple in combinations(n,3):
        cols = list(zip(*(n[i] for i in triple)))
        den = det(*cols)
        if den == 0:
            continue
        independent += 1
        rhs = tuple(h[i] for i in triple)
        x = tuple(F(det(*cols[:j], rhs, *cols[j+1:]), den) for j in range(3))
        if all(dot(n[i],x) <= h[i] for i in n):
            vertices.add(x)
    assert (independent, len(vertices)) == (344,24)

    # Directed boundary edges are detected by strict orientation in the
    # plane. Cone a fan from a facet vertex to one fixed polytope vertex.
    # No facet barycentres or tetrahedra based at the origin are used here.
    anchor = min(vertices)
    volumes = []
    first = [F(0)]*3
    edges = set()
    faces = {}
    for i in n:
        verts = {v for v in vertices if dot(n[i],v) == h[i]}
        assert len(verts) == cells[i][1] >= 3
        boundary = [(a,b) for a,b in permutations(verts,2)
                    if all(det(sub(b,a),sub(c,a),n[i]) > 0 for c in verts-{a,b})]
        assert len(boundary) == len(verts)
        nxt = dict(boundary)
        assert set(nxt) == set(nxt.values()) == verts
        polygon = [min(verts)]
        while len(polygon) < len(verts):
            polygon.append(nxt[polygon[-1]])
        assert set(polygon) == verts and nxt[polygon[-1]] == polygon[0]
        faces[i] = {tuple(sorted(e)) for e in boundary}
        edges.update(faces[i])
        for a,b in zip(polygon[1:-1],polygon[2:],strict=True):
            c = polygon[0]
            vol = det(sub(c,anchor),sub(a,anchor),sub(b,anchor))/6
            assert vol >= 0 and (vol == 0) == (anchor in verts)
            volumes.append(vol)
            for j in range(3):
                first[j] += vol*(anchor[j]+a[j]+b[j]+c[j])/4
    assert len(edges) == 36
    volume = sum(volumes)
    g = tuple(v/volume for v in first)
    heights = {i:h[i]-dot(n[i],g) for i in n}
    assert min(heights.values()) > 0
    ref = json.loads((HERE/'upper.json').read_bytes())
    assert g == tuple(map(F,ref['centroid'])) and volume == F(ref['volume'])
    ids = {i:tuple(map(F,x)) for i,x in enumerate(ref['vertices'],1)}
    assert len(ids) == len(vertices) and set(ids.values()) == vertices
    stable = []
    margins = {}
    assert len(ref['facets']) == 14
    for i in sorted(n):
        r = ref['facets'][i-1]
        assert i == r['facet'] and n[i] == tuple(r['n'])
        assert {tuple(sorted((ids[a],ids[b]))) for a,b in r['edges']} == faces[i]
        foot = tuple(g[k]+heights[i]*n[i][k]/h[i] for k in range(3))
        assert dot(n[i],foot) == h[i] and foot == tuple(map(F,r['foot']))
        delta = {j:(dot(n[j],foot)-h[j])/heights[j] for j in n if j != i}
        assert delta == {int(k):F(x) for k,x in r['residuals'].items()}
        m = max(delta.values())
        assert m == F(r['m']) != 0
        assert delta[cells[i][2]] == m and m*10**8//1 == cells[i][3]
        margins[i] = m
        if m < 0:
            stable.append(i)
    assert stable == [11] and min((m,i) for i,m in margins.items() if m>0)[1] == 7
    print('PASS Section 11: 14 planes, 24 vertices, 36 edges, volume, centroid,')
    print('14 feet and 182 residuals. Stable facet 11. Smallest positive margin on 7.')


def insert_leaf(tree):
    """All canonical results of adjoining one leaf, including at the root."""
    yield tuple(sorted(tree+((),)))
    for i,branch in enumerate(tree):
        for graft in insert_leaf(branch):
            yield tuple(sorted(tree[:i]+(graft,)+tree[i+1:]))


def cover(source):
    # Every rooted tree with at least two vertices has a non-root leaf.
    # Remove one to obtain the inverse step to insert_leaf.
    current = {()}
    for _ in range(12):
        current = {new for tree in current for new in insert_leaf(tree)}
    assert len(current) == 12486
    parents = json.loads(gzip.decompress((HERE/'parents.json.gz').read_bytes()))
    cases = {}
    depth_count = Counter()
    position_count = Counter()
    for idx,parent in enumerate(parents):
        assert len(parent) == 12 and all(0 <= p < i for i,p in enumerate(parent,1))
        kids = [[] for _ in range(13)]
        for i,p in enumerate(parent,1):
            kids[p].append(i)
        rooted = {}
        for v in reversed(range(13)):
            rooted[v] = tuple(sorted(rooted[j] for j in kids[v]))
        current.remove(rooted[0])
        # Cut every edge on the marked path. The ordered sequence of
        # residual rooted components determines the marked type bijectively.
        groups = defaultdict(list)
        for mark in range(1,13):
            sequence = [rooted[mark]]
            v = mark
            while v:
                p = parent[v-1]
                sequence.append(tuple(sorted(rooted[j] for j in kids[p] if j != v)))
                v = p
            groups[tuple(sequence)].append(mark)
        for code,orbit in groups.items():
            d = len(code)-1
            if d >= 4:
                cases[idx, tuple(orbit)] = d
                depth_count[d] += 1
                position_count[d] += len(orbit)
    assert not current
    assignment = json.loads(gzip.decompress((HERE/'assignment.json.gz').read_bytes()))
    steps = {}
    terminal = defaultdict(list)
    for tree,m,orbit,address,step in assignment['claims']:
        key = tree,tuple(sorted(orbit))
        assert key in cases and key not in steps and m in orbit
        steps[key] = step
        if step >= 296:
            terminal[tree].append((cases[key],tuple(sorted(orbit)),address))
    assert steps.keys() == cases.keys()
    tables = list(rows(source))
    for name,counter in [('Orbits',depth_count),('Positions',position_count)]:
        row, = [x for x in tables if x[0] == name]
        assert list(map(int,row[1:])) == [counter[d]for d in range(4,13)]+[counter.total()]
    # Recover the two lengths and all printed mark IDs from actual parents.
    seen = set()
    for row in tables:
        if len(row) != 5 or not row[0].isdigit() or not row[1].startswith('$') or int(row[0]) < 1000:
            continue
        idx = int(row[0])
        assert idx in terminal and idx not in seen
        seen.add(idx)
        parent = parents[idx]
        assert parent.count(0)==2 and all(parent.count(i)<=1 for i in range(1,13))
        lengths = []
        for v in set(range(1,13))-set(parent):
            length = 0
            while v:
                v = parent[v-1]
                length += 1
            lengths.append(length)
        assert sorted(lengths) == list(map(int,row[1].strip('$').split('+')))
        depths = list(map(int,row[2].split(',')))
        marks = [tuple(map(int,x.strip(' $').split(r'\sim'))) for x in row[3].split(',')]
        addresses = list(map(int,row[4].split(',')))
        assert sorted(zip(depths,marks,addresses,strict=True)) == sorted(terminal[idx])
    assert seen == set(terminal) and len(seen) == 5
    start, = [x for x in tables if x[0] == "" and len(x) == 5]
    assert list(map(int,start[2:])) == [len({k for k,_ in cases}),len(cases),position_count.total()]
    observed = []
    for row in tables:
        if len(row) != 5 or not row[0].isdecimal() or int(row[0])>300:
            continue
        j = int(row[0])
        alive = [key for key,step in steps.items() if step>j]
        summary = [len({k for k,_ in alive}),len(alive),sum(len(o) for _,o in alive)]
        assert list(map(int,row[2:])) == summary
        observed.append(j)
    assert observed == [16,17,65,77,78,94,95,148,201,285,295,296,297,298,299,300]
    print('PASS Section 7: leaf insertion, cut-path orbits and printed survival rows.')
    print('These checks do not prove the individual geometric exclusions.')


if __name__ == '__main__':
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit('Use python audit_tables.py ARTICLE_DIRECTORY with assertions enabled.')
    root = Path(sys.argv[1])
    example((root/'upper.tex').read_text('utf8'))
    cover((root/'cover.tex').read_text('utf8'))
