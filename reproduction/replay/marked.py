"""Public replay of the 147 receipts, from a reconstructed project root.

    py -3.12 -B path/to/replay/marked.py --list
    py -3.12 -B path/to/replay/marked.py --check
    py -3.12 -B path/to/replay/marked.py --full [--group short5,6530]

See marked.md for the scope of each run and the mathematical prerequisites.
"""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import cache
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

if not __debug__ or not sys.dont_write_bytecode:
    raise RuntimeError("Run with -B, assertions on, no -O or -OO")
if sys.version_info[:2] != (3, 12) or sys.implementation.name != "cpython":
    raise RuntimeError("CPython 3.12 required")

ROOT = Path.cwd().resolve()
PKG = Path(__file__).resolve().parent
WORKER = PKG / "marked_worker.py"
PIN = "59a9f20935d8ef674958f763178f1663742220ec1feddcadce1771fd408d3259"
ANSWERS = "cbaa2bda3b4411570bec3171b974dec448a75f8d6ac2c218058d2f2eb7a1a5e9"
MERIDIAN = "tmp/cohort281_333/crossing_meridian/"
ZIG = "tmp/height5_compiler/ziglang/zig.exe"
LEFT = {(7719,6,40),(7509,11,208),(7509,12,273),(7077,11,239),(7077,12,274),
        (5888,10,193),(5888,11,279),(6597,10,192),(6597,11,267),(6597,12,298)}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def unique(pairs):
    result = dict(pairs)
    assert len(result) == len(pairs)
    return result


def document(path, expected):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected, path
    return json.loads(raw, object_pairs_hook=unique)


def source(path):
    return document(ROOT/path, REG[path])


def table(stem):
    return source("tmp/" + stem + ".json")


def keys(values):
    assert all(type(x) is list and len(x) == 3 and all(type(t) is int for t in x) for x in values)
    answer = set(map(tuple, values))
    assert len(answer) == len(values)
    return answer


@cache
def card(name):
    return source(MERIDIAN + name + ".json")


def check_receipts():
    """Rebuild the set difference directly from all signed input triples."""
    before, last = source(MID["parent"]), source(MID["ledger"])
    alive = keys(before["maximizing_remaining"])
    assert len(alive) == 907 and len(last["full_receipts"]) == 147
    scope = table("z48scope")
    assert (REG[MID["parent"]], REG[MID["ledger"]]) == (scope["initial"], scope["ledger"])
    assert scope["ledger"] == SEAL["frozen"]
    cards = {n:(tag,h,keys(ks)) for g in scope["families"] for tag,n,h,ks,_ in g["receipts"]}
    assert len(cards) == sum(len(g["receipts"]) for g in scope["families"]) == 147
    commands = {j for j,*_ in MID["commands"]}
    assert len(commands) == len(MID["commands"]) == 233
    assert set(MID["done"]) == set(EXPECT["middle"]) == commands
    assert len(MID["receipts"]) == 84 and len(SEAL["successful_processes"]) == 31
    look = {k.casefold(): v for k,v in REG.items()}
    for p, h in MID["sources"].items():
        assert look[p.replace("\\", "/").casefold()] == h
    groups = table("z48roll")["rows"]
    old = {i:(t,keys(k)) for i,t,k,good in groups if good}
    assert sorted(old) == [*range(1,54), *range(138,148)]
    labels = [tag for part in table("z48plan")["batches"] for tag in part["receipt_tags"]]
    assert len(labels) == len(set(labels)) == 147
    used = set()
    sizes = []
    for i,(n,h) in enumerate(last["full_receipts"], 1):
        tag, stamp, marks = cards.pop(n)
        assert tag == labels[i-1] and h == stamp == REG[MERIDIAN+n]
        assert keys(source(MERIDIAN+n)["excluded"]) == marks and marks and marks <= alive
        if 54 <= i <= 137:
            j, t, name, checksum, _, calls, data = MID["receipts"][i-54]
            assert (i, tag, n, h, marks) == (j, t, name, checksum, keys(data))
            assert calls and set(calls) <= commands
            assert all(h in EXPECT["middle"][x]["h"] for x in calls)
        else:
            assert old[i] == (tag, marks)
        used.update(marks)
        alive -= marks
        sizes.append(len(marks))
    assert not cards and used == keys(last["direct"]) and len(used) == 897
    assert alive == LEFT == keys(last["maximizing_remaining"]) == keys(scope["remaining"])
    assert [sum(sizes[:53]), sum(sizes[53:137]), sum(sizes[137:])] == [148,730,19]
    print("Structural partition: 907 = 148 + 730 + 19 + 10. All 147 receipt sets disjoint.")
    print("Ten residual marked keys:", sorted(alive))


