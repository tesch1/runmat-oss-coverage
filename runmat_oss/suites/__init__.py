"""The adapters. Each one names its packages, finds the tests and writes the script of one test."""
import importlib

NAMES = ["spinach", "chebfun", "matpower", "cosmomvpa", "ltfat", "easyspin", "jsonlab", "pulseq"]


def load(name):
    return importlib.import_module(f"{__name__}.{name}")
