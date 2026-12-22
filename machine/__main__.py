"""Run with python3 -m machine from the repository root."""

from pathlib import Path

from .workbook import build

output = Path("build/excel-machine.xlsx")
output.parent.mkdir(exist_ok=True)
build(output)
print(output.resolve())
