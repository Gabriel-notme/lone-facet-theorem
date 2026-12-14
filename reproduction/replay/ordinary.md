# Ordinary comparison trees and the reduction to 907 marked cases

The corresponding mathematical argument is in the appendix headed *Ordinary comparisons and the passage to 907 marked trees*. This is the middle of the proof. It starts from the list of 438 ordinary trees with 1854 true-mark orbits, proves the transition to 281 ordinary trees with 1318 orbits, then uses maximizing parents and reduces to 907 marked keys. It also verifies the 888 additional comparison events required by that last family. The other parts of the reproduction establish the initial list, the geometric input lemmas and the subsequent exclusions.

## How to run

Restore the base evidence and supplemental inputs into one writable evidence root using the package instructions. Use a short local path with sufficient free space. The root must contain `tmp`, `continuation` and `output/pdf`. The launcher, supplementary manifest and `marked.py` stay together in the package's `replay` directory. The evidence root is the working directory for every command below. The following PowerShell examples assume the package is next to that root in a directory called `package`.

```powershell
$ordinary = (Resolve-Path ..\package\replay\ordinary.py).Path
py -3.12 -B -X utf8 $ordinary --list
py -3.12 -B -X utf8 $ordinary --check
py -3.12 -B -X utf8 $ordinary --full
```

Use CPython 3.12 on 64-bit Windows with assertions on. The driver requires `-B` and the Python interpreters for its internal arithmetic jobs run with `-I -S`. Those jobs use the standard library. The two shared calls have the additional requirements of `marked.py`. Install the supplied toolchain layout with Zig at `tmp/height5_compiler/ziglang/zig.exe` and its normal library directory present before the full run. The native source target uses the bundled Clang C front end, with the reference environment reporting Clang 22.1.8. Large native groups are CPU intensive and can run for hours. The driver schedules jobs serially. Keep each complete run in its own scratch-capable installation and allow the compiler its normal cache space.

The completion status of the process is significant. A successful run prints a final line beginning with `PASS` and the selected job counts. A failed assertion, changed input, compiler failure, trap or missing key stops the calculation with a nonzero process exit status. Check `$LASTEXITCODE` when directing output to a file. The per-job lines report time and progress separately. Do not use a partial log as a successful receipt.

## Scope of each mode

* `--list` reads the binding and enumerates job IDs, groups and underlying programs. It does no geometric work.
* `--check` runs the twelve marked structural and small arithmetic jobs. It checks coloured tree identities, the order of replacements, seed coverage data, the common multiplier substitution, both four-edge supporting inequalities, signed axial and profile data, and the interfaces at 1318 and 907. It omits the large numerical cells. A successful check establishes only this subset.
* `--full` reconstructs the domains and arithmetic and reruns the two indicated shared computations. It can be split by `--group` or `--job`. These options take comma-separated names from `--list`. A job can be launched independently for diagnosis. Its mathematical assumptions still have to be proved in the indicated order.

```powershell
py -3.12 -B -X utf8 $ordinary --full --group ordinary
py -3.12 -B -X utf8 $ordinary --full --group shared
py -3.12 -B -X utf8 $ordinary --full --group prefix,mixed
py -3.12 -B -X utf8 $ordinary --full --job stem-320,stem-510,stem-333
py -3.12 -B -X utf8 $ordinary --full --job seven-4-11,batch-09
```

The first three commands together cover all four groups. The last two illustrate selected work. The overall package may use `--full --skip-shared` if `marked.py --full` is also run. In a split run the omitted jobs are exactly `marked.py --full --group short5,6530`. They supply the short five-site arm and the ordinary 6530/10 case. The 907 list is admissible as index data in the two shared jobs. Their deductions do not depend on excluding that list.

## Numerical work and order of evidence

### ordinary

The root of every comparison tree is the normalized pole of the stable facet. A true mark is an actual pole minimizing projection on the root. Replacing an arrow by a strict comparison preserves the shape of the physical body, the pole set and mark. In this part the chosen arrows need only be strict. The jobs `order`, `incidence` and `extra` compare complete labelled positions, rooted isomorphisms and all required failed shortcuts. The reductions remove 536 orbits. They include all four formerly admitted positions on tree 10109.

