# Excel Machine

Excel Machine implements logic gates, a half-adder and a one-bit full-adder for Problem Solving Methods, Assignment 2. The full-adder connects two five-NAND half-adders and combines their carries with an OR gate built from three NANDs. You can trace every stage in worksheet cells.

## Open the workbook

1. Download [excel-machine.xlsx](excel-machine.xlsx) and open it in a spreadsheet application that supports `ISFORMULA` and automatic recalculation. No macros or Python installation are needed to use it.
2. On **Logic**, leave A at 1 and change B from 0 to 1 in the amber cell **D6**. AND changes to 1, OR stays at 1 and XOR falls to 0.
3. Switch to **Adders**. It has its own inputs in B6 and D6. The starting pair (1, 0) produces binary `01`. Change D6 to 1. Carry becomes 1, sum becomes 0, and the result reads `10` in binary and 2 in decimal.
4. On **Full Adder**, enter `1, 1, 0` in **B6**, **D6** and **F6** (A, B and carry in). The first stage produces a carry in **N12**. Change the inputs to `1, 0, 1`. The result stays at binary `10`, but now the second stage produces the carry in **N13**.
5. Follow [the illustrated manual](docs/manual.md) to trace the formulas, compare outputs with the truth tables and recover from invalid input.

![The full-adder showing the second stage producing a carry for 1 plus 0 plus 1](docs/full-adder-second.png)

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
/usr/bin/python3 -m unittest -v tests.calc
```

Calc opens a temporary workbook in a fresh profile. The tests check all four input pairs on the two-input sheets and all eight triples on Full Adder. They verify the internal NAND signals, intermediate carries, sum bits and both number displays. They also verify that the sheets operate independently and recover from nine invalid values on each switch. They rely on Ubuntu's LibreOfficeKit library at `/usr/lib/libreoffice/program/libmergedlo.so`. The portable suite checks the packaged formulas and worksheet structure without a spreadsheet engine.

## How the code is organized

| Layer | Responsibility |
| --- | --- |
| [Gates](machine/gates.py) | Define NAND, inversion and valid bit expressions independently of the layout. |
| [Circuit](machine/board.py) | Wire the [half-adder and full-adder](machine/adders.py) to worksheet cells and provide independent reference tables. |
| [Workbook](machine/workbook.py) | Lay out the sheets, protect formulas and validate inputs. [Styles](machine/styles.py) define presentation and [the writer](machine/xlsx.py) packages the XML into an XLSX archive. |

Every function has a docstring. A test checks this convention in the generator, scripts and tests.
