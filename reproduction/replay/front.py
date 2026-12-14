"""Replay the ordinary-comparison reduction from order 13 to table 59.

Run from the reconstructed data root. No previously compiled proof binary
or transcript is used. See front.md for the distinction between comparison
runs, necessary checks, and the logical order of the geometric implications.
"""
from __future__ import annotations

import argparse
from collections import Counter
from contextlib import contextmanager
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tempfile
import time
from zipfile import ZipFile


# Steps beginning with '@' call project sources, all others are archive
# numbers in a115index. These are execution batches, not a proof by induction
# on those numbers. One command at a time. The full path also runs CHECK.
GROUPS = {
    'incidence': ['@a156simple', '@a158arrows', '@a171crown', '@a121front',
                  '@a119slots', '@s49map', '@s49inventory', '@s50map',
                  '@h66rows', '@h66stem'],
    'bounds': ['@a159tilt', '@a160sixteen', '@a168clip', '@s48near',
               '@a163four', '@a164direct', '@h66gap', '@h66fork', '@s49side',
               '@s49path'],
    'native': ['@s48audit', '@s51audit', '@a219pair'],
    'terminal': [568],
    'profiles': [154, 86, 405, 404, 93, 94, 627, 633, 617, 612, 630, 502,
                 576, 623, 563, 562, 564, 619, 671, 406, 156, 155, 497, 508],
    'dual': ['@a170run 1 21 22 14 18 17', '@a172run 10 9', '@a174eight'],
    'transfer': [52, 386, 635, 584, 734, 35, 163, 314, 161, 313, 84, 661, 724],
    'initial': [557, 44, 528, 529, 90, 89, 536, 91, 522, 282, 535, 137, 695,
                142, 438, 539, 428, 304, 300, 301, 541, 135, 221],
    'prefix': ['@a188prefix', '@s49prefix', 145, 411, 396, 429, 162, 66],
    'meridians': [130, 523, 327, 532, 328, 533, 329, 330, 48, 82, 83,
                  '@a190fork', 520, *range(331, 354)],
    'sections': ['@a199run tree', '@a207pre 48', '@a207pre 82', '@a209hook 48',
                 '@a209hook tree', '@s52audit'],
    'graphs': [320, 321, 322, 323, 324, 325],
    'axial': [531],
    'stems': [690, 200, 198, 189, 206, 205, 199, 195, 186, 185, 188, 194,
              192, 193, 191, 126, 124, 202, 203, 204, 207, 201],
    'leafless': [534, 546, 545, 684],
}
CHECK = ('@a186census', '@s53flow', '@s50fix')
REPAIR = ('@s50axis', '@s50check', '@a200peak', '@a201rank', '@s50fix --run')
DIRECT = '@z53direct'
GRAPH = set(range(320, 326))
NUMERIC = {'a190fork', 'a199run', 'a207pre', 'a209hook', 's52audit', 'z53direct', 's50fix'}
NATIVE = {568, 684, 124, 126, 191, 192, 193, 194, 201, 203, 204, 207, 690,
          '@s48audit', '@s51audit', '@a219pair'}
# Resolve a Windows junction to the restored data directory consistently.
ROOT = (Path.cwd() / 'tmp').resolve().parent
T = ROOT / 'tmp'
F = ROOT / 'output/pdf'
ZIG = T / 'height5_compiler/ziglang/zig.exe'
BINDING = '59a9f20935d8ef674958f763178f1663742220ec1feddcadce1771fd408d3259'
ALL = [u for seq in GROUPS.values() for u in seq]
assert len(ALL) == len(set(ALL))


def note(*args):
    print(*args, flush=True)


def sha(p):
    with p.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def safe(key):
    p = PurePosixPath(key)
    assert p.parts and not p.is_absolute() and '..' not in p.parts
    assert not any(x in key for x in (':', '\\', '\0'))
    return p


def checked(root, key, expected):
    p = root / safe(key)
    assert p.resolve(strict=True).is_relative_to(root)
    assert sha(p) == expected, f'Incorrect file: {p}'
    return p


