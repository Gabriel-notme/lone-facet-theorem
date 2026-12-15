# The Lone Facet Theorem

## Verification package

Kexin Jiang · kxj264@student.bham.ac.uk

This package accompanies a computer-assisted argument for the minimum number of maximal facets of a strictly monostable homogeneous solid convex polyhedron. Use the **volume** centroid of the solid. A foot on the boundary of a facet is inadmissible. There is no requirement on the number of unstable equilibria.

The article gives the proof strategy, the four-edge argument in detail, the central-section test and the reduction. The mathematical descriptions in [arguments](arguments/README.md), the two proof archives and the verification programs are integral parts of the computational proof. The calculation is not a proof-assistant formalization. Checking file integrity alone cannot establish a geometric impossibility.

## Start with the small calculations

The examples below use PowerShell. Start in the directory containing this README and `run.py`. Use CPython 3.12 with assertions enabled. The first three commands need only its standard library.

~~~powershell
py -3.12 -B -S -X utf8 .\run.py --small
py -3.12 -B -S -X utf8 .\census.py --all
py -3.12 -B -S -X utf8 .\upper.py --json
~~~

The first command checks the following items.

| File | What is checked |
|---|---|
| [upper.py](upper.py) | The fourteen planes in Reshetov's Appendix A, all vertices, facet polygons, edges, cone volumes, centroid, feet, residuals and the two paths in Figure 1. The reconstructed data are compared to [upper.json](upper.json). Vertex indices and facet numbers in that file start at 1. The entry of the root in `parents` is the root itself, a convention for recording a maximum over all poles. |
| [four.py](four.py), [second.py](second.py) | The two families of rational matrix inequalities for the four-edge argument in Section 3. |
| [near_axis.py](near_axis.py) | The auxiliary bound for the corrected axial test on tree 7486. The rest of the subdivision belongs to the front driver. |
| [census.py](census.py) | The 12,486 rooted types, canonical marked types, depth histogram, 43,342 eligible marked orbits and the assignment to 301 steps. It reads `parents.json.gz` and `assignment.json.gz`. This is a set and multiplicity calculation. It does not check the claimed geometric obstruction at each step. |

### Independent comparison with the printed tables

A second implementation [audit_tables.py](audit_tables.py) takes the directory containing the article sources as its argument. With the files from the source ZIP run `py -3.12 -B -S -X utf8 .\audit_tables.py ..\article`. From the corresponding ancillary directory of the unpacked preprint run `py -3.12 -B -S -X utf8 .\audit_tables.py ..\..`. It reads the planes from the LaTeX table, solves by determinants and uses a vertex as the common apex of a different triangulation. It compares all the feet and residuals, as well as the exact volume and centroid. It also constructs rooted trees by leaf insertion and identifies mark orbits by cutting the entire marked path. The resulting depth counts, survival rows and last ten mark identities are compared directly to Section 7. These are checks of the example and the printed combinatorics. They do not certify the geometric exclusions.

### Data formats and drawings

The output of `upper.py --json` uses integers and strings of the form `numerator/denominator`. The shorter display uses decimal approximations only for orientation. An optional regeneration of the three vector figures uses NumPy and Matplotlib (reference versions 2.5.5 and 3.11.2). In the environment created below, run `& $py -m pip install matplotlib==3.11.2` and `& $py "$pkg\figures.py" target-directory`. The drawings do not enter any numerical decision.

## External inputs

