# Add a package

A package is worth adding when its tests run without a person, check results and not only the absence of an error, and
cover a field or a language feature that the present suites do not.

1. Add a line to `packages.txt`: name, URL, commit, license.
2. Add `runmat_oss/suites/<name>.py`, and the name to `NAMES` in `runmat_oss/suites/__init__.py`.

| Name in the adapter | Need | Meaning |
|---|---|---|
| `PACKAGES` | yes | the packages to copy |
| `SCRIPT` | yes | the script of one test; it opens a `try` block, and the runner adds the `catch` block |
| `find_tests(root)` | yes | the names of the tests |
| `prepare(root, run_script)` | no | changes to the copy, for example to compile MEX files |
| `values(root, test)` | no | more `<<name>>` values for the script |
| `skipped(root, test)` | no | a reason why the test cannot run, or nothing |
| `checks(root, test, status, message, output)` | no | the results of single checks inside a test |
| `FUNCTIONS` | no | local functions of the script |

The script prints one marker line: `@PASS`, `@FAIL <text>` or `@SKIP <text>`. Use only basic language features in it, so
that a failure belongs to the package and not to the harness. Prove with a second program, for example GNU Octave
(`--runmat octave-cli`), that the adapter can give a `PASS`.

Examined, and not suites yet: Robotics Toolbox and Spatial Math Toolbox (`functiontests` of `matlab.unittest`), YALMIP
(needs external solvers), matlab2tikz (compares hashes of one MATLAB version), Manopt (its tests check almost no result).
