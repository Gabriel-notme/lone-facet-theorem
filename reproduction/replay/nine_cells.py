"""Independent incidence audit for group 39L3b, stages 54 through 61.

Run from the extracted proof root. Standard library only. This program reads
integer tables and completed records. Use arms.py for the geometric arithmetic.
"""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import pairwise, product
import json
from pathlib import Path

MASTER = "59a9f20935d8ef674958f763178f1663742220ec1feddcadce1771fd408d3259"
LONG = (110, 200, 250, 300, 350, 400, 450, 500, 550, 600, 650, 700, 750,
        800, 850, 895, 950, 1000, 1101)
SHORT = (55, 150, 250, 300, 350, 400, 450, 500, 550, 600, 700, 850, 1000,
         1200, 1500, 1800, 1953)
K = (1000, 1001, 1002, 1004, 1006, 1009, 1013, 1018, 1025, 1035, 1050,
     1070, 1095, 1130, 1180)
Y = (-650, -240, 60, 350, 550, 740, 920, 1080, 1220, 1350, 1460, 1560,
     1650, 1730, 1800, 1870, 1940, 2010, 2080, 2150, 2220, 2300, 2380,
     2470, 2570, 2680, 2810, 2960, 3140, 3350, 3600, 3900, 4300, 4800,
     5500, 6500, 8000, 10500, 14000)
V = (2000, 2150, 2300, 2450, 2600, 2750, 2900, 3050, 3200, 3350, 3500,
     3650, 3800, 3950, 4100, 4250, 4400, 4550, 4700, 4850, 5000, 5200,
     5400, 5600, 5800, 6000, 6300, 6700, 7200, 7800, 8600, 9600, 11000,
     13000, 15000, 18000)
MODES = (0, 0, 0, 1, 2, 3, 4, 5, 7, 8)
V_BLOCKS = ((0, 15), (15, 27), (27, 35))
COUNTS = (2597, 2403, 3395, 2270, 2989, 2068, 2523, 1925, 3224, 2953)
ANGLES = set(product(LONG[:-1], SHORT[:-1]))
ACTIVE = {(b, c) for b, c in ANGLES if b < 700 or c < 1500}


class Reader:
    def __init__(self):
        name = "tmp/a228bind.json"
        raw = Path(name).read_bytes()
        assert sha256(raw).hexdigest() == MASTER, name
        self.expected = json.loads(raw)["sha256"]
        self.used = {name: MASTER}

    def read(self, stem):
        name = "tmp/" + stem + ".json"
        raw = Path(name).read_bytes()
        digest = sha256(raw).hexdigest()
        assert self.expected[name] == digest, name
        self.used[name] = digest
        return json.loads(raw)


def geometry(files):
    """Check the two endpoint substitutions and a common reference margin."""
    assert len(ANGLES) == 288 and len(ACTIVE) == 274
    for grid in (LONG, SHORT, K, Y, V):
        assert all(l < r for l, r in pairwise(grid))
    assert [V[j] for j in (0, 15, 27, 30, 35)] == [2000, 4250, 6700, 8600, 18000]
    assert [Y[j] for j in (30, 33, 35, 38)] == [3600, 4800, 6500, 14000]
    # The angular implication is supplied by z47Window. Here we check the
    # conversion from cotangent thresholds to cosine thresholds.
    for b, u in ((700, 550), (1500, 820), (850, 635)):
        assert b*b*10**6 > (10**6 + b*b)*u*u
    assert 930*K[12] > 10**6 and 910*K[13] > 10**6 and 850*K[14] > 10**6

    refs = []
    for l, r in pairwise(SHORT):
        t = files.read(f"z47a_{l}_{r}_100_140_0")
        assert t["key"] == [l, r, 100, 140, 0] and len(t["pole"]) == 4
        refs.extend(h for _, _, h in t["pole"])

    prices = []
    tails = {}
    n = 0
    for l, r in pairwise(LONG):
        suffix = f"_{l}_{r}_100_140_1"
        plain = files.read("h53" + suffix)
        joint = files.read("h53c" + suffix)
        reverse = files.read("h54e" + suffix)
        tails[l] = files.read("h54bound" + suffix)
        for t in (plain, joint, reverse):
            assert t["key"] == [l, r, 100, 140, 1]
        for t in (plain, joint):
            for field in ("late", "gy"):
                assert len(t[field]) == 38
                assert all(len(row) == len(Y) for row in t[field])
        for i, j, k in product(range(38), (0, -1), range(4)):
            assert plain["late"][i][j][k] <= joint["late"][i][j][k]
            assert plain["gy"][i][j][k] == 0 <= joint["gy"][i][j][k]
            n += 1
        modes = reverse["data"][:4]
        assert [m[:3] for m in modes] == [[5, "lo", 3600], [5, "lo", 4800],
                                          [5, "norm", 0], [5, "all", 0]]
        for _, _, _, lines, _ in modes:
            part = [(h, s) for h, s in lines if -3000000 <= s <= -1000000]
            assert part[0][1] == -1000000 and part[-1][1] == -3000000
            assert all(a[1] > b[1] for a, b in pairwise(part))
            prices.extend(h for h, _ in part)
    gap = min(prices) - (max(refs)*K[14] + 999)//1000
    assert n == 5472 and gap == 1015590
    return tails, n, gap


