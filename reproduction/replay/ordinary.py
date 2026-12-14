"""Replay the ordinary comparison census and the reduction to 907 marked paths.

Run this external driver with the restored evidence root as the working directory.
    py -3.12 -B ordinary.py --list
    py -3.12 -B ordinary.py --check
    py -3.12 -B ordinary.py --full
See ordinary.md for assumptions, subsets, shared tasks and the finite C change.
"""
from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tempfile
import time

if not __debug__:
    raise RuntimeError("Python assertions are required")
if not sys.dont_write_bytecode:
    raise RuntimeError("Pass -B to Python")
if sys.version_info[:2] != (3, 12):
    raise RuntimeError("Use CPython 3.12")

SCRIPT = Path(__file__).resolve()
ROOT = (Path.cwd() / "tmp").resolve().parent
if any((Path.cwd() / part).resolve() != ROOT / part
       for part in ("tmp", "continuation", "output/pdf")):
    raise RuntimeError("tmp, continuation and output/pdf must share the restored project root")
T = ROOT / "tmp"
B = T / "cohort281_333"
SCRATCH = T / "pdfs/m14" if (T / "pdfs/m14").is_dir() else T
ZIG = T / "height5_compiler/ziglang/zig.exe"
MANIFEST = T / "a228bind.json"
BIND_HASH = "59a9f20935d8ef674958f763178f1663742220ec1feddcadce1771fd408d3259"
TRACE = B / "verified_resume_union_set_238_6fa47e1ee5cce621afd8.json"
TRACE_HASH = "14b182f7644a46929630b41fbeffbd7805461be9b9c9120bf08ae49c5150f962"
BATCHES = "crossing_meridian"

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def checked_json(path, h):
    blob = path.read_bytes()
    if hashlib.sha256(blob).hexdigest() != h:
        raise ValueError(f"Unexpected SHA-256 for {path}")
    return json.loads(blob)

def inputs():
    table = checked_json(MANIFEST, BIND_HASH)["sha256"]
    add = json.loads(SCRIPT.with_name("ordinary_inputs.json").read_bytes())
    assert not (add.keys() & table.keys())
    table.update(add)
    table["tmp/a228bind.json"] = BIND_HASH
    return table

# All commands below run in separate interpreters. The list is built from the
# actual outer partition, without consulting old success logs.
def plan():
    jobs = {}
    def add(group, key, cmd, quick=False):
        assert key not in jobs
        jobs[key] = (group, cmd.split(), quick)

    add("ordinary", "order", "h71order.py", True)
    add("ordinary", "seed-index", "h70seed.py", True)
    add("ordinary", "source-map", "@sources", True)
    for key in ("axis", "incidence", "extra", "energy", "qp"):
        add("ordinary", key, f"s47{key}.py", key == "incidence")
    for n in (320, 510):
        add("ordinary", f"stem-{n}", f"s47chief.py {n}")
    add("ordinary", "six", "s47six.py")
    add("ordinary", "seeds", "a224finite.py 1")
    for n in (5745, 5832, 1003):
        add("ordinary", f"wide-{n}", f"s47wide.py {n}")
    add("ordinary", "stem-333", "s47chief.py 333")
    add("ordinary", "joint-51", "s47joint.py bernstein_51 qp_51 joint19 joint32")
    add("ordinary", "joint-10", "s47joint.py bernstein_10 joint2 joint8 fallback")
    add("ordinary", "reopen", "a129direct.py")
    # Include all 285109 keys. No --shared, no old EXE, no a124shared.
    add("ordinary", "branches", "@branches")
    add("shared", "shared-short", "@marked short5")
    add("shared", "shared-eight", "@marked 6530")

    for key in ("a195first", "z51second", "z50first", "z50minors", "a164direct"):
        add("prefix", key, f"{key}.py", key in ("a195first", "z51second"))
    add("prefix", "d4", "h65short.py", True)
    add("prefix", "axis-signed", "h65axis.py", True)
    add("prefix", "angles", "h65caps.py")
    add("prefix", "last", "h65last.py")
    add("prefix", "mapping", "h65wide.py", True)
    add("prefix", "roles-01", "h65basin.py")
    for key in ("two", "three", "four"):
        add("prefix", "roles-" + key, f"h65roles.py {key}")
    for key in ("one", "two", "three", "four"):
        add("prefix", "alternative-" + key, f"h65independent.py {key}")
    add("prefix", "tables-3785", "h65profile.py", True)
    for n in range(1, 4):
        add("prefix", f"tree-3785-{n+9}", f"@radial {n}")
    add("prefix", "seven-grid", "dec11_third_ancestor_crossing.py")
    for i, j in ((4,11), (5,12), (5,6)):
        add("prefix", f"seven-{i}-{j}",
            f"dec11_two_tail_sections.py seven 3 check-cover --arrow {i} {j}")
    add("prefix", "seven-all", "dec12_seven_all_crossings.py replay")
    add("prefix", "eleven-order", "h65eleven.py")
    for n in (4, 3, 2):
        add("prefix", f"eleven-{n}", f"dec11_eleven_bridge.py {n}")
    add("prefix", "eleven-1", "dec12_eleven_bridge1_full_replay.py")
    add("prefix", "cuts-260", "h65scope.py")
    add("prefix", "link-907", "@link", True)
    for n, cmd in enumerate(["angular_fork_family_replay.py", "dec12_five_full_descriptor.py",
                             "dec12_straight_closure.py"] + [f"h65groups.py {i}" for i in range(4)]):
        add("prefix", f"family-{n}", cmd)
    trace = checked_json(TRACE, TRACE_HASH)
    assert len(trace["batches"]) == 53
    for i, q in enumerate(trace["batches"]):
        cmd = q["exact_replay"]
        assert all(isinstance(x, str) and re.fullmatch(r"[A-Za-z0-9_.+-]+", x) for x in cmd)
        add("prefix", f"batch-{i:02d}", " ".join(cmd))
    add("mixed", "dependencies", "h69order.py", True)
    add("mixed", "mixed-duals", "h65extension.py --deep")
    add("mixed", "cross-57", "h67cross.py")
    return jobs

