"""Integration checks for the packaged XLSX workbook."""

import os
import io
from contextlib import redirect_stdout
from pathlib import Path
import runpy
import tempfile
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from machine.board import FULL_INPUTS, INPUTS, adder_circuit, circuit, full_adder_circuit
from machine.bytes import TICKS, byte_adder, registers
from machine.workbook import build
from machine.xlsx import MAIN, REL


class WorkbookTest(unittest.TestCase):
    def setUp(self):
        """Build a fresh workbook and parse its XML parts for each test."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "gates.xlsx"
        build(self.path)
        with ZipFile(self.path) as archive:
            self.assertIsNone(archive.testzip())
            self.parts = {name: ET.fromstring(archive.read(name)) for name in archive.namelist()}
        links = {link.get("Id"): link.get("Target") for link in self.parts["xl/_rels/workbook.xml.rels"]}
        self.sheets = {entry.get("name"): self.parts["xl/" + links[entry.get(f"{{{REL}}}id")]]
                       for entry in self.parts["xl/workbook.xml"].find("{*}sheets")}
        self.assertEqual(list(self.sheets),
                         ["Logic", "Adders", "Full Adder", "Byte Adder", "Registers", "Subtraction"])

    def test_command_builds_the_same_file(self):
        """Verify that the command-line entry point reproduces a direct build."""
        previous = Path.cwd()
        self.addCleanup(os.chdir, previous)
        os.chdir(self.path.parent)
        with redirect_stdout(io.StringIO()):
            runpy.run_module("machine", run_name="__main__")
        self.assertEqual(Path("build/excel-machine.xlsx").read_bytes(), self.path.read_bytes())

    def test_live_formulas_survive_packaging(self):
        """Check the stored circuit, automatic recalculation and starting bits."""
        self.assertEqual(self.parts["xl/workbook.xml"].find(".//{*}calcPr").get("calcMode"), "auto")
        for name, expected in [("Logic", circuit()), ("Adders", adder_circuit()),
                               ("Full Adder", full_adder_circuit())]:
            with self.subTest(sheet=name):
                cells = {c.get("r"): c for c in self.sheets[name].iter(f"{{{MAIN}}}c")}
                formulas = {address: c.findtext("{*}f") for address, c in cells.items()
                            if c.find("{*}f") is not None}
                self.assertEqual(formulas, expected)
                inputs = FULL_INPUTS if name == "Full Adder" else INPUTS
                self.assertEqual([cells[a].findtext("{*}v") for a in inputs], ["1"] + ["0"] * (len(inputs) - 1))

    def test_only_switches_are_editable_and_validated(self):
        """Check that protection and list validation target each sheet's switches."""
        formats = self.parts["xl/styles.xml"].find("{*}cellXfs")
        for name in ("Logic", "Adders", "Full Adder"):
            sheet = self.sheets[name]
            with self.subTest(sheet=name):
                self.assertEqual(sheet.find("{*}sheetProtection").get("sheet"), "1")
                unlocked = {c.get("r") for c in sheet.iter(f"{{{MAIN}}}c")
                            if formats[int(c.get("s"))].find("{*}protection[@locked='0']") is not None}
                self.assertEqual(unlocked, set(FULL_INPUTS if name == "Full Adder" else INPUTS))
                validation = sheet.find(".//{*}dataValidation")
                self.assertEqual(set(validation.get("sqref").split()), unlocked)
                self.assertEqual(validation.findtext("{*}formula1"), '"0,1"')
                self.assertEqual(validation.get("errorStyle"), "stop")
                self.assertEqual(validation.get("allowBlank"), "0")

    def test_full_adder_highlight_uses_carry_in(self):
        """The active row must match all three inputs and span the eight cases."""
        sheet = self.sheets["Full Adder"]
        rows = sheet.find("{*}conditionalFormatting[@sqref='B17:N24']")
        self.assertIsNotNone(rows)
        self.assertEqual(rows.findtext(".//{*}formula"),
                         'AND($B$8="READY",$B17=$B$6,$D17=$D$6,$F17=$F$6)')

    def test_byte_sheets(self):
        """Verify that every formula is shipped and only intended controls are unlocked."""
        formats = self.parts["xl/styles.xml"].find("{*}cellXfs")
        for name, signals, inputs in [
            ("Byte Adder", byte_adder(), {"B6", "D6"}),
            ("Subtraction", byte_adder(subtract=True), {"B6", "D6"}),
            ("Registers", registers(), {f"{col}{row}" for col in "DFHJ" for row in TICKS}),
        ]:
            with self.subTest(sheet=name):
                sheet = self.sheets[name]
                self.assertEqual(sheet.find("{*}sheetProtection").get("sheet"), "1")
                cells = list(sheet.iter(f"{{{MAIN}}}c"))
                self.assertEqual(len(cells), len({c.get("r") for c in cells}))
                self.assertEqual({c.get("r"): c.findtext("{*}f") for c in cells
                                  if c.find("{*}f") is not None}, signals)
                unlocked = {c.get("r") for c in cells
                            if formats[int(c.get("s"))].find("{*}protection[@locked='0']") is not None}
                self.assertEqual(unlocked, inputs)
                rules = sheet.find("{*}dataValidations")
                byte = rules.find("{*}dataValidation[@type='whole']")
                self.assertEqual(byte.get("sqref"), "D11:D18" if name == "Registers" else "B6 D6")
                self.assertEqual([item.text for item in byte], ["0", "255"])
                for rule in rules:
                    self.assertEqual(rule.get("errorStyle"), "stop")
                    self.assertEqual(rule.get("allowBlank"), "0")
        bits = self.sheets["Registers"].find(".//{*}dataValidation[@type='list']")
        self.assertEqual(bits.get("sqref"), "F11:F18 H11:H18 J11:J18")
        self.assertEqual(bits.findtext("{*}formula1"), '"0,1"')
