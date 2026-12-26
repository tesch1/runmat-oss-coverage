"""Pulseq (MRI sequences): each file runs its own test functions; each function that completes counts too."""
import re

PACKAGES = ["pulseq"]

SCRIPT = """addpath(genpath('<<root>>/pulseq/matlab')); cd('<<root>>/pulseq/tests');
try
  if exist('functiontests')
    oss_r = run(<<name>>()); oss_n = 0;
    for oss_k = 1:numel(oss_r)
      if oss_r(oss_k).Passed, fprintf('\\nTest function %s completed successfully\\n', char(oss_r(oss_k).Name));
      else, oss_n = oss_n + 1; end
    end
    if oss_n > 0, fprintf('\\n@FAIL %d of %d test functions\\n', oss_n, numel(oss_r)); else, fprintf('\\n@PASS\\n'); end
  else
    <<name>>
    fprintf('\\n@PASS\\n');
  end
"""


def find_tests(root):
    return [f.stem for f in sorted((root / "pulseq" / "tests").glob("test*.m"))]


def checks(root, test, status, message, output):
    text = (root / "pulseq" / "tests" / f"{test}.m").read_text(errors="replace")
    done = set(re.findall(r"Test function (?:\w+/)?(\w+) completed successfully", output))
    if status == "PASS" and not done:
        status, message = "ERROR", "no test function reports a result"
    names = [n for n in re.findall(r"^\s*function\s+(test\w+)\s*\(", text, re.M) if n != test]
    return status, message, {n: ("PASS", "") if n in done else ("ERROR", "did not complete") for n in names}