def transfer():
    """Recover every surviving *actual* maximal path and all three set differences."""
    import h64bridge as h
    import h65wide as wide
    wide.context()
    h.P = wide.trees
    assert len(h.P) == 281 and len(wide.index) == 1318
    available = set()
    depth4 = set()
    for i,m in wide.index.values():
        path = h.path(h.P[i], m)
        assert len(path) >= 5
        if len(path) == 5:
            depth4.add((i, m))
        else:
            options = wide.options[i,m]
            assert options.count(path) == 1
            available.add((i, m, options.index(path)))
    assert len(available) == 1302 and len(depth4) == 16
    first = {k for g,k,i,j,r in wide.inputs() if g == "135"}
    data = h.read(B / "verified_dec12_ordinary_unbounded_basin.json",
                  "768b53191f72064e5a59d23a9ec7225b6a9426298c1e8bdd8619464edb6580cd")
    rest = h.keys(data["all_maximizing"])
    assert len(first) == 135 and first <= available and available - first == rest
    h.finalwaves(rest)
    print("Incidence verified, 1318 - 16 - 135 - 22 - 238 = 907")

def sources():
    """Check the common C expression and every exact replacement in memory."""
    from a224finite import adapt, ORIGINAL, FINITE
    assert ORIGINAL == b"double shrink=fmin(1.,256./fmax(x,y));"
    assert FINITE == b"double peak=fmax(x,y),shrink=peak>256.?256./peak:1.;"
    ordinary = json.loads((T/"h70observe.json").read_bytes())["inputs"]
    prior = json.loads((T/"a210trail.json").read_bytes())["sha256"]
    paths = sorted(k for k in ordinary.keys() | prior.keys() if k.endswith("/middle_three_caps.c"))
    assert len(paths) == 19
    distinct = set()
    for path in paths:
        raw = (ROOT / path).read_bytes()
        fixed = adapt(raw)
        assert fixed.count(FINITE) == 1 and ORIGINAL not in fixed and fixed.replace(FINITE, ORIGINAL) == raw
        text = raw.replace(b"\r\n", b"\n")
        part = text[text.index(b"static void tryweight"):text.index(b"static Span project5(")]
        assert hashlib.sha256(part).hexdigest() == "1106f46a7d8b7dc0c778583c25f7ebe3b02849b3e3b79b4212e54a4beb429d9b"
        distinct.add(hashlib.sha256(raw).digest())
    assert len(distinct) == 11
    print("19 C paths, 11 byte-distinct originals, common finite replacement checked")