def early_shapes():
    """Reconstruct the 103+32+13 keys from the unmodified parent arrays."""
    base = source("tmp/census_joint_single_ledgers/true_groups_2_8_19_32_three_mark_10109_281.json")
    parents = {i:p for i,p,o in base["trees"]}
    assert len(parents)==281
    groups = {tag:keys(rows) for g in table("z48scope")["families"]
              for tag,n,h,rows,_ in g["receipts"]}
    def union(*tags):
        return set().union(*(groups[t] for t in tags))
    depth, shape, fifth = {}, {}, set()
    for k in keys(source(MID["parent"])["maximizing_remaining"]):
        i,m,_ = k
        p = parents[i]
        assert len(p)==13 and p[0]==-1 and all(0<=p[t]<t for t in range(1,13))
        children = [[] for _ in p]
        for t in range(1,13):
            children[p[t]].append(t)
        @cache
        def height(t):
            return max((1+height(j) for j in children[t]),default=0)
        path = [m]
        while path[-1]:
            path.append(p[path[-1]])
        path.reverse()
        depth[k] = len(path)-1
        assert depth[k]>=5
        ext = [max((1+height(j) for j in children[a] if j!=b),default=0)
               for a,b in zip(path[:5],path[1:6],strict=True)]
        shape[k] = (*ext[:4],height(path[4]))
        if ext[:2]==[0,0] and max(ext[2:])<=1 and height(path[5])<=5:
            fifth.add(k)
        if k in keys(card("sx13_extra_early")["eligible"]):
            assert ext[0]==1 and height(path[4])==6
            last = {path[4]}
            for _ in range(5):
                last = {j for t in last for j in children[t]}
            assert len([j for j in last if children[j]])==1
    def match(d,rule):
        return {k for k,v in shape.items() if depth[k]==d and rule(*v)}
    sets = [keys(card("sx13_"+q)["eligible"])
            for q in ("early","extra_early","t2_early","s2_early","r2_early")]
    assert list(map(len,sets))==[67,6,10,2,18]
    assert sets[0]|sets[1]==match(6,lambda a,b,c,d,e:max(a,b,c,d)<=1 and e<=6)
    assert sets[2]==match(6,lambda a,b,c,d,e:max(a,b,c)<=1 and d==2 and e<=6)
    assert sets[3]==match(6,lambda a,b,c,d,e:a==b==d==0 and c==2 and e<=6)
    assert sets[4]==match(6,lambda a,b,c,d,e:a==0 and b==2 and c<=1 and d<=1 and e<=5)
    six = union("nine","four",*(t for t in groups if t.startswith("wave_")))
    assert six==set.union(*sets) and len(six)==103
    assert fifth==keys(card("sx13_fifth")["eligible"]) and len(fifth)==183
    assert union("seven","late7")==match(7,lambda *x:x==(0,0,0,1,5))
    assert groups["hub"]==match(7,lambda *x:x==(0,0,0,0,6))
    crown, pair = union("crown63","crown60","crown50"),union("q2_2","q2_7")
    assert len(crown)==8 and crown<=fifth and crown<=match(7,lambda *x:x==(0,0,0,1,6))
    assert len(pair)==9 and pair-fifth=={(11306,10,89)}
    assert pair<=match(7,lambda a,b,c,d,e:a==b==0 and c==1 and d<=1 and e==5)
    nine = union("axis9",*(t for t in groups if t.startswith("ninth_")))
    assert nine==match(9,lambda *x:x==(0,0,0,0,5))
    assert nine-fifth==groups["axis9"]=={(12340,12,77),(12341,11,97)}
    tags = [t for g in table("z48plan")["batches"] if g["last"]<=53 for t in g["receipt_tags"]]
    assert Counter(depth[k] for k in union(*tags))=={6:103,7:32,9:13}
    print("First shapes and fifth-pole exceptions checked from the parent arrays.")


