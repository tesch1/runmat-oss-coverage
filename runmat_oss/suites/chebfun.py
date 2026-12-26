"""Chebfun (computing with functions): a test returns a logical vector and passes when all its values are true."""

PACKAGES = ["chebfun"]

SCRIPT = """addpath('<<root>>/chebfun'); cd('<<root>>/chebfun/tests/<<folder>>');
warning('off', 'CHEBFUN:CHEBFUN:vertcat:join'); warning('off', 'CHEBFUN:CHEBOP2:chebop2:experimental');
try
  oss_r = <<name>>(); oss_r = double(oss_r(:));
  if all(oss_r), fprintf('\\n@PASS\\n');
  else, fprintf('\\n@FAIL checks %s\\n', sprintf('%d ', find(oss_r == 0))); end
"""


def find_tests(root):
    return [f"{t.parent.name}/{t.stem}" for t in sorted((root / "chebfun" / "tests").glob("*/test_*.m"))]
