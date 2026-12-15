"""Fetch and verify the two Lone Facet proof archives. Requires Python 3.12."""
import argparse
import hashlib
import http.client
import json
from pathlib import Path
import sys
import time
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
BASE = "https://github.com/Gabriel-notme/lone-facet-theorem/releases/download/proof-data-v1/"
BLOCK = 1 << 20


def check(path, spec):
    """Hash the actual on-disk ZIP, including when reusing an existing file."""
    if not path.is_file() or path.stat().st_size != spec["size"]:
        raise ValueError(f"Missing or incorrect size: {path}")
    with path.open("rb") as src:
        actual = hashlib.file_digest(src, "sha256").hexdigest()
    if actual != spec["sha256"]:
        raise ValueError(f"SHA-256 mismatch: {path}")
    print(f"SHA-256 OK  {actual}  {path.name}", flush=True)


def source(name, folder):
    if folder is not None:
        return (folder / name).open("rb")
    request = Request(BASE + name, headers={"User-Agent": "LoneFacetData/1.0"})
    return urlopen(request, timeout=120)


def transfer(src, asset, dest=None):
    """Read exactly one part. With dest=None, check a saved part in place."""
    digest = hashlib.sha256()
    left = asset["size"]
    while left:
        data = src.read(min(BLOCK, left))
        if not data:
            return False
        digest.update(data)
        if dest is not None:
            dest.write(data)
        left -= len(data)
    return digest.hexdigest() == asset["sha256"]


def append_part(out, asset, folder):
    start = out.tell()
    name = asset["name"]
    attempts = 1 if folder is not None else 4
    for i in range(attempts):
        out.seek(start)
        try:
            print(f"Reading {name} ({asset['size']:,} bytes)", flush=True)
            with source(name, folder) as src:
                if not transfer(src, asset, out) or src.read(1):
                    raise ValueError(f"Unexpected size or SHA-256 for {name}")
            out.flush()
            print(f"Verified {name}", flush=True)
            return
        except (OSError, http.client.HTTPException, ValueError) as exc:
            if i + 1 == attempts:
                raise
            print(f"{name}: {exc}. Retrying...", file=sys.stderr)
            time.sleep(3 * 2**i)


def assemble(path, spec, folder):
    partial = path.with_suffix(".zip.partial")
    if partial.is_symlink():
        raise ValueError(f"Refusing to write through a symlink: {partial}")
    mode = "r+b" if partial.exists() else "x+b"
    with partial.open(mode) as out:
        if partial.stat().st_nlink > 1:
            raise ValueError(f"Refusing to write a hard-linked file: {partial}")
        saved = partial.stat().st_size
        if saved > spec["size"]:
            raise ValueError(f"Unexpected partial file size: {partial}")
        for asset in spec["assets"]:
            start = out.tell()
            if start + asset["size"] <= saved and transfer(out, asset):
                print(f"Reusing verified {asset['name']}", flush=True)
                continue
            out.seek(start)
            append_part(out, asset, folder)
    check(partial, spec)
    if path.exists() or path.is_symlink():
        raise FileExistsError(f"Refusing to replace {path}")
    partial.rename(path)
    print(f"Ready: {path}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE.parent,
                        help="ZIP destination (default: repository root)")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--from-dir", type=Path, metavar="DIR",
                       help="read the 15 data assets from DIR instead of GitHub")
    group.add_argument("--verify-only", action="store_true",
                       help="check existing complete ZIPs offline without writing")
    args = parser.parse_args()
    manifest = json.loads((HERE / "data.json").read_bytes())
    if not args.verify_only:
        args.output.mkdir(parents=True, exist_ok=True)
    for name, spec in manifest.items():
        path = args.output / name
        if args.verify_only or path.exists() or path.is_symlink():
            check(path, spec)
        else:
            assemble(path, spec, args.from_dir)
    print("Both archives verified. Follow reproduction/README.md for extraction and replay.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, http.client.HTTPException, ValueError) as error:
        sys.exit(f"Archive check failed: {error}")
