"""Run one of this repository's modules against untrusted input files.

    python3 -I tools/run_isolated.py ingest.lsj_a INPUT_DIR OUTPUT_DIR

With -I, Python ignores environment variables and does not put the current
directory or the script's directory on the import path, so nothing in a
downloaded directory can be imported by accident. This launcher then adds
exactly one path: the repository root, found from this file's own location.
"""
import runpy
import sys
from pathlib import Path


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("usage: python3 -I tools/run_isolated.py MODULE [ARGS...]")
    root = Path(__file__).resolve().parent.parent
    sys.path.insert(0, str(root))
    module = sys.argv[1]
    sys.argv = [module, *sys.argv[2:]]
    runpy.run_module(module, run_name="__main__", alter_sys=True)


if __name__ == "__main__":
    main()
