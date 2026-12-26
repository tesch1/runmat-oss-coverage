"""Fetches the packages at their pinned commits and makes the copies in which the tests run."""
import os
import pathlib
import re
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PINS = ROOT / "packages.txt"
STORE = pathlib.Path(os.environ.get("RUNMAT_OSS_EXTERNAL", ROOT / ".external")).resolve()
MATHWORKS = re.compile(rb"copyright[^\n]*math\s?works", re.I)
SOURCES = {".m", ".c", ".cc", ".cpp", ".h", ".hpp", ".f", ".f90", ".tlc", ".tst"}


def pins():
    table = {}
    for line in PINS.read_text().splitlines():
        f = line.split("#", 1)[0].split()
        if f:
            table[f[0]] = (f[1], f[2])
    return table


def git(path, *args):
    return subprocess.run(["git", "-C", str(path), *args], check=True, text=True, capture_output=True).stdout.strip()


def fetch(names):
    for name in names:
        url, commit = pins()[name]
        path = STORE / name
        if not (path / ".git").exists():
            path.mkdir(parents=True, exist_ok=True)
            git(path, "init", "-q")
            git(path, "remote", "add", "origin", url)
        head = subprocess.run(["git", "-C", str(path), "rev-parse", "-q", "--verify", "HEAD"], text=True,
                              capture_output=True).stdout.strip()
        if head != commit:
            print(f"fetch {name} @ {commit[:10]}", flush=True)
            git(path, "fetch", "-q", "--depth", "1", "origin", commit)
            git(path, "checkout", "-q", "--force", "FETCH_HEAD")


def update(names):
    """Move the pins to the newest commits."""
    text = PINS.read_text()
    for name in names:
        url, commit = pins()[name]
        new = subprocess.run(["git", "ls-remote", url, "HEAD"], check=True, text=True, capture_output=True).stdout.split()[0]
        text = text.replace(commit, new)
        print(f"{name}: {commit[:10]} -> {new[:10]}")
    PINS.write_text(text)


def has_mathworks_notice(path):
    try:
        return MATHWORKS.search(path.read_bytes()) is not None
    except OSError:
        return False


def mathworks_files(folder):
    """The source files with a MathWorks copyright notice. Only a search; no text of them is printed or kept."""
    return sorted(p for p in folder.rglob("*") if p.suffix.lower() in SOURCES and p.is_file() and not p.is_symlink()
                  and ".git" not in p.parts and has_mathworks_notice(p))


def copy(name, target, skip_mathworks):
    """Copy a package to a new folder; return the number of files that were left out."""
    source = STORE / name
    if sys.platform == "darwin":
        subprocess.run(["cp", "-cR", str(source), str(target)], check=True)
    else:
        subprocess.run(["cp", "-R", "--reflink=auto", str(source), str(target)], check=True)
    shutil.rmtree(target / ".git", ignore_errors=True)
    files = mathworks_files(target) if skip_mathworks else []
    for f in files:
        f.unlink()
    return len(files)
