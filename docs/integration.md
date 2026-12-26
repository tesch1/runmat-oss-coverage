# Use in the RunMat repository

RunMat can use this harness from outside, or keep a copy of it in its own tree. It needs only a RunMat program.

## A work loop for a developer or a coding agent

1. `python3 -m runmat_oss selftest --runmat <program>` must be fully correct.
2. Take a behavior from the top of `BEHAVIORS.md`, and run its example with `behaviors --pattern <name> --keep`. When all
   examples are correct, open `results/<version>/GAPS.md`. Take a cause that stops many tests in several suites.
3. `python3 -m runmat_oss show --runmat <program> <suite> <test>` repeats the example of that line.
4. Make the smallest script that shows the gap. Correct RunMat, and add a new, small test to RunMat's own tests. Do not
   copy the test of the package.
5. Run the suite again with `--pattern`, then the complete suite with `--baseline <version>`. The exit status is 1 when a
   test that passed before does not pass now.
6. Record with `--label dev`, then `report`. The next cause is now visible.

## In CI

- **Each pull request:** `selftest`, and `run --suite octave --pattern <subject> --baseline <version>` for the changed
  subject.
- **Each night:** `run --suite all --label nightly --baseline <last release>`, then `compare`.
- **Each release:** `run --runmat <tag>`, then `report`, and a commit of `results/<tag>/`.

Cache `.external/` with the hash of `packages.txt` as key. `RUNMAT_OSS_EXTERNAL` moves this folder, so that several
checkouts can share it.

## What decides that a result is right

1. The conditions in the tests of the packages.
2. The behavior of a second implementation as a black box.
3. For an algorithm: the paper or the book.

Source code or documentation of MathWorks is never a source.