def twin_incidence():
    """Match the two historical merge inputs by actual parent slots."""
    turn, pivot = card("sx13_turn_10"), card("sx13_pivot15")
    pairs = {}
    for obj, records, slots in [(turn, "entries", (2,3)), (pivot, "records", (0,1))]:
        selected = keys(obj["excluded"])
        assert len(selected) == len(obj[records]) == 15
        for k,p,*_ in obj[records]:
            k = tuple(k)
            selected.remove(k)
            assert k not in pairs and p[:11] == list(range(-1,10))
            a,z = p[11:]
            assert a in slots and a <= z <= (9 if obj is turn else 8)
            pairs[k] = (a,z)
    assert len(set(pairs.values())) == 30
    assert turn["late"] == pivot["late"] and len(turn["late"]) == 4
    for b,(n,h) in enumerate(turn["late"], 7):
        assert REG[MERIDIAN+n] == h
        q = source(MERIDIAN+n)
        assert q["depth"] == 10 and q["crossing"] == b and set(pairs) <= keys(q["keys"])
        if b > 8:
            continue
        need = set(pairs)
        parts = (["twsev1_early25", "twsev1_mid18_complete"] if b == 7 else
                 ["rgt_all8", "twin1_b8_front", "twin1_b8_r8", "twin1_b8_r9"])
        for s in parts:
            q = card(s)
            pv = [r["pair"] for r in q["proofs"]] if s == "twin1_b8_front" else q["parents"]
            assert q.get("b", q.get("crossing")) == b
            for k, pair in zip(q["keys"], pv, strict=True):
                k = tuple(k)
                if k in pairs:
                    assert tuple(pair) == pairs[k]
                    need.remove(k)
        assert not need
    print("Depth ten: matched 15+15 labelled parent pairs in both early partitions.")


def linked_card(row):
    name,h = row
    assert REG[MERIDIAN+name] == h
    return source(MERIDIAN+name)


def transfer():
    """No geometry is inferred from a prior receipt without its numerical replay."""
    chain = linked_card(card("sx13_endchain")["report"])
    assert chain["excluded"] == [[12485,9,75],[12485,10,116]]
    for field, jobs in (("initial", ["20-00"]), ("radius", ["34-00","82-00","30-06","30-05","30-05"])):
        cur = chain[field]
        for i,k in enumerate(jobs):
            assert cur[1] in EXPECT["middle"][k]["h"]
            v = linked_card(cur)
            if i + 1 < len(jobs):
                cur = v["prior"]
    assert len(chain["parts"]) == 19 and sum(q[-1] for q in chain["parts"]) == 14789
    v = card("sx13_exterior5")
    _,_,tilt,kin,weak,extra = v["components"]
    assert kin == MID["receipts"][134-54][2:4] and tilt == MID["receipts"][136-54][2:4]
    plan = linked_card(linked_card(tilt)["weighted"])
    for j, (_,tally,passes) in enumerate(plan["checks"]):
        assert tally == [[756,2889713],[424,1004143]][j]
        for i,rec in enumerate(passes):
            atoms = linked_card(rec)
            exp = EXPECT["middle"][f"35-0{2+j+2*i}"]["h"]
            assert rec[1] in exp and atoms["tally"] == tally and len(atoms["parts"]) == (32,18)[j]
            start = work = 0
            for tag in atoms["parts"]:
                item = linked_card(tag)
                assert tag[1] in exp and item["first"] == start and item["count"] > 0
                assert item["mode"] == ("check","ordinary")[i]
                start += item["count"]
                work += item["work"]
            assert [start,work] == tally
    assert len(plan["checks"]) == 2 and all(len(t[-1]) == 2 for t in plan["checks"])
    low = []
    margin = []
    end = 1000
    for z, (row,s,l) in zip(linked_card(kin)["strong"],v["strong"],strict=True):
        f,upper,_,_,g = row
        assert f < upper == end and row == z[0] and s == z[1]
        end = f
        assert s[1] in EXPECT["middle"]["33-00" if f>614 else "33-05"]["h"]
        if f>418:
            assert l == z[3] and l[1] in EXPECT["middle"]["33-02"]["h"]
        else:
            assert l[0] == f"dec13_extcharge_{f}.json" and l[1] in EXPECT["outer"]["141.5"]["h"]
            low.append(l)
        pair = []
        for ref, sign in ((s,1), (l,-1)):
            q = linked_card(ref)
            i,j,k = q["proof"]
            assert q["row"] == row and i >= j > 0 and k > sign*g*10**7
            pair.append(k-sign*g*10**7)
        margin.append([*pair,sum(pair)])
    assert len(margin) == 37 and end == 311 and len(low) == 9 and low == linked_card(extra)["parts"]
    assert list(map(min,zip(*margin))) == [18715,3114,103596]
    tiles = linked_card(weak)["proofs"]
    assert Counter(q[0] for q in tiles) == {False:123, True:27}
    assert sum(t[0] for q in tiles for t in q[-1]) == 297555
    assert all(len(q[-1]) == 2 and all(i>=0 and slack>0 for i,slack in q[-1]) for q in tiles)
    print("Transfers: #138 prior chain and #141 inputs from #134 and #136 agree.")


