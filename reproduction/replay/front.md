# Front reduction from all rooted trees of order 13 to table 59

## Replaying this part

Use the data root restored by the package setup as the working directory. The script itself may stay in the external package. In PowerShell, set the first variable to the script's location. The following relative example assumes that the reproduction directory is beside the restored data directory.

~~~powershell
$front = '..\reproduction\replay\front.py'
py -3.12 -B $front --list
py -3.12 -B $front --check
py -3.12 -B $front --full
~~~

Use 64-bit Python 3.12 with assertions enabled. The arithmetic replay targets Windows with the NumPy, SciPy and Numba environment and the Zig distribution from setup. The compiler is addressed as `tmp/height5_compiler/ziglang/zig.exe` relative to the data root. No stored proof executable or previous success transcript is used. The setup must restore `tmp/a228bind.json` and the directories `tmp`, `continuation` and `output/pdf`. The empty object in `front_inputs.json` means that the data already appear in that register.

The launcher creates fresh working directories for archives. It can use an existing, writable directory supplied with `--scratch` instead of the operating system's temporary directory. Avoid deeply nested paths. Some basenames are 245 characters long. Enable Windows long paths or choose a sufficiently short temporary directory. Use a local volume with room for the C compiler cache and at least one expanded archive. Each job runs with one worker where a pool is used, and one thread for numerical libraries. Compiler processes can have their own internal threads. Enter the following commands separately to see the underlying command list, do a small independent arithmetic run, or split the calculation.

~~~powershell
py -3.12 -B $front --list --commands --archive 531 325 568
py -3.12 -B $front --full --archive 497 528 535 635
py -3.12 -B $front --full --group native
py -3.12 -B $front --full --group axial graphs
py -3.12 -B $front --full --group terminal
~~~

Each `--full` job starts with the structural check. The complete run may take many hours on one machine. The long terminal, dual, meridian and stem jobs are especially expensive. Run the groups separately to keep a record of completed pieces. An interruption within a group can be handled by repeating that group. The script has no cache of accepted mathematical results. A nonzero exit code, assertion failure, interrupted child or missing expected result leaves that part incomplete. Use the unfiltered `--full` invocation for a single end-to-end run of this reduction. A filtered invocation ends with `FRONT REQUESTED PART PASS` and covers only the part selected.

## What is recomputed

A numerical identifier such as #325 is a zero-based index in the ordered keys of `tmp/a115index.json`. The original argument vectors come from `tmp/a206front.json`. They describe 135 archive roles and 654 original command entries. Their original order of discovery has no mathematical significance. The complete replay replaces 56 historical graph partition commands and the defective #531 command. It runs the remaining 597 entries, with the build and worker changes below, and the additional project programs. `--list --commands` shows archive arguments before Python and compiler path substitution. Names prefixed by @ denote scripts in `tmp` with the extension omitted.

The structural run verifies input identities, the archive entry points and the archived ledger sources. It enumerates the rooted and pointed types in `a186census.py` and reconstructs the first 66 credits in `s53flow.py`. It also checks the three signed grid inventories, the graph addresses and the reproducibility of the repaired #531 sources. Counts read from terminal manifests during this run describe the requested work. Fresh terminal inequalities require the arithmetic runs. The downstream counts printed by the census are comparisons of interfaces only.

| Group | Scope of the arithmetic or combinatorial replay |
|---|---|
| incidence | Initial geometric dispatch, crown substitutions, all ordinary ledger edges and intersections, interval-slot multiplicities, physical label assignments and the last four whole-tree classifications |
| bounds | Height and near-root estimates, the two four-step separation constants, nonancestor determinants, side branches and the one-ended path bound |
| native | Independent C table and angle probes and two signed mode-100 requests from #568 |
| terminal | All profiles of #568, including the nested singleton packet and the short-height prerequisites |
| profiles | The 23 remaining initial archives and #508. The programs reconstruct #497 from its local inputs and compare every resulting row |
| dual | Additional arithmetic for positive-definite multipliers, sectors and moments in the profile packets, including #508 |
| transfer | Four-edge separation, actual choices of the new parent, apex and split-pair arithmetic and moment inequalities |
| initial | Initial branch and end-position reductions through table 12, including the separate sixth-companion slab in #438 |
| prefix | Both six-template checkers and historical prefix and ledger commands |
| meridians | Ordinary slot templates and their intersections, together with #48, #82 and the ordinary fork proof #83 |
| sections | Additional scalar recomputations for ordinary sector scores, chords, path, moving-axis and moving-section tests |
| graphs | Six ledger applications and the complete replacement replay across all 52 physical graphs |
| axial | Corrected #531, its independent axial and rank proofs, and its remaining nonaxial cells |
| stems | Height-five to height-nine cases and their auxiliary checks through table 58 |
| leafless | Table assembly in #534, #546 and #545, followed by every sixth-stem panel of #684 and the table 59 census |

