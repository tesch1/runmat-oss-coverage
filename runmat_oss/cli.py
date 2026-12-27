"""Run the tests of open source packages through RunMat.

  python3 -m runmat_oss selftest --runmat v0.7.8
  python3 -m runmat_oss behaviors --runmat v0.7.8
  python3 -m runmat_oss run --runmat ./target/release/runmat --label dev --suite jsonlab,chebfun
  python3 -m runmat_oss show --runmat v0.7.8 chebfun chebtech/test_abs
  python3 -m runmat_oss compare v0.7.8 dev
  python3 -m runmat_oss report
"""
import argparse
import collections
import concurrent.futures
import json
import os
import pathlib
import shutil
import sys

from . import behaviors, packages, releases, report, runner, suites, usage, workarounds

EVERY = [*suites.NAMES, "octave", *(f"parse-{p}" for p in runner.PARSE)]
GROUPS = {"all": EVERY, "packages": suites.NAMES, "parse": [n for n in EVERY if n.startswith("parse-")]}

SELFTEST = {
    "scalar": ("oss_assert(true)", "PASS"), "scalar_false": ("oss_assert(false)", "ERROR"),
    "vector": ("oss_assert([1 1 1])", "PASS"), "vector_false": ("oss_assert([1 0 1])", "ERROR"),
    "matrix_false": ("oss_assert([1 1; 1 0])", "ERROR"), "empty": ("oss_assert([])", "ERROR"),
    "equal": ("oss_assert([1 2; 3 4], [1 2; 3 4])", "PASS"), "value": ("oss_assert([1 2; 3 5], [1 2; 3 4])", "ERROR"),
    "size": ("oss_assert([1 2], [1; 2])", "ERROR"), "class": ("oss_assert(single(1), 1)", "ERROR"),
    "tolerance": ("oss_assert(1.01, 1, 0.1)", "PASS"), "tolerance_bad": ("oss_assert(1.2, 1, 0.1)", "ERROR"),
    "relative": ("oss_assert(101, 100, -0.02)", "PASS"), "relative_bad": ("oss_assert(103, 100, -0.02)", "ERROR"),
    "nan": ("oss_assert([1 NaN], [1 NaN])", "PASS"), "nan_bad": ("oss_assert([1 NaN], [NaN 1])", "ERROR"),
    "inf": ("oss_assert([1 Inf], [1 Inf], 1)", "PASS"), "inf_bad": ("oss_assert([1 Inf], [1 -Inf], 1)", "ERROR"),
    "text": ("oss_assert('abc', 'abc')", "PASS"), "text_bad": ("oss_assert('abc', 'abd')", "ERROR"),
    "cell": ("oss_assert({1, 'a'}, {1, 'a'})", "PASS"), "cell_bad": ("oss_assert({1, 'a'}, {1, 'b'})", "ERROR"),
    "struct": ("oss_assert(struct('a', 1), struct('a', 1))", "PASS"),
    "struct_bad": ("oss_assert(struct('a', 1), struct('a', 2))", "ERROR"),
    "complex": ("oss_assert([1+2i 3], [1+2i 3], 1e-9)", "PASS"),
    "complex_bad": ("oss_assert([1+2i 3], [1+3i 3], 1e-9)", "ERROR"),
    "crash_free_error": ("error('X:y', 'text')", "ERROR"), "missing": ("oss_no_such_function(1)", "ERROR"),
}


def program(args):
    path = args.runmat
    if not os.path.exists(path) and (path == "latest" or path.startswith("v")):
        path = str(releases.get(path))
    p = runner.Program(path, getattr(args, "label", None), args.gpu)
    if args.workaround and not getattr(args, "label", None):
        p.label += "".join(workarounds.SUFFIX[w] for w in args.workaround)
    return p


def names(text):
    out = []
    for n in text.split(","):
        out += GROUPS.get(n, [n])
    unknown = set(out) - set(EVERY)
    if unknown:
        sys.exit(f"unknown suite: {', '.join(sorted(unknown))}; see 'list'")
    return list(dict.fromkeys(out))


