"""The test suite of GNU Octave: extraction of the %! blocks, translation to MATLAB, and exclusion."""
import collections
import pathlib
import re
import shutil

HERE = pathlib.Path(__file__).resolve().parent

# Octave spellings with the same meaning in MATLAB are translated; other Octave-only syntax excludes the test.
OCTAVE_END_KEYWORDS = {"endif", "endwhile", "endfor", "endfunction", "endswitch", "end_try_catch", "endparfor"}
OCTAVE_KEYWORDS = {"end_unwind_protect", "unwind_protect", "unwind_protect_cleanup", "do", "until", "endspmd"}
OCTAVE_OPERATORS = ["++", "--", "+=", "-=", "*=", "/=", "^=", "|=", "&="]
OCTAVE_ELEMENT_OPERATORS = [".*=", "./=", ".\\=", ".^="]


def octave_only_names():
    names = set()
    for line in (HERE / "octave_only.txt").read_text().splitlines():
        if not line.startswith("#"):
            names.update(line.split())
    return names


def not_matlab_cases():
    """Case ids whose expected result differs in MATLAB, from not_matlab.txt ("<id>  # reason")."""
    found = (re.match(r"([^#\s]\S*)\s+#\s*(.*)$", line) for line in (HERE / "not_matlab.txt").read_text().splitlines())
    return {m[1]: m[2] for m in found if m}


def translate(code):
    """Return (MATLAB code, identifiers, set of reasons the code is not MATLAB) for Octave or MATLAB source text."""
    # A statement such as x *= -1; is x = x * (-1);
    code = re.sub(r"(?m)^(\s*)([A-Za-z_]\w*)\s*([-+*/^|&])=(?!=)\s*([^\n;#%]+);[ \t]*$", r"\1\2 = \2 \3 (\4);", code)
    out, idents, reasons = [], [], set()
    i, n = 0, len(code)
    prev = ""  # last significant character outside strings and comments
    stack = []  # open brackets; "@" marks the parameter list of an anonymous function
    assigns, commented = 0, False
    while i < n:
        c = code[i]
        two = code[i:i + 2]
        if c == "\n" or (c in ";," and not stack):
            assigns = 0
            if c == "\n" and stack and stack[-1] in "(@g" and not commented:
                out.append(" ...")
            commented = False
            prev = c if c != "\n" else ""
            out.append(c)
            i += 1
            continue
        if c in " \t\r":
            out.append(c)
            i += 1
            continue
        if c in "#%":
            j = code.find("\n", i)
            j = n if j < 0 else j
            commented = bool(stack) and stack[-1] in "(@g"
            out.append(("... %" if commented else "%") + code[i + 1:j])
            i = j
            continue
        if c == '"':
            j = i + 1
            while j < n and code[j] != '"' and code[j] != "\n":
                j += 2 if code[j] == "\\" and code[j + 1:j + 2] != '"' else 1
            text = code[i:j + 1]
            if "\\" in text:
                reasons.add("double-quoted string")
                out.append(text)
            else:  # an Octave double-quoted string without escapes is a char array
                out.append("'" + text[1:-1].replace("'", "''") + "'")
            i = j + 1
            prev = "s"
            continue
        if c == "'" and not (prev.isalnum() or prev in "_)]}.'s"):
            j = i + 1
            while j < n and code[j] != "\n":
                if code[j] == "'":
                    if code[j + 1:j + 2] == "'":
                        j += 2
                        continue
                    break
                j += 1
            out.append(code[i:j + 1])
            i = j + 1
            prev = "s"
            continue
        if c.isalpha() or c == "_":
            j = i
            while j < n and (code[j].isalnum() or code[j] == "_"):
                j += 1
            word = code[i:j]
            if prev != ".":
                idents.append(word)
                if word in OCTAVE_KEYWORDS:
                    reasons.add("keyword " + word)
                if word in OCTAVE_END_KEYWORDS:
                    word = "end"
                if word == "assert":
                    word = "oss_assert"
            out.append(word)
            prev = "a"
            i = j
            continue
        if c.isdigit():
            j = i
            while j < n and (code[j].isalnum() or code[j] in "._"):
                if code[j] == "." and code[j + 1:j + 2] in ("*", "/", "\\", "^", "'"):
                    break
                j += 1
            if "_" in code[i:j]:
                reasons.add("digit separator")
            out.append(code[i:j])
            prev = "0"
            i = j
            continue
        if two in OCTAVE_OPERATORS:
            reasons.add("operator " + two)
        if code[i:i + 3] in OCTAVE_ELEMENT_OPERATORS and code[i + 3:i + 4] != "=":
            reasons.add("operator " + code[i:i + 3])
        if code[i:i + 3] == ".**":
            out.append(".^")
            prev = "^"
            i += 3
            continue
        if two in ("**", "!="):
            out.append("^" if two == "**" else "~=")
            prev = "="
            i += 2
            continue
        if c == "!":
            c = "~"
        if c in "([{":
            # "g" marks parentheses that group an expression
            stack.append("@" if c == "(" and prev == "@" else "g" if c == "(" and prev and prev in "=|&~<>+-*/" else c)
        elif c in ")]}":
            opened = stack.pop() if stack else ""
            if c == ")" and opened != "@" and code[i + 1:i + 2] in ("(", "{"):
                reasons.add("indexing a call result")
        elif c == "'" and code[i + 1:i + 2] == "(" and not (stack and stack[-1] in "[{"):
            reasons.add("indexing a call result")
        elif c == "=" and two != "==" and prev not in "=~<>!" and stack and stack[-1] in "@g":
            reasons.add("default parameter value" if stack[-1] == "@" else "assignment in an expression")
        elif c == "=" and two != "==" and prev == "]" and stack:
            reasons.add("assignment in an expression")
        elif c == "=" and two != "==" and prev not in "=~<>!" and not stack:
            assigns += 1
            if assigns > 1:
                reasons.add("chained assignment")
        if two in ("==", "~=", "<=", ">=", "&&", "||", ".*", "./", ".^", ".'", ".\\"):
            out.append(two)
            prev = two[1]
            i += 2
            continue
        out.append(c)
        prev = c
        i += 1
    return "".join(out), idents, reasons


