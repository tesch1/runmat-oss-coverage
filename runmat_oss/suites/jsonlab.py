"""JSONLab (JSON and binary data): the groups of its three runners, and each check that a group prints."""
import re

PACKAGES = ["jsonlab"]
RUNNERS = {"main": "run_jsonlab_test", "nifti": "run_jnifty_test", "units": "run_jsonlab_unit_test"}
FUZZ = "oss_r = test_jsonlab_fuzz('iterations', 20); " \
       "if ~(oss_r.failed == 0 && oss_r.errors == 0 && oss_r.passed > 0), error('the fuzz test failed'); end"

SCRIPT = """addpath('<<root>>/jsonlab'); cd('<<root>>/jsonlab/test');
try
  <<call>>;
  fprintf('\\n@PASS\\n');
"""


def find_tests(root):
    names = []
    for kind, file in RUNNERS.items():
        text = (root / "jsonlab" / "test" / f"{file}.m").read_text()
        groups = re.findall(r"^if \(ismember\('(\w+)', tests\)", text, re.M)
        names += [f"{kind}/{g}" for g in dict.fromkeys(groups) if g not in RUNNERS]
    return names + ["fuzz"]


def values(root, test):
    kind, _, group = test.partition("/")
    return {"call": FUZZ if test == "fuzz" else f"{RUNNERS[kind]}({{'{group}'}})"}


def checks(root, test, status, message, output):
    """A check that expects an error does not pass when the error only says that a function is missing."""
    if test == "fuzz":
        return status, message, {}
    found = {}
    for ok, bad in re.findall(r"^(?:Testing |  )(\S.*): ok$|^Warning: Test (.*?): failed", output, re.M):
        name = " ".join((ok or bad).split())
        failed = bad or re.search(r"Undefined function|not supported|Could not lower", name)
        name = re.sub(r"^((?:jdatadecode|load(?:yaml|bj|json|msgpack)) .*?): .*", r"\1", name)
        if failed or name not in found:
            found[name] = ("FAIL", "the check failed") if failed else ("PASS", "")
    wrong = sum(s != "PASS" for s, _ in found.values())
    if status == "PASS" and wrong:
        status, message = "FAIL", f"{wrong} of {len(found)} checks"
    elif status == "PASS" and not found:
        status, message = "ERROR", "no check ran"
    return status, message, found
