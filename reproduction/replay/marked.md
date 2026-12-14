# Replaying the reduction from 907 marked paths to ten

A **key** is a triple of integers. They identify the rooted tree, a representative of the marked orbit and the index of the labelled maximizing path in the parent table. A **receipt** is a JSON record that lists keys together with data or references for a local exclusion. A **job** runs one verifier with specified arguments. Several jobs can prove one receipt. Conversely one numerical argument can support several receipts. Counting keys requires taking set differences.

The mathematical appendix *Marked paths* explains which implications these computations certify. Read the general support, centroid, moment and tree lemmas in the paper first. This stage takes the 907 keys as its input. Their derivation and the final proofs for the ten remaining keys are separate stages. The files here do not establish the minimum on their own.

## Running the driver

Use the package setup to reconstruct the tree of inputs. In a Windows PowerShell session, set `$marked` to the absolute path of `replay\marked.py` in this distribution, then change directory to the reconstructed root. This directory contains `tmp\a228bind.json`, `tmp\cohort281_333` and `continuation`. Use a short local path on disk. Keep each data file and Python source byte for byte, including its line breaks. For a complete replay install the package's numerical dependencies and the specified 64-bit Windows Zig 0.17.1 toolchain under `tmp\height5_compiler\ziglang`. Keep Python outside the reconstructed root. Use 64-bit CPython 3.12. Enable assertions and suppress bytecode output.

```powershell
py -3.12 -B $marked --list
py -3.12 -B $marked --check
py -3.12 -B $marked --full --group orbit,orbit-check,79-01,06-03
py -3.12 -B $marked --full
```

The third line is a small example. The last line starts the entire numerical replay. Run it on a machine where a long sequential computation can finish. No per-job timeouts are imposed. The verifier uses no online service. The dispatcher's own code uses the Python standard library. Jobs marked `site` permit installed packages, including NumPy, SciPy and Numba. The `std` jobs start with `-S`. Jobs marked `+zig` need the compiler. A missing input, mismatched digest, failed mathematical assertion, unexpected child or mismatched answer stops the run.

* `--list` prints the selected top-level jobs in execution order, with their entry files and arguments.
* `--check` tests the entire set partition, the first 53 shape assignments and their exceptional fifth-position cases from the underlying parent arrays, the registrations of the 233 middle jobs and their local receipts, the transfer tests below and the source bytes of the selected entry points. This mode does **no** expensive geometric replay. A successful structural test alone gives no exclusion theorem.
* `--full` performs those checks, then recomputes the selected arguments. With no group filter this dispatches 297 jobs. The run creates a new `tmp\pdfs\m14\marked-run-*` directory containing one transcript per job and a `passed.jsonl` file. Each completed row records the script, arguments and digests of the script and the new transcript. Only a successful invocation produces `summary.json`. Its `complete` flag is true exactly when all jobs were selected. A failed run may leave diagnostic transcripts.

### Selecting a part

Repeat `--group`, or give comma-separated names. The selection is a union in schedule order. Use an exact job name from `--list` for a single run, for instance `--full --group 141.5`. Group selection does not recursively run prerequisites. This permits examination of any calculation against its fixed inputs. To draw the full conclusion from several runs, use the same reconstruction and driver, require success for every run, and check that the union of their `jobs` arrays equals the entire `--list`. Partial results are never used to skip a computation automatically.

| Group | Content |
|---|---|
| `short5` | Ordinary placements of the short-fifth test, the archived fast panels and seven instrumented replays, also used for receipt 147 |
| `6530` | The two ordinary eight-step programs `14-01` and `15-03` |
| `interface` | Support constants, forbidden-edge orders, role maps, angle enclosures and auxiliary exact checks |
| `early` | Receipts 1–53, via `six-first`, `six-last` and `seven-nine` |
| `middle` | All 233 commands supporting receipts 54–137, including `6530` |
| `mid-00` through `mid-36` | Individual original batches, after identical calls have been coalesced |
| `mid-77` through `mid-82` | Additional numerical invocations needed behind aggregate records |
| `chains` | Terminal single-path partitions and anchors, and the older 5888 tests |
| `tail-138` through `tail-145` | Individual last batches prior to the two 7509 cases |
| `long5` | The separate pure Python 7509 test used for receipt 146 |
| `tail` | `chains`, `tail-138` through `tail-145` and `long5` |
| `ledger` | Reconstructs the historical ordered receipt ledger |
| `all` | Every job, including `short5` |