class Inputs:
    def __init__(self):
        if not (T / 'a228bind.json').is_file():
            raise SystemExit('Change working directory to the restored data root containing tmp/a228bind.json.')
        for sub in ('tmp', 'output/pdf', 'continuation'):
            assert (Path.cwd() / sub).resolve(strict=True) == ROOT / sub, sub
        self.hashes = load(checked(ROOT, 'tmp/a228bind.json', BINDING))['sha256']
        self.done = set()
        self.jobs = {int(k): v for k, v in load(self.verify('tmp/a206front.json'))['jobs'].items()}
        self.index = load(self.verify('tmp/a115index.json'))
        self.names = list(self.index)
        self.tables = load(self.verify('tmp/h64sources.json'))
        assert len(self.names) == 735 and len(self.tables) == 60
        assert set(self.jobs) == {i for i in ALL if type(i) is int}
        assert len(self.jobs) == 135 and sum(len(v['original']) for v in self.jobs.values()) == 654
        assert {i for i, v in self.jobs.items() if v.get('superseded')} == {531}
        assert set(self.jobs[531]['required']) == {v[1:].replace(' ', '.py ', 1) if ' ' in v
                                                 else v[1:] + '.py' for v in REPAIR}

    def verify(self, key):
        if key not in self.done:
            checked(ROOT, key, self.hashes[key])
            self.done.add(key)
        return ROOT / key

    @contextmanager
    def archive(self, i):
        key, *nested = self.jobs[i]['archive']
        p = self.verify(key)
        if i == 198:
            # Distinct versions have the same basename. The table uses this one.
            assert key == self.jobs[534]['archive'][0]
            member, h = nested
            assert member == 'output/pdf/' + self.names[198]
            assert self.index[self.names[534]]['nested'][member] == h != self.index[self.names[198]]['sha']
            with ZipFile(p) as outer:
                data = outer.read(member)
            assert hashlib.sha256(data).hexdigest() == h
            src = BytesIO(data)
        else:
            assert not nested and key == 'output/pdf/' + self.names[i]
            assert self.index[self.names[i]]['sha'] == self.hashes[key]
            src = p
        with ZipFile(src) as z:
            yield z

    def inventory(self):
        # Inputs read by supplemental modules. Includes the nested dependency
        # versions in a121front. Neither the historical logs nor a supplied
        # .exe are inputs to the arithmetic. The local Zig is a build tool.
        modules = {x[1:].split()[0] for x in [*ALL, *CHECK, *REPAIR, DIRECT] if type(x) is str}
        modules.update("""a114archives a116batch a118six a120base a127one a170dual
                          a187signed a189bound a198sector a207eight a208chord
                          a212guard h64bridge z53count z53short""".split())
        for mod in sorted(modules):
            self.verify('tmp/' + mod + '.py')
        for file in """a202flow.json s49path.json s50axis.json s51probe.c
            s50fixed/tree7486_joint_cover.py s50fixed/tree7486_section_cover.py
            s50fixed/replay_tree7486_cover.py z53short.json z53late.json
            census_joint_single_ledgers/true_groups_2_8_19_32_three_mark_10109_281.json
            true_282_max_first_parent_transfer.json
            cohort281_333/verified_resume_union_set_238_6fa47e1ee5cce621afd8.json""".split():
            self.verify('tmp/' + file)
        for n in ('1_3', '2_2'):
            self.verify(f'continuation/lift_winding/four_step_split_ordinary_{n}.json')
        for n, rec in self.tables.items():
            key = 'output/pdf/' + n
            assert self.hashes[key] == rec['sha256']
            self.verify(key)
        extras = set()
        for i in {*self.jobs, 540}:
            n = self.names[i]
            extras.add(n)
            for path in self.index[n]['nested']:
                base = PurePosixPath(path).name
                if base in self.index:
                    extras.add(base)
        for n in sorted(extras):
            self.verify('output/pdf/' + n)
        note('Verified project inputs', len(self.done), 'including', len(extras), 'archive files')

