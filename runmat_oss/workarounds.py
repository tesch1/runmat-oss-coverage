"""Changes to the copy of a package that hide one known gap, to show the failures behind it. Never used by default."""
import re

OPENERS = {"function", "if", "for", "parfor", "while", "switch", "try", "spmd", "classdef", "properties", "methods",
           "events", "enumeration", "arguments"}
CLASS_BLOCKS = {"properties", "methods", "events", "enumeration", "arguments"}
TOKEN = re.compile(r"""(?P<cont>\.\.\.[^\n]*)|(?P<word>[A-Za-z]\w*)|(?P<num>\d[\w.]*)|(?P<nl>\n)|(?P<space>[ \t\r]+)|(?P<any>.)""")


def keywords(text):
    """(offset of the line, word) for each block keyword and each 'end' outside strings, comments and brackets."""
    found, depth, before, first, line, i = [], 0, "", True, 0, 0
    while i < len(text):
        if first:
            block = re.compile(r"[ \t]*%\{[ \t\r]*\n").match(text, i)
            if block:
                close = re.compile(r"^[ \t]*%\}[ \t\r]*$", re.M).search(text, block.end())
                i = close.end() if close else len(text)
                first = False
                continue
        m = TOKEN.match(text, i)
        kind, s = m.lastgroup, m[0]
        i = m.end()
        if kind == "space":
            before = before + " " if before else before
            continue
        if kind == "cont":
            i = min(i + 1, len(text))
            before = " "
            continue
        if kind == "nl":
            before, first, line = "", True, i
            continue
        if s == "%":
            i = text.find("\n", i)
            i = len(text) if i < 0 else i
            continue
        if s == '"' or (s == "'" and not re.search(r"[\w)\]}.']$", before)
                        and not (before.endswith(" ") and not depth and re.search(r"[)\]}.']\s*$", before))):
            string = re.compile(r"(?:[^\n%s]|%s%s)*%s?" % (s, s, s, s)).match(text, i)
            i = string.end()
            before, first = "s'", False
            continue
        if s in "([{":
            depth += 1
        elif s in ")]}":
            depth = max(0, depth - 1)
        elif kind == "word" and not depth and not before.endswith("."):
            following = re.compile(r"[ \t]*(=(?!=)|\(|\.)?").match(text, i)[1]
            starts = first or before.endswith((";", ",", ")", ") ")) or s == "end"
            if s == "end" or (s in OPENERS and following != "=" and starts and
                              (s not in CLASS_BLOCKS or (first and following != "."))):
                found.append((line, s))
        before, first = (before + s)[-4:], False
    return found


def function_end(text):
    """Add the 'end' of the functions to a file that has none; other files stay as they are."""
    words = keywords(text)
    functions = [line for line, w in words if w == "function"]
    classes = any(w == "classdef" for _, w in words)
    opened = sum(w != "end" and (classes or w not in CLASS_BLOCKS) for _, w in words)
    if classes or not functions or opened - sum(w == "end" for _, w in words) != len(functions):
        return text
    parts, last = [], 0
    for line in functions[1:]:
        parts.append(text[last:line])
        last = line
    parts.append(text[last:])
    return "".join(p + ("" if p.endswith("\n") else "\n") + "end\n" for p in parts)


def utf8(text):
    """Text that is not valid UTF-8 is ISO 8859-1; the bytes are given back as UTF-8."""
    try:
        text.encode("latin-1").decode("utf-8")
        return text
    except UnicodeDecodeError:
        return text.encode("utf-8").decode("latin-1")


SIGNATURE = re.compile(r"\A((?:[ \t\r]*(?:%[^\n]*)?\n)*[ \t]*function\b[ \t]*(?:(?:\[[^\]\n]*\]|\w+)[ \t]*=[ \t]*)?)([A-Za-z]\w*)")


def file_name(text, stem):
    """Give the first function of a function file the name of the file."""
    return SIGNATURE.sub(lambda m: m[1] + stem, text, count=1) if stem.isidentifier() else text


ALL = {"function-end": lambda text, stem: function_end(text), "utf8": lambda text, stem: utf8(text), "file-name": file_name}
SUFFIX = {"function-end": "-noend", "utf8": "+utf8", "file-name": "+file-name"}


def change(names, data, stem):
    """The bytes of one file after the named changes."""
    text = data.decode("latin-1")
    for name in names:
        text = ALL[name](text, stem)
    return text.encode("latin-1")


def apply(name, root):
    """Change all .m files below root; return the number of changed files."""
    count = 0
    for path in root.rglob("*.m"):
        if path.is_file() and not path.is_symlink():
            data = path.read_bytes()
            new = change([name], data, path.stem)
            if new != data:
                path.write_bytes(new)
                count += 1
    return count