Both archives are required for `--check` and `--full`. Choose either GitHub or Zenodo. Both supply the same 7,749,764,014 bytes. Allow extra space for extraction and the compiler as described [below](#reference-environment). Keep both ZIPs intact for `prepare.py`.

### Download from GitHub

Start in `reproduction`, the directory containing this README. The [downloader](fetch_data.py) uses only the Python 3.12 standard library.

~~~powershell
py -3.12 -B -S -X utf8 .\fetch_data.py
~~~

This downloads the [release assets](https://github.com/Gabriel-notme/lone-facet-theorem/releases/tag/proof-data-v1) to the repository root beside `Lone_Facet_Theorem.pdf`. The main archive is split into consecutive byte ranges named `proof-data.zip.001` through `proof-data.zip.014`. The helper joins them in numeric order and checks each part and both complete archives against [data.json](data.json). The supplement is a single `proof-extra.zip`.

- **Interrupted transfer.** Rerun the same command. The script rechecks completed parts in `*.zip.partial` and fetches any incomplete or damaged part again. Use one downloader at a time per directory. If an existing final ZIP fails verification, inspect it and move it aside before retrying.
- **Offline assembly.** If you already downloaded the 14 parts and the supplement into `E:\parts`, run `py -3.12 -B -S -X utf8 .\fetch_data.py --from-dir E:\parts`. This reads the local assets and needs space for the assembled ZIPs.
- **Different destination.** Add `--output E:\data` to write the ZIPs there. Pass both paths to `prepare.py` using `--archive` and `--extra` as shown below.

### Download whole ZIPs from Zenodo

The [Zenodo record](https://zenodo.org/records/25196536) has DOI [10.5281/zenodo.25196536](https://doi.org/10.5281/zenodo.25196536). Use the two direct links below and save both files with the indicated names in the parent of this directory. To check the ZIPs offline, run `py -3.12 -B -S -X utf8 .\fetch_data.py --verify-only`.

| Archive | Files | Compressed bytes | Expanded bytes |
|---|---:|---:|---:|
| [proof-data.zip](https://zenodo.org/api/records/25196536/files/proof-data.zip/content) | 15,604 | 7,349,729,735 | 14,208,328,901 |
| [proof-extra.zip](https://zenodo.org/api/records/25196536/files/proof-extra.zip/content) | 403 | 400,034,279 | 970,928,184 |

SHA-256 of the archives, in that order

~~~text
1896f8d1297a7f9015bc83645c7ec4a53804e984c1e7ac671449244955dd063d  proof-data.zip
c32756c2b4fcdf32acc7bab5f343713d796bd46062cd7fa091e8e35040eef868  proof-extra.zip
~~~

The first archive includes `tmp/a228bind.json` and all indexed files other than four executable entries, using redacted copies of eight logs as described below. The second provides 402 further ordinary inputs and `tmp/a122guarded.log`. Some inputs are themselves archives. Keep those intact. Programs, tables and historical records in the extracted directory are addressed by their relative names, even when an old log displays the path on the machine of origin. The historical reports and notes include Chinese text.

### Reference environment

The heavy replay targets Windows x64. The reference installation used 64-bit CPython 3.12.0, the versions in `requirements.txt`, and the Windows AMD64 `ziglang` 0.17.1 distribution with Clang 22.1.8. Default NumPy integers must be 64 bit. The marked driver checks the compiler digest. The expected SHA-256 of `zig.exe` is `8d6f248cdb0fc2ecd5e17c5282ef3f8a4b614beac12e6d27d12462cde59fe56b`. Install the entire compiler distribution including its libraries. The separate figure generator is optional.

Choose short **new** directories on a local volume. The extracted files occupy 15,179,257,085 bytes. The extractor requires strictly more than 16,252,998,909 bytes free before writing them. Additional space is required for Python, compiler libraries and caches, temporary expansions, builds and new logs. Long-path support is recommended, since some nested archive names are very long. Use a writable scratch directory. A failed extraction may leave an incomplete tree. In that case use a different new root for the retry.

The following paths are examples. The Python environment and the package itself must be outside the data root. Use a clean shell and a clean virtual environment, with no site customizations or optimization flags. Do not use `-O` or `-OO`. A fresh extraction matters because `-B` suppresses writes of bytecode but cannot protect against existing cached modules or extra files.

~~~powershell
$pkg = (Get-Location).Path
$root = 'D:\lf'
$work = 'D:\w'
$venv = 'D:\lf-env'
$py = Join-Path $venv 'Scripts\python.exe'
$env:PYTHONUTF8 = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONOPTIMIZE = ''
$env:PYTHONPATH = ''
$env:PYTHONHOME = ''
$env:PYTHONSAFEPATH = ''
py -3.12 -m venv $venv
& $py -m pip install -r "$pkg\requirements.txt"
New-Item -ItemType Directory -Path $work
& $py -B -S -X utf8 "$pkg\prepare.py" $root
& $py -m pip install --no-deps --target "$root\tmp\height5_compiler" ziglang==0.17.1
~~~

When archives are elsewhere, replace just the extraction command by the following, with your actual paths.

~~~powershell
& $py -B -S -X utf8 "$pkg\prepare.py" $root --archive 'E:\data\proof-data.zip' --extra 'E:\data\proof-extra.zip'
~~~

Package installation can use local wheels. No online service is used in the mathematical computations. Use unprivileged execution and inspect the source before running code that compiles native verifiers.

## Recompute

Run commands separately and check the exit status of each. `--list` prints the schedules. `--check` reads the evidence, recomputes incidence and some arithmetic, and does not regenerate all numerical subdivisions. `--full` includes the preceding evidence checks and invokes the four computational drivers. It is a long sequential computation. Budget days rather than minutes for the complete schedule. The numerical worker count is deliberately limited. Compiler subprocesses can use additional threads. The scratch argument affects the front driver only.

~~~powershell
& $py -B -X utf8 "$pkg\run.py" --list $root
& $py -B -X utf8 "$pkg\run.py" --check $root --scratch $work
& $py -B -u -X utf8 "$pkg\run.py" --full $root --scratch $work *> "$work\full.log"
$LASTEXITCODE
Get-Content -LiteralPath "$work\full.log" -Tail 15
~~~

A zero exit status and the final line beginning `PASS all four numerical schedules` are required for a successful full run. The analytic implications and the validity of the programs must also be checked. A partial transcript, an interrupted call or a result from a filtered schedule does not have this meaning. The package does not include a global resume flag. Individual drivers have selectors for reproducing parts independently. Do not run two writing schedules on the same root. In particular the marked driver writes fresh transcripts under `tmp/pdfs/m14`, and some final verifiers may write scratch records into `tmp`. The two input archives remain unchanged.

## Which evidence supports which claim?

| Article | Steps | Marked orbits | Verification manual | Driver guide |
|---|---:|---:|---|---|
| 7.1 | 0–65 | 43,342 to 1,854 | [A](arguments/front.tex) | [front](replay/front.md) |
| 7.2 | 66–148 | 1,854 to 907 | [B](arguments/ordinary.tex) | [ordinary](replay/ordinary.md) |
| 7.3 | 149–295 | 907 to 10 | [C](arguments/marked.tex) | [marked](replay/marked.md) |
| 8 | 296–300 | 10 to 0 | [D](arguments/arms.tex) | [arms](replay/arms.md) |

These are first assignments in the register, not a chronology. Some tests use earlier facts with an overlapping domain. Two heavy jobs common to the ordinary and marked drivers are delegated to the latter in the joint schedule. They cannot both be omitted.

* `prepare.py --verify ROOT` rereads all 16,007 required files. It does not promise an absence of unrelated files. The original master index has 15,607 entries. The distribution omits four executable entries, includes the index itself, and replaces local user paths in eight logs. [redacted.json](redacted.json) gives the digests of the public copies. The proof programs and tables are unchanged.
* `replay/transcript.py` checks 84 reports covering 730 claims in the historical trace. The assignment file is separately compared byte for byte after decompression against `tmp/a202flow.json`. The commands in `run.py` check the flow, dependency order and routes, including path identifiers where required. These checks cannot test a continuous inequality on their own.
* `replay/nine_cells.py` and `replay/six_weights.py` are additional independent implementations of specific finite checks. Their scope is described in [nine_cells.md](replay/nine_cells.md) and [six_weights.md](replay/six_weights.md).
* The negative-root correction for tree 7486, the guarded multiplier calculation and the whole-rectangle assignment for the reverse ninth row take priority over superseded records. See the individual driver guides and [registers.tex](arguments/registers.tex). A proposed trial may be accepted only after checking its entire stated domain.

A source-only copy with the small data verifies examples and the combinatorial accounting. Access to both large archives is necessary to reproduce the claimed global exclusion.