# Numeric table indices are insertion positions in h64sources. #540 is
# a redundant branch. Its full input is compared by a121front.
TABLE_IDS = [528,529,90,89,536,91,522,535,539,540,411,145,541,130,523,
             396,429,327,532,328,533,329,162,48,330,83,520,*range(331,353),
             320,353,321,322,323,324,325,534,546,545,684]
GENERATED = {528: 'frontier', 48: 'rebuilt',
             **dict.fromkeys([90, 89, 91, 535], 'reconstructed'),
             **dict.fromkeys([529,536,522,539,541,145,411,396,429,162], 'regenerated')}


def command(i, text, files, cwd, binary):
    """Parse only simple argument vectors from the authenticated inventory."""
    assert re.fullmatch(r'[A-Za-z_0-9 ,./=+-]+', text)
    words = text.split()
    assert all(not w.startswith('/') and '..' not in w for w in words)
    if words[0] == 'cc':
        [src] = [w for w in words if w.endswith('.c')]
        assert words[-2] == '-o' and src in files and Path(src).name == src
        binary = words[-1]
        assert binary in {'audit', 'check_box', 'checker', 'verify'}
        return [str(ZIG), 'cc', '-O3', '-std=c11', '-UNDEBUG', '-ftrapv',
                src, '-lm', '-o', binary + '.exe'], binary
    if words[0] in ('python', 'python3'):
        words.pop(0)
    stdlib = i in {568, 154, 86, 405, 404, 93, 94, 627, 633, 617, 612,
                   630, 502, 576, 623, 563, 562, 564, 619, 671, 406, 156, 155, 497}
    while words[0] in ('-B', '-S', '-u'):
        stdlib |= words.pop(0) == '-S'
    assert words[0].endswith('.py') and words[0] in files
    if i in (203, 204) and words[0] == 'audit_separate_partition.py':
        assert '--workers' not in words
        words.extend(['--workers', '1'])
    for j, token in enumerate(words):
        if token == 'ZIG':
            assert i == 568
            words[j] = str(ZIG)
        elif token.startswith('./'):
            assert binary and token == './' + binary
            words[j] = str(cwd / (binary + '.exe'))
    return [sys.executable, '-X', 'utf8', '-u', '-B', *(['-S'] if stdlib else []), *words], binary


def arguments(inputs, i, z, cwd):
    files = set()
    for item in z.infolist():
        s = item.filename
        assert safe(s).as_posix() == s.rstrip('/')
        assert (item.external_attr >> 16) & 0o170000 != 0o120000
        assert not (item.flag_bits & 1)
        files.add(s)
    assert len(z.infolist()) == len({v.casefold() for v in files})
    binary = None
    for idx, s in enumerate(inputs.jobs[i]['original']):
        args, binary = command(i, s, files, cwd, binary)
        yield idx, args


def edit(path, before, after, times=1):
    raw = path.read_bytes()
    assert raw.count(before) == times, path
    path.write_bytes(raw.replace(before, after))


def instrument_terminal(folder):
    # Preserve all three real C sources, model selection and traversal. Add
    # trapping runtime checks when the nested and outer scripts compile them.
    main = folder / 'replay_all_terminal_profiles.py'
    guard = b'''    def guards(at, n):
        p = at / 'replay.py'
        raw = p.read_bytes()
        old = b"'-O2','-UNDEBUG'"
        flags = b",'-fsanitize=undefined,array-bounds','-fsanitize-trap=all','-fno-sanitize-recover=all'"
        assert raw.count(old) == n
        p.write_bytes(raw.replace(old, old + flags))
    guards(here, 3)
'''
    needle = b'    def call(at,filename,*args):'
    edit(main, needle, guard + needle)
    edit(main, b"        call(outer,'replay.py',", b"        guards(outer, 1)\n        call(outer,'replay.py',")
    compile(main.read_bytes(), str(main), 'exec')