The following split covers the same schedule as a single full run, with the two ordinary jobs in `6530` repeated by `middle` if the first line has already run.

```powershell
py -3.12 -B $marked --full --group short5,6530
py -3.12 -B $marked --full --group interface,early
py -3.12 -B $marked --full --group middle
py -3.12 -B $marked --full --group tail,ledger
```

The ordinary uses of `short5` and `6530` require only the relevant ordinary census and geometric lemmas. The scripts also read the stored marked table to identify labels. No other marked exclusion is needed as a geometric premise for these two tests. This distinction is essential when using them to justify a forbidden comparison.

## What is checked

The immutable parent and final filenames are `parent` and `ledger` in `tmp/a185mid.json`. Read receipt numbers from the final `full_receipts` array starting at one. The driver pairs the labels in `tmp/z48plan.json` with filenames, SHA-256 digests and explicit excluded sets in `tmp/z48scope.json`. It checks the actual `excluded` arrays of all 147 records against the current set of surviving keys, with distinctness and integer type checks. The first 53 receipts remove 148 keys, the following 84 remove 730, and the final ten remove 19. None overlaps a preceding removal. The ten exceptions are

```text
5888 10 193      5888 11 279
6597 10 192      6597 11 267      6597 12 298
7077 11 239      7077 12 274
7509 11 208      7509 12 273
7719  6  40
```

These are labelled cases. Several refer to a single tree. Additional geometric tests of an already covered case give no extra subtraction.

### First and middle batches

* `six-first` joins the five disjoint early lists of sizes 67, 6, 10, 2 and 18, and recomputes crossings 2–4. Four ordered cases use their own continuation. `six-last` repeats 36 late subdivisions on the other 99 keys. `seven-nine` also runs both inputs for the fifth-step test and the 66 exchanges needed in the exceptional ninth-step cases. The replacement in `z48cones.py` checks integer combinations and the resulting quadratic forms. Geometric justification for the generated inequalities comes from the appendix.
* The middle schedule is the `commands` table in `tmp/a185mid.json`. Its first column names the invocation. Its remaining fields specify the Python flags, basename, arguments and original positions. Its `receipts` array ties each affected marked set to the calls that emit the required digest. There are 205 distinct base invocations and 28 added calls. The wrapper checks the requested programs and arguments of 26 Python children and the sources for seven temporary native builds.
* `mid-77` replays the two-leaf partitions. `--check` additionally recovers all 30 distinct pairs of parent slots from the 15 turn and 15 pivot records. It compares the slots in the fine seventh and eighth crossing lists, and checks membership in all four late lists. `mid-78` runs the weak regions. `mid-79` fills 30 omitted status rows and four auxiliary side-cone rows. `mid-80` redoes the 12119 tests. `mid-81` redoes the fourth-step and angular tables. `mid-82` supplies the numerical handoff needed by the twelve-step argument.
* For streams `31-00`, `31-01`, `31-02` and the combined `79-00` and `33-10`, the driver compares the printed integer rows directly with the prescribed records. These four streams have 37 rows each. For the last one, the 30 and 7 records lie on opposite sides of 362. The two directions use signed thresholds. The remaining verifiers check their own success conditions, often including exact comparison with a pre-existing record.

### Last batches

