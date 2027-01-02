# Excel Machine

Excel Machine is a workbook for Problem Solving Methods, Assignment 2. Its six worksheets use NAND gates to implement eight-bit addition, two’s-complement subtraction and two clocked registers. You can inspect each gate, follow a carry across a byte and edit the register history one tick at a time.

## Open the workbook

1. Download [excel-machine.xlsx](excel-machine.xlsx) and open it in a spreadsheet application that supports `ISFORMULA` and automatic recalculation. No macros or Python installation are needed to use it.
2. On **Logic**, leave A at 1 and change B from 0 to 1 in the amber cell **D6**. AND changes to 1, OR stays at 1 and XOR falls to 0.
3. Switch to **Adders**. It has its own inputs in B6 and D6. The starting pair (1, 0) produces binary `01`. Change D6 to 1. Carry becomes 1, sum becomes 0, and the result reads `10` in binary and 2 in decimal.
4. On **Full Adder**, enter `1, 1, 0` in **B6**, **D6** and **F6** (A, B and carry in). The first stage produces a carry in **N12**. Change the inputs to `1, 0, 1`. The result stays at binary `10`, but now the second stage produces the carry in **N13**.
5. On **Byte Adder**, change **B6** from 127 to 255, leaving **D6** at 1. The low byte wraps to zero and the ninth bit becomes 1. The total is 256.
6. On **Registers**, change **F13** to 1. Tick 3 now loads 99 into R0 while R1 keeps 1. Tick 6 clears both registers even though both loads are enabled.
7. On **Subtraction**, swap the default operands 9 and 3 in **B6** and **D6**. The resulting byte is 250, borrow is 1 and the exact difference is −6. Set both operands to 9 to light the zero flag.

The illustrated guides cover [gates and one-bit adders](docs/manual.md), [byte addition and registers](docs/bytes.md) and [subtraction](docs/subtraction.md). Each includes cell formulas, worked examples and input recovery.

![The carry travels through every bit when adding 255 and 1](docs/byte-carry.png)

The workbook was tested in LibreOffice Calc 26.2 on Linux. Microsoft Excel has yet to be verified. If values are missing, enable automatic calculation and recalculate the sheet. A static file preview may show blank cells because the generator writes formulas without cached answers.

## Rebuild and test

Use Python 3.11 or newer. The generator and portable tests use only the standard library. From a terminal on Linux, start in the directory where you want the repository.

```bash
git clone https://github.com/cciprii/excel-machine.git
cd excel-machine
python3 -m machine
python3 report.py
```

If you already have the project, run the last two commands from its root. The first writes a fresh copy to `build/excel-machine.xlsx`, preserving the workbook in the repository root. The second runs the portable tests and regenerates [line coverage](reports/README.md). Run `python3 -m unittest -v` for the same tests without rewriting the report. To open the fresh copy on Linux, run `libreoffice --calc build/excel-machine.xlsx`.

### Live spreadsheet tests on Ubuntu

These optional tests use the distribution's LibreOffice installation and Python UNO bindings. If they are absent, install them with `sudo apt install libreoffice-calc python3-uno`. Use the system Python to find UNO.

```bash
python3 report.py --calc
```

This runs both suites and saves the [Calc integration report](reports/integration.md) alongside the line coverage report. To run just the spreadsheet tests without rewriting either report, use `/usr/bin/python3 -m unittest -v tests.calc`.

Calc opens a temporary workbook in a fresh profile. The tests check all four input pairs on the two-input sheets and all eight triples on Full Adder. They verify the internal NAND signals, intermediate carries, sum bits and both number displays. Addition and subtraction each run through all 65,536 unsigned byte pairs. The subtraction checks include the wrapped byte, exact difference, carry, borrow and zero flag. The register tests cover every combination of loads and reset, compare individual stored bits and verify recovery from invalid input. They rely on Ubuntu's LibreOfficeKit library at `/usr/lib/libreoffice/program/libmergedlo.so`. The portable suite checks the packaged formulas and worksheet structure without a spreadsheet engine.

## How the code is organized

| Layer | Responsibility |
| --- | --- |
| [Gates](machine/gates.py) | Define NAND, inversion and valid bit expressions independently of the layout. |
| [Circuit](machine/board.py) | Wire [one-bit adders](machine/adders.py), the [carry chain and register gates](machine/bytes.py) to worksheet cells. |
| [Workbook](machine/workbook.py) | Lay out the [byte worksheets](machine/byte_sheets.py) and the original circuits. The [worksheet grid](machine/grid.py) protects formulas and validates inputs. [Styles](machine/styles.py) define presentation and [the writer](machine/xlsx.py) packages the XML into an XLSX archive. |

Every function has a docstring. A test checks this convention in the generator, scripts and tests.
