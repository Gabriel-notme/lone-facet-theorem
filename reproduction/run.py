"""Entry point for the computational evidence for The Lone Facet Theorem.

--small needs just this directory. The other modes need a prepared data root.
--check includes the file, coverage and transcript checks plus light arithmetic.
--full additionally runs the numerical proof. It is a long, single-job queue.
"""
import argparse
import hashlib
import gzip
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
REPLAY = HERE / 'replay'
SMALL = ('upper', 'four', 'second', 'near_axis', 'census')
DRIVERS = ('front', 'ordinary', 'marked', 'arms')
TRACE = ('a195first z51replay a203bush a202flow s53flow h71order h69order '
         'h67cross a27close a41close a52close a93close a113close a222route').split()
ENV = dict(os.environ, PYTHONOPTIMIZE='', PYTHONUTF8='1',
           PYTHONDONTWRITEBYTECODE='1', OPENBLAS_NUM_THREADS='1',
           OMP_NUM_THREADS='1', MKL_NUM_THREADS='1', NUMBA_NUM_THREADS='1',
           PYTHONPATH='', PYTHONHASHSEED='0', PYTHONIOENCODING='utf-8')

for key in ('PYTHONHOME','PYTHONSAFEPATH','PYTHONPYCACHEPREFIX','PYTHONSTARTUP'):
    ENV.pop(key,None)

def call(cwd, script, *args, pure=False):
    cmd = [sys.executable,'-B','-u','-X','utf8']
    if pure:
        cmd.append('-S')
    cmd.extend([str(script),*args])
    print('>>>', Path(script).name,*args,flush=True)
    t = time.monotonic()
    subprocess.run(cmd,cwd=cwd,env=ENV,check=True)
    print('<<<', Path(script).name, 'seconds', round(time.monotonic()-t,2),flush=True)

def full_environment(root, *, compiler=True):
    if sys.platform!='win32' or sys.version_info[:2]!=(3,12):
        raise SystemExit('The reference native build uses 64-bit Windows CPython 3.12.')
    if struct.calcsize("P")!=8:
        raise SystemExit('A 64-bit interpreter is required.')
    call(root,'-c', 'import numpy as n, scipy, numba, llvmlite; '
         'assert n.array([1]).dtype.itemsize == 8; '
         'print("NumPy, SciPy, Numba, llvmlite", n.__version__, scipy.__version__, '
         'numba.__version__, llvmlite.__version__)')
    if not compiler:
        return
    zig = root/'tmp/height5_compiler/ziglang/zig.exe'
    if not zig.is_file():
        raise SystemExit('Install the external toolchain in the prepared root as described in README.md.')
    with zig.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!='8d6f248cdb0fc2ecd5e17c5282ef3f8a4b614beac12e6d27d12462cde59fe56b':
            raise SystemExit('Wrong zig.exe for the pinned native replay. See README.md.')
    subprocess.run([str(zig),'version'],cwd=root,env=ENV,check=True)
    subprocess.run([str(zig),'cc','--version'],cwd=root,env=ENV,check=True)

def main():
    if not __debug__ or sys.version_info[:2] != (3,12) or sys.implementation.name != 'cpython':
        raise SystemExit('Use CPython 3.12 with assertions enabled.')
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group(required=True)
    for mode in ('small','list','check','full'):
        group.add_argument('--'+mode,action='store_true')
    parser.add_argument('root',nargs='?',type=Path,help='directory created by prepare.py')
    parser.add_argument('--scratch',type=Path,help='existing short Windows scratch directory for front.py')
    args=parser.parse_args()
    if not args.small and args.root is None:
        parser.error('Provide the prepared data root, or use --small.')
    if args.small:
        if args.root is not None or args.scratch is not None:
            parser.error('--small takes no other arguments')
    else:
        root=args.root.resolve(strict=True)
        if not (root/'tmp/a228bind.json').is_file():
            parser.error('Choose the prepared root containing tmp/a228bind.json.')
        opts = ['--scratch',str(args.scratch.resolve(strict=True))] if args.scratch else []
        if args.list:
            for key in DRIVERS:
                call(root,REPLAY/(key+'.py'),'--list')
            return
    for key in SMALL:
        call(HERE,HERE/(key+'.py'),pure=True)
    raw = subprocess.check_output([sys.executable,'-B','-S','-X','utf8',
                                   str(HERE/'upper.py'),'--json'],env=ENV,cwd=HERE)
    if json.loads(raw)!=json.loads((HERE/'upper.json').read_bytes()):
        raise SystemExit('The displayed example data disagree with the rational reconstruction.')
    print('PASS small rational examples, matrices, near-axis test and combinatorial assignment.',flush=True)
    if args.small:
        print('No global geometric recomputation requested.')
        return
    call(HERE,HERE/'prepare.py','--verify',str(root),pure=True)
    if gzip.decompress((HERE/'assignment.json.gz').read_bytes()) != (root/'tmp/a202flow.json').read_bytes():
        raise SystemExit('The small assignment and the route input disagree.')
    print('PASS identical marked orbit assignment and route input.',flush=True)
    full_environment(root,compiler=args.full)
    call(root,REPLAY/'transcript.py',pure=True)
    call(root,root/'tmp/a223trace.py',*TRACE,pure=True)
    call(root,REPLAY/'nine_cells.py','--check',pure=True)
    for key in DRIVERS:
        tail=opts if key=='front' else []
        call(root,REPLAY/(key+'.py'),'--check',*tail)
    print('PASS evidence checks. Large geometric subdivisions have not been regenerated at this stage.',flush=True)
    if args.check:
        return
    for key in DRIVERS:
        tail=opts if key=='front' else ['--skip-shared'] if key=='ordinary' else []
        call(root,REPLAY/(key+'.py'),'--full',*tail)
    # marked --full includes both jobs skipped in ordinary. A nonzero child
    # status aborts the queue before this postcondition is printed.
    print('PASS all four numerical schedules. The analytic arguments remain necessary.',flush=True)

if __name__=='__main__':
    main()
