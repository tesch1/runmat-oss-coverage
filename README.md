# runmat-oss-coverage

This repository measures how much of the open source MATLAB-language code [RunMat](https://github.com/runmat-org/runmat)
can run, and describes the behaviors of the language that must change to run the rest. It is made for the developers of
RunMat and their coding agents.

**Start with [BEHAVIORS.md](BEHAVIORS.md).** Each entry is one behavior: a small program, the expected output, the
result of each RunMat version, and the number of packages and files that use the form. The tests of the packages and the
test blocks of GNU Octave then show how far real programs run.

It uses only the Python standard library (Python 3.12 or later), `git` and `ps`, on macOS and Linux. The Linux releases of RunMat also need `libopenblas.so.0`.

## Results

RunMat v0.6.2 is the last release under the Apache License 2.0. Versions from 0.7.0 use the Business Source License 1.1.
Each cell shows the passes, the total and the rate. Skipped tests are not in the total. 🟢 is 90% or more, 🟡 is 10% or
more, and 🔴 is less than 10%.

`2026-121` is not a release. It is the branch `integration/2026-121` of RunMat at commit `91dc8762`, built from source with
Rust 1.90.0, all default features and a static HDF5. The program itself reports version 0.7.4.

The results of v0.7.8 and `2026-121` come from the same Linux x86_64 computer. The results of v0.6.2 come from macOS arm64.
v0.7.8 ran on both platforms, without Spinach on macOS. The same package tests and Octave test blocks pass on both; two
behaviors and five files of the parse checks pass only on macOS. The files stop at the limit of time or memory. The two behaviors need no Java on macOS, but the Linux
computer has no Java, and there both versions stop at functions that name Java, also in a branch that does not run. All 136
LTFAT tests of `2026-121` stop for this reason.

<!-- results:begin -->

### Behaviors to correct, the most used first

🟢 yes: the output is correct. 🔴 no: the program runs, but the output is wrong. 🟠 error, crash, timeout or memory: the program stops.

| Behavior | Packages (of 18) | Files (of 26658) | v0.6.2 | v0.7.8 | 2026-121 | octave-11.3.0 |
|---|---:|---:|---|---|---|---|
| [A function file can leave out the closing `end` of its functions](BEHAVIORS.md#function-without-end) | 16 | 15836 | 🟠 error | 🟠 error | 🟢 yes | 🟢 yes |
| [The constructor of a class in an `@` folder is found through `addpath`](BEHAVIORS.md#class-folder-on-path) | 12 | 5933 | 🟠 error | 🟠 error | 🟠 error | 🟢 yes |
| [A function that is found through `addpath` can use `varargin`, `nargin` and optional inputs](BEHAVIORS.md#varargin-through-path) | 18 | 5305 | 🟠 error | 🟢 yes | 🟢 yes | 🟢 yes |
| [`fullfile` accepts an empty part](BEHAVIORS.md#fullfile-empty-part) | 17 | 1609 | 🟠 error | 🟠 error | 🟠 error | 🟢 yes |
| [A function file is called by its file name, not by the name in its first line](BEHAVIORS.md#function-name-from-file) | 15 | 1544 | 🟠 error | 🟠 error | 🟢 yes | 🟢 yes |
| [`isinteger`, `isfloat`, `isstruct` and `cast` exist](BEHAVIORS.md#class-tests-of-numbers) | 18 | 1383 | 🟠 error | 🟠 error | 🟠 error | 🟢 yes |
| [All elements of a cell array can be the outputs of a call](BEHAVIORS.md#outputs-into-cell-list) | 13 | 885 | 🟠 error | 🟢 yes | 🟢 yes | 🟢 yes |
| [A wrapper can forward all inputs and outputs](BEHAVIORS.md#forward-all-outputs) | 9 | 718 | 🟠 error | 🟢 yes | 🟢 yes | 🟢 yes |
| [A method in its own file can call the method of the superclass](BEHAVIORS.md#superclass-method-in-own-file) | 7 | 545 | 🟠 error | 🟠 error | 🟠 error | 🟢 yes |
| [Command syntax of `axis` accepts all its words, also several](BEHAVIORS.md#axis-command-words) | 11 | 520 | 🟠 error | 🟠 error | 🟠 error | 🟢 yes |
| [`filesep`, `pathsep`, `mexext`, `computer` and `ispc` work without parentheses in a function](BEHAVIORS.md#names-of-the-system) | 16 | 489 | 🟠 error | 🔴 no | 🟢 yes | 🟢 yes |
| [`load` gives back structures that hold cell arrays](BEHAVIORS.md#load-nested-values) | 14 | 410 | 🟠 error | 🟢 yes | 🟢 yes | 🟢 yes |
| [The outputs of a call can be separated by spaces](BEHAVIORS.md#outputs-without-comma) | 12 | 409 | 🟠 error | 🟠 error | 🟠 error | 🟢 yes |
| [`version`, `ver`, `computer` and `exist` answer the usual questions about the program](BEHAVIORS.md#which-program) | 18 | 384 | 🟠 error | 🟠 error | 🔴 no | 🟢 yes |
| [The name of a function alone is a statement that calls it](BEHAVIORS.md#function-as-statement) | 17 | 345 | 🟠 error | 🟠 error | 🟠 error | 🟢 yes |
| [`lasterr` and `lasterror` give the last error in a `catch` without a variable](BEHAVIORS.md#last-error) | 14 | 320 | 🟠 error | 🟠 error | 🟠 error | 🟢 yes |
| [A keyword after a dot is a field name](BEHAVIORS.md#keyword-field-names) | 10 | 212 | 🟠 error | 🟠 error | 🟢 yes | 🟢 yes |
| [`expm`, `logm` and `orth` exist](BEHAVIORS.md#matrix-exponential) | 8 | 205 | 🟠 error | 🟠 error | 🟠 error | 🟢 yes |
| [A file that is not used does not stop the other functions of its folder](BEHAVIORS.md#unused-file-with-java-or-library-call) | 11 | 177 | 🟢 yes | 🟠 error | 🟢 yes | 🟢 yes |
| [An anonymous function can pass `varargin{:}` to another function](BEHAVIORS.md#anonymous-varargin) | 12 | 174 | 🟠 error | 🟠 error | 🟢 yes | 🟢 yes |
| **All examples that are correct** | | | **8 of 57** | **14 of 57** | **30 of 57** | **55 of 57** |

All behaviors, each with an example: [BEHAVIORS.md](BEHAVIORS.md).

### Tests of the packages

| Package | v0.6.2 | v0.7.8 | 2026-121 |
|---|---:|---:|---:|
| spinach | 🔴 0 / 288 (0.0%) | 🔴 0 / 288 (0.0%) | 🔴 17 / 288 (5.9%) |
| chebfun | 🔴 0 / 1102 (0.0%) | 🔴 1 / 1102 (0.1%) | 🔴 1 / 1102 (0.1%) |
| matpower | 🔴 0 / 102 (0.0%) | 🔴 0 / 102 (0.0%) | 🔴 0 / 102 (0.0%) |
| cosmomvpa | 🔴 0 / 152 (0.0%) | 🔴 0 / 152 (0.0%) | 🔴 0 / 152 (0.0%) |
| ltfat | 🔴 0 / 136 (0.0%) | 🔴 0 / 136 (0.0%) | 🔴 0 / 136 (0.0%) |
| easyspin | 🔴 0 / 1280 (0.0%) | 🔴 0 / 1280 (0.0%) | 🟡 279 / 1280 (21.8%) |
| jsonlab | 🔴 0 / 62 (0.0%) | 🔴 0 / 62 (0.0%) | 🟡 12 / 73 (16.4%) |
| pulseq | 🔴 0 / 420 (0.0%) | 🔴 0 / 420 (0.0%) | 🟡 50 / 420 (11.9%) |
| **Total** | 🔴 **0 / 3542 (0.0%)** | 🔴 **1 / 3542 (0.0%)** | 🟡 **359 / 3553 (10.1%)** |

All outcomes of these tests:

| Version | 🟢 PASS | 🔴 FAIL | 🟠 ERROR | 🟠 CRASH | 🟠 TIMEOUT | 🟠 MEMORY | ⚪ SKIP |
|---|---:|---:|---:|---:|---:|---:|---:|
| v0.6.2 | 0 | 0 | 3542 | 0 | 0 | 0 | 6 |
| v0.7.8 | 1 | 1 | 3268 | 0 | 272 | 0 | 6 |
| 2026-121 | 359 | 83 | 2443 | 27 | 640 | 1 | 6 |

### Test blocks of GNU Octave

| Octave source folder | v0.6.2 | v0.7.8 | 2026-121 |
|---|---:|---:|---:|
| liboctinterp/corefcn | 🟡 1946 / 3996 (48.7%) | 🟡 2538 / 3996 (63.5%) | 🟡 2609 / 3996 (65.3%) |
| liboctinterp/dldfcn | 🟡 8 / 18 (44.4%) | 🟡 9 / 18 (50.0%) | 🟡 9 / 18 (50.0%) |
| liboctinterp/graphics | 🔴 0 / 7 (0.0%) | 🔴 0 / 7 (0.0%) | 🔴 0 / 7 (0.0%) |
| liboctinterp/interp | 🟡 20 / 118 (16.9%) | 🟡 46 / 118 (39.0%) | 🟡 47 / 118 (39.8%) |
| liboctinterp/octave-value | 🟡 98 / 196 (50.0%) | 🟡 147 / 196 (75.0%) | 🟡 147 / 196 (75.0%) |
| liboctinterp/parse-tree | 🔴 16 / 218 (7.3%) | 🟡 194 / 218 (89.0%) | 🟡 188 / 218 (86.2%) |
| scripts/+containers | 🟡 21 / 44 (47.7%) | 🟡 21 / 44 (47.7%) | 🟡 21 / 44 (47.7%) |
| scripts/+matlab | 🔴 0 / 47 (0.0%) | 🔴 0 / 47 (0.0%) | 🟡 17 / 47 (36.2%) |
| scripts/@ftp | 🟢 14 / 14 (100.0%) | 🟢 14 / 14 (100.0%) | 🟢 14 / 14 (100.0%) |
| scripts/audio | 🟡 13 / 63 (20.6%) | 🟡 17 / 63 (27.0%) | 🟡 17 / 63 (27.0%) |
| scripts/elfun | 🟡 22 / 83 (26.5%) | 🟡 50 / 83 (60.2%) | 🟡 50 / 83 (60.2%) |
| scripts/general | 🟡 603 / 1320 (45.7%) | 🟡 716 / 1320 (54.2%) | 🟡 725 / 1320 (54.9%) |
| scripts/geometry | 🔴 0 / 125 (0.0%) | 🔴 12 / 125 (9.6%) | 🔴 12 / 125 (9.6%) |
| scripts/image | 🟡 159 / 461 (34.5%) | 🟡 185 / 461 (40.1%) | 🟡 185 / 461 (40.1%) |
| scripts/io | 🟢 13 / 14 (92.9%) | 🟢 13 / 14 (92.9%) | 🟢 13 / 14 (92.9%) |
| scripts/linear-algebra | 🟡 148 / 466 (31.8%) | 🟡 171 / 466 (36.7%) | 🟡 171 / 466 (36.7%) |
| scripts/miscellaneous | 🟡 198 / 426 (46.5%) | 🟡 316 / 426 (74.2%) | 🟡 340 / 426 (79.8%) |
| scripts/ode | 🟡 25 / 157 (15.9%) | 🟡 37 / 157 (23.6%) | 🟡 37 / 157 (23.6%) |
| scripts/optimization | 🟡 29 / 95 (30.5%) | 🟡 59 / 95 (62.1%) | 🟡 59 / 95 (62.1%) |
| scripts/path | 🔴 0 / 3 (0.0%) | 🔴 0 / 3 (0.0%) | 🔴 0 / 3 (0.0%) |
| scripts/plot | 🟡 191 / 655 (29.2%) | 🟡 236 / 655 (36.0%) | 🟡 240 / 655 (36.6%) |
| scripts/polynomial | 🟡 98 / 254 (38.6%) | 🟡 125 / 254 (49.2%) | 🟡 125 / 254 (49.2%) |
| scripts/profiler | 🔴 0 / 11 (0.0%) | 🟡 3 / 11 (27.3%) | 🟡 3 / 11 (27.3%) |
| scripts/set | 🟡 131 / 306 (42.8%) | 🟡 170 / 306 (55.6%) | 🟡 174 / 306 (56.9%) |
| scripts/signal | 🟡 82 / 348 (23.6%) | 🟡 103 / 348 (29.6%) | 🟡 103 / 348 (29.6%) |
| scripts/sparse | 🟡 51 / 251 (20.3%) | 🟡 71 / 251 (28.3%) | 🟡 71 / 251 (28.3%) |
| scripts/specfun | 🟡 70 / 434 (16.1%) | 🟡 87 / 434 (20.0%) | 🟡 88 / 434 (20.3%) |
| scripts/special-matrix | 🔴 13 / 186 (7.0%) | 🟡 21 / 186 (11.3%) | 🟡 21 / 186 (11.3%) |
| scripts/statistics | 🟡 702 / 1564 (44.9%) | 🟡 989 / 1564 (63.2%) | 🟡 1000 / 1564 (63.9%) |
| scripts/strings | 🟡 230 / 399 (57.6%) | 🟡 257 / 399 (64.4%) | 🟡 269 / 399 (67.4%) |
| scripts/time | 🟡 56 / 160 (35.0%) | 🟡 96 / 160 (60.0%) | 🟡 95 / 160 (59.4%) |
| test | 🟡 948 / 3797 (25.0%) | 🟡 1464 / 3797 (38.6%) | 🟡 1657 / 3797 (43.6%) |
| **Total** | 🟡 5905 / 16236 (36.4%) | 🟡 8167 / 16236 (50.3%) | 🟡 8507 / 16236 (52.4%) |

### Files that parse and compile

| Package | v0.6.2 | v0.7.8 | 2026-121 |
|---|---:|---:|---:|
| spinach | 🟡 1567 / 2074 (75.6%) | 🟢 1953 / 2074 (94.2%) | 🟢 2033 / 2074 (98.0%) |
| chebfun | 🟡 2789 / 3435 (81.2%) | 🟡 2981 / 3435 (86.8%) | 🟢 3149 / 3435 (91.7%) |
| matpower | 🟡 180 / 990 (18.2%) | 🟡 279 / 990 (28.2%) | 🟢 932 / 990 (94.1%) |
| cosmomvpa | 🟡 47 / 341 (13.8%) | 🟡 48 / 341 (14.1%) | 🟢 329 / 341 (96.5%) |
| moxunit | 🔴 2 / 137 (1.5%) | 🔴 2 / 137 (1.5%) | 🟢 137 / 137 (100.0%) |
| ltfat | 🟡 122 / 1072 (11.4%) | 🟡 132 / 1072 (12.3%) | 🟢 1042 / 1072 (97.2%) |
| unlocbox | 🟡 169 / 227 (74.4%) | 🟡 178 / 227 (78.4%) | 🟢 221 / 227 (97.4%) |
| easyspin | 🟡 523 / 1733 (30.2%) | 🟡 611 / 1733 (35.3%) | 🟢 1710 / 1733 (98.7%) |
| jsonlab | 🔴 7 / 101 (6.9%) | 🔴 7 / 101 (6.9%) | 🟢 97 / 101 (96.0%) |
| pulseq | 🟡 144 / 231 (62.3%) | 🟡 204 / 231 (88.3%) | 🟢 227 / 231 (98.3%) |
| yalmip | 🔴 34 / 1710 (2.0%) | 🔴 45 / 1710 (2.6%) | 🟢 1695 / 1710 (99.1%) |
| cvx | 🔴 41 / 554 (7.4%) | 🟡 106 / 554 (19.1%) | 🟡 474 / 554 (85.6%) |
| export_fig | 🟡 14 / 18 (77.8%) | 🟡 16 / 18 (88.9%) | 🟡 16 / 18 (88.9%) |
| robotics | 🟡 232 / 466 (49.8%) | 🟡 263 / 466 (56.4%) | 🟢 442 / 466 (94.8%) |
| fieldtrip | 🔴 365 / 5333 (6.8%) | 🔴 441 / 5333 (8.3%) | 🟢 5047 / 5333 (94.6%) |
| eeglab | 🔴 28 / 656 (4.3%) | 🔴 34 / 656 (5.2%) | 🟡 462 / 656 (70.4%) |
| spm12 | 🔴 270 / 4147 (6.5%) | 🔴 335 / 4147 (8.1%) | 🟡 3721 / 4147 (89.7%) |
| mtex | 🟡 1756 / 3433 (51.2%) | 🟡 2079 / 3433 (60.6%) | 🟢 3224 / 3433 (93.9%) |
| **Total** | 🟡 **8290 / 26658 (31.1%)** | 🟡 **9714 / 26658 (36.4%)** | 🟢 **24958 / 26658 (93.6%)** |

The most frequent causes: [v0.6.2](results/v0.6.2/GAPS.md), [v0.7.8](results/v0.7.8/GAPS.md), [2026-121](results/2026-121/GAPS.md).

<!-- results:end -->

Why so many packages have no passes: these packages are large, and a test loads many of their files. One form that RunMat
does not accept, in one file that a test needs, stops the test. In v0.6.2 and v0.7.8 the most frequent form is a function
file without a closing `end`; `2026-121` accepts it. The zeros were checked with direct calls outside the harness, and
samples of each suite pass in other programs. Three gaps can be hidden with `--workaround`, to see the next ones.

How to read the numbers:

- A package test passes only when all its checks pass, so one missing function near the start of a package can stop all
  of its tests. The number of tests per cause in `GAPS.md` is more useful than the rate.
- Some suites also count the checks inside a test (JSONLab, Pulseq). Their totals grow when more code runs.
- The Octave column is a check of the harness, not a target: it shows that the adapters and the extracted cases can pass.
  Octave runs only the suites that support it.
- A `TIMEOUT` of `2026-121` is usually not a slow test. 12 of the 640 package tests with this outcome were repeated with
  400 s in place of 60 s, and none came to an end: 7 stopped at the limit of 8 GB, and 5 at 400 s.
- The runs use `language.compat = "matlab"`, CPU only, and headless plots. The limits, the date and the commits of the
  packages are in `results/<version>/summary.json`.

## Use

```bash
# The harness itself must work in the program before its results count.
python3 -m runmat_oss selftest --runmat ./target/release/runmat

# Check the behaviors, or work on one of them (--keep keeps the files of the example).
python3 -m runmat_oss behaviors --runmat ./target/release/runmat
python3 -m runmat_oss behaviors --runmat ./target/release/runmat --pattern function-without-end --keep

# Run suites with a local build, and fail on each test that passes in v0.7.8 and not here.
python3 -m runmat_oss run --runmat ./target/release/runmat --label dev --suite jsonlab,matpower --baseline v0.7.8

# Work on one subject. Nothing is recorded with --pattern.
python3 -m runmat_oss run --runmat ./target/release/runmat --suite octave --pattern 'strings/strsplit'

# Run one test, and print its script, its output and the command that repeats it.
python3 -m runmat_oss show --runmat ./target/release/runmat matpower t_jacobian

# Use an official release. It is downloaded and its SHA-256 digest is checked.
python3 -m runmat_oss run --runmat latest

# Compare two recorded versions, and write the tables of this page, BEHAVIORS.md and the GAPS.md files.
python3 -m runmat_oss compare v0.6.2 v0.7.8
python3 -m runmat_oss report
```

`python3 -m runmat_oss list` prints the names of the suites. `all`, `packages` and `parse` are groups.

### Look behind a gap

A test stops at its first error, so a frequent gap hides the ones behind it. These options change the
temporary copy of the packages, and the results go to a separate folder. They are never on by default.

- `--workaround function-end` adds the missing `end` of functions.
- `--workaround utf8` converts ISO 8859-1 files to UTF-8.
- `--workaround file-name` gives the first function of a file the name of the file.

 Remove a workaround from `runmat_oss/workarounds.py` when RunMat no longer needs it.

## The three levels

| Level | Suites | What it finds |
|---|---|---|
| Parse | `parse-<package>`, 18 packages | `runmat check` on each file alone; only errors of the parser and the compiler count |
| Test blocks of GNU Octave | `octave` | about 16,000 small cases for the language and single library functions |
| Tests of packages | 8 suites | real programs: classes, packages, paths, numerics, MAT-files, test frameworks |

| Suite | Field |
|---|---|
| `spinach` | spin dynamics (NMR, EPR), optimal control |
| `chebfun` | numerical computing with functions |
| `matpower` | power system simulation |
| `cosmomvpa` | neuroimaging, and the test framework MOxUnit |
| `ltfat` | time-frequency analysis, and UNLocBoX (without MEX files) |
| `easyspin` | EPR spectroscopy |
| `jsonlab` | JSON and binary data exchange |
| `pulseq` | MRI pulse sequences |

## Rules

1. **Packages are test input.** They are fetched to `.external/` at the commits in `packages.txt`. No code, test or data of
   a package is in this repository.
2. **MathWorks files are left out by default.** `--skip-mathworks` is on: a file with a MathWorks copyright notice is not
   parsed, and is deleted from the copy in which the tests run. `--no-skip-mathworks` turns this off.
3. **One process per test,** with limits for CPU time and memory. The time limit counts CPU time, so a busy computer does
   not cause a `TIMEOUT`.
4. **Honest counts.** A skipped test is not a pass. A case that expects an error does not pass when the message only says
   that something is undefined or not supported, or when its setup fails.
5. **Each exclusion has a reason.** `runmat_oss/not_matlab.txt` has one line for each Octave case with a result that is not
   the MATLAB result. `runmat_oss/octave_only.txt` has the names that exist only in Octave.
6. **A regression is corrected, not recorded.**

## Outcomes

| Outcome | Meaning |
|---|---|
| `PASS` | all checks pass |
| `FAIL` | the test ran and reports a wrong result |
| `ERROR` | an error stopped the test |
| `CRASH` | a panic, a signal, or an end without a result |
| `TIMEOUT`, `MEMORY` | the process was stopped at a limit |
| `SKIP` | the package itself skips the test, or the test needs a program that is not part of the package |

More: [how to use this in the RunMat repository](docs/integration.md), [how to add a package](docs/adding-a-package.md).

## License

The code of this repository has the MIT license. The packages have their own licenses; they are only run, and never
redistributed here.