def print_results(name, results, count):
    counts = collections.Counter(s for s, _ in results.values())
    print(f"{name}: {report.rate(counts)} pass; {dict(counts)}")
    found = collections.Counter(report.cause(s, m) for s, m in results.values() if s not in ("PASS", "SKIP"))
    for text, n in found.most_common(count):
        print(f"  {n:5} {text}")


def run(args):
    p = program(args)
    lost_total = 0
    for name in names(args.suite):
        if p.is_octave and name.startswith("parse-"):
            continue
        r = runner.Run(p, pathlib.Path(args.work) / p.label / name, args)
        results, info = r.suite(name)
        print_results(name, results, args.causes)
        if args.baseline:
            lost, gained = report.compare(report.read(args.baseline, name), results, name, args.pattern)
            print(f"  against {args.baseline}: {len(lost)} regressions, {len(gained)} new passes")
            for t in lost:
                print(f"  REGRESSION {t}: {' '.join(results.get(t, ('missing', '')))}")
            lost_total += len(lost)
        if not args.pattern and not args.no_save:
            report.write(p.label, name, results, info)
        if not args.keep:
            shutil.rmtree(r.work, ignore_errors=True)
    return 1 if lost_total else 0


def show(args):
    """Run one test and print its script and its complete output."""
    shutil.rmtree(pathlib.Path(args.work) / "show", ignore_errors=True)
    r = runner.Run(program(args), pathlib.Path(args.work) / "show", args)
    args.pattern = ""
    if args.name == "octave":
        script, _ = r.octave_cases()[0][args.test]
    else:
        suite = suites.load(args.name)
        root, _ = r.copy(suite.PACKAGES)
        if hasattr(suite, "prepare"):
            suite.prepare(root, lambda n, text: r.execute(text.replace("<<root>>", str(root))))
        script = r.package_script(suite, root, args.test)
    args.keep = True
    out = r.execute(script)
    folder = r.work / "tests" / str(r.count)
    print(f"--- script: {folder / 'run_test.m'}\n{(folder / 'run_test.m').read_text()}\n--- output\n{out.out}\n--- error output\n{out.err}")
    print(f"--- {' '.join(r.classify(out))}; {out.cpu:.1f} s, {out.memory / 1e9:.1f} GB")
    print(f"--- repeat: RUNMAT_CONFIG={r.env['RUNMAT_CONFIG']} {' '.join(r.program.command(folder / 'run_test.m'))}")


def selftest(args):
    """Prove that the assertion helper and the marker lines work in the program, before its results count."""
    r = runner.Run(program(args), pathlib.Path(args.work) / "selftest", args)
    bad = 0

    def one(name):
        script = f"try\n  {SELFTEST[name][0]};\n  fprintf('\\n@PASS\\n');\n{runner.CATCH}"
        return name, *r.classify(r.execute(script))

    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        rows = list(pool.map(one, SELFTEST))
    for name, status, message in rows:
        expected = SELFTEST[name][1]
        if status != expected or (expected == "ERROR" and "bad" in name and "oss_assert:" not in message):
            bad += 1
            print(f"  {name}: {status} {message}; expected {expected}")
    print(f"selftest of {r.program.label}: {len(SELFTEST) - bad} of {len(SELFTEST)} correct")
    return 1 if bad else 0


def run_behaviors(args):
    r = runner.Run(program(args), pathlib.Path(args.work) / "behaviors" / pathlib.Path(args.runmat).name, args)
    results = behaviors.run(r, args.jobs, args.pattern)
    for name, (status, message) in results.items():
        print(f"{status:8} {name}  {message}")
    print(f"{r.program.label}: {sum(s == 'PASS' for s, _ in results.values())} of {len(results)} behaviors are correct")
    if not args.pattern:
        behaviors.record(r.program.label, results)


def count_uses(args):
    table = usage.count()
    (report.RESULTS / "usage.json").write_text(json.dumps(table, indent=1) + "\n")


def write_report(args):
    report.readme()
    behaviors.page()