def branches(work):
    """Unroll s47branch.audit with only the EXE receipt references handled separately."""
    import s47branchReplay as replay
    import s47branch as b
    b.incidence()
    obsolete = {k:v for k,v in inputs().items() if k.endswith(".exe") and not k.endswith("/zig.exe")}
    seen = set()
    for file,h in b.get(b.u)["proof"].items():
        path = ROOT/file
        receipt = checked_json(path,h)
        for name,v in receipt.get("dependencies",receipt.get("checked_files",{})).items():
            key = Path(name).as_posix()
            assert not Path(name).is_absolute() and ".." not in Path(name).parts
            if key in obsolete:
                # These are provenance fields. None of the three old programs
                # participates in the re-checked partition or arithmetic.
                assert obsolete[key] == v
                seen.add(key)
            else:
                assert sha(ROOT/key) == v, key
    assert len(seen) == 3 and seen == set(obsolete)
    tasks = replay.ModelTable()
    import struct
    b.base(tasks)
    for name,h in (("G","7628a5841f1e4e3cb9e1d084670306641d2274deba71d0ec2cdc7caac2c7fe7f"),
                   ("F","a847cf4828517ada82bb01b236490ccda093e4fb559cef007d38c89b17feed4e")):
        records = sorted((p[:10],p[-1]) for p in
                         (struct.unpack("<10HB",v) for v in tasks.data[name]))
        assert hashlib.sha256(json.dumps(records,separators=(",",":")).encode("ascii")).hexdigest() == h
    assert len(tasks.data["G"]) == 19621 and len(tasks.data["F"]) == 16361
    for m in (10,11):
        b.sub(m,tasks)
    total = 0
    for phase, spans in (("fifth",[(0,43750),(49500,50000)]),
                         ("sixth",[(43750,49500)])):
        holes = b.sub(12,tasks,phase)
        pending = b.overlap(phase,holes,tasks)
        for l,h in spans:
            total += b.slab(phase,pending,l,h,tasks)
    assert total == 63001
    counts = {k:len(v) for k,v in tasks.data.items()}
    assert counts == {"G":19815,"F":17080,"10":27610,"11":80127,
                      "12":90247,"L":27294,"J":22936}, counts
    assert sum(counts.values()) == 285109
    print("Rebuilt all profiles", counts, flush=True)
    for key,rows in tasks.data.items():
        replay.verify(key, rows, work)

def radial(depth):
    """Select profile index 1 without reading or running a historical binary."""
    import h65fresh as geo
    import h65profile as tables
    from h65native import MAN
    tables.read_tables()
    geo.setup()
    folder = B / f"depth_{depth}"
    meta = checked_json(folder/"manifest.json", MAN[depth])
    assert meta["actual_cases"][1] == [3785, 9 + depth]
    with tempfile.TemporaryDirectory(prefix="radial-") as name:
        temp = Path(name)
        for filename, h in meta["sources"].items():
            assert re.fullmatch(r"[A-Za-z0-9_]+\.[hc]", filename)
            raw = (folder/filename).read_bytes()
            assert hashlib.sha256(raw).hexdigest() == h
            (temp/filename).write_bytes(raw)
        assert all(re.fullmatch(r"[A-Z0-9_]+(?:=[0-9]+)?", k) for k in meta["flags"])
        cmd = [str(ZIG), "cc", "-std=gnu11", "-O2", "-include", "string.h",
               "-UNDEBUG", "-Werror=integer-overflow", "-fsanitize=undefined,array-bounds",
               "-fsanitize-trap=all", *["-D"+flag for flag in meta["flags"]],
               "middle_three_caps.c", "-o", "ordinary.exe"]
        subprocess.run(cmd, cwd=temp, check=True)
        terms = geo.hist.collect(depth)
        assert len(terms) == (25574,49539,100930)[depth-1]
        geo.cut.clip.cache_clear()
        geo.hist.native(depth, terms, temp/"ordinary.exe", 0)
        print("Verified profile 3785", 9 + depth, len(terms))

