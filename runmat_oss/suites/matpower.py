"""MATPOWER (power systems): MP-Test counts the checks; a test passes when none failed and all planned checks ran."""
import re

PACKAGES = ["matpower"]
SOLVERS = re.compile("fmincon|minopf|tspopf|ipopt|knitro|bpmpd|clp|cplex|glpk|gurobi|highs|mosek|osqp|dc_ot|sdpopf|"
                     "insolvable|globalopt|pardiso")
LISTS = ["lib/t/test_matpower.m", "most/lib/t/test_most.m"]
FOLDERS = ["lib", "lib/t", "data", "mips/lib", "mips/lib/t", "mp-opt-model/lib", "mp-opt-model/lib/t", "mptest/lib",
           "mptest/lib/t", "most/lib", "most/lib/t", "most/examples"]

SCRIPT = "".join(f"addpath('<<root>>/matpower/{f}');\n" for f in FOLDERS) + """
global t_num_of_tests t_counter t_ok_cnt t_not_ok_cnt t_skip_cnt
try
  <<name>>(1);
  if t_not_ok_cnt == 0 && t_counter == t_num_of_tests && t_ok_cnt + t_skip_cnt == t_counter
    if t_ok_cnt > 0, fprintf('\\n@PASS\\n'); else, fprintf('\\n@SKIP all checks skipped\\n'); end
  else
    fprintf('\\n@FAIL %d of %d checks, %d planned\\n', t_not_ok_cnt, t_counter, t_num_of_tests);
  end
"""


def find_tests(root):
    names = []
    for path in LISTS:
        names += re.findall(r"^\s*tests\{end\+1\} = '(\w+)'", (root / "matpower" / path).read_text(), re.M)
    return sorted({n for n in names if not SOLVERS.search(n)})


def skipped(root, test):
    option = re.compile(r"^[^%\n]*mpoption\(.*'sopf\.", re.M)
    files = [root / "matpower" / f / f"{test}.m" for f in FOLDERS]
    if any(option.search(f.read_text(errors="replace")) for f in files if f.exists()):
        return "needs the solver c3sopf, which is not part of MATPOWER"
