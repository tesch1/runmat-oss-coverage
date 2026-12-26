"""Spinach (spin dynamics): a test function returns a structure and passes when its field 'failures' is empty."""
import re

PACKAGES = ["spinach"]

SCRIPT = """R = '<<root>>/spinach';
addpath(genpath([R '/etc'])); addpath(genpath([R '/experiments']));
addpath(genpath([R '/interfaces'])); addpath(genpath([R '/kernel']));
addpath([R '/tests']); addpath([R '/tests/kernel']); addpath([R '/tests/interfaces']); addpath([R '/tests/lib']);
try
  oss_r = <<name>>();
  if isempty(oss_r.failures), fprintf('\\n@PASS\\n');
  else, fprintf('\\n@FAIL %s\\n', char(oss_r.failures{1})); end
"""


def prepare(root, run_script):
    # The checks for the MATLAB release and for folders of installed toolboxes do not apply to another program.
    startup = root / "spinach" / "kernel" / "integrity" / "existentials.m"
    text, found = re.subn(r"% Global Matlab release\n.*?(?=% List top level)", "", startup.read_text(), flags=re.S)
    if not found:
        raise SystemExit("spinach: existentials.m has changed; adapt the adapter")
    startup.write_text(text)
    for cache in (root / "spinach" / "kernel" / "cache").glob("*.mat"):
        cache.unlink()


def find_tests(root):
    files = [t for sub in ("kernel", "interfaces") for t in sorted((root / "spinach" / "tests" / sub).glob("test_*.m"))]
    return [t.stem for t in files if not t.read_text(errors="replace").startswith("% Test: manual")]
