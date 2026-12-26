"""Downloads an official RunMat release and checks it against the SHA-256 digest that GitHub publishes."""
import hashlib
import json
import os
import pathlib
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request

CACHE = pathlib.Path(os.environ.get("RUNMAT_OSS_BIN", pathlib.Path.home() / ".cache" / "runmat-oss-coverage" / "bin"))
API = "https://api.github.com/repos/runmat-org/runmat/releases"
SYSTEMS = {("Darwin", "arm64"): "macos-aarch64", ("Darwin", "x86_64"): "macos-x86_64",
           ("Linux", "x86_64"): "linux-x86_64"}


def get(version):
    """The path of the program of a release; version is 'latest' or a tag such as v0.7.8."""
    if version != "latest" and (CACHE / version / "runmat").exists():
        return CACHE / version / "runmat"
    system = SYSTEMS.get((platform.system(), platform.machine()))
    if not system:
        sys.exit("no RunMat release for this computer; give the path of a program")
    url = f"{API}/latest" if version == "latest" else f"{API}/tags/{version}"
    with urllib.request.urlopen(url) as r:
        release = json.load(r)
    tag = release["tag_name"]
    target = CACHE / tag / "runmat"
    if target.exists():
        return target
    asset = next(a for a in release["assets"] if a["name"] == f"runmat-{tag}-{system}.tar.gz")
    print(f"download {asset['name']} ({asset['size'] / 1e6:.0f} MB)", flush=True)
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=CACHE) as tmp:
        file = pathlib.Path(tmp) / "runmat.tar.gz"
        with urllib.request.urlopen(asset["browser_download_url"]) as r, open(file, "wb") as f:
            shutil.copyfileobj(r, f)
        with open(file, "rb") as f:
            digest = hashlib.file_digest(f, "sha256").hexdigest()
        if asset.get("digest") != f"sha256:{digest}":
            sys.exit(f"{asset['name']}: the SHA-256 digest is not the published one")
        with tarfile.open(file) as t:
            t.extractall(target.parent, filter="data")
    subprocess.run([str(target), "--version"], check=True, stdout=subprocess.DEVNULL)
    return target
