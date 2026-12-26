"""Runs a program in its own process group with limits on CPU time, wall time and resident memory."""
import os
import pathlib
import re
import signal
import subprocess
import sys
import threading
import time

INTERVAL = 0.5
OUTPUT_LIMIT = 2_000_000


class Result:
    def __init__(self, code, out, err, cpu, memory, limit):
        self.code, self.out, self.err, self.cpu, self.memory, self.limit = code, out, err, cpu, memory, limit


def seconds(text):
    """The seconds of a ps time such as 1-02:03:04 or 3:04.56."""
    days, _, rest = text.rpartition("-")
    total = 0.0
    for part in rest.split(":"):
        total = total * 60 + float(part)
    return total + 86400 * int(days or 0)


def process_table():
    """CPU seconds and resident bytes per process group."""
    groups = {}
    out = subprocess.run(["ps", "-A", "-o", "pgid=,rss=,time="], capture_output=True, text=True).stdout
    for line in out.splitlines():
        try:
            group, rss, used = line.split()
            cpu, memory = groups.get(int(group), (0.0, 0))
            groups[int(group)] = (cpu + seconds(used), memory + int(rss) * 1024)
        except ValueError:
            continue
    return groups


class Monitor(threading.Thread):
    """One thread that looks at all running programs, because each look starts a ps process."""

    def __init__(self):
        super().__init__(daemon=True)
        self.lock, self.watched = threading.Lock(), {}

    def add(self, pid, limits):
        entry = {"limits": limits, "cpu": 0.0, "memory": 0, "limit": None, "start": time.monotonic()}
        with self.lock:
            self.watched[pid] = entry
        return entry

    def remove(self, pid):
        with self.lock:
            self.watched.pop(pid, None)

    def run(self):
        while True:
            time.sleep(INTERVAL)
            with self.lock:
                busy = bool(self.watched)
            if not busy:
                continue
            table = process_table()
            with self.lock:
                for pid, e in self.watched.items():
                    cpu, memory = table.get(pid, (0.0, 0))
                    e["cpu"], e["memory"] = max(e["cpu"], cpu), max(e["memory"], memory)
                    cpu_limit, wall_limit, memory_limit = e["limits"]
                    if e["limit"]:
                        continue
                    if memory_limit and memory > memory_limit:
                        e["limit"] = "MEMORY"
                    elif cpu > cpu_limit or time.monotonic() - e["start"] > wall_limit:
                        e["limit"] = "TIMEOUT"
                    if e["limit"]:
                        kill(pid)


MONITOR = Monitor()


def kill(pid):
    try:
        os.killpg(pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass


def tail(path):
    with open(path, "rb") as f:
        f.seek(0, os.SEEK_END)
        f.seek(max(0, f.tell() - OUTPUT_LIMIT))
        text = f.read().decode(errors="replace")
    return re.sub(r"\x1b\[[\d;]*[A-Za-z]", "", text).replace("\r\n", "\n")


def run(cmd, folder, env, cpu, memory):
    """Run cmd with folder as current folder. cpu is in seconds, memory in bytes; the wall limit is 20 times cpu."""
    if not MONITOR.is_alive():
        try:
            MONITOR.start()
        except RuntimeError:
            pass
    folder = pathlib.Path(folder)
    out, err = folder / "stdout.txt", folder / "stderr.txt"
    with open(out, "wb") as o, open(err, "wb") as e:
        p = subprocess.Popen(cmd, cwd=folder, env=env, stdin=subprocess.DEVNULL, stdout=o, stderr=e,
                             start_new_session=True)
        entry = MONITOR.add(p.pid, (cpu, 20 * cpu, memory))
        try:
            code = p.wait()
        finally:
            MONITOR.remove(p.pid)
            kill(p.pid)
    return Result(code, tail(out), tail(err), entry["cpu"], entry["memory"], entry["limit"])


def free_memory_percent():
    try:
        if sys.platform == "darwin":
            out = subprocess.run(["memory_pressure", "-Q"], capture_output=True, text=True).stdout
            return int(re.search(r"free percentage: (\d+)", out)[1])
        info = dict(re.findall(r"(\w+):\s+(\d+)", pathlib.Path("/proc/meminfo").read_text()))
        return 100 * int(info["MemAvailable"]) // int(info["MemTotal"])
    except (OSError, TypeError, KeyError):
        return 100


GATE = threading.Lock()


def wait_for_memory(minimum):
    """Hold a new test while the computer has little free memory."""
    if minimum <= 0:
        return
    with GATE:
        while free_memory_percent() < minimum:
            time.sleep(2)
