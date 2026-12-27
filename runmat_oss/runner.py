"""Runs the tests of one suite, one process per test, and gives (status, message) for each."""
import concurrent.futures
import datetime
import json
import os
import pathlib
import platform
import re
import shutil
import subprocess
import threading

from . import octave, packages, process, suites, workarounds

HELPER = pathlib.Path(__file__).resolve().parent / "helpers" / "oss_assert.m"
STATUSES = ["PASS", "FAIL", "ERROR", "CRASH", "TIMEOUT", "MEMORY", "SKIP"]
PARSE = ["spinach", "chebfun", "matpower", "cosmomvpa", "moxunit", "ltfat", "unlocbox", "easyspin", "jsonlab", "pulseq",
         "yalmip", "cvx", "export_fig", "robotics", "fieldtrip", "eeglab", "spm12", "mtex"]
MISSING = re.compile(r"undefined (?:function|variable)|not (?:yet )?(?:supported|implemented|available)|unsupported|"
                     r"could not lower|unimplemented|cannot find function", re.I)

CATCH = """catch oss_e
  fprintf('\\n@ERR %s\\n', strrep(char(oss_e.message), char(10), ' '));
  try
    for oss_k = 1:min(2, numel(oss_e.stack))
      fprintf('@AT %s:%d\\n', char(oss_e.stack(oss_k).file), oss_e.stack(oss_k).line);
    end
  catch
  end
end
"""

CONFIG = """[package]
name = "oss-coverage"
version = "0.0.1"

[runtime.language]
compat = "matlab"

[runtime.telemetry]
enabled = false

[runtime.accelerate]
enabled = {gpu}

[runtime.plotting]
mode = "headless"
force_headless = true
"""


class Program:
    """The program under test: RunMat, or GNU Octave as a reference for the harness itself."""

    def __init__(self, path, label=None, gpu=False):
        self.path = str(pathlib.Path(shutil.which(path) or path).resolve())
        out = subprocess.run([self.path, "--version"], capture_output=True, text=True, errors="replace").stdout
        self.is_octave = out.startswith("GNU Octave")
        found = re.search(r"(?:version|runmat) (\d+\.\d+\.\d+[\w.+-]*)", out)
        if not found:
            raise SystemExit(f"{path}: '--version' prints no version")
        self.version = found[1]
        self.label = label or ("octave-" if self.is_octave else "v") + self.version
        self.gpu = gpu

    def command(self, script):
        if self.is_octave:
            return [self.path, "--norc", "--quiet", "--no-gui", "--no-history", str(script)]
        return [self.path, "run", str(script)]


