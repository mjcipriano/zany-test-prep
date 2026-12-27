#!/usr/bin/env python3
"""Run the Python tooling tests in parallel and fail if anything fails.

    python3 tools/dev/run_tests.py                 # everything, one process per core
    python3 tools/dev/run_tests.py test_figures    # some modules
    python3 tools/dev/run_tests.py -j 2 --slow 15  # two processes; list the 15 slowest

It runs the same tests as ``python3 -m unittest discover -s tools/tests -t .``, split by
test class so that the slow classes do not wait for each other. A module that cannot be
imported is a failure, never a skip: from v3.6.0 to v3.19.0 CI hid five such modules
behind ``| tail -40``, which returns the exit status of ``tail``.
"""
from __future__ import annotations

import argparse
import io
import multiprocessing
import os
import sys
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TESTS = ROOT / "tools" / "tests"


def cases(suite):
    for t in suite:
        if isinstance(t, unittest.TestSuite):
            yield from cases(t)
        else:
            yield t


def units(modules):
    """(unit name, number of tests, bytes of source): one unit per test class."""
    found, broken = {}, []
    for module in modules:
        name = f"tools.tests.{module}"
        for case in cases(unittest.TestLoader().loadTestsFromName(name)):
            if type(case).__name__ in ("_FailedTest", "ModuleImportFailure"):
                broken.append((name, str(getattr(case, "_exception", "cannot be loaded"))))
                continue
            key = f"{name}.{type(case).__name__}"
            found[key] = found.get(key, 0) + 1
    return found, broken


def run(unit):
    start = time.time()
    out = io.StringIO()
    suite = unittest.TestLoader().loadTestsFromName(unit)
    result = unittest.TextTestRunner(stream=out, verbosity=0).run(suite)
    bad = len(result.failures) + len(result.errors) + len(result.unexpectedSuccesses)
    return unit, result.testsRun, bad, len(result.skipped), time.time() - start, out.getvalue() if bad else ""


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("modules", nargs="*", help="module names in tools/tests (default: all)")
    ap.add_argument("-j", "--jobs", type=int, default=os.cpu_count() or 2)
    ap.add_argument("--slow", type=int, default=5, help="how many of the slowest classes to list")
    args = ap.parse_args(argv)

    os.chdir(ROOT)
    sys.path.insert(0, str(ROOT))
    modules = [m.removesuffix(".py") for m in args.modules] or sorted(p.stem for p in TESTS.glob("test_*.py"))
    start = time.time()
    found, broken = units(modules)
    expected = sum(found.values())
    print(f"{expected} tests in {len(found)} classes, {len(modules)} modules, {args.jobs} processes", flush=True)

    ran = failed = skipped = 0
    times, reports = [], []
    # A fresh process for every class: tests that patch a module cannot affect each other.
    with multiprocessing.get_context("fork").Pool(args.jobs, maxtasksperchild=1) as pool:
        for unit, n, bad, skip, seconds, text in pool.imap_unordered(run, sorted(found, key=lambda u: -found[u])):
            ran, failed, skipped = ran + n, failed + bad, skipped + skip
            times.append((seconds, unit))
            if bad:
                reports.append(text)
                print(f"FAILED {unit} ({bad} of {n})", flush=True)

    for text in reports:
        print("\n" + text)
    for name, why in broken:
        print(f"\nCANNOT LOAD {name}\n{why}")
    for seconds, unit in sorted(times, reverse=True)[:args.slow]:
        print(f"  {seconds:6.1f}s  {unit.removeprefix('tools.tests.')}")
    lost = expected - ran
    print(f"Ran {ran} tests in {time.time() - start:.0f}s: {failed} failed, {skipped} skipped, "
          f"{len(broken)} modules could not be loaded" + (f", {lost} never ran" if lost else ""))
    ok = not (failed or broken or lost) and ran > 0
    print("OK" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
