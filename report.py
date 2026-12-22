"""Run standard tests and write annotated line counts for the machine package."""

from pathlib import Path
import trace
import unittest

root = Path(__file__).resolve().parent
output = root / "reports"
output.mkdir(exist_ok=True)


def run_tests():
    """Discover the portable tests and return their combined result."""
    suite = unittest.defaultTestLoader.discover(str(root / "tests"), top_level_dir=str(root))
    return unittest.TextTestRunner(verbosity=2).run(suite)


tracer = trace.Trace(count=True, trace=False)
if not tracer.runfunc(run_tests).wasSuccessful():
    raise SystemExit(1)

counts = {(file, line): hits for (file, line), hits in tracer.results().counts.items()
          if Path(file).parent == root / "machine"}
trace.CoverageResults(counts=counts).write_results(show_missing=True, coverdir=str(output))
summary = ["# Generator line coverage", "", "Module | Executed | Missed", "--- | ---: | ---:"]
for source in sorted((root / "machine").glob("*.py")):
    report = output / f"machine.{source.stem}.cover"
    lines = [line.rstrip() for line in report.read_text().splitlines()]
    report.write_text("\n".join(lines) + "\n")
    hit = sum(line.partition(":")[0].strip().isdigit() for line in lines)
    missed = sum(line.startswith(">>>>>>") for line in lines)
    summary.append(f"[{source.name}]({report.name}) | {hit} | {missed}")
summary.extend(["", "Generated with `python3 report.py` using Python's trace module.",
                "Counts cover Python lines. The separate Calc tests check the spreadsheet results."])
(output / "README.md").write_text("\n".join(summary) + "\n")