@dataclass
class Job:
    name: str
    group: str
    source: str
    args: tuple = ()
    site: bool = False
    expected: dict | None = None

    def native(self):
        return bool((self.expected or {}).get("cc")) or self.name == "5888"

    def script(self):
        return "tmp/" + self.source


def schedule():
    jobs = {}
    def add(key,group,src,args=(),site=False,expected=None):
        assert key not in jobs and "tmp/"+src in REG
        jobs[key] = Job(key,group,src,tuple(args),site,expected)
    def mid(k):
        flags,src,args,_ = calls[k]
        assert flags in (["-B","-S","-u"],["-B","-u"])
        group = "6530" if k in ("14-01","15-03") else "mid-"+k[:2]
        add(k,group,src,args,"-S" not in flags,EXPECT["middle"][k])
    calls = {k:r for k,*r in MID["commands"]}
    # The panels and the ordinary 6530/10 test precede the nonedge argument.
    add("orbit","short5","z48orbit.py",["--save"])
    add("orbit-check","short5","z48orbit_check.py")
    add("panels","short5","z48portable/verify.py",["shortfast"],True)
    for i in range(7):
        add("trap-"+str(i),"short5","z48shortcheck.py",[str(i)],True)
    for k in ("14-01","15-03"):
        mid(k)
    for mod in ("z48support","z48edges","h69order","z49route","z49pair","z49entry",
                "z49stem","z49cone","z49round","z49delta","z49native","z49profile","z49split",
                "a143planes"):
        add(mod,"interface",mod+".py")
    add("six-first","early","z48early.py")
    add("six-last","early","z48waves.py")
    add("seven-nine","early","z48others.py")
    # Recompute the input streams behind merged/staged invocations.
    for k in calls:
        if k.startswith(("77-", "78-", "79-", "80-", "81-")):
            mid(k)
    for k in calls:
        if k.startswith("34-") and "82-00" not in jobs:
            mid("82-00")
        if k not in jobs:
            mid(k)
    add("chain-partition","chains","z48chain.py")
    add("chain-anchor","chains","a180anchor.py")
    add("5888-pre","chains","z48long_pre.py")
    add("5888","chains","z48long.py")
    seen = set()
    for t,j,_,src,h in SEAL["successful_processes"]:
        key = f"{t}.{j}"
        ext = EXPECT["outer"][key]
        assert REG["tmp/"+src] == h and ext["file"] == src
        add(key,"tail-"+t[:3],src,ext["args"],src=="dec13_extendedweak.py",ext)
        seen.add(key)
    assert len(seen) == 31 and seen == EXPECT["outer"].keys()
    add("long5","long5","z48portable/verify.py",["data","main"],True)
    add("ledger","ledger","z48ledger.py")
    assert len(set(jobs)&set(calls)) == 233 and sum(len(x.get("child",())) for x in EXPECT["middle"].values()) == 26
    return jobs


def select(jobs,groups):
    lookup = defaultdict(set)
    for k,j in jobs.items():
        lookup[j.group].add(k)
        if k in EXPECT["middle"]:
            lookup["middle"].add(k)
            lookup["mid-"+k[:2]].add(k)
        if j.group.startswith("tail-") or j.group in ("chains","long5"):
            lookup["tail"].add(k)
        lookup["all"].add(k)
        lookup[k].add(k)
    requested = {q.strip() for item in groups for q in item.split(",")} or {"all"}
    if requested - lookup.keys():
        raise SystemExit("Unknown group or job: "+", ".join(sorted(requested-lookup.keys())))
    subset = set().union(*(lookup[x] for x in requested))
    return {k:j for k,j in jobs.items() if k in subset}