def install_guard(work, table):
    """Check inputs as used and keep builds in scratch. This is not a sandbox."""
    run = subprocess.run
    tmpdir = tempfile.TemporaryDirectory
    def in_work(*args, **kw):
        kw["dir"] = work
        return tmpdir(*args, **kw)
    tempfile.TemporaryDirectory = in_work
    binaries = set()
    verified = set()
    reading = False
    def audit(event, args):
        nonlocal reading
        if event == "subprocess.Popen":
            exe = Path(args[0]).resolve()
            if exe != ZIG.resolve() and exe not in binaries:
                raise PermissionError(f"Unexpected program {exe}")
        if event != "open" or reading or isinstance(args[0], int):
            return
        name,mode,flags = args
        if not isinstance(name, (str, bytes)):
            return
        fname = os.fsdecode(name)
        if fname.endswith(".pyc"):
            return
        if fname in verified and os.path.isabs(fname) and not flags & (
            os.O_CREAT|os.O_WRONLY|os.O_TRUNC|os.O_APPEND|os.O_RDWR):
            return
        p = Path(fname).resolve()
        if p.is_relative_to(work):
            return
        if flags & (os.O_CREAT|os.O_WRONLY|os.O_TRUNC|os.O_APPEND|os.O_RDWR):
            raise PermissionError(f"Verifier attempted to write outside scratch: {p}")
        if not p.is_relative_to(ROOT):
            if p.is_relative_to(Path(sys.base_prefix).resolve()) or p in (SCRIPT,SCRIPT.with_name("ordinary_inputs.json")):
                return
            if p.exists():
                raise PermissionError(f"Input outside the evidence tree: {p}")
            return
        key = p.relative_to(ROOT).as_posix()
        if p == SCRIPT or p == SCRIPT.with_name("ordinary_inputs.json") or p == ZIG:
            return
        if not p.is_file():
            return
        if key not in table:
            raise FileNotFoundError(f"Unregistered project input: {key}")
        if key.endswith((".exe", ".dll")):
            raise PermissionError(f"Historical executable not an input: {key}")
        reading = True
        try:
            if sha(p) != table[key]:
                raise ValueError(f"Input changed: {key}")
        finally:
            reading = False
        verified.add(fname)
    sys.addaudithook(audit)
    def checked_run(cmd, *args, **kwargs):
        exe = Path(cmd[0]).resolve()
        kwargs["executable"] = str(exe)
        if exe == ZIG.resolve():
            cwd = Path(kwargs["cwd"]).resolve()
            assert cwd.is_relative_to(work) and cmd[1] == "cc"
            if "middle_three_caps.c" in cmd:
                from a224finite import adapt, ORIGINAL, FINITE
                f = cwd/"middle_three_caps.c"
                t = f.read_bytes()
                if ORIGINAL in t:
                    t = adapt(t)
                    f.write_bytes(t)
                assert ORIGINAL not in t and t.count(FINITE) == 1
                cmd = [*cmd, "-fno-fast-math", "-fsanitize=float-divide-by-zero",
                       "-fsanitize-trap=all", "-fno-sanitize-recover=all"]
                print("Finite C input", hashlib.sha256(t).hexdigest(), flush=True)
            assert "-ffast-math" not in cmd
            dest = (cwd / cmd[cmd.index("-o")+1]).resolve()
            assert dest.is_relative_to(work)
            result = run(cmd, *args, **kwargs)
            assert result.returncode == 0 and dest.is_file()
            binaries.add(dest)
            return result
        assert exe in binaries
        return run(cmd, *args, **kwargs)
    subprocess.run = checked_run
    return verified

def one(name, work):
    """Run a certificate job in one isolated interpreter."""
    sys.path.insert(0, str(T))
    sys.pycache_prefix = str(work / "never-read-cache")
    table = inputs()
    _, cmd, _ = plan()[name]
    observed = install_guard(work, table)
    if cmd[0] == "@sources":
        sources()
    elif cmd[0] == "@link":
        transfer()
    elif cmd[0] == "@branches":
        branches(work)
    elif cmd[0] == "@radial":
        radial(int(cmd[1]))
    else:
        assert re.fullmatch(r"\w+\.py", cmd[0])
        path = T / cmd[0]
        sys.argv = [str(path), *cmd[1:]]
        try:
            runpy.run_path(str(path), run_name="__main__")
        except SystemExit as e:
            if e.code not in (None,0):
                raise
    print("Completed", name, "registered reads", len(observed), flush=True)

def verify_output(name, lines):
    if name.startswith("family-") or name.startswith("batch-"):
        data = checked_json(TRACE, TRACE_HASH)
        n = int(name.split("-")[1])
        if name.startswith("batch-"):
            entry = data["batches"][n]
            assert any(entry["file"] in x and entry["sha256"] in x.split() for x in lines), name
        else:
            old = checked_json(B / data["previous"][0], data["previous"][1])
            h = [old["joint"], old["five_fork_physical_proof"],
                 old["straight_physical_proof"], *old["families"]][n]
            assert any(h in x.split() for x in lines), name
    if name.startswith("alternative-"):
        assert any(x.startswith("independent integer sums and radial integrals ") for x in lines)
    if name in ("stem-320","stem-510","stem-333"):
        import ast
        mode,n = {"stem-320": ("(320, 4, 2)",11022), "stem-510": ("(510, 4, 2)",10506),
                  "stem-333": ("(320, 0, 3)",14853)}[name]
        entry, = (x for x in lines if x.startswith(mode + " " + str(n) + " ["))
        parts = entry[entry.index("["):].split("]",1)
        counts = dict(ast.literal_eval(parts[0] + "]"))
        assert sum(counts.values()) == n and set(counts) <= {1,2,3,4,8,9,11,13}
        if 11 in counts:
            fine = {int(a):int(b) for a,b in re.findall(r"(\d+)=(\d+)", parts[1])}
            assert sum(fine.values()) >= n and set(fine) <= {1,2,3,4,8,9,13}
        if name == "stem-333":
            assert counts == {1:554,3:5889,13:8410}
    if name == "seeds":
        assert any(x.startswith("PASS finite coefficients") for x in lines)
    if name == "branches":
        totals = {x.split()[1]: int(x.split()[2]) for x in lines if x.startswith("verified ")}
        assert set(totals) == {"G","F","10","11","12","L","J"} and sum(totals.values()) == 285109, totals