def adapt(i, folder):
    """Edits apply only in the disposable unpacked directory."""
    if i == 568:
        instrument_terminal(folder)
    if i == 684:
        edit(folder / 'continuation/cubic13/clean_sixth_tiles.py',
             b"compiler=ROOT/'tmp/height5_compiler/ziglang/zig.exe'",
             b"compiler=Path(os.environ['SIXTH_ZIG'])")
    if i in {185, 186, 188, 189, 191, 192, 193}:
        pool = b'ProcessPoolExecutor(max_workers=4)'
        changed = [p for p in folder.glob('*.py') if pool in p.read_bytes()]
        assert changed
        for p in changed:
            edit(p, pool, b'ProcessPoolExecutor(max_workers=1)')


def environment(scratch, cache=None):
    cache = cache or scratch
    e = dict(os.environ)
    for name in ('PYTHONPATH','PYTHONHOME','PYTHONOPTIMIZE','PYTHONINSPECT',
                 'PYTHONSTARTUP','PYTHONSAFEPATH','PYTHONBREAKPOINT'):
        e.pop(name, None)
    e.update(PYTHONUTF8='1', PYTHONDONTWRITEBYTECODE='1',
             PYTHONPYCACHEPREFIX=str(cache / 'no-pyc'), NUMBA_NUM_THREADS='1',
             OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1', OMP_NUM_THREADS='1',
             NUMEXPR_NUM_THREADS='1', GRANDT_JOBS='1', SIXTH_ZIG=str(ZIG),
             NUMBA_CACHE_DIR=str(cache / 'jit-cache'))
    for key in ('TMP', 'TEMP', 'TMPDIR'):
        e[key] = str(scratch)
    return e


def execute(args, cwd, env):
    before = time.monotonic()
    subprocess.run(args, cwd=cwd, env=env, check=True)
    return round(time.monotonic() - before, 2)


# A few auxiliary scripts normally place their own temporary directories
# alongside their source file. Route those and other temporary directories
# to scratch, preserving __file__, imports, cwd and argument lists.
LAUNCH = r'''
import os, runpy, sys, tempfile
from pathlib import Path
p = Path(sys.argv[1]).resolve()
sys.argv = sys.argv[1:]
sys.path[0] = str(p.parent)
real = tempfile.TemporaryDirectory
def relocated(*args, **kw):
    if not args:
        kw['prefix'] = ''
        if kw.get('dir') is not None and Path(kw['dir']).resolve() == p.parent:
            del kw['dir']
    return real(*args, **kw)
tempfile.TemporaryDirectory = relocated
runpy.run_path(str(p), run_name='__main__')
'''


def auxiliary(step, env):
    mod, *args = step[1:].split()
    cmd = [sys.executable, '-X', 'utf8', '-u', '-B']
    if mod not in NUMERIC or step == '@s50fix':
        cmd.append('-S')
    note('BEGIN', step)
    elapsed = execute([*cmd, '-c', LAUNCH, str(T / (mod + '.py')), *args], ROOT, env)
    note('PASS', step, elapsed, 's')


def archive_job(inputs, i, scratch, env):
    note('BEGIN archive', i, inputs.names[i])
    with inputs.archive(i) as z, tempfile.TemporaryDirectory(prefix='', dir=scratch) as where:
        folder = Path(where)
        queue = list(arguments(inputs, i, z, folder))
        if i == 531:
            raise AssertionError('#531 must use the replacement')
        if i in GRAPH:
            # The second command family used extra assumptions. Reconstruct
            # the ledger as published, then use z53direct on all 52 graphs.
            assert 'apply_thirteen_arrow_geometry.py' in queue[0][1]
            assert all('eight_back_partition.py' in row for _, row in queue[1:])
            queue = queue[:1]
        z.extractall(folder)
        adapt(i, folder)
        for idx, row in queue:
            note('START', i, idx, *row[1:])
            elapsed = execute(row, folder, env)
            note('PASS', i, idx, elapsed, 's')
        if i == 497:
            assert load(folder / 'recomputed.json') == load(folder / 'thirteen_tree_ledger.json')
        if i in GENERATED:
            key = list(inputs.tables)[TABLE_IDS.index(i)]
            assert load(folder / (GENERATED[i] + '.json')) == load(F / key), i
            note('RECONSTRUCTED', i, key)
    note('DONE archive', i, len(queue))

