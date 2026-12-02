"""Runs every offline test of Mod Reveal. No game needed.

    pip install lupa
    python tests/run_all.py            exit code 0 = all passed     (-v: tracebacks of failures)

The tests in tests/test_*.py load the mod's real scripts into Lua 5.1 (lupa) on a stand-in for the game
(tests/harness.py) and check the numbered requirements of docs/specs; the check messages name their IDs.
tests/test_offline.py, the older end-to-end run through two loads, runs as its own process.
"""
import importlib
import pathlib
import subprocess
import sys
import traceback

sys.dont_write_bytecode = True  # no __pycache__ in the repo
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import harness  # noqa: E402


def main():
    for path in sorted(HERE.glob("test_*.py")):
        if path.stem != "test_offline":
            importlib.import_module(path.stem)
    failed = 0
    for fn in harness.TESTS:
        try:
            fn()
            print(f"ok    {fn.__module__}.{fn.__name__}")
        except Exception as e:  # a Lua error in the mod is a failed test too
            failed += 1
            print(f"FAIL  {fn.__module__}.{fn.__name__}: {(str(e).strip().splitlines() or [type(e).__name__])[0]}")
            if "-v" in sys.argv:
                traceback.print_exc()
    total = len(harness.TESTS) + 1
    result = subprocess.run([sys.executable, "-B", str(HERE / "test_offline.py")], capture_output=True, text=True)
    if result.returncode == 0 and "ALL OK" in result.stdout:
        print("ok    test_offline (two loads, end to end)")
    else:
        failed += 1
        print("FAIL  test_offline (two loads, end to end)")
        print((result.stdout + result.stderr)[-3000:])
    print(f"\n{total - failed} of {total} passed - {'FAILED' if failed else 'ALL OK'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
