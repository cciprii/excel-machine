"""Run standard tests and write annotated line counts for the machine package."""

import argparse
from pathlib import Path
import subprocess
import trace
import unittest

root = Path(__file__).resolve().parent
output = root / "reports"
output.mkdir(exist_ok=True)


def run_tests():
    """Discover the portable tests and return their combined result."""
    suite = unittest.defaultTestLoader.discover(str(root / "tests"), top_level_dir=str(root))
    return unittest.TextTestRunner(verbosity=2).run(suite)


def run_calc_report():
    """Run the Ubuntu Calc suite in system Python and keep its actual results."""
    run = subprocess.run(
        ["/usr/bin/python3", "-m", "unittest", "-v", "tests.calc"],
        cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
    )
    print(run.stdout, end="")
    outcome = "Passed" if run.returncode == 0 else "Failed"
    report = [
        "# LibreOffice Calc integration tests", "",
        f"**{outcome}**", "",
        "Regenerate this report with `python3 report.py --calc` on Ubuntu.",
        "The suite builds a temporary workbook and checks the recalculated cells in Calc.",
        "Each exhaustive test iterates over all 256 × 256 unsigned input pairs.", "",
        "```text", run.stdout.rstrip(), "```", "",
    ]
    (output / "integration.md").write_text("\n".join(report), encoding="utf-8")
    if run.returncode:
        raise SystemExit(run.returncode)


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--calc", action="store_true", help="also save the live spreadsheet test report")
args = parser.parse_args()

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
                "Counts cover Python lines. The [Calc test report](integration.md) records spreadsheet results."])
(output / "README.md").write_text("\n".join(summary) + "\n")

if args.calc:
    run_calc_report()