def exclusion(code, banned):
    """Return (translated code, reason or None)."""
    code, idents, reasons = translate(code)
    if re.search(r"\bfunction\b[^\n]*\([^)\n]*=", code):
        reasons.add("default parameter value")
    if "Octave:" in code:
        reasons.add("Octave-specific identifier")
    defined = set(re.findall(r"\bfunction\s+(?:\[?[\w\s,~]*\]?\s*=\s*)?(\w+)", code))
    defined |= set(re.findall(r"(?:^|[;,\n]|\bfor)\s*(\w+)\s*(?:\([^)\"']*\))?\s*=(?!=)", code))
    # I is the imaginary unit unless the code gives it a value or uses it as an argument or in a text.
    if "I" in idents and "I" not in defined and not re.search(
            r"@\([^)]*\bI\b|\[[^\]\n]*\bI\b[^\]\n]*\]\s*=(?!=)|['\"][^'\"\n]*\bI\b[^'\"\n]*['\"]|\bI\s*[({.]|function[^\n]*\bI\b", code):
        code = re.sub(r"\bI\b", "1i", code)
        idents = [name for name in idents if name != "I"]
    for name in idents:
        if (name.startswith("__") or name in banned) and name not in defined:
            reasons.add("function " + name)
            break
    return code, (sorted(reasons)[0] if reasons else None)


OCTAVE_SKIP_DIRS = ("scripts/deprecated/", "scripts/legacy/", "scripts/pkg/", "scripts/testfun/", "scripts/help/",
                    "scripts/gui/", "scripts/prefs/", "scripts/java/", "scripts/web/", "scripts/startup/")


def octave_blocks(text):
    blocks = []
    for lineno, line in enumerate(text.splitlines(), 1):
        if not line.startswith("%!"):
            continue
        m = re.match(r"%!([a-z_]+)(.*)$", line)
        if m:
            blocks.append([lineno, m.group(1), m.group(2).strip(), []])
        elif blocks:
            blocks[-1][3].append(line[3:] if line.startswith("%! ") else line[2:])
    return blocks


def split_error_pattern(s):
    """Split the text of an %!error block into (expected message or identifier, code)."""
    s, pattern = s.strip(), ""
    if s.startswith("<"):
        end = s.find(">")
        pattern, s = (s[1:end], s[end + 1:]) if end >= 0 else (s[1:], "")
    s = s.strip()
    m = re.match(r"id=\S+\s*", s)
    return (pattern + " " + m.group().strip(), s[m.end():]) if m else (pattern, s)


def assigns(code, name):
    """Whether code has an assignment to a variable, its elements or fields, alone or in a list of outputs."""
    x = re.escape(name)
    return re.search(rf"(?m)(^|[;,])\s*{x}\b[^=\n;]*(?<![~!<>])=[^=]|\[[^\]\n]*\b{x}\b[^\]\n]*\]\s*=[^=]", code) is not None


def function_name(f):
    m = re.match(r"function\s+(?:\[?[\w\s,~]*\]?\s*=\s*)?(\w+)", f)
    return m.group(1) if m else None


def used_functions(code, functions):
    """The %!function blocks (name -> latest definition) that code calls, directly or through other functions."""
    named = dict(functions)
    used, todo = [], [code]
    while todo:
        words = set(re.findall(r"\w+", todo.pop()))
        for name in list(named):
            if name in words:
                used.append(named.pop(name))
                todo.append(used[-1])
    return "\n".join(used)


HELPERS = {}