def compare_rows(key, lines):
    # a155rows in a form that uses today's four recalculations directly.
    if key not in ("31-00","31-01","31-02","33-10","79-00"):
        return
    if key.startswith("31-"):
        stream = int(key[-1])
        wanted = card("sx13_twoarms")["strong"][stream]["primary"]
    else:
        stream = 3
        wanted = [q[5] for q in card("sx13_kin3")["strong"]]
    assert len(wanted) == 37
    sign = -1 if stream < 2 else 1
    assert all(n>=w>0 and z>sign*g*10**7 for _,_,_,_,g,n,w,z in wanted)
    if key == "79-00":
        requested = [[r[0],*r[-3:]] for r in wanted if r[0]>362]
        actual = [list(map(int,s.split()[1:])) for s in lines if s.startswith("ROW ")]
        assert len(requested) == 30 and actual == requested
    else:
        actual = []
        for s in lines:
            if not s.startswith("ok "):
                continue
            numbers = list(map(int,re.findall(r"-?\d+",s.partition("CacheInfo")[0])))
            if stream >= 2:
                assert numbers.pop(0) == stream-2
            actual.append(numbers)
        if key=="33-10":
            wanted = [r for r in reversed(wanted) if r[0]<=362]
            assert len(wanted)==7
        assert actual == wanted
    assert not any(s.startswith("failed ") for s in lines)


def panel_lines(lines):
    return [re.sub(r" [0-9]+\.[0-9]+ (?=[a-f0-9]{64}$)"," ",s) for s in lines
            if not s.startswith("instrumented ") and re.search(r"[a-f0-9]{64}$",s)]


def evaluate(job,path):
    out = path.read_text(encoding="utf-8-sig",errors="replace")
    assert "Traceback (most recent call last)" not in out, path
    all_lines = out.splitlines()
    lines = [s.strip() for s in all_lines if s.strip() and not s.startswith(("MARKED_PY ","MARKED_CC "))]
    k = job.name
    assert lines, (k,"no output")
    if (e := job.expected) is not None:
        got_cc = [s.split()[1] for s in all_lines if s.startswith("MARKED_CC ")]
        got_children = []
        for s in all_lines:
            if s.startswith("MARKED_PY "):
                _,f,a = s.split(" ",2)
                got_children.append([Path(f).name,json.loads(a)])
        assert got_cc == e.get("cc",[]) and got_children == e.get("child",[]), (k,got_cc,got_children)
        if "h" in e:
            emitted = sorted(re.findall(r"\b[0-9a-f]{64}\b","\n".join(lines)))
            assert emitted == e["h"], (k,"certificate digests",Counter(e["h"])-Counter(emitted),Counter(emitted)-Counter(e["h"]))
        else:
            assert lines[-1].split(" CacheInfo")[0] == e["last"], (k, lines[-1], e["last"])
        compare_rows(k,lines)
    elif k=="panels":
        assert lines[-1]=="PASS ['shortfast']" and "full numerical replay complete" in lines
        assert panel_lines(lines) == sum(EXPECT["traps"],[])
    elif k.startswith("trap-"):
        i = int(k[-1])
        assert "PASS signed stage "+str(i)+" " in out
        assert panel_lines(lines) == EXPECT["traps"][i]
    elif k=="long5":
        assert lines == EXPECT["long"]
    elif k=="six-first" or k=="seven-nine":
        history = EXPECT["early"]
        wanted = (history["z48EarlyResults"] if k=="six-first" else
                  history["z48OtherResults"] + history["z48OtherRetry1"])
        actual = [s.split(" {",1)[0] for s in lines if s.startswith("PASS ") and "historical" not in s]
        assert actual == wanted
        if k=="seven-nine":
            assert "checked 66 exchanges 11_12 13 " in out
    elif k=="six-last":
        assert "PASS late crossings 99 marks" in out and sum(s.startswith("OK ") for s in lines)==36
    elif k=="5888":
        for msg in ("PASS sectors 7 5495","PASS sectors 10 5450",
                    "PASS direct 6","PASS direct 7","PASS direct 10"):
            assert msg in lines
        assert any(s.startswith("MARKED_CC c13long_termt.c ") for s in all_lines)
    elif k=="ledger":
        assert "PASS historical checkpoint 147 receipts" in out
    elif k=="h69order":
        assert "H69 incidence only, passed" in out
    elif k=="orbit-check":
        assert "PASS ordinary 28+7 placements" in out


