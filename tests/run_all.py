"""Runs every check at the same time and prints each one's output.

    python tests/run_all.py
"""
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

FOLDER = Path(__file__).resolve().parent


def run(path):
    done = subprocess.run([sys.executable, "-X", "utf8", str(path)], capture_output=True, text=True, encoding="utf-8")
    return path.name, done.returncode, (done.stdout + done.stderr).strip()


if __name__ == "__main__":
    began, failed = time.time(), 0
    with ThreadPoolExecutor() as pool:
        for name, code, output in pool.map(run, sorted(FOLDER.glob("check_*.py"))):
            failed += code != 0
            print(f"{'FAIL' if code else 'ok'}  {name}\n{output}\n", flush=True)
    print(f"{failed} failed" if failed else "Everything passed", f"in {time.time() - began:.0f} s")
    sys.exit(bool(failed))
