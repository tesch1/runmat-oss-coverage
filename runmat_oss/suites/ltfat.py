"""LTFAT (time-frequency analysis) with UNLocBoX: a test returns the number of failed checks. No MEX files are used."""
import re
import shutil

PACKAGES = ["ltfat", "unlocbox"]

SCRIPT = """addpath('<<root>>/ltfat'); ltfatstart(0); addpath('<<root>>/ltfat/testing'); cd('<<root>>/ltfat/testing');
global LTFAT_TEST_TYPE
LTFAT_TEST_TYPE = '<<folder>>';
try
  oss_n = test_<<name>>();
  if oss_n == 0, fprintf('\\n@PASS\\n'); else, fprintf('\\n@FAIL %d checks\\n', oss_n); end
"""


def prepare(root, run_script):
    box = root / "ltfat" / "thirdparty" / "unlocbox"
    shutil.rmtree(box, ignore_errors=True)
    (root / "unlocbox").rename(box)


def find_tests(root):
    folder = root / "ltfat" / "testing"
    text = "\n".join(l for l in (folder / "test_all_ltfat.m").read_text().splitlines() if not l.lstrip().startswith("%"))
    todo, ignored = [re.findall(r"'(\w+)'", re.search(start + r"\s*=\s*\{(.*?)\}", text, re.S)[1])
                     for start in (r"tests_todo", r"definput\.keyvals\.ignore")]
    ignored = {re.sub("^test_", "", n) for n in ignored}
    names = sorted({n for n in todo if n not in ignored and (folder / f"test_{n}.m").exists()})
    return [f"{p}/{n}" for p in ("double", "single") for n in names]
