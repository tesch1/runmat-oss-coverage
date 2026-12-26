"""EasySpin (EPR spectroscopy): a test gets options and reference data and passes when all returned values are true."""
import re

PACKAGES = ["easyspin"]
COMPILE = """cd('<<root>>/easyspin/easyspin/private'); oss_f = dir('*.c');
for oss_k = 1:numel(oss_f)
  try, mex(oss_f(oss_k).name, '-Dbit64', '-silent'); fprintf('\\n@OK %s\\n', oss_f(oss_k).name);
  catch oss_e, fprintf('\\n@BAD %s: %s\\n', oss_f(oss_k).name, char(oss_e.message)); end
end
"""

SCRIPT = """addpath('<<root>>/easyspin/easyspin'); cd('<<root>>/easyspin/tests');
try
  oss_o = struct('Display', false, 'Regenerate', false, 'Verbosity', 0);
  oss_d = []; oss_f = 'data/<<name>>.mat';
  if exist(oss_f, 'file'), oss_d = load(oss_f, 'data'); oss_d = oss_d.data; end
  <<call>>;
  if isempty(oss_r), fprintf('\\n@SKIP the test returns no value\\n');
  elseif all(double(oss_r(:))), fprintf('\\n@PASS\\n');
  else, fprintf('\\n@FAIL subtests %s\\n', sprintf('%d ', find(double(oss_r(:)) == 0))); end
"""


def prepare(root, run_script):
    out = run_script("compile", COMPILE).out
    return f"MEX files: {len(re.findall('^@OK ', out, re.M))} compiled, {len(re.findall('^@BAD ', out, re.M))} failed"


def find_tests(root):
    return sorted(f.stem for f in (root / "easyspin" / "tests").glob("*_*.m"))


def values(root, test):
    """The call follows the numbers of inputs and outputs of the test, as in the package's own runner."""
    text = (root / "easyspin" / "tests" / f"{test}.m").read_text(errors="replace")
    m = re.search(r"^\s*function\s+(?:(\[[^\]]*\]|\w+)\s*=\s*)?\w+\s*(?:\(([^)]*)\))?", text, re.M)
    outputs, inputs = (len(re.findall(r"[\w~]+", x or "")) for x in (m[1], m[2])) if m else (1, 0)
    if inputs == 2 and outputs == 2:
        return {"call": f"[oss_r, oss_x] = {test}(oss_o, oss_d)"}
    return {"call": f"oss_r = {test}()" if inputs == 0 else f"oss_r = {test}(oss_o)"}
