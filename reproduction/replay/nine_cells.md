# Cell coverage for the third long-arm point

Run from the extracted proof root, the directory containing `tmp`. Replace
`<package>` by the directory containing the external replay programs.

```powershell
py -3.12 -B -S "<package>/replay/nine_cells.py" --check
py -3.12 -B -S "<package>/replay/nine_cells.py" --inputs
```

Both commands perform the audit. The second prints only a JSON map of every
input path to its SHA-256 digest. They use the Python standard library, read
only data files and require assertions. They do not import the calculation
modules, compile code or create files.

## Scope

This checks the subdivision used by `arms.py` group `39L3b` for the 3+9
chain, with the third long-arm and second short-arm points selected and
\(0.10\le z\le0.14\). It assumes the geometric inequalities of the paper,
including the prefix restrictions and the conditional angular window.
To reproduce the underlying bounds and integrals, run
`arms.py --full --group 39prefix,39L3b` as described in the main instructions.

Of 288 angular rectangles, 14 have both \(b_L\ge0.70\) and \(b_S\ge1.50\).
Here \(u_L>0.55\) forces \(u_S<0.82\), whereas \(b_S\ge1.50\) gives
\(u_S>0.82\). For each of the other 274 rectangles the checker makes one
bit per combination of

* 13 intervals of the long-arm length parameter,
* 38 forward slope intervals for point eight, with the two end extensions,
  and two reverse ranges split at 3,
* 35 forward slope intervals for point nine from 2 to 18, three other
  forward ranges and four reverse ranges.

The checker reads the actual trial parameters and marks each successful
rectangle on this grid. All 5,984,160 cells occur exactly once. This counts
interval indices. Neighbouring closed intervals may share endpoints.
The 26,347 plans include early successes before the angular restriction.
The bit count does not enumerate short lengths, continuous angles,
sign assignments or individual quadrature tests.

The audit matches 455 successful groups of primary trials to 591 recorded
second-pass results, allowing the specified refinements. It compares trial
parameters, counts, residual lists and reported signs. The second-pass
summaries omit individual rectangle identities within a retry. Checking
those identities and recomputing the signs requires the arithmetic replay.
The audit also checks the cutoff rules, 5,472 substitutions at the first
and last eighth-point knots, and a common margin of 1,015,590 millionths
above the short-side reference bound on the reverse ninth-point range
\([1,3]\).

## Bound inputs

All 191 paths are under `tmp`. The checker pins `a228bind.json` and
authenticates the other 190 JSON files against it. There are 18 tables
each with prefixes `h53_`, `h53c_`, `h54e_` and `h54bound_`, and 16
with prefix `z47a_`, all on the 100–140 angular band. The remaining 102
files are 51 pairs of primary and replay records for stages 54 through 61.
The two empty group-5 records after stage 55 are unnecessary.