Python children use the same interpreter as the driver, UTF-8, enabled assertions and disabled bytecode writes. Calls use argument vectors directly. A temporary copy of each archive is used even when the source procedure writes reconstructed output. For each of the sixteen ledger commands that emit separate JSON files with a full table, the launcher compares the parsed result with the corresponding frozen table. The other transitions are checked by their own programs and independently by membership, with the parent arrays and orbits retained. For #198 the code is read from the member in #534. The standalone archive of the same basename has a different digest.

For the explicit C commands the executable path is replaced by the path to the fresh build. The compiler receives C11, optimization, enabled assertions and signed overflow trapping. For #684, the temporary script `clean_sixth_tiles.py` is directed to the configured compiler. For #568, both extracted copies of `replay.py` receive the extra undefined-behaviour and bounds checks of `a122checked.py` with trapping enabled. The three C sources of the two-head packet and the singleton C source are unchanged. The scratch edits in #185, #186, #188, #189 and #191 to #193 change fixed process pools from four to one. #203 and #204 receive a one-worker argument. The fully specified proofs and compiler changes can be inspected in `front.py`. Supplemental scripts whose normal scratch directory would be beside the sources are redirected to the selected temporary location.

## Mathematical interpretation and dependency order

Fix a genuine minimizing polar point \(f\) for the scalar product with the unit root \(e\). A child \(q\) can point to any parent \(p\) satisfying \(p\cdot q>\|q\|^2\). The norm increases strictly. Thus replacing an edge changes the rooted tree and its numbering but leaves the actual body, the root and \(f\) unchanged. A replacement outside the old subtree gives an ordinary comparison tree. A parent chosen by maximizing one scalar product confers maximality only on that chosen edge. Only previously proved ordinary impossibilities are used to forbid a new ordinary comparison here.

A root with a multiset of rooted subtrees gives the unpointed enumeration. A path of rooted trees, carrying the distinguished point at its end, gives the pointed enumeration. For order thirteen, the rooted labelled mass with a fixed root is \(13^{11}\). A marked path of length at most three gives reverse support at most \(1/4\), contrary to \(H\ge1/3\). The remaining 43,342 mark orbits represent 57,714 positions. Each orbit is checked as a set of original vertex labels. A credit to an orbit in `a202flow.json` denotes its first deletion in the bookkeeping.

### Initial templates

The full geometric inputs for #497 include height at most four, the two long branches of #568, common-stem cases, early leaves, terminal crowns, side arms and marked profiles. In the Gram programs each supplied nonnegative combination of linear inequalities is checked by positive definiteness after adding the stated trace and root allowances. The trace bound follows from the unit normalization. The supplementary `a170dual.py` uses integer elimination from the opposite end of the matrix. Adjacent fan rays must have positive determinant, with a full single turn. For each subinterval where a common maximizer is required, the same linear form attains both endpoint bounds. A fixed pair of actual vertices supplies a genuine segment between its endpoints. The signed quadratic moment on a triangle follows by barycentric integration, with clipping at the zero line. These are central sections through the three-dimensional volume centroid. They carry no separate assumption on an area centroid.

The seven-edge direct-leaf family and the four-edge profiles precede the eight-edge direct-leaf family #508. Its check includes the auxiliary cases inside its nested packets. The test of all-terminal reattachments in `s53flow.py` examines 8,106 placements, including some credited later in the ledger. For #623, choose the intermediate vertex from the applicable siblings separately on each of the two links, and retain only the consequent comparisons. The crown check enumerates 484 deep paths on 239 trees. The geometric estimates use one physical label per actual pole in rank tests. A comparison repeated as a weak equality for padding supplies no extra physical label.

In #568 the supported profiles are \((2,1,2,2),(1,2,2,2),(1,1,3,3)\). The last profile is inside `prerequisites/singleton-profile.zip`. Each profile starts from 404 signed rectangles. The manifest check enumerates the quadrant grid with lower corners \((a,b)\), starting at \((1024,0)\), strides 64 and 128, satisfying \((10a)^2+(10b)^2\le(21\cdot1024)^2\), and both signs. Two special refinements are checked at unit-cell multiplicity. The native drivers rebuild the geometry, including the exceptional orbit modes, and compare the respective counts 37,654,654, 23,764,282 and 21,516,586. A signed request may have the same orbit command as its reflected partner. The recorded 82,935,522 visits count the requests with their multiplicities.