def check(inputs, env):
    """Fast structural verification, including actual rooted-tree generation."""
    inputs.inventory()
    assert len(TABLE_IDS) == len(set(TABLE_IDS)) == 60
    tables = list(inputs.tables)
    # Check the prescribed entry points, C source names and table versions
    # even for command families that have been replaced for the proof.
    n = 0
    for i in inputs.jobs:
        with inputs.archive(i) as z:
            n += len(list(arguments(inputs, i, z, ROOT)))
            if i in TABLE_IDS:
                key = tables[TABLE_IDS.index(i)]
                members = [p for p in z.namelist() if PurePosixPath(p).name == key]
                assert members and any(z.read(p) == (F / key).read_bytes() for p in members), i
    assert n == 654
    note('INDEX 135 archive roles, 654 original commands, table sources matched')
    # Call only the arithmetic inventory routines, never their transcript
    # comparisons. This also checks the two mode-300 subpartitions by area.
    sys.path.insert(0, str(T))
    try:
        import a212guard
        import z53count
        note('PROFILE INVENTORY from the manifests. Native computation runs in the terminal group.')
        with inputs.archive(568) as z:
            data = a212guard.read(z)[0]
            b = z.read('prerequisites/singleton-profile.zip')
        assert a212guard.H(b) == '0f2b54b259626dbf5c0444fc4f2c9795a47f33a405fbaf7d15f453a9321697dc'
        with ZipFile(BytesIO(b)) as z:
            rows = a212guard.checks(data + a212guard.read(z)[0])
        assert sum(int(record[2]) for record in rows) == 82935522
        cells = dict(z53count.inventory())
        assert len(cells) == 15718 and len({key[0] for key in cells}) == 52
        early = {k for k,v in cells.items() if z53count.tag(v) in ('maximum parent support', 'actual branch rank')}
        a = load(T / 'z53short.json')
        c = [q for q in load(T / 'z53late.json') if q[4][0] != 'unchanged']
        late = {tuple(q[:4]) for q in c}
        assert len(early) == len(a) == 2758 and {tuple(q[:4]) for q in a} == early
        assert len(late) == len(c) == 408 and late <= cells.keys() - early
        note('GRAPH INPUTS 52 graphs, 15718 addresses, 2758 + 408 replacement addresses')
    finally:
        sys.path.pop(0)
    for script in CHECK:
        auxiliary(script, env)
    note('FRONT CHECK PASS 12486 rooted types, 43342 eligible orbits, 57714 placements')
    note('Table 59 has 438 rooted types, 1854 orbits and 1974 placements')
    note('This check does not verify the continuous geometric exclusions.')


def expand(steps):
    """Execute each corrected script once in place of its archived predecessor."""
    graph = False
    for step in steps:
        if step == 531:
            yield from REPAIR
        else:
            yield step
        if step in GRAPH:
            graph = True
        if graph and step == 325:
            yield DIRECT
            graph = False
    if graph:
        yield DIRECT


def selection(inputs, a):
    if a.group:
        seq = [x for group in a.group for x in GROUPS[group]]
    elif a.archive:
        seq = a.archive
        if set(seq) - inputs.jobs.keys():
            raise SystemExit(f'Unknown archive numbers: {sorted(set(seq) - inputs.jobs.keys())}')
        seq = sorted(seq, key=ALL.index)
    else:
        seq = ALL
    if len(set(seq)) != len(seq):
        raise SystemExit('Choose each group or archive at most once.')
    return list(expand(seq))