* `axis`, `energy`, `qp` and `extra` check constants, quadratic completions, distance labels and angular table entries. `extra` includes the deep support table.
* `stem-320` and `stem-510` replay the two four-edge path masks. `six` restores the possible root leaves on panel `1010110110` of the six-edge stem and tests the ordinary and marked profiles in their dependency order. The rest of that stem proof is in the initial census. `stem-333` treats the actual depth-five terminal mark.
* `seed-index` and `seeds` recover the common prefixes and check all primary cells in both resolutions. The 90126 and 1722 outer cells contain 568201 and 14892 final geometric tests. A nested test must cover both halves. The original histograms are checked for agreement after the fresh computation.
* The three `wide` jobs perform 86670 tests. `joint-51` and `joint-10` reconstruct and test shared labels and the separate residual boxes. Together they cover 430111 terminals. In particular the final four outstanding boxes for the group of eight are tested on all eight physical trees.
* `reopen` and `branches` reconstruct the five-dimensional parameter boxes. All seven input models for marks 10, 11, 12 of tree 10109 are rebuilt in scratch directories, including the 19621 common and 16361 specific starting terminals. The driver tests 285109 distinct input keys, including the original common portions. The build designated G0 is an additional fallback on the identical remaining common rows if any arise. There is no blanket exemption for a previous successful run.

### shared and prefix

Use ordinary reattachment only with proven ordinary exclusions. For a four-edge shortened path, the original first or second maximizing arrow must be identified to invoke the corresponding supporting inequality. `a195first` and `z51second` supply the two arithmetic checks. The additional four-step jobs include earlier cross-checks. `d4` checks all 5208 single shortcuts of the longer original paths. `axis-signed` verifies constants for the signed root-direction triple. `angles` recomputes the axial moment exclusions starting at one third, through 0.33822 for a five-edge path.

The `roles` jobs prove the five distance alternatives for a shortened path. The `alternative` jobs recompute their exact dual sums by full integer matrices and their integrals by affine envelopes. These two implementations share the necessary geometric model and proposed duals. `tables-3785` checks the physical restrictions and the three `tree-3785` jobs reopen all 37664 nontransferable boxes. Only the common portion of the 10109 computation transfers. The three new calculations test 25574, 49539 and 100930 distinct keys for the indicated physical profile.

The `seven` jobs prove the common third-ancestor case, imposing three special comparisons separately before using any of their negations. The `eleven` jobs treat the 28 path-shortening events. The order job checks the two exceptional ordered-path Gram separations. `mapping`, `cuts-260` and `link-907` check the hypotheses of the 22 and 238 later exclusions. The seven `family` jobs and 53 `batch` jobs compute the actual inequalities over those domains. The latter use the exact replay arguments in the bound 238-key index. Every such job checks its output against the corresponding record. Batches 30 and 33 overlap in one key. Their common key is debited once. The final arithmetic on marked orbits is

```text
1318 - 16 - 135 - 22 - 238 = 907.
```

### mixed

The 907 marked keys have 88464 extra comparison tests in their data. Some 39896 form cycles and 47680 fall outside the ordinary catalogue after a change of parent. The balance consists of 888 events, with possible repetition of an underlying case. `dependencies` checks applicability by the ordered path with the indicated parent changes. `mixed-duals` includes the 344 strict duals for 32 direct Gram events and the 667 strict duals for seven ten-edge systems. The other applications use the previously proved groups. `cross-57` identifies the relabelled ordinary 10460/5 case. No event count is added to the number of deleted marked orbits. This part of the calculation does not assume a theorem forbidding every ordinary four-edge chain.

## Identity checks and native arithmetic

The primary manifest is `tmp/a228bind.json`. The additional paths in `ordinary_inputs.json` are relative to the same evidence root, have SHA-256 values, and are disjoint from the primary table. Restore them before running. Some of these data files are assembled by name at run time. The supplementary list includes the files observed in those readings. Each ordinary child verifies its project inputs as it reads them. This facility checks identity and helps diagnose staging errors. The child does not enforce an operating-system security boundary. The compiler and the standard runtime are environmental inputs.

All C programs used for decisions are compiled from checked sources. Three old executable hashes in receipts for tree 10109 are compared only as provenance against the primary manifest. The driver does not read those programs. There is no need to install them. Only the supplied compiler location and executables just built under the current scratch directory are admitted as subprocesses in the ordinary children. The original evidence files are read-only. Temporary files are written below `tmp`, in the subdirectory `pdfs/m14` when present.

The job `source-map` checks the nineteen paths to `middle_three_caps.c`, eleven distinct source hashes and a common normalized multiplier routine. Before compilation each such scratch file receives exactly one guarded-division change. The old scale proposal was `fmin(1.,256./fmax(x,y))`. The computation sets `peak=fmax(x,y)` and uses `peak>256.?256./peak:1.`. The builds disable fast math, trap division by zero and retain the arithmetic checks in the original verification programs. The floating proposal only suggests nonnegative rational multipliers for a spherical-cap inequality. Its proof uses a directed integer norm bound and a downward-rounded subtraction term. The new computation makes no assumption about the effect of a floating zero denominator.

Most stored partitions and multipliers are replayed using the original rational or integer terminal formulas in freshly built or imported code. The ordering, several domain decoders, and the additional role integrals and dual sums are checked separately. This is a reproducibility claim for the specified arithmetic, with the mathematical argument and the program semantics both open to examination.