def tail_key(m, n, p):
    """Identify the conditional derivative packet in the two infinite tails."""
    if m == -2:
        tag = "all_0"
    elif m == -1:
        tag = "rev_0"
    else:
        hi = [u for u in (3600, 4800, 6500, 8000) if Y[m] >= u]
        lo = [u for u in (2100, 2570, 2960, 3600, 4800) if Y[n] <= u]
        tag = f"hi_{max(hi)}" if hi else f"lo_{min(lo)}" if lo else "all_0"
    return tag + ("_1_100" if p == 3 else "_-1_250")


def mask(stage, q, args, proved, tails):
    """Map an actual recorded trial to length, eighth and ninth indices."""
    assert len(args) in (17, 19) and all(type(x) is int for x in args)
    p, l, h, m, n, i, j = args[:7]
    mode, big, small = args[13:16]
    assert p == MODES[q] and 0 <= l < h <= 13
    if p:
        assert i == j == 0
        a, b, i, j = 0, 1, 0, 1
    else:
        a, b = V_BLOCKS[q]
        assert a <= i < j <= b

    if m >= 0:
        assert m < n <= 38 and mode == 0
        eighth = range(m, n)
    elif m == -1:
        assert n == -1 and mode in (0, 1, 2)
        eighth = (38, 39) if mode == 0 else [37 + mode]
    else:
        assert (m, n, mode) == (-2, -1, 0)
        eighth = range(40)

    assert 0 < small <= big <= 2630 and 1000*big <= 2320*K[l]
    if stage == 58:
        assert (p == 1 and (m, n) == (35, 38)) or (m == -1 and mode == 2 and p in (1, 4))
        assert 1000*small <= 2080*K[l]
    elif 39 in eighth or 37 in eighth:
        assert 1000*big <= 2080*K[l]
    if p in (3, 7):
        key = tail_key(m, n, p)
        for x, _ in proved:
            bounds = tails[x][key][2]
            assert len(bounds) == 4 and small*10**6 <= K[l]*min(bounds)

    # The thirty-eight direct slope intervals include the outer extensions
    # at both ends. The other two indices describe the reverse direction.
    word = (1 << (h-l)) - 1
    return sum(word << (13*((b-a)*u + v-a) + l)
               for u in eighth for v in range(i, j))


def receipts(records, args, count):
    """Match the second arithmetic's recorded trials, including refinements."""
    remaining = count
    used = 0
    for attempt in range(4):
        if not remaining:
            break
        expected = list(args)
        if attempt:
            if args[0] == 0:
                expected[7:10] = [3, 2, 2] if attempt == 1 else [2, 1, 1]
            else:
                expected[7:10] = [1, 1, 1]
            expected[11] += 2*attempt
        run, (number, upper, checks) = next(records)
        assert run == expected and 0 <= number <= remaining
        assert (upper is not None and upper < 0 and checks > 0) or (
            number == 0 and upper is None and checks == 0)
        used += 1
        remaining -= number
    assert not remaining
    return used


def coordinates(seq):
    points = {tuple(k) for k in seq}
    assert len(seq) == len(points) and points <= ANGLES
    return points