def helper_path(folder, root, work):
    """An addpath command for a translated copy of the .m and .mat files beside a .tst file, or nothing without such files."""
    if folder in HELPERS:
        return HELPERS[folder]
    HELPERS[folder] = ""
    files = [f for f in folder.rglob("*.m") if f.is_file()]
    if files and folder != root / "test" and folder.name != "help-name-forms":
        copy = work / "helpers" / folder.name
        for f in files:
            code = translate(f.read_text(errors="replace"))[0]
            code = re.sub(r"(?m)^(\s*|.*[;,]\s*)end(function|if|for|while|switch|classdef|properties|methods|enumeration|"
                          r"events|arguments|parfor|spmd|_try_catch)\b", r"\1end", code)
            code = re.sub(r"!=", "~=", code)
            code = re.sub(r"!(?=[\w(\[ ])", "~", code)
            target = copy / f.relative_to(folder)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(code)
        for f in folder.rglob("*.mat"):
            target = copy / f.relative_to(folder)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(f, target)
        HELPERS[folder] = f"addpath('{copy}');\n"
    return HELPERS[folder]




def ok_script(shared, code, functions):
    return f"try\n{shared}\n{code}\n  fprintf('\\n@PASS\\n');\n<<catch>>\n<<functions>>\n{functions}\n"


def error_script(shared, code, functions):
    """The setup is outside the tested code, so that an error of the setup is not the expected error."""
    return (f"oss_ready = 0;\ntry\n{shared}\n  oss_ready = 1;\n<<catch>>\nif oss_ready\ntry\n{code}\n"
            f"  fprintf('\\n@FAIL no error is raised\\n');\ncatch oss_e\n"
            f"  fprintf('\\n@RAISED %s\\n', strrep(char(oss_e.message), char(10), ' '));\nend\nend\n<<functions>>\n{functions}\n")


def cases(root, work):
    """Return ({case id: (script, expected message or None)}, excluded cases by reason)."""
    HELPERS.clear()
    banned, differs = octave_only_names(), not_matlab_cases()
    found, excluded = {}, collections.Counter()
    files = sorted([*root.glob("scripts/**/*.m"), *root.glob("liboctinterp/**/*.cc"), *root.glob("test/**/*.tst"),
                    *root.glob("test/**/*.m")])
    for path in files:
        rel = path.relative_to(root).as_posix()
        text = path.read_text(errors="replace") if path.is_file() else ""
        if "%!" not in text:
            continue
        file_reason = None
        if rel.startswith(OCTAVE_SKIP_DIRS):
            file_reason = "Octave-only directory"
        elif path.suffix == ".m" and (path.stem in banned or path.stem.startswith("__")):
            file_reason = "Octave-only function"
        functions, last, shared, names = {}, None, "", []
        for line, kind, rest, body in octave_blocks(text):
            body = "\n".join(body)
            if kind == "function":
                last = function_name("function " + rest)
                if last:
                    functions[last] = f"function {rest}\n{body}"
                continue
            if kind == "endfunction":
                if last in functions:
                    functions[last] += "\nend\n"
                continue
            if kind == "shared":
                names = [x.strip() for x in rest.split(",") if x.strip()]
                shared = "".join(f"{x} = [];\n" for x in names) + body + "\n"
                continue
            if kind not in ("test", "assert", "error", "warning"):
                excluded[f"%!{kind} block"] += 1
                continue
            tag = re.match(r"<(\*?)\d+>\s*", rest) if kind in ("test", "assert") else None
            if tag and not tag[1]:
                excluded["known open Octave bug"] += 1
                continue
            rest = rest[tag.end():] if tag else rest
            pattern = None
            block = f"{rest}\n{body}"
            if kind == "assert":
                block = "assert " + block
            elif kind in ("error", "warning"):
                text_, block = split_error_pattern(block)
                pattern = text_ if kind == "error" else None
            helpers = used_functions(shared + block, functions)
            reason = exclusion(f"{shared}{block}\n{helpers}", banned)[1]
            name = f"{rel}:{line}"
            if file_reason or reason:
                reason = file_reason or reason
                excluded["Octave-only function" if reason.startswith("function ") else reason] += 1
            elif name in differs:
                excluded["the MATLAB result differs (not_matlab.txt)"] += 1
            else:
                path_ = helper_path(path.parent, root, work) if rel.startswith("test/") and path.suffix == ".tst" else ""
                parts = [exclusion(x, banned)[0] if x.strip() else "" for x in (shared, block, helpers)]
                make = error_script if kind == "error" else ok_script
                found[name] = (path_ + make(*parts), pattern)
            # A block that assigns to a shared variable changes it for the later blocks; its other variables end with it.
            if (kind in ("test", "assert") and any(assigns(block, x) for x in names) and
                    not exclusion(block, banned)[1] and not re.search(r"\.[*/^\\]=", block)):
                shared += f"try\n{block}\ncatch\nend\nclearvars -except {' '.join(names)}\n"
    return found, excluded


def group(name):
    """The row of a case in the report: the first two folders of its path."""
    return re.sub(r"^test/.*", "test", "/".join(name.split(":", 1)[0].split("/")[:-1][:2]))
