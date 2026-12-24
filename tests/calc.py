"""Optional live integration tests for Ubuntu with LibreOffice and python3-uno."""

import ctypes
from itertools import product
import os
from pathlib import Path
import tempfile
import unittest

from machine.board import COLUMNS, FULL_INPUTS, INPUTS, TRUTH_TABLE
from machine.workbook import build


class CalcTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """Load Calc in-process with a temporary user profile and no GUI."""
        profile = tempfile.TemporaryDirectory()
        cls.addClassCleanup(profile.cleanup)
        folder = Path(profile.name)
        os.environ["SAL_USE_VCLPLUGIN"] = "svp"
        os.environ["XDG_RUNTIME_DIR"] = str(folder)
        program = "/usr/lib/libreoffice/program"
        library = ctypes.CDLL(program + "/libmergedlo.so", mode=ctypes.RTLD_GLOBAL)
        start = library.libreofficekit_hook_2
        start.argtypes = [ctypes.c_char_p, ctypes.c_char_p]
        start.restype = ctypes.c_void_p
        kit = start(program.encode(), (folder / "profile").as_uri().encode())
        if not kit:
            raise RuntimeError("Could not start LibreOfficeKit")
        # LibreOfficeKitClass begins with nSize followed by the destroy function.
        table = ctypes.cast(kit, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p)))[0]
        destroy = ctypes.CFUNCTYPE(None, ctypes.c_void_p)(table[1])
        cls.addClassCleanup(destroy, kit)

        import uno
        from com.sun.star.beans import PropertyValue

        context = uno.getComponentContext()
        desktop = context.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", context)
        path = folder / "machine.xlsx"
        build(path)
        cls.book = desktop.loadComponentFromURL(path.as_uri(), "_blank", 0,
                                               (PropertyValue("Hidden", 0, True, 0),))
        cls.addClassCleanup(cls.book.close, True)
        cls.logic = cls.book.Sheets.getByName("Logic")
        cls.adders = cls.book.Sheets.getByName("Adders")
        cls.full = cls.book.Sheets.getByName("Full Adder")

    def cell(self, address):
        """Return the live Calc range for one address on the Logic sheet."""
        return self.logic.getCellRangeByName(address)

    def test_all_switch_pairs_and_probes(self):
        """Compare displayed outputs and all four XOR stages with bitwise results."""
        for a, b, *outputs in TRUTH_TABLE:
            with self.subTest(a=a, b=b):
                self.cell("B6").Value = a
                self.cell("D6").Value = b
                self.book.calculateAll()
                self.assertEqual(self.cell("B8").String, "READY")
                self.assertEqual([self.cell(col + "6").String for col in COLUMNS[2:]],
                                 list(map(str, outputs)))
                p = 1 - (a & b)
                probes = [p, 1 - (a & p), 1 - (b & p), a ^ b]
                self.assertEqual([self.cell(col + "12").String for col in "BFJN"],
                                 list(map(str, probes)))

    def test_half_adder(self):
        """Exercise all four input pairs and verify carry, sum, both displays and probes."""
        cell = self.adders.getCellRangeByName
        for a, b in [(0, 0), (0, 1), (1, 0), (1, 1)]:
            with self.subTest(a=a, b=b):
                cell("B6").Value = a
                cell("D6").Value = b
                self.book.calculateAll()
                self.assertEqual(cell("B8").String, "READY")
                self.assertEqual(cell("F6").String, str(a & b))
                self.assertEqual(cell("H6").String, str(a ^ b))
                self.assertEqual(cell("J6").String, f"{a + b:02b}")
                self.assertEqual(cell("N6").String, str(a + b))
                p = 1 - (a & b)
                probes = [p, 1 - (a & p), 1 - (b & p), a ^ b]
                self.assertEqual([cell(col + "12").String for col in "BFJN"],
                                 list(map(str, probes)))

    def test_full_adder(self):
        """Check all gate probes, both carry paths and both displays for eight triples."""
        cell = self.full.getCellRangeByName
        for a, b, cin in product((0, 1), repeat=3):
            with self.subTest(a=a, b=b, cin=cin):
                cell("B6").Value, cell("D6").Value, cell("F6").Value = a, b, cin
                self.book.calculateAll()
                self.assertEqual(cell("B8").String, "READY")
                for row, x, y in [(12, a, b), (13, a ^ b, cin)]:
                    p = 1 - (x & y)
                    expected = [p, 1 - (x & p), 1 - (y & p), x ^ y, x & y]
                    self.assertEqual([cell(f"{col}{row}").String for col in "FHJLN"],
                                     list(map(str, expected)))
                value = a + b + cin
                carry, low = divmod(value, 2)
                self.assertEqual([cell(c + "6").String for c in "HJLN"],
                                 [str(carry), str(low), f"{value:02b}", str(value)])

    def test_switches_are_independent(self):
        """Keep the three sheets independent when changing their switches."""
        self.cell("B6").Value = self.cell("D6").Value = 0
        self.adders.getCellRangeByName("B6").Value = 1
        self.adders.getCellRangeByName("D6").Value = 1
        full_cell = self.full.getCellRangeByName
        full_cell("B6").Value = full_cell("D6").Value = full_cell("F6").Value = 1
        self.book.calculateAll()
        self.assertEqual(full_cell("L6").String, "11")
        self.assertEqual(self.cell("J6").String, "0")
        self.assertEqual(self.adders.getCellRangeByName("J6").String, "10")

    def test_bad_values_and_recovery(self):
        """Check that bad input disables all live values and recovery restores them."""
        invalid = [("String", ""), ("String", "1"), ("String", "abc"),
                   ("Value", -1), ("Value", 0.5), ("Value", 2),
                   ("Formula", "=1/0"), ("Formula", "=TRUE()"), ("Formula", "=1")]
        xor = [c + "12" for c in "BFJN"]
        stages = [f"{c}{row}" for row in (12, 13) for c in "FHJLN"]
        for sheet, inputs, columns, probes, result, restored in [
            (self.logic, INPUTS, "FHJLN", xor, "J6", "1"),
            (self.adders, INPUTS, "FHJN", xor, "J6", "10"),
            (self.full, FULL_INPUTS, "HJLN", stages, "L6", "11"),
        ]:
            cell = sheet.getCellRangeByName
            outputs = [c + "6" for c in columns] + probes
            for switch in inputs:
                cell(switch).Value = 1
            for address in inputs:
                for field, value in invalid:
                    with self.subTest(sheet=sheet.Name, address=address, value=value):
                        setattr(cell(address), field, value)
                        self.book.calculateAll()
                        self.assertEqual(cell("B8").String, "INVALID")
                        for output in outputs:
                            self.assertEqual(cell(output).String, "-")
                        cell(address).Value = 1
                        self.book.calculateAll()
                        self.assertEqual(cell("B8").String, "READY")
                        self.assertEqual(cell(result).String, restored)
