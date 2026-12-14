# The Lone Facet Theorem

**The minimum number of facets of a strictly monostable homogeneous convex polyhedron**  
Kexin Jiang · [Preprint, 23 pages](Lone_Facet_Theorem.pdf) · [LaTeX source](article/main.tex) · [Verification guide](reproduction/README.md)

For a solid of uniform density, drop the perpendicular from the volume centroid to the plane of each maximal facet. We require exactly one foot in the relative interior of its facet and every other foot outside its closed facet. The paper gives a computer-assisted argument that the attainable facet counts are exactly the integers **14 and above**. The upper bound uses Reshetov's construction. The new part is the obstruction at thirteen facets.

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

Obtain **both** `proof-data.zip` and `proof-extra.zip` from the accompanying data record or the author. These files are external to this repository. Put them beside this README, keeping both names unchanged. Follow the [extraction, integrity and replay instructions](reproduction/README.md). The reference environment for the long computation is 64-bit Windows with CPython 3.12. The verification guide specifies all four drivers, their dependencies and the two archive digests. The modes `--check` and `--full` have different scopes. Only the latter schedules all the numerical calculations.

The manuscript is a preprint. The verification notes and calculations form part of the proof. This is not a formalization in a proof assistant.

## Build and cite

From `article`, compile `main.tex` with XeLaTeX until references stabilize, or run `tectonic main.tex`. The three vector figures are included in [article/figures](article/figures). [Their generator](reproduction/figures.py) is optional. The six verification notes can be read as PDFs or compiled separately as described [here](reproduction/arguments/README.md).

See [CITATION.cff](CITATION.cff) for citation data and [the disclosure](article/disclosure.tex) for the use of AI in the work. Please report possible errors with the statement or calculation identifier, the exact command if applicable, and the relevant output.

Contact: [kxj264@student.bham.ac.uk](mailto:kxj264@student.bham.ac.uk).
