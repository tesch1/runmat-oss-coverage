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
Each cell shows the passes, the total and the rate. Skipped tests are not in the total. A column with `+function-end` is
not a result of RunMat alone: see [Look behind a gap](#look-behind-a-gap).

<!-- results:begin -->

### Behaviors to correct, the most used first

| Behavior | Packages (of 18) | Files (of 26658) | v0.6.2 | v0.7.8 | octave-11.3.0 |
|---|---:|---:|---|---|---|
| [A function file can leave out the closing `end` of its functions](BEHAVIORS.md#function-without-end) | 16 | 15836 | **no** | **no** | yes |
| [The constructor of a class in an `@` folder is found through `addpath`](BEHAVIORS.md#class-folder-on-path) | 12 | 5933 | **no** | **no** | yes |
| [A function that is found through `addpath` can use `varargin`, `nargin` and optional inputs](BEHAVIORS.md#varargin-through-path) | 18 | 5305 | **no** | yes | yes |
| [`fullfile` accepts an empty part](BEHAVIORS.md#fullfile-empty-part) | 17 | 1609 | **no** | **no** | yes |
| [A function file is called by its file name, not by the name in its first line](BEHAVIORS.md#function-name-from-file) | 15 | 1544 | **no** | **no** | yes |
| [`isinteger`, `isfloat`, `isstruct` and `cast` exist](BEHAVIORS.md#class-tests-of-numbers) | 18 | 1383 | **no** | **no** | yes |
| [A wrapper can forward all inputs and outputs](BEHAVIORS.md#forward-all-outputs) | 9 | 718 | **no** | yes | yes |
| [A method in its own file can call the method of the superclass](BEHAVIORS.md#superclass-method-in-own-file) | 7 | 545 | **no** | **no** | yes |
| [Command syntax of `axis` accepts all its words, also several](BEHAVIORS.md#axis-command-words) | 11 | 520 | **no** | **no** | yes |
| [`filesep`, `pathsep`, `mexext`, `computer` and `ispc` work without parentheses in a function](BEHAVIORS.md#names-of-the-system) | 16 | 489 | **no** | **no** | yes |
| [`load` gives back structures that hold cell arrays](BEHAVIORS.md#load-nested-values) | 14 | 410 | **no** | yes | yes |
| [The outputs of a call can be separated by spaces](BEHAVIORS.md#outputs-without-comma) | 12 | 409 | **no** | **no** | yes |
| [`version`, `ver`, `computer` and `exist` answer the usual questions about the program](BEHAVIORS.md#which-program) | 18 | 384 | **no** | **no** | yes |
| [The name of a function alone is a statement that calls it](BEHAVIORS.md#function-as-statement) | 17 | 345 | **no** | **no** | yes |
| [`lasterr` and `lasterror` give the last error in a `catch` without a variable](BEHAVIORS.md#last-error) | 14 | 320 | **no** | **no** | yes |
| [A keyword after a dot is a field name](BEHAVIORS.md#keyword-field-names) | 10 | 212 | **no** | **no** | yes |
| [`expm`, `logm` and `orth` exist](BEHAVIORS.md#matrix-exponential) | 8 | 205 | **no** | **no** | yes |
| [A file that is not used does not stop the other functions of its folder](BEHAVIORS.md#unused-file-with-java-or-library-call) | 11 | 177 | yes | **no** | yes |
| [An anonymous function can pass `varargin{:}` to another function](BEHAVIORS.md#anonymous-varargin) | 12 | 174 | **no** | **no** | yes |
| [A `:` in a cell array can be an index](BEHAVIORS.md#index-with-colon-text) | 14 | 164 | **no** | **no** | yes |
| **All examples that are correct** | | | **7 of 54** | **15 of 54** | **52 of 54** |

All behaviors, each with an example: [BEHAVIORS.md](BEHAVIORS.md).

### Tests of the packages

| Package | v0.6.2 | v0.7.8 |
|---|---:|---:|
| spinach | 0 / 288 (0.0%) | not run |
| chebfun | 0 / 1102 (0.0%) | not run |
| matpower | 0 / 102 (0.0%) | 0 / 102 (0.0%) |
| cosmomvpa | 0 / 152 (0.0%) | 0 / 152 (0.0%) |
| ltfat | 0 / 136 (0.0%) | 0 / 136 (0.0%) |
| easyspin | 0 / 1280 (0.0%) | 0 / 1280 (0.0%) |
| jsonlab | 0 / 62 (0.0%) | 0 / 62 (0.0%) |
| pulseq | 0 / 420 (0.0%) | 0 / 420 (0.0%) |
| **Total** | **0 / 3542 (0.0%)** | **0 / 2152 (0.0%)** |

All outcomes of these tests:

| Version | PASS | FAIL | ERROR | CRASH | TIMEOUT | MEMORY | SKIP |
|---|---:|---:|---:|---:|---:|---:|---:|
| v0.6.2 | 0 | 0 | 3542 | 0 | 0 | 0 | 6 |
| v0.7.8 | 0 | 0 | 2152 | 0 | 0 | 0 | 6 |

### Files that parse and compile

| Package | v0.6.2 | v0.7.8 |
|---|---:|---:|
| spinach | 1567 / 2074 (75.6%) | 1954 / 2074 (94.2%) |
| chebfun | 2789 / 3435 (81.2%) | not run |
| matpower | 180 / 990 (18.2%) | not run |
| cosmomvpa | 47 / 341 (13.8%) | not run |
| moxunit | 2 / 137 (1.5%) | not run |
| **Total** | **4585 / 6977 (65.7%)** | **1954 / 2074 (94.2%)** |

The most frequent causes: [v0.6.2](results/v0.6.2/GAPS.md), [v0.7.8](results/v0.7.8/GAPS.md).

<!-- results:end -->

Why so many packages have no passes: these packages are large, and a test loads many of their files. One form that RunMat
does not accept, in one file that a test needs, stops the test. The most frequent form is a function file without a
closing `end`. The zeros were checked with direct calls outside the harness, and samples of each suite pass in other
programs. Three gaps can be hidden with `--workaround`, to see the next ones.

How to read the numbers:

- A package test passes only when all its checks pass, so one missing function near the start of a package can stop all
  of its tests. The number of tests per cause in `GAPS.md` is more useful than the rate.
- Some suites also count the checks inside a test (JSONLab, Pulseq). Their totals grow when more code runs.
- The Octave column is a check of the harness, not a target: it shows that the adapters and the extracted cases can pass.
  Octave runs only the suites that support it.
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
