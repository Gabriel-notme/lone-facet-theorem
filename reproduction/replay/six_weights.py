"""Independent verification of the three 6+6 trial domains and their quadratures.

Run in the proof root. No native code is compiled, no data files are written.
NumPy is needed by the production drivers when extracting their actual tables.
The reconstruction and all tests on numbers use Python integers and Fraction.
"""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations, pairwise, product
from math import ceil, floor, isqrt
from pathlib import Path
import argparse
import importlib
import json
import os
import sys

D = Path('tmp').resolve()
G = 10**6
T = Q(58, 25)
CUT = Q(213, 100)
MASKS = (18, 21, 45)
ENDS = (T, T, Q(3386297, 1586407))
CASES = (24, 26, 27)


def trials(m, source):
    # Auxiliary planes for the test domain, not physical facet inequalities.
    def half(bits):
        for j, (h, a) in enumerate(((1461977, 160956), (1606491, -243973),
                                    (2109549, -745923), (3386297, -1586407),
                                    (4828406, -1582159))):
            active = j in (0, 4) or bool(bits & (1 << (j-1)))
            yield h, a, h if active else 1584244, active

    mask = MASKS[m]
    # All tuples mean h + a*t - b*ell, units 1/G.
    rows = [(2320*G, -1000*G, 2320*G, True)]
    for u, v in product(half(mask % 8), half(mask // 8)):
        rows.append(tuple(x+y for x, y in zip(u[:3], v[:3])) + (u[3] and v[3],))
    q = source.q
    h = q.rows(Q(1), Q(1), Q(1, 5), Q(1, 5))
    joined = q.joined(h, h, mask)
    trial = [(u*G, a*G, b*G, active) for u, a, b, active in joined[1:]]
    assert Counter(trial) == Counter(rows[1:])
    assert min(Q(h, -a) for h, a, b, ok in rows if ok and a < 0) == ENDS[m]
    return sorted({p[:3] for p in rows}, key=lambda p: (p[2], p[0], p[1]))


def det(p, q, r):
    return (q[0]-p[0])*(r[1]-p[1]) - (q[1]-p[1])*(r[0]-p[0])


def hull(walls):
    # The bounded intersection of u*t+v*ell+w >= 0. Enumerate all supporting
    # line pairs. Feasibility before division uses integer arithmetic only.
    vertices = set()
    for (a, b, c), (d, e, f) in combinations(walls, 2):
        z = a*e-b*d
        if not z:
            continue
        x, y = b*f-c*e, c*d-a*f
        if z < 0:
            z, x, y = -z, -x, -y
        if all(u*x+v*y+w*z >= 0 for u, v, w in walls):
            vertices.add((Q(x, z), Q(y, z)))

    def chain(points):
        stack = []
        for p in points:
            while len(stack) >= 2 and det(stack[-2], stack[-1], p) <= 0:
                stack.pop()
            stack.append(p)
        return stack[:-1]

    if len(vertices) < 3:
        return ()
    points = sorted(vertices)
    poly = tuple(chain(points) + chain(reversed(points)))
    if len(poly) < 3:
        return ()
    assert set(poly) == vertices
    assert all(det(a, b, p) > 0 for a, b in boundary(poly) for p in poly if p not in (a, b))
    return poly


def boundary(poly):
    return pairwise(poly + poly[:1])


def area(tri):
    return abs(det(*tri)) / 2


def fan(poly, centered):
    if centered:
        center = tuple(sum(col) / len(poly) for col in zip(*poly))
        return [(center, p, q) for p, q in boundary(poly)]
    return [(poly[0], p, q) for p, q in pairwise(poly[1:])]


def midpoint(a, b):
    return ((a[0]+b[0])/2, (a[1]+b[1])/2)


def moments(poly):
    # Degree-two cubature at the three edge midpoints. Return area, then
    # integrals of 24 t ell, 24 t and 24 t^2.
    totals = [Q(0)] * 4
    for tri in fan(poly, False):
        s = area(tri)
        totals[0] += s
        for a, b in boundary(tri):
            t, y = midpoint(a, b)
            totals[1] += 8*s*t*y
            totals[2] += 8*s*t
            totals[3] += 8*s*t*t
    return tuple(totals)


def sqrt_box(x):
    # sqrt(p/q) = sqrt(pq)/q. Enclose on a different grid from both drivers.
    a = x.numerator*x.denominator * 10**112
    k = isqrt(a)
    assert k*k <= a < (k+1)**2
    d = x.denominator * 10**56
    return Q(k, d), Q(k + int(k*k != a), d)


def difference(a, b):
    return a[0]-b[1], a[1]-b[0]


def same_cycle(p, q):
    i = p.index(q[0])
    assert p[i:] + p[:i] == q


def geometry(m, source):
    # Characterize all positive-area cells independently of the source clipping.
    rows = trials(m, source)
    walls = [(1, 0, 0), (0, 1, 0)] + [(a, -b, h) for h, a, b in rows]
    poly = hull(walls)
    assert all(x >= 0 and y >= 0 and x+T*y <= T for x, y in poly)
    assert poly[0] == (0, 0) and poly[-1] == (0, 1)
    assert all(b > 0 for _, _, b in rows)
    assert CUT <= ENDS[m] <= T
    expected = []
    for h, a, b in rows:
        cell = hull(walls + [(u-a, b-v, g-h) for g, u, v in rows])
        if cell:
            expected.append((cell, moments(cell), b))
    metrics = moments(poly)
    assert tuple(map(sum, zip(*(z for p, z, b in expected)))) == metrics
    assert len(expected) == (5, 8, 4)[m]

    # Match each archived cell, retaining its fan origin only after validating
    # the whole counterclockwise cycle. Old scalar hints in slot 3 are unused.
    raw, border, R, end = source.plan(m)
    assert end == ENDS[m] and R == metrics[1]
    polygons, ranks, sides = [], [], defaultdict(list)
    old = Q(0)
    for i, ((points, mass, _), (p, z, b)) in enumerate(zip(raw, expected, strict=True)):
        q = tuple((Q(x, d), Q(y, d)) for x, y, d in points)
        same_cycle(p, q)
        assert mass == z[1] > 0
        polygons.append(q)
        num = difference(sqrt_box((old+mass)**3), sqrt_box(old**3))
        rank = tuple(v/mass for v in num)
        assert rank[0] > (ranks[-1][1] if ranks else 0)
        ranks.append(rank)
        old += mass
        for u, v in boundary(q):
            sides[min(u, v), max(u, v)].append((u, v, i))
    assert old == R
    ranks.append(tuple(3*x/2 for x in sqrt_box(R)))
    assert ranks[-1][0] > ranks[-2][1]

    # For a CCW cell a rightward edge is its lower edge. Pair the complete
    # directed boundary with the matching edge of the adjacent cell or roof.
    outline = set()
    for a, b in boundary(poly):
        chain = sorted({p for edge in sides for p in edge if det(a, b, p) == 0}, reverse=(a>b))
        assert chain[0] == a and chain[-1] == b
        outline.update(pairwise(chain))
    roof = {(b, a) for a, b in outline if a[0] > b[0]}
    assert sorted((a, b) for a, b in roof) == sorted(((x, y), (u, v)) for x, y, u, v in border)
    jumps = []
    for (a, b), occurrences in sides.items():
        if len(occurrences) == 1:
            u, v, i = occurrences[0]
            outline.remove((u, v))
            if (a, b) in roof:
                assert u == b and v == a
                lower, higher = i, len(raw)
            else:
                assert a[0] == b[0] == 0 or a[1] == b[1] == 0
                continue
        else:
            (u, v, i), (w, z, j) = occurrences
            assert (u, v) == (z, w)
            if a[0] == b[0]:
                continue
            lower, higher = (i, j) if u == b else (j, i)
            assert expected[lower][2] < expected[higher][2]
        change = difference(ranks[higher], ranks[lower])
        assert lower < higher and 0 < change[0] <= change[1] and a[0] < b[0]
        jumps.append((a, b, change))
    assert not outline
    return polygons, ranks, jumps, metrics


def compositions(n):
    for i in range(n+1):
        for j in range(n-i+1):
            yield (i, j, n-i-j)


def lattice(tri, n):
    # Upward elementary triangles: alpha + e_i, |alpha|=n-1.
    # Downward: alpha + (1,1,1) - e_i, |alpha|=n-2.
    grid = {k: tuple(sum(x*b for x, b in zip(col, k))/n for col in zip(*tri))
            for k in compositions(n)}
    for shift in (1, 2):
        for k in compositions(n-shift):
            yield tuple(grid[tuple(k[j] + int((i == j) == (shift == 1))
                                   for j in range(3))] for i in range(3))


def add(data, point, weight, bracket):
    assert weight >= 0 and 0 < bracket[0] <= bracket[1]
    if weight:
        target = data[point]
        for i in range(2):
            target[i] += weight * bracket[i]


def blank():
    return defaultdict(lambda: [Q(0), Q(0)])


def segments(a, b, n):
    return pairwise([(a[0]+(b[0]-a[0])*j/n, a[1]+(b[1]-a[1])*j/n) for j in range(n+1)])


def linear(data, a, b, measure, bracket):
    # Simpson for f linearly interpolated. Its midpoint value assigns half
    # of the middle sample to each endpoint hat.
    h = (b[0]-a[0])/6
    for p in (a, b):
        add(data, p, h*(measure(*p)+2*measure(*midpoint(a, b))), bracket)


def axial(end, n):
    data = blank()
    for a, b in segments((Q(0), Q(0)), (end, Q(0)), n):
        linear(data, a, b, lambda x, y: 12*x*x, (1, 1))
    assert len(data) == n+1
    assert sum(u for u, v in data.values()) == 4*end**3
    assert sum(x*u for (x, y), (u, v) in data.items()) == 3*end**4
    return data


def mixed(geo, centered):
    cells, ranks, jumps, (A, R, t, tt) = geo
    n, length = (10, 32) if centered else (8, 25)
    data = blank()
    for poly, rank in zip(cells, ranks[:-1], strict=True):
        for tri in fan(poly, centered):
            s = area(tri)/n**2
            count = 0
            for sub in lattice(tri, n):
                assert area(sub) == s > 0
                count += 1
                # Mid-edge cubature for 24*t times each local hat function.
                for a, b in boundary(sub):
                    part = 4*s*midpoint(a, b)[0]
                    add(data, a, part, rank)
                    add(data, b, part, rank)
            assert count == n*n
    for a, b, gap in jumps:
        for u, v in segments(a, b, length):
            linear(data, u, v, lambda x, y: 24*x*y, gap)
    # Independent analytic totals for affine f = 1, t and ell.
    for func, factor in ((lambda x, y: 1, 3*t/2), (lambda x, y: x, 3*tt/2),
                         (lambda x, y: y, 2*R)):
        totals = [sum(func(*p)*w[i] for p, w in data.items()) for i in range(2)]
        assert totals[0]**2 <= R*factor**2 <= totals[1]**2
    return data


def directed(data, second):
    """Recover each exact integer table, including repeated packed rows."""
    result = Counter()
    peak, total = 0, 0
    for (x, y), (lo, hi) in data.items():
        assert 0 < lo <= hi and min(x, y) >= 0 and x+T*y <= T
        if second:
            def encode(w):
                return floor(10**8*x), ceil(10**8*y), floor(10**12*w)
        else:
            def encode(w):
                p = w*10**10
                return floor(p), floor(x*p), ceil(x*p), ceil(y*p)
        row = encode(lo)
        assert row == encode(hi) and min(row) >= 0
        result[row] += 1
        if second:
            t, ell, w = row
            assert w < 10**14 and w <= 10**12*lo <= 10**12*hi <= w+2
            assert t <= 10**8*x < t+1 and ell-1 < 10**8*y <= ell
            # val = h*V + slope*(t or t+1) - deduction*ell
            bound = 500*G*(10**8+t+1+ell)
            total += bound*(w+2)
        else:
            w, t0, t1, ell = row
            assert t0 <= t1 and max(row) <= 10**11
            assert w <= 10**10*lo and t0 <= 10**10*x*lo
            assert t1 >= 10**10*x*hi and ell >= 10**10*y*hi
            bound = 50*G*(w+t1+ell)
            total += bound
        peak = max(bound, peak)
    assert 0 < peak < 2**63 and total + 10**18 < 2**127
    assert 0 < len(data) < (20000 if second else 10000)
    return result, peak


def primary_rows(a):
    assert len(a.shape) == 2 and a.shape[1] == 4
    assert a.flags.c_contiguous and a.dtype.name == "int64"
    return Counter(map(tuple, a.tolist()))


def other_rows(a):
    assert len(a) % 3 == 0
    it = iter(a)
    return Counter(zip(it, it, it, strict=True))


def exercise_driver(app):
    # Replay the actual wrapper with a tagged, non-computing substitute for
    # the two native calls. No monkey-patching, native build or score run.
    np = app.np
    tables, full = app.weights()
    masks = [(a, b, axis) for a in range(4) for b in range(2) for axis in (1, 0)]
    choices = [(a, b) for a in range(2) for b in range(2)]

    def tag(a, b, axis):
        return (20 + 4*a + 2*b + axis) * app.V

    class Probe:
        def __init__(self):
            self.calls = 0
            self.scans = 0

        def integrate(self, p, n, fixed, count, extras, size, out):
            assert n == len(p) and size == 1 and count == len(fixed)
            assert (fixed[:, 0] > 0).all() and (extras[:, :, 0] > 0).all()
            if self.calls == 0:
                assert p is full
                assert list(extras[0, :, 0]) == [6*G, 7*G, 8*G]
                out[0] = 22*app.V
            else:
                a, b, axis = masks[self.calls-1]
                assert p is tables[(a >> 1)+b][axis]
                for j in (1, 2):
                    retained = (a & j) != 0
                    pos = 0 if axis else 2
                    assert (int(extras[0, j, pos]) == (6+j)*G) == retained
                out[0] = tag(a, b, axis)
            self.calls += 1

        def reduce4(self, z, n, ind):
            a, b = choices[self.scans]
            self.scans += 1
            assert n == 1
            expected = [tag(a, b, 1), tag(a, b, 0), tag(3-a, 1-b, 1), tag(3-a, 1-b, 0)]
            assert z[0].tolist() == [x+b*d*app.V for x, d in zip(expected, (-7, -4, 7, 4))]
            ind[0] = 0
            return 1

    spy = Probe()
    sample = np.array([[[6*G, 0], [7*G, G], [8*G, -G]]], dtype=np.int64)
    ids = np.array([[0, 1000, 0]], dtype=np.int64)
    app.arm(spy, 0, 240 if app.__name__ == "a27main" else 50, app.B[0], 1000, (sample, ids))
    assert spy.calls == 17 and spy.scans == 4
    # Reversing the global sign recovers the unlisted cases with own bit 1.
    for a, b in product(range(4), range(2)):
        i, j = (a, b) if a < 2 else (3-a, 1-b)
        assert (i, j) in choices
        assert ((a >> 1)+b) == (j if a < 2 else 2-j)


def read_drivers(second):
    # The original programs do not save the quadrature arrays. Import them
    # only to expose the arrays and the particular fan origins being tested.
    os.environ.update(OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", OMP_NUM_THREADS="1")
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(D))
    manifest = json.loads((D/"a228bind.json").read_bytes())["sha256"]

    def load(name):
        p = D/(name+".py")
        assert sha256(p.read_bytes()).hexdigest() == manifest["tmp/"+p.name]
        app = importlib.import_module(name)
        assert Path(app.__file__).resolve() == p
        return app

    source = load("a23weights")
    drivers = [load(f"a{i}main") for i in CASES]
    companions = [load(f"e{i}quad") for i in CASES] if second else []
    for file in (["a19fast.c"] + [e.__name__+".c" for e in companions]):
        assert sha256((D/file).read_bytes()).hexdigest() == manifest["tmp/"+file]
    for app in list(sys.modules.values()):
        file = getattr(app, "__file__", None)
        if file and Path(file).parent == D and file.endswith(".py"):
            p = Path(file)
            assert sha256(p.read_bytes()).hexdigest() == manifest["tmp/"+p.name]
    assert source.T == T and source.S == 10**10
    for app in drivers:
        assert app.axial is source.axial and app.quadrature is source.quadrature
        assert app.G == G and app.V == 10**7 and app.S[0] == app.T[0] == 0
        assert app.T[-1] == 232 and app.S[-1] == 240
        assert all(x < y for grid in (app.S, app.B, app.T, app.K) for x, y in pairwise(grid))
        assert app.K[0] == 1000 and app.K[-1] == 1255
        exercise_driver(app)
    for app in companions:
        assert (app.NX, app.NB, app.NA, app.T) == (10, 32, 100, T)
        assert (app.V, app.WT) == (10**8, 10**12)
    return source, drivers, companions


def main():
    if not __debug__ or sys.version_info < (3, 12):
        raise RuntimeError("Use CPython 3.12 with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--primary", action="store_true", help="skip the companion grids")
    args = parser.parse_args()
    source, drivers, companions = read_drivers(not args.primary)
    peak = [0, 0]
    for second, apps in enumerate((drivers, companions)):
        if not apps:
            continue
        n = (80, 100)[second]
        common, size = directed(axial(CUT, n), second)
        peak[second] = size
        for app in apps:
            if second:
                assert other_rows(app.cut()) == common
            else:
                assert primary_rows(app.weights()[1]) == common
    for m in range(3):
        geo = geometry(m, source)
        counts = []
        for second, apps in enumerate((drivers, companions)):
            if not apps:
                continue
            x, xpeak = directed(mixed(geo, second), second)
            y, ypeak = directed(axial(ENDS[m], (80, 100)[second]), second)
            peak[second] = max(peak[second], xpeak, ypeak)
            for app in apps:
                if second:
                    a, b = app.plan(m)
                    assert other_rows(a) == y and other_rows(b) == x
                else:
                    w, cut = app.weights()
                    assert len(w) == 3
                    a, b = w[m]
                    assert primary_rows(a) == x and primary_rows(b) == y
            counts.append((x.total(), y.total()))
        print("plan", m, "cells", len(geo[0]), "jumps", len(geo[2]),
              "axis end", ENDS[m], "(mixed,axis)", counts, flush=True)
    print("peak absolute 64-bit row bounds", peak[:1+bool(companions)])
    print("PASS 6+6 trial quadrature and shared tables", "primary only" if args.primary else "both grids")


if __name__ == "__main__":
    main()
