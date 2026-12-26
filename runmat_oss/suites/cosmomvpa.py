"""CoSMoMVPA (neuroimaging) and MOxUnit (test framework): the real MOxUnit runs each test file."""

PACKAGES = ["cosmomvpa", "moxunit"]

SCRIPT = """addpath('<<root>>/moxunit/MOxUnit'); moxunit_set_path();
addpath(genpath('<<root>>/cosmomvpa/mvpa')); addpath(genpath('<<root>>/cosmomvpa/external'));
cd('<<root>>/<<folder>>/tests');
try
  oss_run_file(@<<name>>);
"""
FUNCTIONS = """
function oss_run_file(file)
  r = MOxUnitTestReport(0, fopen(tempname(), 'w')); r = run(file(), r); n = countTestOutcomes(r);
  bad = 0; ok = 0; first = '';
  for k = 1:n
    o = getTestOutcome(r, k);
    if ~isNonFailure(o)
      if bad == 0, first = [getName(getTest(o)) ': ' getSummaryContent(o)]; end
      bad = bad + 1;
    elseif isSuccess(o)
      ok = ok + 1;
    end
  end
  if bad > 0, fprintf('\\n@FAIL %d failed, %d passed; %s\\n', bad, ok, strrep(first, char(10), ' '));
  elseif ok > 0, fprintf('\\n@PASS\\n');
  elseif n > 0, fprintf('\\n@SKIP all tests skipped\\n');
  else, fprintf('\\n@ERR no test function found\\n'); end
end
"""


def find_tests(root):
    return [f"{p}/{t.stem}" for p in PACKAGES for t in sorted((root / p / "tests").glob("test_*.m"))]