After the initial families the counts are 2,533 trees, 10,882 orbits and 12,545 positions. For a genuine four-step mark, the two separation inequalities of `a163four.py` and `a164direct.py` give a gain above the old third-to-second link exceeding \(1/100\) and above every admissible two-step ball exceeding \(1/1000\), with unit root. Select an actual maximizing replacement for the third point. Eight orbits have no possible new parent. All 235 candidate choices of the next 98 orbits are tested. There remain 10,776 orbits on 12,401 positions.

### Marked tables up to the graph tests

The input ledger for #528 is compared label by label. The sixty source tables are ordered by `h64sources.json`. There are forty-eight credited transitions because several tables describe branches or intersections. In particular, table 9 branches at table 7. Table 12 agrees with the intersection of 8 and 9 after removing \((12485,12)\). The later joins are \(14=13\cap10,\ 18=17\cap15,\ 20=19\cap16,\ 26=23\cap25\). Tables 36 and 41 are redundant. Table 55 implies the intermediate graph ledgers 49 and 51 to 54. These identities concern sets of labelled marked trees.

The six short-prefix tests in `a188prefix.py` and `s49prefix.py` cover the actual deletions of tables 11, 10, 15, 16 and 22. The extra historical scalar programs are retained as comparisons. The ordinary templates can be matched by injections of side positions into distinct slots. A slot beginning earlier and ending later covers the shorter interval by adding weak zero-turn steps. `a119slots.py` uses earliest eligible end and `s53flow.py` independently propagates the possible used-slot sets. The two counts for tree 12198 at table 25 require #83, which applies to an ordinary tree.

The separate directional checks use the same input enclosure and the required whole angular cells. The supplementary routines address 190 ordinary templates, four requests each from #48 and #82, and 52 actual-parent templates. The scalar audit checks 723 path terminals, 393 moving-pole axis terminals and 13 moving-section terminals. The chord checks include 70 ordinary chords and 651 translated chords on ordinary slot templates. The graph script performs its own checks of the 446 graph translations.

### The physical graphs and #531

For #320 to #325 the ledger builders are retained. The historical geometry invocations are replaced together by `z53direct.py`. Selecting any archive in this range runs that common geometry once. All graphs use table 50 as the ordinary input. There are 2,098 possible replacement edges, including 539 whose altered mark falls within the same group. These remain allowed. The unified geometry reads the actual pre-strengthening rows. It bypasses the old maximum-support and branch-rank routines. It checks 944 and 1,814 immediate replacements, followed by 232 plain, 80 sector and 96 translated-chord replacements. All other surviving requests are checked in the same fresh traversal. Both replacement maps must be exhausted with 15,718 addresses accounted for. Auxiliary witness files supply candidate choices only.

For #531 the superseded command in the register is never executed. The former axial test used a spherical cap to bound the projection of a parent onto \(-r\). For a unit cap axis \(g\) and unit root \(r\) it used \(c=r\cdot g\) where the required directional cosine is \(-c\). This can underestimate the projection when \(c<0\). The replacement controls each positive part, includes the two auxiliary caps \(1/4,1/8\), and tests the largest three entries. `s50axis.py` reconstructs the 88,597 affected boxes and regenerates the sparse refinement records. `s50check.py` checks 91,261 refined leaves. The independent `a200peak.py` evaluates endpoints and the interior peak of the angular product on the unsplit boxes, verifying an upper bound strictly below \(987365/10^6\). The independent `a201rank.py` propagates rational support directions and verifies all 131,080 rank entries. Finally `s50fix.py --run` verifies the patched sources against their archived originals, checks the original prefix partition and replays the remaining section, joint and spatial tests with the repaired axial branch. The tree is 7486 and its two root-pointed marks are 5 and 12.

### Last four ordinary tables

| Table | Rooted types | Mark orbits | Positions |
|---:|---:|---:|---:|
| 55 | 1,161 | 4,146 | 4,645 |
| 56 | 959 | 3,604 | 3,988 |
| 57 | 563 | 2,318 | 2,476 |
| 58 | 451 | 1,948 | 2,078 |
| 59 | 438 | 1,854 | 1,974 |

`s50map.py` independently assigns whole-tree conditions to the survivors of table 55 before inspecting the removal lists. Establish #690, corrected #531, #124, #195 and #185 first. Then use #202. Next come #203 and tree 6472 of #204, followed by tree 7021 of #204. Then come #207 and #201. End with #684. All 356 reattachments in this last argument decrease the assigned proof level, counting trees outside table 55 as already settled. An essential reattachment of 7021 reaches 6472. The final thirteen trees tested by #684 require 91 reattachments to earlier exclusions and all of its listed sixth-stem panels.

Table 59 is the handoff to the next ordinary reduction. This component stops at its 438 types. The remaining ordinary, maximizing-parent and double-chain reductions are separate parts of the reproduction package.
