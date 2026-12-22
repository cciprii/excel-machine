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

from machine.board import INPUTS, circuit
from machine.workbook import build
from machine.xlsx import MAIN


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
        self.sheet = self.parts["xl/worksheets/sheet1.xml"]
        self.cells = {c.get("r"): c for c in self.sheet.iter(f"{{{MAIN}}}c")}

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
        formulas = {address: c.findtext("{*}f") for address, c in self.cells.items()
                    if c.find("{*}f") is not None}
        self.assertEqual(formulas, circuit())
        self.assertEqual([self.cells[a].findtext("{*}v") for a in INPUTS], ["1", "0"])

    def test_only_switches_are_editable_and_validated(self):
        """Check that protection and list validation target exactly the input cells."""
        self.assertEqual(self.sheet.find("{*}sheetProtection").get("sheet"), "1")
        formats = self.parts["xl/styles.xml"].find("{*}cellXfs")
        unlocked = {addr for addr, c in self.cells.items()
                    if formats[int(c.get("s"))].find("{*}protection[@locked='0']") is not None}
        self.assertEqual(unlocked, set(INPUTS))
        validation = self.sheet.find(".//{*}dataValidation")
        self.assertEqual(set(validation.get("sqref").split()), unlocked)
        self.assertEqual(validation.findtext("{*}formula1"), '"0,1"')
        self.assertEqual(validation.get("errorStyle"), "stop")
        self.assertEqual(validation.get("allowBlank"), "0")
