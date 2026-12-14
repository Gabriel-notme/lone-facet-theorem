"""One run of a frozen verifier in a clean CPython interpreter.

Only path adaptations and restrictions on side effects are made here.
The archived source files are never edited. The guard prevents accidental
writes and wrong-root reads. As with the delivered sources, it assumes a
trusted local interpreter, installation and compiler, not a security sandbox.
"""
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile

BIND = "59a9f20935d8ef674958f763178f1663742220ec1feddcadce1771fd408d3259"
HERE = Path(__file__).resolve()
COMPILER = "tmp/height5_compiler/ziglang/zig.exe"
NATIVE = {
    "resume_global_eta_wide.c", "resume_global_pure7safe.c",
    "resume_global_lens.c", "dec13_nine6.c", "dec13_96second.c", "c13long_termt.c",
}


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def adapt(code, old, new):
    if code.count(old) != 1:
        raise ValueError("Unexpected source in the portable adapter: " + old)
    return code.replace(old, new)


def main():
    if not __debug__ or not sys.dont_write_bytecode or sys.version_info[:2] != (3, 12):
        raise RuntimeError("Use CPython 3.12 -B with assertions enabled")
    root, scratch, relative, *args = sys.argv[1:]
    root, scratch = Path(root).resolve(), Path(scratch).resolve()
    tmp = root / "tmp"
    target = (root / relative).resolve()
    assert target.is_relative_to(tmp) and target.suffix == ".py"
    assert scratch.is_dir() and scratch.is_relative_to(tmp / "pdfs" / "m14")
    assert scratch.name.startswith("marked-")
    bind = tmp / "a228bind.json"
    assert digest(bind) == BIND
    registered = {n.casefold(): h for n, h in json.loads(bind.read_bytes())["sha256"].items()}
    registered["tmp/a228bind.json"] = BIND
    assert digest(target) == registered[relative.casefold()]
    compiler = root / COMPILER
    assert Path.cwd().resolve() in (root, tmp / "z48portable")
    sys.path[0] = str(target.parent)
    if not target.is_relative_to(tmp / "z48portable"):
        sys.path.append(str(root))
    sys.pycache_prefix = str(scratch / "_unused_pyc")
    sys.argv = [str(target), *args]
    tempfile.tempdir = str(scratch)
    temporary = tempfile.TemporaryDirectory
    run = subprocess.run
    verified = {target, bind}
    in_guard = False

    def folder(*a, **kw):
        # Old verifiers put toolchain output next to the proof sources.
        if kw.get("dir") is not None:
            assert Path(kw["dir"]).resolve() in (tmp, scratch)
        kw["dir"] = str(scratch)
        return temporary(*a, **kw)

    def guard(event, parameters):
        nonlocal in_guard
        if in_guard:
            return
        if event == "open":
            name, mode, flags = parameters
            if isinstance(name, int):
                return
            name = os.fsdecode(name)
            if name == os.devnull:
                return
            writing = flags & (os.O_WRONLY | os.O_RDWR | os.O_APPEND | os.O_CREAT | os.O_TRUNC)
            # The compiler, Python installation and NumPy/Numba are external dependencies.
            p = Path(name)
            if not p.is_absolute():
                p = Path.cwd() / p
            if not writing and not p.is_relative_to(root):
                return
            if p in verified and not writing:
                return
            p = p.resolve()
            if p.is_relative_to(scratch):
                return
            if writing:
                raise PermissionError("Unexpected write outside private run", p)
            if not p.is_relative_to(root) or not p.is_file():
                return
            if p in verified:
                return
            rel = p.relative_to(root).as_posix().casefold()
            in_guard = True
            try:
                if rel not in registered or digest(p) != registered[rel]:
                    raise RuntimeError("Unregistered or changed project input", rel)
                verified.add(p)
            finally:
                in_guard = False
        elif event in ("os.remove", "os.rename", "os.mkdir", "os.rmdir", "os.link",
                       "os.symlink", "os.chmod", "os.truncate"):
            for path in parameters[:2 if event in ("os.rename", "os.link", "os.symlink") else 1]:
                if isinstance(path, int):
                    continue
                p = Path(os.fsdecode(path)).resolve()
                if event == "os.mkdir" and p.is_dir():
                    continue
                if not p.is_relative_to(scratch):
                    raise PermissionError("Unexpected filesystem operation", event, p)
        elif event in ("os.chdir", "os.system", "os.startfile") or event.startswith("socket."):
            raise PermissionError(event)
        elif event == "ctypes.dlopen" and parameters[0]:
            p = Path(os.fsdecode(parameters[0]))
            if p.is_absolute() and p.is_relative_to(root) and not p.resolve().is_relative_to(scratch):
                raise PermissionError("Prebuilt project library", p)

    def launch(cmd, *a, **kw):
        if not isinstance(cmd, (list, tuple)) or not cmd:
            raise ValueError("Unexpected subprocess request")
        if cmd[0] == sys.executable:
            i = 1
            while cmd[i] in ("-B", "-S", "-u"):
                i += 1
            assert "-B" in cmd[1:i] and not kw.get("shell")
            child = Path(cmd[i]).resolve()
            assert child.is_relative_to(tmp) and child.suffix == ".py"
            rel = child.relative_to(root).as_posix()
            print("MARKED_PY", rel, json.dumps(cmd[i+1:], separators=(",", ":")), flush=True)
            invoke = [sys.executable, *cmd[1:i], "-X", "utf8", str(HERE),
                      str(root), str(scratch), rel, *cmd[i+1:]]
            return run(invoke, *a, **kw)
        if Path(cmd[0]).resolve() != compiler or cmd[1] != "cc":
            raise ValueError("Unexpected tool request", cmd)
        assert not a and not kw.get("shell") and kw.get("check")
        assert {"-ftrapv", "-UNDEBUG", "-shared"} <= set(cmd) and cmd[-2] == "-o"
        src, dst = Path(cmd[-3]).resolve(), Path(cmd[-1]).resolve()
        assert src.parent == tmp and src.name in NATIVE and dst.is_relative_to(scratch)
        assert not dst.exists() and dst.suffix == ".dll"
        assert digest(compiler) == registered[COMPILER]
        assert digest(src) == registered[src.relative_to(root).as_posix().casefold()]
        flags = list(cmd[1:-3])
        if src.name in {"resume_global_eta_wide.c", "resume_global_pure7safe.c", "resume_global_lens.c"}:
            flags += ["-fsanitize=undefined,array-bounds", "-fsanitize-trap=all"]
        print("MARKED_CC", src.name, " ".join(flags), flush=True)
        build = [str(compiler), *flags, str(src), "-o", str(dst)]
        return run(build, cwd=scratch, check=True)

    tempfile.TemporaryDirectory = folder
    subprocess.run = launch
    sys.addaudithook(guard)
    name = target.name
    if name == "z48long.py":
        # This DLL is built in the current private directory, even for a single job.
        inc = tmp / "c13long_t4.c"
        assert digest(inc) == registered["tmp/c13long_t4.c"]
        dll = scratch / "z48core.dll"
        launch([str(compiler), "cc", "-std=c11", "-O2", "-ftrapv", "-UNDEBUG",
                "-fsanitize=undefined", "-fsanitize-trap=undefined", "-shared",
                str(tmp / "c13long_termt.c"), "-o", str(dll)], check=True)
    if name in ("a147kin.py", "z48long.py", "z48shortcheck.py"):
        code = target.read_text(encoding="utf-8-sig")
        if name == "a147kin.py":
            # Select the numerical branch, never the developer's staging branch.
            code = adapt(code, "local.parent.name.startswith('a133-')", "local.parent==Path.cwd()")
        elif name == "z48long.py":
            code = adapt(code, "dll=T/'z48cc'/'z48core.dll'", "dll=type(T)(" + repr(str(dll)) + ")")
        else:
            code = adapt(code, "str(T/'z48cc'/'nc')", repr(str(scratch / "numba")))
        scope = dict(__name__="__main__", __file__=str(target), __spec__=None, __package__="")
        exec(compile(code, str(target), "exec"), scope)
    else:
        runpy.run_path(str(target), run_name="__main__")


if __name__ == "__main__":
    main()