class Run:
    def __init__(self, program, work, options):
        self.program, self.options = program, options
        self.work = pathlib.Path(work).resolve()
        self.work.mkdir(parents=True, exist_ok=True)
        (self.work / "home").mkdir(exist_ok=True)
        config = self.work / "config" / "runmat.toml"
        config.parent.mkdir(exist_ok=True)
        config.write_text(CONFIG.format(gpu="true" if program.gpu else "false"))
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("RUNMAT_")}
        self.env.update(HOME=str(self.work / "home"), RUNMAT_CONFIG=str(config), RUNMAT_TELEMETRY_ENABLED="0",
                        MallocLargeCache="0", NO_COLOR="1")
        self.lock, self.count = threading.Lock(), 0

    def clean(self, text):
        """One line without the folders of this computer."""
        text = " ".join(text.split())
        for folder, name in ((self.work, "<work>"), (packages.STORE, "<store>"), (pathlib.Path.home(), "<home>")):
            text = text.replace(f"/private{folder}", name).replace(str(folder), name)
        return re.sub(r"<work>/(?:tests|root)/(?:\d+/)?", "", text)[:300]

    def execute(self, script, command=None, name="run_test.m", files={}):
        """Run a script in a folder of its own."""
        with self.lock:
            self.count += 1
            folder = self.work / "tests" / str(self.count)
        shutil.rmtree(folder, ignore_errors=True)
        folder.mkdir(parents=True)
        (folder / "tmp").mkdir()
        file = folder / name
        for other, data in files.items():
            (folder / other).parent.mkdir(parents=True, exist_ok=True)
            (folder / other).write_bytes(data)
        if isinstance(script, pathlib.Path):
            file.write_bytes(workarounds.change(self.options.workaround, script.read_bytes(), script.stem))
        else:
            body, _, functions = script.partition("<<functions>>")
            # Octave defines the functions of a script when it comes to them, so they go first there.
            file.write_text(f"1;\n{functions}\n{body}" if self.program.is_octave else body + functions)
            if "oss_assert" in script:
                shutil.copy(HELPER, folder)
        process.wait_for_memory(self.options.min_free)
        try:
            return process.run(command(file) if command else self.program.command(file), folder,
                               {**self.env, "TMPDIR": str(folder / "tmp")}, self.options.cpu, self.options.memory * 1e9)
        finally:
            if not self.options.keep:
                shutil.rmtree(folder, ignore_errors=True)

    def classify(self, r):
        """The status and message of a test script from its last marker line."""
        if r.limit:
            return r.limit, f"stopped at the limit of {self.options.cpu} s" if r.limit == "TIMEOUT" else \
                f"stopped at the limit of {self.options.memory:g} GB"
        found = re.findall(r"^@(PASS|SKIP|FAIL|ERR|RAISED)\b ?(.*)", r.out, re.M)
        panic = re.search(r"panicked at .*?(?:\n.*)?", r.err)
        if found and not (r.code < 0 or panic):
            kind, message = found[-1]
            places = re.findall(r"^@AT (.*)", r.out, re.M)
            if kind == "ERR" and places:
                message += " < " + " < ".join(re.sub(r".*/", "", p) for p in places[:2])
            return {"ERR": "ERROR"}.get(kind, kind), self.clean(message)
        if panic:
            return "CRASH", self.clean("panic: " + panic[0])
        if r.code < 0:
            return "CRASH", f"signal {-r.code}: " + self.clean(r.err[-200:])
        error = re.search(r"^error: (.*)", r.err + "\n" + r.out, re.M)
        if error:
            return "ERROR", self.clean(error[1])
        return "CRASH", f"exit {r.code}, no result: " + self.clean((r.err or r.out)[-200:])

    def many(self, name, tests, one):
        """Run one(test) for all tests in parallel. The partial file makes --resume possible."""
        partial = self.work / f"{name}.partial.jsonl"
        rows = {}
        if self.options.resume and partial.exists():
            for line in partial.read_text().splitlines():
                test, result = json.loads(line)
                rows[test] = result
        todo = [t for t in tests if t not in rows]
        with open(partial, "a" if rows else "w") as log, \
                concurrent.futures.ThreadPoolExecutor(self.options.jobs) as pool:
            futures = {pool.submit(one, t): t for t in todo}
            for n, f in enumerate(concurrent.futures.as_completed(futures), 1):
                rows[futures[f]] = f.result()
                log.write(json.dumps([futures[f], rows[futures[f]]]) + "\n")
                log.flush()
                if n % max(1, len(todo) // 4) == 0:
                    good = sum(r[0][0] == "PASS" for r in rows.values())
                    print(f"  {name}: {len(rows)} of {len(tests)}, {good} pass", flush=True)
        return rows

    def copy(self, names):
        root = self.work / "root"
        shutil.rmtree(root, ignore_errors=True)
        root.mkdir()
        packages.fetch(names)
        removed = {n: packages.copy(n, root / n, self.options.skip_mathworks) for n in names}
        for w in self.options.workaround:
            print(f"  {names[0]}: {w} changes {workarounds.apply(w, root)} files", flush=True)
        return root, removed

    def package(self, name):
        """The own tests of a package."""
        suite = suites.load(name)
        root, removed = self.copy(suite.PACKAGES)
        note = suite.prepare(root, lambda n, text: self.execute(text.replace("<<root>>", str(root)))) \
            if hasattr(suite, "prepare") else None
        tests = [t for t in suite.find_tests(root) if re.search(self.options.pattern, t)]

        def one(test):
            why = suite.skipped(root, test) if hasattr(suite, "skipped") else None
            if why:
                return [["SKIP", why], {}]
            r = self.execute(self.package_script(suite, root, test))
            status, message = self.classify(r)
            checks = {}
            if hasattr(suite, "checks"):
                status, message, checks = suite.checks(root, test, status, message, r.out + "\n" + r.err)
            return [[status, message], {k: [s, self.clean(m)] for k, (s, m) in checks.items()}]

        results = {}
        for test, (result, checks) in self.many(name, tests, one).items():
            results[test] = result
            results.update({f"{test}/{' '.join(k.split())}": v for k, v in checks.items()})
        return results, {"files left out (MathWorks notice)": sum(removed.values()), **({"note": note} if note else {})}

    @staticmethod
    def package_script(suite, root, test):
        folder, _, last = test.rpartition("/")
        values = {"functions": "<<functions>>", "root": root, "name": last, "folder": folder,
                  **(suite.values(root, test) if hasattr(suite, "values") else {})}
        text = suite.SCRIPT + CATCH + "<<functions>>" + getattr(suite, "FUNCTIONS", "")
        return re.sub(r"<<(\w+)>>", lambda m: str(values[m[1]]), text)

    def octave_cases(self):
        packages.fetch(["octave"])
        found, excluded = octave.cases(packages.STORE / "octave", self.work)
        scripts = {k: (script.replace("<<catch>>", CATCH), pattern) for k, (script, pattern) in found.items()
                   if re.search(self.options.pattern, k)}
        return scripts, excluded

    def octave(self):
        """The test blocks of GNU Octave."""
        cases, excluded = self.octave_cases()

        def one(name):
            script, pattern = cases[name]
            status, message = self.classify(self.execute(script))
            if status == "RAISED":
                missing = MISSING.search(message) and not re.search("undefined|not supported|unsupported", pattern or "")
                status, message = ("ERROR", message) if missing else ("PASS", "")
            return [[status, message], {}]

        results = {k: v[0] for k, v in self.many("octave", list(cases), one).items()}
        return results, {"excluded": dict(excluded.most_common())}

    def parse(self, name):
        """Each file of a package alone through 'runmat check'; only errors of the parser and the compiler count."""
        packages.fetch([name])
        root = packages.STORE / name
        files = {p.relative_to(root).as_posix(): p for p in sorted(root.rglob("*.m"))
                 if p.is_file() and not p.is_symlink() and ".git" not in p.parts}
        left_out = [k for k, p in files.items() if packages.has_mathworks_notice(p)] if self.options.skip_mathworks else []
        for k in left_out:
            del files[k]

        def one(file):
            r = self.execute(files[file], lambda f: [self.program.path, "check", "--json", f.name], files[file].name)
            if r.limit:
                return [list(self.classify(r)), {}]
            try:
                report = json.loads(r.out[r.out.index("{"):])
            except ValueError:
                return [list(self.classify(r)), {}]
            for d in report["diagnostics"]:
                if d["severity"] == "error" and d["category"] in ("syntax", "compile"):
                    at = (d.get("primary") or {}).get("line", 0)
                    return [["FAIL", self.clean(f"{d['message']} < line {at}")], {}]
            return [["PASS", ""], {}]

        tests = [f for f in files if re.search(self.options.pattern, f)]
        results = {k: v[0] for k, v in self.many(f"parse-{name}", tests, one).items()}
        return results, {"files left out (MathWorks notice)": len(left_out)}

    def suite(self, name):
        if name.startswith("parse-"):
            results, extra = self.parse(name[6:])
        elif name == "octave":
            results, extra = self.octave()
        else:
            results, extra = self.package(name)
        names = [name[6:]] if name.startswith("parse-") else ["octave"] if name == "octave" else suites.load(name).PACKAGES
        info = {"program": f"{'octave' if self.program.is_octave else 'runmat'} {self.program.version}",
                "date": datetime.date.today().isoformat(), "platform": f"{platform.system()} {platform.machine()}",
                "limits": {"cpu_seconds": self.options.cpu, "memory_gb": self.options.memory},
                "gpu": self.program.gpu, "skip_mathworks": self.options.skip_mathworks,
                "workarounds": self.options.workaround,
                "pins": {n: packages.pins()[n][1] for n in names}, **extra}
        return results, info
