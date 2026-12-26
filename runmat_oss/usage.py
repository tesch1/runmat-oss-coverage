"""Counts the files of the packages that use the form of a behavior, to put the behaviors in order."""
import collections
import concurrent.futures
import re

from . import packages, runner, workarounds

NAMES = "besselj|bessely|besseli|besselk|besselh"
CODE = {  # behavior: pattern in a line of code without comment
    "axis-command-words": r"^\s*axis\s+(?:square|vis3d|image\s+\w|\w+\s+\w+)",
    "anonymous-varargin": r"@\([^)]*\)[^;]*\w\([^;()]*\{:\}[^)]*\)",
    "forward-all-outputs": r"\[varargout\{1:[^}]*\}\]\s*=",
    "output-into-cell-element": r"^\s*\[[^\]=]*\w\{\w+\}[^\]=]*\]\s*=[^=]",
    "outputs-without-comma": r"^\s*\[\s*[A-Za-z]\w*(?:\s+[A-Za-z]\w*)+\s*\]\s*=[^=]",
    "empty-output-list": r"^\s*function\s*\[\s*\]\s*=",
    "end-in-nested-brackets": r"\w[({]\[[^\]()=]*\bend\b[^\]()=]*\][)}]",
    "keyword-field-names": r"\w\.(?:import|end|if|for|function|properties|methods|events|global|switch|case|while)\b(?!\s*\()",
    "superclass-method-in-own-file": r"\b\w+@\w+\(",
    "index-with-colon-text": r"""=\s*\{?\s*':'|\{':'\}|repmat\(\{':'\}""",
    "rand-state": r"""\brandn?\(\s*'(?:state|seed|twister)'""",
    "bessel-functions": rf"\b(?:{NAMES})\(",
    "class-tests-of-numbers": r"\b(?:isinteger|isfloat|isstruct|cast)\(",
    "matrix-exponential": r"\b(?:expm|logm|orth)\(",
    "coordinate-transforms": r"\b(?:cart2pol|pol2cart|cart2sph|sph2cart)\(",
    "names-of-the-system": r"\b(?:filesep|pathsep|mexext|ispc)\b(?!\()",
    "which-program": r"\b(?:ver|version|computer)\b\s*(?:\(|;|\))",
    "java-calls-can-fail": r"\b(?:usejava|javachk|javaaddpath|java\.\w+)",
    "unused-file-with-java-or-library-call": r"\b(?:usejava|java(?:add|rm|class)path|javaMethod|javaObject|calllib|loadlibrary)\b",
    "end-with-expanded-index": r"\w\((?:[^()=]*\bend\b[^()=]*,[^()=]*\{:\}|[^()=]*\{:\}[^()=]*,[^()=]*\bend\b)[^()=]*\)",
    "outputs-into-cell-list": r"^\s*\[[^\]=]*\{[^}\]=]*:[^}\]=]*\}[^\]=]*\]\s*=[^=]",
    "import-package": r"^\s*import\s+\w+\.",
    "eval-with-second-text": r"\beval\(\s*'(?:[^']|'')*'\s*,|\beval\(\s*\w+\s*,",
    "input-parser": r"\binputParser\b", "assign-to-all-elements": r"^\s*\[\s*\w+(?:\([^)]*\))?\.\w+\s*\]\s*=[^=]",
    "regexp-names": r"\bregexpi?\(.*'names'", "last-error": r"\b(?:lasterr|lasterror)\b",
    "nargin-of-function": r"\bnarg(?:in|out)\s*\(", "strsplit-options": r"\bstrsplit\(.*,.*,",
    "old-style-class": r"=\s*class\(\s*\w+\s*,", "grow-from-nothing": r"\w\(end\s*\+\s*1\)\.\w+",
    "fullfile-empty-part": r"\bfullfile\(", "char-results": r"\bstrsplit\(", "load-nested-values": r"=\s*load\(",
    "function-as-statement": r"^[ \t]*(?:startup|setup|install|define_constants|tic|toc|init)\w*;?[ \t]*$",
    "varargin-through-path": r"^\s*function\b.*\bvarargin\b",
}
PATTERNS = {k: re.compile(v, re.M) for k, v in CODE.items()}
BLOCK = re.compile(r"^[ \t]*%\{[ \t\r]*\n.*?^[ \t]*%\}[ \t\r]*$", re.M | re.S)
STRING = re.compile(r"(?<![\w)\]}.'])'(?:[^'\n]|'')*'")


def without_comment(line):
    """The line up to the first % outside a string."""
    if "%" not in line:
        return line
    masked = STRING.sub(lambda m: "x" * len(m[0]), line)
    at = masked.find("%")
    return line if at < 0 else line[:at]


def forms(path):
    """The names of the behaviors that a file uses."""
    data = path.read_bytes()
    text = data.decode("latin-1")
    found = set()
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        found.add("source-latin1")
    if workarounds.function_end(text) != text:
        found.add("function-without-end")
    code = "\n".join(map(without_comment, BLOCK.sub("", text).splitlines()))
    found.update(k for k, p in PATTERNS.items() if p.search(code))
    m = re.match(r"\s*function\b\s*(?:[^=(\n]*=\s*)?([\w.]+)", code)
    if m and m[1].split(".")[-1] != path.stem:
        found.add("function-name-from-file")
    parent = path.parent.name
    if parent.startswith("@"):
        found.add("class-folder-on-path")
    return found


def package_files(name):
    return [p for p in (packages.STORE / name).rglob("*.m") if p.is_file() and not p.is_symlink()
            and ".git" not in p.parts and not packages.has_mathworks_notice(p)]


def count(jobs=4):
    """{package: {"files": n, "uses": {behavior: n}}}"""
    packages.fetch(runner.PARSE)
    table = {}
    with concurrent.futures.ProcessPoolExecutor(jobs) as pool:
        for name in runner.PARSE:
            files = package_files(name)
            uses = collections.Counter(f for found in pool.map(forms, files, chunksize=50) for f in found)
            table[name] = {"files": len(files), "uses": dict(sorted(uses.items()))}
            print(f"  {name}: {len(files)} files", flush=True)
    return table