def launch(key, task):
    group, cmd, _ = task
    print(f"\n[{group}/{key}]", *cmd, flush=True)
    then = time.monotonic()
    env = os.environ.copy()
    for variable in ("POLAR_ORDINARY_TARGET", "SIXTH_TERMINAL_PROFILE", "PYTHONPATH", "PYTHONHOME"):
        env.pop(variable, None)
    env.update(PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS="1",
               OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", NUMBA_NUM_THREADS="1")
    if group == "shared":
        linked = SCRIPT.with_name("marked.py")
        subprocess.run([sys.executable, "-B", "-X", "utf8", "-u", str(linked),
                        "--full", "--group", cmd[1]], cwd=ROOT, env=env, check=True)
    else:
        with tempfile.TemporaryDirectory(prefix="ordinary-", dir=SCRATCH) as folder:
            run = [sys.executable, "-B", "-I", "-S", "-X", "utf8", "-u",
                   str(SCRIPT), "_one", key, folder]
            log = []
            with subprocess.Popen(run, cwd=ROOT, stdout=subprocess.PIPE, text=True,
                                  encoding="utf-8", env=env) as child:
                for line in child.stdout:
                    print(line, end="", flush=True)
                    log.append(line.rstrip())
            if child.returncode:
                raise subprocess.CalledProcessError(child.returncode, run)
            assert log and log[-1].startswith(f"Completed {key} registered reads "), key
            verify_output(key, log)
    print(f"PASS {key}, {time.monotonic()-then:.1f} s", flush=True)

def main():
    if sys.argv[1:2] == ["_one"]:
        work = Path(sys.argv[3]).resolve()
        assert work.parent == SCRATCH and work.name.startswith("ordinary-") and work.is_dir()
        one(sys.argv[2], work)
        return
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--list", action="store_true", help="list all job IDs")
    mode.add_argument("--check", action="store_true", help="quick structural and small rational tests")
    mode.add_argument("--full", action="store_true", help="run all selected arithmetic jobs")
    choose = ap.add_mutually_exclusive_group()
    choose.add_argument("--group", help="comma-separated groups: ordinary,shared,prefix,mixed")
    choose.add_argument("--job", help="comma-separated IDs as printed by --list")
    ap.add_argument("--skip-shared", action="store_true", help="leave short5 and 6530 to marked.py")
    opts = ap.parse_args()
    if not MANIFEST.is_file():
        ap.error("Run from the restored evidence root containing tmp/a228bind.json")
    inputs()
    jobs = plan()
    def selected(text, known):
        keys = text.split(",") if text else set(known)
        if set(keys) - set(known):
            ap.error("Unknown names " + ", ".join(sorted(set(keys)-set(known))))
        return set(keys)
    groups = selected(opts.group, {item[0] for item in jobs.values()})
    names = selected(opts.job, jobs)
    if opts.skip_shared:
        groups.discard("shared")
    chosen = {k:v for k,v in jobs.items() if k in names and v[0] in groups and (not opts.check or v[2])}
    if not chosen:
        ap.error("No jobs selected. Use --list to identify jobs marked for --check.")
    if opts.list:
        for k,(g,cmd,fast) in chosen.items():
            print(f"{g:9} {k:22} {'check' if fast else '     '} {' '.join(cmd)}")
        return
    for k,task in chosen.items():
        launch(k, task)
    print("PASS", len(chosen), "jobs", dict(Counter(t[0] for t in chosen.values())))
    if opts.check:
        print("Structural subset only. Continuous terminal proofs have not been replayed.")
    elif len(chosen) != len(jobs):
        print("Partial run. The proof requires all jobs, including the two shared groups.")

if __name__ == "__main__":
    main()