def compare(args):
    total = 0
    for name in EVERY:
        if name in report.summary(args.old) and name in report.summary(args.new):
            new = report.read(args.new, name)
            lost, gained = report.compare(report.read(args.old, name), new, name)
            total += len(lost)
            print(f"{name}: {len(lost)} regressions, {len(gained)} new passes")
            for t in lost[:args.limit]:
                print(f"  REGRESSION {t}: {' '.join(new.get(t, ('missing', '')))}")
    return 1 if total else 0


def main():
    ap = argparse.ArgumentParser(prog="runmat_oss", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--runmat", default="latest", help="path of the program, a release tag, or 'latest' (default)")
    common.add_argument("--gpu", action="store_true", help="let RunMat use the GPU (default: CPU only)")
    common.add_argument("--jobs", type=int, default=min(6, os.cpu_count() or 1))
    common.add_argument("--cpu", type=float, default=60, metavar="S", help="CPU seconds per test (default 60)")
    common.add_argument("--memory", type=float, default=8, metavar="GB", help="memory per test (default 8)")
    common.add_argument("--min-free", type=int, default=15, metavar="PERCENT",
                        help="start no test while less memory of the computer is free (default 15)")
    common.add_argument("--skip-mathworks", action=argparse.BooleanOptionalAction, default=True,
                        help="leave out the files with a MathWorks copyright notice (default: yes)")
    common.add_argument("--work", default=str(packages.ROOT / ".work"), help="folder for the copies of the packages")
    common.add_argument("--keep", action="store_true", help="keep the folder of each test")
    common.add_argument("--workaround", action="append", choices=list(workarounds.ALL), default=[],
                        help="change the copies of the packages to hide a known gap and show the next one")
    common.set_defaults(pattern="", resume=False)
    p = sub.add_parser("run", parents=[common], help="run suites and record the results")
    p.add_argument("--suite", default="all", help="names from 'list', or all, packages, parse (default all)")
    p.add_argument("--pattern", default="", help="only tests that match this regular expression; nothing is recorded")
    p.add_argument("--label", help="name of the result folder (default: the version)")
    p.add_argument("--baseline", metavar="LABEL", help="exit with 1 when a test that passes there does not pass now")
    p.add_argument("--resume", action="store_true", help="continue a run that was stopped")
    p.add_argument("--no-save", action="store_true", help="do not write to results/")
    p.add_argument("--causes", type=int, default=15, help="number of failure causes to print")
    p.set_defaults(call=run)
    p = sub.add_parser("show", parents=[common], help="run one test and print its script and output")
    p.add_argument("name", choices=[*suites.NAMES, "octave"])
    p.add_argument("test")
    p.set_defaults(call=show)
    p = sub.add_parser("selftest", parents=[common], help="check the harness itself on a program")
    p.set_defaults(call=selftest)
    p = sub.add_parser("compare", help="regressions and new passes between two result folders")
    p.add_argument("old")
    p.add_argument("new")
    p.add_argument("--limit", type=int, default=20)
    p.set_defaults(call=compare)
    p = sub.add_parser("report", help="write README.md tables, BEHAVIORS.md and the GAPS.md files")
    p.set_defaults(call=write_report)
    p = sub.add_parser("behaviors", parents=[common], help="run the small examples of single behaviors")
    p.add_argument("--pattern", default="", help="only examples that match this regular expression; nothing is recorded")
    p.add_argument("--label", help="name of the result folder (default: the version)")
    p.set_defaults(call=run_behaviors)
    p = sub.add_parser("usage", help="count the files of the packages that use each behavior")
    p.set_defaults(call=count_uses)
    p = sub.add_parser("list", help="print the names of the suites")
    p.set_defaults(call=lambda a: print("\n".join(EVERY)))
    p = sub.add_parser("update", help="move the pins of packages to their newest commits")
    p.add_argument("packages", nargs="+")
    p.set_defaults(call=lambda a: packages.update(a.packages))
    args = ap.parse_args()
    return args.call(args)