* Use `20-00` for the initial 12485 branch. Run `30-05` and `30-06` before `82-00` and `34-00`. For receipt 138, `138A.0` and `138B.0` repeat the terminal argument and `138B.1` binds it to the keys. The terminal partition has 19 bands and 14,789 accepted leaves. The `chains` jobs also redo the partition tests and the 5888 computations behind 140, 142 and 144.
* For 141, `--check` walks the stored references into 134 and 136. It checks the two weighted partitions, the 37 consecutive strips with the correct signs and all 150 weak records. In a numerical run the short side uses `33-00` and `33-05`. The long side uses `33-02` above 418 and the new `141.5` in the other nine strips. The two short-arm possibilities borrow the weighted arrays, checked in both modes by `35-02` through `35-06`. Both external-root versions of the weak test run in `141.3` and `141.4`. Running `tail-141` on its own would omit the earlier computations.
* For 143, `143.1` and `143.2` each cover plan indices 0 through 12. For 145 the two small examples are supplementary. Jobs `145.2` through `145.8` check the ordinary region, both prefix choices and all three terminal ranges. The final manifest checks the inputs, including `da13_f12_0_22.json`, `da13_f11_22_40.json` and `da13_f11_40_100000.json`.
* The 7509 programs check the last two removals with their own nested directory `tmp/z48portable`. The main and short runs both read the local ledger. Only the short test calls the complete fast panel calculation. `trap-0` through `trap-6` repeat it in separate interpreters, checking array bounds and signed integer operations in the decorated kernels. The two passes must reproduce the same 24 lines of numerical certificates after the elapsed times are removed. This checks a shared implementation with extra arithmetic guards. It does not furnish a second derivation of the geometry.

## Trust boundaries and diagnostics

`marked.py` pins the registry `tmp/a228bind.json` and the accompanying `marked_expected.json`. `marked_inputs.json` is empty because the registry already covers these inputs. The registry is also the index of exact source paths. `marked_expected.json` stores expected digests, terminal messages, invocation arguments and selected comparison rows extracted from the previous verified runs. It contains no solver or precomputed substitute for a verifier. The numerical jobs rerun the source programs, including their internal assertions. For 204 middle commands and all 31 registered outer commands, the driver compares the multiset of 64-digit hexadecimal digests emitted by the numerical process. For the other 29 middle commands it compares the final report, dropping the cache statistics. Additional direct row checks apply as described above. The expected outputs permit regression checks. Their agreement cannot prove that the underlying inequalities model every geometric realization.

`marked_worker.py` launches each original program in a fresh interpreter. It redirects temporary compiler products and caches to a new private directory, restricts Python file writes, verifies observed project inputs against the registry, and dispatches nested Python calls through the same wrapper. Three exact string replacements are made only in memory. They select the numerical branch of `a147kin.py`, redirect the scratch DLL in `z48long.py`, and relocate the Numba cache in `z48shortcheck.py`. Each replacement requires a single exact match. Input and certificate files are left in place. The program uses only fresh native proof libraries. The builds retain signed overflow trapping and assertions, and the single-chain kernels also use undefined-behaviour and bounds traps. This is an audit mechanism for trusted sources and tools. It cannot monitor every operation in a native library.

A run can fail for environmental reasons before it reaches a geometric operation. Keep the transcript of the first failed job, compare the input tree with the package manifest and rerun that exact job after correcting the installation. Preserve the standard case-insensitive Windows path semantics. Keep the reconstructed files in one directory tree without any junction between its root and `tmp`. Several verifiers compare the same file through two paths. No old native library, author account path or developer staging directory is required.

### Historical rows required as data

Keep all 14 of the following files in `tmp` with their original bytes. The `sources` map in `tmp/a185mid.json` and the registry in `tmp/a228bind.json` specify their digests. These files provide input rows and coverage records for three assembly checks. The full replay also computes the underlying inequalities in separate jobs. A successful assembly check alone cannot certify those inequalities.

Job `30-06` runs `resume_global_4765fixed.py staged`, which calls the assembly routine in `resume_global_4765eight.py`. It reads these ten files. Job `30-05` recomputes the associated rectangular and boundary tests.

```text
resume_global_etaextra.log
resume_global_etalo3.log
resume_global_etascan0.log
resume_global_etascan1.log
resume_global_etascan2.log
resume_global_etawide.log
resume_global_etyfringe.log
resume_global_etylow.log
resume_global_etylow3.log
resume_global_m58final.log
```

Jobs `31-06` and `33-11` run `dec13_splitcheck.py` and `dec13_bindkin.py`. Together they read these four files. The driver checks the recomputed rows from `31-00`, `31-01`, `31-02`, `33-10` and `79-00` against the two corresponding receipt tables.

```text
dec13_stronglater1.log
resume_section_7719_joint_d6audit.log
resume_section_7719_joint_d6long.log
resume_section_7719_joint_d6right.log
```
