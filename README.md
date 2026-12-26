# runmat-oss-coverage

This repository measures how much of the open source MATLAB-language code [RunMat](https://github.com/runmat-org/runmat)
can run. It runs the own test suites of open source packages, and the test blocks of GNU Octave, through a RunMat
program. It is made for the developers of RunMat and their coding agents: each run shows which gap stops the most tests,
and each failure can be repeated with one command.

It uses only the Python standard library (Python 3.12 or later), `git` and `ps`, on macOS and Linux.

## Results

RunMat v0.6.2 is the last release under the Apache License 2.0. Versions from 0.7.0 use the Business Source License 1.1.
Each cell shows the passes, the total and the rate. Skipped tests are not in the total. A column with `+function-end` is
not a result of RunMat alone: see [Look behind a gap](#look-behind-a-gap).

<!-- results:begin -->
<!-- results:end -->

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

# Run suites with a local build, and fail on each test that passes in v0.7.8 and not here.
python3 -m runmat_oss run --runmat ./target/release/runmat --label dev --suite jsonlab,matpower --baseline v0.7.8

# Work on one subject. Nothing is recorded with --pattern.
python3 -m runmat_oss run --runmat ./target/release/runmat --suite octave --pattern 'strings/strsplit'

# Run one test, and print its script, its output and the command that repeats it.
python3 -m runmat_oss show --runmat ./target/release/runmat matpower t_jacobian

# Use an official release. It is downloaded and its SHA-256 digest is checked.
python3 -m runmat_oss run --runmat latest

# Compare two recorded versions, and write the tables of this page and the GAPS.md files.
python3 -m runmat_oss compare v0.6.2 v0.7.8
python3 -m runmat_oss report
```

`python3 -m runmat_oss list` prints the names of the suites. `all`, `packages` and `parse` are groups.

### Look behind a gap

A test stops at its first error, so a frequent gap hides the ones behind it. `--workaround function-end` adds the missing
`end` keywords to the temporary copy of the packages and records the results in a separate folder. It is never on by
default. Remove a workaround from `runmat_oss/workarounds.py` when RunMat no longer needs it.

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
