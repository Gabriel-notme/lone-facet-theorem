# The Lone Facet Theorem: The minimum number of facets of a strictly monostable homogeneous convex polyhedron

**We prove that a solid convex polyhedron of uniform density needs at least 14 faces to rest stably on exactly one face and tip over on every other face.**

A. Reshetov constructed such a solid with 14 faces. Our computer-assisted proof rules out every possible shape with 13 faces. **This proves that 14 is the exact minimum.**

Why does ruling out 13 also rule out every smaller number? Cutting off a sufficiently small corner in the right direction adds exactly one face and preserves the unique stable face. Any example with fewer than 13 faces could therefore be turned into one with 13. Starting from Reshetov’s example, the same construction gives **every face count from 14 onward**.

Kexin Jiang（蒋可欣） · [中文介绍](https://gabriel-notme.github.io/lone-facet-theorem/zh.html) · [Paper and abstract](https://gabriel-notme.github.io/lone-facet-theorem/) · [Preprint, 23 pages](Lone_Facet_Theorem.pdf) · [DOI 10.5281/zenodo.25196536](https://doi.org/10.5281/zenodo.25196536) · [LaTeX source](article/main.tex) · [Verification guide](reproduction/README.md)

## Proof data

**[Verification data on GitHub](https://github.com/Gabriel-notme/lone-facet-theorem/releases/tag/proof-data-v1)** · [Zenodo archive](https://zenodo.org/records/25196536)

Cloning this repository gives you the paper and verification programs. To fetch **both** data archives from GitHub, run the following command at the repository root with Python 3.12.

~~~powershell
py -3.12 -B -S -X utf8 .\reproduction\fetch_data.py
~~~

The [download script](reproduction/fetch_data.py) retrieves the supplement, joins the 14 parts of the main archive and [checks SHA-256](reproduction/data.json) for each part and both complete ZIPs. Run the same command again to resume after an interruption.

For manual download, the links below give the same two archives as whole ZIP files from Zenodo. Save both beside this README.

| Direct download from Zenodo | Contents | Files | Size |
|---|---|---:|---:|
| [proof-data.zip](https://zenodo.org/api/records/25196536/files/proof-data.zip/content) | Main evidence archive | 15,604 | 7.35 GB |
| [proof-extra.zip](https://zenodo.org/api/records/25196536/files/proof-extra.zip/content) | Additional inputs and log | 403 | 400 MB |

The [verification guide](reproduction/README.md#external-inputs) gives SHA-256 digests, extraction instructions and commands for all four computational drivers.

## What counts as stable?

We count only maximal flat faces, called *facets*. Project the solid’s volume centroid perpendicularly onto the plane of each facet. Exactly one projection must lie in the relative interior of its facet. Every other projection must lie strictly outside the corresponding closed facet. This excludes projections on the boundary of a facet.

## How to read the proof

1. Read Sections 2–3 for the polar comparison tree and the four-edge argument. The centroid always belongs to the original solid. The polar supplies the comparisons.
2. Read Sections 4–6 for the volume and section estimates. The key geometric issue is how much imbalance in a central section can be compensated by the two sides together.
3. Sections 7–9 give the finite reduction and the last five pairs of paths. Read these with the [verification notes](reproduction/arguments/README.md), including the detailed hypotheses of each test. The disappearance of the last mark from a register is meaningful only after the associated geometric tests have been justified.
4. Section 10 deduces the complete set of facet counts. Section 11 checks all fourteen planes using the true volume centroid. The [exact data](reproduction/upper.json) include the individual feet and comparison residuals.

## A first check

From the repository root, with CPython 3.12 and its standard library, run

~~~powershell
py -3.12 -B -S -X utf8 .\reproduction\run.py --small
~~~

For a separate check of the printed tables, run `py -3.12 -B -S -X utf8 .\reproduction\audit_tables.py .\article`. It reconstructs the example directly from the typeset input and enumerates the trees by a second method.

The first command reconstructs the example and checks the small rational inequalities, the rooted trees and the assignment of all 43,342 eligible mark orbits. It does not recompute the numerical exclusions.

## Full verification

With [both archives](#proof-data) in place, follow the [setup instructions](reproduction/README.md#reference-environment) for 64-bit Windows and CPython 3.12. The [replay commands](reproduction/README.md#recompute) serve different purposes.

- `--check` verifies file integrity, coverage, recorded evidence and selected calculations.
- `--full` repeats these checks and runs all four numerical schedules. Allow several days.

The manuscript is a preprint. The verification notes and calculations form part of the proof. This is not a formalization in a proof assistant.

## Build and cite

From `article`, compile `main.tex` with XeLaTeX until references stabilize, or run `tectonic main.tex`. The three vector figures are included in [article/figures](article/figures). [Their generator](reproduction/figures.py) is optional. The six verification notes can be read as PDFs or compiled separately as described [here](reproduction/arguments/README.md).

See [CITATION.cff](CITATION.cff) for citation data and [the disclosure](article/disclosure.tex) for the use of AI in the work. Please report possible errors with the statement or calculation identifier, the exact command if applicable, and the relevant output.

Contact: [kxj264@student.bham.ac.uk](mailto:kxj264@student.bham.ac.uk).
