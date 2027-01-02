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

    def test_all_byte_sums(self):
        """Recalculate all 65,536 operand pairs and check every result field."""
        cell = self.book.Sheets.getByName("Byte Adder").getCellRangeByName
        a, b = cell("B6"), cell("D6")
        display = cell("F6:N6")
        for x in range(256):
            a.Value = x
            for y in range(256):
                b.Value = y
                row = display.DataArray[0]
                carry, low = divmod(x + y, 256)
                self.assertEqual((row[0], row[4], row[6], row[8]),
                                 (f"{low:08b}", low, carry, x + y), (x, y))

    def test_all_byte_differences(self):
        """Check byte, binary, borrow, exact difference, zero and carry for 65,536 pairs."""
        cell = self.book.Sheets.getByName("Subtraction").getCellRangeByName
        a, b = cell("B6"), cell("D6")
        display, flags = cell("F6:N6"), cell("D20:H20")
        for x in range(256):
            a.Value = x
            for y in range(256):
                b.Value = y
                row = display.DataArray[0]
                zero, *_, carry = flags.DataArray[0]
                low = (x - y) % 256
                self.assertEqual((row[0], row[4], row[6], row[8], zero, carry),
                                 (f"{low:08b}", low, int(x < y), x - y, int(x == y), int(x >= y)),
                                 (x, y))

    def test_subtraction_trace(self):
        """Inspect the inverted byte and the carry through each of the eight stages."""
        cell = self.book.Sheets.getByName("Subtraction").getCellRangeByName
        for a, b in [(9, 3), (3, 9), (0, 0), (0, 255), (255, 0), (255, 255)]:
            cell("B6").Value, cell("D6").Value = a, b
            carry = 1
            for bit in range(8):
                x, y = (a >> bit) & 1, 1 - ((b >> bit) & 1)
                outgoing, low = divmod(x + y + carry, 2)
                values = [cell(f"{col}{12 + bit}").String for col in "DFHJL"]
                self.assertEqual(values, list(map(str, (x, y, carry, low, outgoing))))
                carry = outgoing

    def test_byte_carries_and_stages(self):
        """Follow both half-adders and the outgoing carry across byte boundaries."""
        cell = self.book.Sheets.getByName("Byte Adder").getCellRangeByName
        for a, b in [(0, 0), (127, 1), (255, 1), (85, 170), (255, 255)]:
            cell("B6").Value, cell("D6").Value = a, b
            carry = 0
            for bit in range(8):
                x, y = (a >> bit) & 1, (b >> bit) & 1
                outgoing, low = divmod(x + y + carry, 2)
                self.assertEqual([cell(f"{col}{12+bit}").Value for col in "DFHJL"],
                                 [x, y, carry, low, outgoing])
                for stage, (left, right) in enumerate([(x, y), (x ^ y, carry)]):
                    p = 1 - (left & right)
                    probes = [p, 1 - (left & p), 1 - (right & p), left ^ right, left & right]
                    self.assertEqual([cell(f"{col}{24 + 2*bit + stage}").Value for col in "FHJLN"], probes)
                carry = outgoing

    def test_invalid_byte_inputs(self):
        """A bypassed input rule must disable the entire ripple chain until repaired."""
        for name, result in [("Byte Adder", "2"), ("Subtraction", "0")]:
            cell = self.book.Sheets.getByName(name).getCellRangeByName
            cell("B6").Value = cell("D6").Value = 1
            outputs = ["F6", "J6", "L6", "N6", "D12", "H19", "N39"]
            if name == "Subtraction":
                outputs.extend(["D20", "H20"])
            for address in ("B6", "D6"):
                for field, value in [("String", ""), ("String", "123"), ("Value", -1),
                                     ("Value", 256), ("Value", 1.5), ("Formula", "=1/0"), ("Formula", "=2")]:
                    with self.subTest(sheet=name, address=address, value=value):
                        setattr(cell(address), field, value)
                        self.assertEqual(cell("B8").String, "INVALID")
                        for output in outputs:
                            self.assertEqual(cell(output).String, "-")
                        cell(address).Value = 1
                        self.assertEqual(cell("N6").String, result)

    def test_register_transitions(self):
        """Test all control combinations and each bit of both registers after every tick."""
        cell = self.book.Sheets.getByName("Registers").getCellRangeByName
        # Restore the editable controls so other tests can inspect the shipped example.
        for col in "DFHJ":
            target = cell(f"{col}11:{col}18")
            self.addCleanup(target.setDataArray, target.DataArray)
        controls = list(product((0, 1), repeat=3))
        for offset in range(8):
            r0 = r1 = 0
            for tick in range(8):
                row = tick + 11
                data = (37 * tick + 71 * offset) % 256
                load0, load1, reset = controls[(tick + offset) % 8]
                for col, value in zip("DFHJ", (data, load0, load1, reset), strict=True):
                    cell(f"{col}{row}").Value = value
                if reset:
                    r0 = r1 = 0
                else:
                    if load0:
                        r0 = data
                    if load1:
                        r1 = data
                self.assertEqual(cell(f"P{row}").String, "READY")
                for col, start, state in [("L", 24, r0), ("N", 35, r1)]:
                    self.assertEqual(cell(f"{col}{row}").String, str(state))
                    bits = "".join(cell(f"{c}{start+tick}").String for c in "DFHJLNPR")
                    self.assertEqual(bits, f"{state:08b}")
            self.assertEqual([cell(c + "6").String for c in "BFHL"],
                             [f"{r0:08b}", str(r0), f"{r1:08b}", str(r1)])

    def test_register_trace_and_recovery(self):
        """Verify the example program, history edits and invalid-row propagation."""
        cell = self.book.Sheets.getByName("Registers").getCellRangeByName
        expected = [(127, 0), (127, 1), (127, 1), (128, 1), (255, 255), (0, 0), (0, 13), (7, 13)]
        for row, pair in enumerate(expected, 11):
            self.assertEqual((cell(f"L{row}").Value, cell(f"N{row}").Value), pair)
        cell("F13").Value = 1
        self.assertEqual(cell("L13").String, "99")
        cell("F13").Value = 0
        for col in "DFHJ":
            target = cell(col + "13")
            original = target.Value
            for field, bad in [("Value", 256 if col == "D" else 2), ("Value", -1), ("Value", 0.5),
                               ("String", ""), ("String", "1"), ("Formula", "=1"), ("Formula", "=1/0")]:
                with self.subTest(col=col, bad=bad):
                    setattr(target, field, bad)
                    self.assertEqual(cell("P12").String, "READY")
                    self.assertEqual(cell("L12").String, "127")
                    for address in ("P13", "P18", "N6"):
                        self.assertEqual(cell(address).String, "INVALID")
                    for address in ("B6", "L13", "N18", "R26", "D42"):
                        self.assertEqual(cell(address).String, "-")
                    target.Value = original
                    self.assertEqual(cell("N6").String, "READY")
                    self.assertEqual(cell("L13").String, "127")