def invoke(job, scratch, logfile):
    src = ROOT/job.script()
    assert digest(src) == REG[job.script()], src
    flags = ["-B","-u","-X","utf8"] + ([] if job.site else ["-S"])
    env = os.environ.copy()
    for k in ("PYTHONHOME","PYTHONPATH","PYTHONOPTIMIZE","PYTHONPYCACHEPREFIX",
              "PYTHONSAFEPATH","NUMBA_DISABLE_JIT","NUMBA_CACHE_DIR"):
        env.pop(k,None)
    env.update(PYTHONDONTWRITEBYTECODE="1",PYTHONUTF8="1",PYTHONHASHSEED="0",
               OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",NUMBA_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",
               TMP=str(scratch), TEMP=str(scratch), TMPDIR=str(scratch),
               ZIG_GLOBAL_CACHE_DIR=str(scratch/"zg"), ZIG_LOCAL_CACHE_DIR=str(scratch/"zl"),
               NUMBA_CACHE_DIR=str(scratch/"nc"))
    call = [sys.executable,*flags,str(WORKER),str(ROOT),str(scratch),job.script(),*job.args]
    begin = time.monotonic()
    with logfile.open("xb") as stream:
        child = subprocess.run(call, cwd=ROOT,env=env,stdout=stream,stderr=subprocess.STDOUT)
    try:
        if child.returncode:
            raise RuntimeError((job.name,"nonzero return code",child.returncode))
        evaluate(job,logfile)
    except Exception:
        print("Failed job",job.name,"transcript",logfile,flush=True)
        print(logfile.read_bytes()[-1800:].decode("utf-8",errors="replace"),flush=True)
        raise
    elapsed = round(time.monotonic()-begin,2)
    return dict(name=job.name,source=job.script(),args=job.args,seconds=elapsed,
                script_sha256=REG[job.script()],log_sha256=digest(logfile))


def execute(selected, all_jobs):
    if any(j.native() for j in selected.values()):
        if sys.platform!="win32" or sys.maxsize<=2**32:
            raise RuntimeError("Use Windows x64 for the selected native verifiers")
        if not (ROOT/ZIG).is_file() or digest(ROOT/ZIG)!=REG[ZIG]:
            raise RuntimeError("Install the specified Zig distribution under tmp/height5_compiler/ziglang first")
    folder = ROOT/"tmp/pdfs/m14"
    folder.mkdir(parents=True,exist_ok=True)
    out = Path(tempfile.mkdtemp(prefix="marked-run-",dir=folder))
    print("Fresh transcripts:",out,flush=True)
    globalrun = selected.keys()==all_jobs.keys()
    with (out/"passed.jsonl").open("x",encoding="utf-8") as f:
        for i,(k,j) in enumerate(selected.items(),1):
            print(f"{i}/{len(selected)}  {k}  {j.source}",flush=True)
            with tempfile.TemporaryDirectory(prefix="marked-work-", dir=folder) as scratch:
                row = invoke(j,Path(scratch),out/(k+".log"))
            print(json.dumps(row,separators=(",",":")),file=f,flush=True)
            print("PASS",row["name"],row["seconds"],"s",flush=True)
    summary=dict(structural_hash=PIN,driver=digest(Path(__file__).resolve()),worker=digest(WORKER),
                 jobs=list(selected),complete=globalrun,passed_sha256=digest(out/"passed.jsonl"))
    with (out/"summary.json").open("x",encoding="utf-8") as f:
        json.dump(summary,f,indent=2)
    print("PASS",len(selected),"fresh top-level jobs")
    if globalrun:
        print("Complete 147-receipt arithmetic replay. Ten marked keys pass to the separate two-arm proofs.")
    else:
        print("Partial replay. No conclusion for the unrun commands.")


def main():
    global MID,REG,SEAL,EXPECT
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--list",action="store_true",help="print the exact ordered schedule")
    action.add_argument("--check",action="store_true",help="check incidence and reference data only")
    action.add_argument("--full",action="store_true",help="recompute the selected numerical proofs")
    parser.add_argument("--group",action="append",default=[],help="group or job names, separated by commas")
    a = parser.parse_args()
    REG = document(ROOT/"tmp/a228bind.json",PIN)["sha256"]
    EXPECT = document(PKG/"marked_expected.json",ANSWERS)
    MID = table("a185mid")
    SEAL = table("z48seal")
    jobs = schedule()
    subset = select(jobs,a.group)
    if a.list:
        for k,j in subset.items():
            label = "site" if j.site else "std"
            if j.native():
                label += "+zig"
            print(f"{j.group:12} {k:18} {label:9} {j.script()}",*j.args)
        print(len(subset),"of",len(jobs),"top-level jobs")
        return
    check_receipts()
    early_shapes()
    twin_incidence()
    transfer()
    for job in subset.values():
        assert digest(ROOT/job.script()) == REG[job.script()]
    print("PASS structural check only.",len(subset),"top-level commands selected.",flush=True)
    if a.full:
        execute(subset,jobs)


if __name__=="__main__":
    main()