def show(inputs, actions, detail):
    for group, rows in GROUPS.items():
        use = [x for x in rows if x in actions or (x == 531 and REPAIR[0] in actions)]
        if not use:
            continue
        if detail:
            note(group, '(archives and auxiliary programs)')
        else:
            note(group, *[f'#{x}' if type(x) is int else x for x in use])
        if detail:
            for x in expand(use):
                if type(x) is int:
                    note(' ', x, inputs.names[x])
                    for k, cmd in enumerate(inputs.jobs[x]['original']):
                        if x in GRAPH and k: continue
                        note('   ', k, cmd)
                else:
                    note(' ', x)
    if REPAIR[0] in actions:
        note('Archive 531 replacement', *REPAIR)
    if DIRECT in actions:
        note('Graph archives 320..325 use ledger commands plus', DIRECT)
    note('Automatic checks', *CHECK)
    note('Selected actions', len(actions))
    note('Request --full for arithmetic, optionally with --group or --archive.')


def main():
    if not __debug__ or sys.flags.optimize:
        raise SystemExit('Assertions must be enabled. Remove -O and PYTHONOPTIMIZE.')
    if sys.version_info[:2] != (3,12):
        raise SystemExit('Use Python 3.12 as specified for the reproduction package.')
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument('--list', action='store_true', help='show the groups without executing proof code')
    mode.add_argument('--check', action='store_true', help='check inputs and combinatorics only')
    mode.add_argument('--full', action='store_true', help='recompute, rather than inspect previous runs')
    part = ap.add_mutually_exclusive_group()
    part.add_argument('--group', nargs='+', choices=GROUPS, help='one or more execution groups')
    part.add_argument('--archive', type=int, nargs='+', help='one or more archive numbers')
    ap.add_argument('--commands', action='store_true', help='expand --list')
    ap.add_argument('--scratch', type=Path, help='existing directory for fresh scratch subdirectories')
    a = ap.parse_args()
    if a.commands and not a.list: ap.error('--commands needs --list')
    if a.check and (a.archive or a.group): ap.error('--check spans the entire front')
    inputs = Inputs()
    steps = selection(inputs, a)
    if a.list:
        show(inputs, steps, a.commands)
        return
    scratch = (a.scratch or Path(tempfile.gettempdir())).resolve(strict=True)
    if not scratch.is_dir():
        raise SystemExit('Choose an existing directory for --scratch.')
    with tempfile.TemporaryDirectory(prefix='front-cache-', dir=scratch) as cache:
        replay(inputs, steps, a, scratch, environment(scratch, Path(cache)))


def replay(inputs, steps, a, scratch, env):
    sys.dont_write_bytecode = True
    sys.pycache_prefix = env['PYTHONPYCACHEPREFIX']
    check(inputs, env)
    if a.check:
        return
    if NATIVE.intersection(steps) and not ZIG.is_file():
        raise SystemExit(f'Install the compiler with the reproduction package setup first: {ZIG}')
    if '@s50fix --run' in steps:
        execute([sys.executable,'-B','-c','import numpy,numba; print(numpy.__version__,numba.__version__)'], ROOT, env)
    if any(x in GRAPH or x == DIRECT or x == '@a199run tree' or
           type(x) is int and 327 <= x <= 353 for x in steps):
        with tempfile.TemporaryDirectory(prefix='', dir=scratch) as where:
            path = Path(where) / ('x' * 245)
            try:
                with path.open('xb') as f: f.write(b'1')
                assert path.read_bytes() == b'1'
            except OSError as exc:
                raise SystemExit('Long scratch names unavailable. Use --scratch on a short path or enable long paths.') from exc
    for j, step in enumerate(steps, 1):
        note(f'FRONT {j}/{len(steps)}', step)
        if type(step) is int:
            archive_job(inputs, step, scratch, env)
        else:
            auxiliary(step, env)
    label = 'REQUESTED PART' if a.group or a.archive else 'FULL REPLAY'
    note('FRONT', label, 'PASS', len(steps), 'actions')


if __name__ == '__main__':
    main()
