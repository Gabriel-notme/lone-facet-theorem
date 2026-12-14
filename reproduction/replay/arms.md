# Verification of the five pairs of paths

This driver starts with the ten marked orbits at step 295. Read [Appendix D](../arguments/arms.tex) with the [common estimates](../arguments/principles.tex). This is a calculation on domains of possible realizations. No finite set of chosen facet normals is assumed representative.

## Invocation

Run in the data root prepared as described in the [package instructions](../README.md). Set the variable to the absolute directory containing `run.py`. For example, with the interpreter of the prepared environment,

~~~powershell
$arms = Join-Path $pkg 'replay\arms.py'
Set-Location -LiteralPath $root
& $py -B -X utf8 $arms --list
& $py -B -X utf8 $arms --check
& $py -B -u -X utf8 $arms --full
~~~

The programs use local Python and C code. They need the supplied inputs, the pinned native toolchain and numerical libraries. A fresh working copy is required. For a **partial** calculation add, for instance, `--group 66` or `--group 39prefix,39L2a,39L2b,39L3geometry,39L3a,39L3b` to `--full`. Give comma-separated identifiers without spaces. The group filter does not turn `--check` into a numerical proof. With no filter the full driver runs all groups. In the joint calculation use `run.py --full` so that the earlier reductions and cross-checks are also included.

## Mark identities

The program verifies the index, the 4,150 input digests in the five closing traces and the incidence of these groups. It obtains both branches from the parent arrays. A comparison is directed toward the root. Paths in the original path register are read from mark to root. Each row below is identified by a tree, a mark label, and the original path index. There is one orbit for either tip of the symmetric pair.

| Step | Group | Tree | Mark / index | Marks left |
|---|---|---:|---|---:|
| 296 | 66 | 7719 | 6 / 40 | 9 |
| 297 | 57 | 7509 | 11 / 208, 12 / 273 | 7 |
| 298 | 48 | 7077 | 11 / 239, 12 / 274 | 5 |
| 299 | 210 | 5888 | 10 / 193, 11 / 279 | 3 |
| 300 | 39 series | 6597 | 10 / 192, 11 / 267, 12 / 298 | 0 |

At every step compare the actual removed set with the indicated triples, the hash of the preceding record and the exact remaining set. Files `a27close`, `a41close`, `a52close`, `a93close` and `a113close` in default mode check records and their incidence. They are not five complete numerical checks. The schedule below supplies the additional calculations.

## Computations

* **66.** `a27close --all` traverses the older regions, both pivot choices, the adaptive region and the common-domain checks. [six_weights.py](six_weights.md) separately reconstructs the integration grids with rational polygons, ranks and quadrature weights.
* **57.** `a41close --all` covers the changes of pivot, the angular tests and the first and second integer integrations for the two charts.
* **48.** `a52close --all` includes the separate test after a change from the fourth to the third long point. The transverse angle is recomputed. The condition on the second long point is retained.
* **210.** `s42seal --replay` redoes the auxiliary domains and the two-sign calculation, followed by `a93close`. The hypothesis specifies the actual minimum on the eighth or ninth point. One must not replace it by a direction chosen freely after testing the two paths.
* **39prefix.** `a112prefix links first window` checks the angular and radius restrictions, including the fourth-point exclusion and recomputation of the angle on changing the pivot. The proof uses the comparisons and the true centroid, without imposing a mark on the subsequent perturbed body. The common switch tests are in `s45switch`, run also with groups 66, 57 and 48.
* **39L2a.** The second long point with small azimuth uses `a108seal --all`. It invokes the geometric tests and both integrations through `a107local`. In particular `a55pre` checks both the short table and the second-pivot base tables. The lower reverse interval uses `a102pass` and `a102check` for the whole box. Earlier cornerwise records may suggest trials but cannot discharge a case.
* **39L2b.** The larger azimuth uses the second long point with positive eighth component. Recheck the half-space and angular geometry, then run both versions of `z47Replay` over all seven slope regions. `s46tails` and `s46interface` check the scaled short tail and the data interfaces. The 445 plans yield 3,738 applicable pairs. Both full integrations are required.
* **39L3geometry.** This is an explicit prerequisite for **39L3a**. It verifies `h45guard`, `h45guard2`, `h49guard`, `h49outer`, `h49reverse`, `h49pos`, `h45grid` and `h46audit 3`. The latter two verify the 48 long-pivot base tables and the finite predecessor rectangles. The arithmetic validators check stored trial parameters. Repeating an optimizer is unnecessary. In particular `h49pos` calls `h45v3.verify` directly, and `h46audit` checks the full rectangles instead of requiring equality to freshly proposed coefficients. The short tables and `a59span` in **39L2a** are also needed.
* **39L3a.** The small-azimuth third-point integrations are partitioned by the long length parameter, with 81,042 accepted plans. The `h49`, `h50` and `h52` computations include the second integrations, refinements and interval checks. A first attempt with any unresolved angular corner is not credited. A replacement choice tests all corners of the affected cell again.
* **39L3b.** The third-point larger-azimuth calculation uses the angular restrictions and shared short data. `h53verify` and the subsequent guard, edge and domain programs precede the two integration schedules through `h61`. [nine_cells.py](nine_cells.md) independently checks the 5,984,160 cell indices, terminal endpoint substitutions and the reverse-row gap. It does not prove any integral. The historical `h61seal` refers to an earlier main function in `z47guard2.py`. The wrapper `a112legacy` verifies the 353 original input hashes, compares the program bodies outside the changed main function and checks the archived version in a temporary directory. The two empty records for group 5 in stages 56 and 57, `h56replay_5.json` and `h57replay_5.json`, may be created in the working copy.

The notation “larger azimuth” in these four subdomains means 0.10 through 0.14 for z. The smaller band is 0 through 0.10. Both include the join. Read the exact conditional windows in Appendix D. Each subdomain uses its own protection lines, cutoff and sign rules. Intermediate counts of angle boxes, signs, quadrature nodes, trial plans and terminals are not counts of additional excluded orbits.

A failure to match a digest or to establish a sign is an error requiring investigation. It must never be interpreted as exclusion. In a partial run, a final zero in an incidence record is still conditional on every other group succeeding.