def check_group(files, tails, q):
    """Read the primary trace. Compute coverage directly from accepted trials."""
    a, b = V_BLOCKS[q] if q < 3 else (0, 1)
    size = 13*40*(b-a)
    complete = (1 << size) - 1
    covered = {k: 0 for k in ACTIVE}
    counts = Counter()

    def mark(start, trials, final=None):
        before = coordinates(start)
        for who, args, result, after in trials:
            rest = coordinates(after)
            assert who == 0 and rest <= before
            proved = before - rest
            count, upper, checks = result
            assert count == len(proved)
            if count:
                assert upper < 0 and checks > 0
                counts["runs"] += 1
                counts["second"] += receipts(records, args, count)
            else:
                assert result == [0, None, 0]
            bits = mask(stage, q, args, proved, tails)
            counts["plans"] += count
            for key in proved & ACTIVE:
                assert not covered[key] & bits, ("overlap", q, stage, key)
                covered[key] |= bits
            before = rest
        if final is not None:
            assert before == coordinates(final)
        return before

    for stage in range(54, 62):
        if q == 5 and stage > 55:
            continue
        if stage == 58 and q not in (3, 6):
            continue
        if stage >= 59 and q in (3, 6):
            continue
        if stage == 60 and q not in (2, 8, 9):
            continue
        if stage == 61 and q != 2:
            continue
        suffix = f"_{q}" if stage < 61 else ""
        primary = {54: "first", 61: "final"}.get(stage, "step")
        if stage == 59 and q in (1, 2):
            primary = "old"
        data = files.read(f"h{stage}{primary}{suffix}")
        secondary = files.read(f"h{stage}replay{suffix}")
        runs, leftover = secondary if stage != 61 else (secondary, [])
        records = iter(runs)
        carry = []

        def save(label, points, empty=False):
            if points or empty:
                carry.append([label, sorted(map(list, points))])

        if stage == 54:
            idx, trial, parts = data
            assert idx == q
            start = mark(ANGLES, [trial])
            for row, branches in parts:
                subset = mark(start, [row])
                for test in branches:
                    save(test[1][1:5], mark(subset, [test]), empty=True)
        elif stage == 55:
            for (l, r, m, n), base, parts in data:
                assert coordinates(base) <= ACTIVE
                for u, v, mode, seq, left in parts:
                    save([l, r, u, v, mode], mark(base, seq, left))
        elif stage in (56, 57, 58):
            for label, base, seq, left in data:
                save(label, mark(base, seq, left))
        elif stage == 59:
            for (l, r, m, n, mode), base, parts in data:
                for x, y, seq, left in parts:
                    save([x, y, m, n, mode], mark(base, seq, left))
        elif stage == 60:
            for label, parts in data:
                for base, seq, left in parts:
                    save(label, mark(base, seq, left))
        else:
            for label, base, parts in data:
                for i, j, kind, seq, left in parts:
                    assert not mark(base, seq, left)
        assert next(records, None) is None and carry == leftover, (q, stage)
    for key, word in covered.items():
        assert word == complete, ("missing cells", q, key, size - word.bit_count())
    assert counts["plans"] == COUNTS[q]
    counts["cells"] = size * len(ACTIVE)
    return counts


def main():
    if not __debug__:
        raise RuntimeError("Assertions are required")
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--check", action="store_true", help="Perform the audit (default)")
    options.add_argument("--inputs", action="store_true",
                         help="Perform the audit and print only the authenticated input manifest")
    args = parser.parse_args()
    files = Reader()
    tails, resets, margin = geometry(files)
    totals = Counter()
    for q in range(10):
        counts = check_group(files, tails, q)
        totals.update(counts)
        if not args.inputs:
            print("group", q, "plans", counts["plans"], "cells", counts["cells"])
    assert totals == Counter(plans=26347, cells=5984160, runs=455, second=591), totals
    assert len(files.used) == 191
    if args.inputs:
        print(json.dumps(files.used, sort_keys=True, indent=2))
        return
    print("endpoint checks", resets, "reverse margin in millionths", margin)
    print("inputs", len(files.used), "successful trial groups", totals["runs"],
          "second-pass records", totals["second"])
    print("PASS", totals["plans"], "plans", totals["cells"], "cells")


if __name__ == "__main__":
    main()
