"""Half-adder wiring and reference data checks."""

import unittest

from machine.adders import half_adder
from machine.board import ADDER_TABLE, adder_circuit
from machine.gates import invert, nand


class HalfAdderTest(unittest.TestCase):
    def test_half_adder_shares_first_nand(self):
        """Check the five gates using addresses independent of the worksheet layout."""
        gates = half_adder("A1", "B1", p="C1", q="D1", r="E1", carry="F1", sum_bit="G1")
        self.assertEqual(gates, {
            "C1": nand("A1", "B1"),
            "D1": nand("A1", "C1"),
            "E1": nand("B1", "C1"),
            "F1": invert("C1"),
            "G1": nand("D1", "E1"),
        })

    def test_half_adder_table(self):
        """Check all four expected rows against ordinary integer addition."""
        self.assertEqual([row[:2] for row in ADDER_TABLE], [(0, 0), (0, 1), (1, 0), (1, 1)])
        for a, b, carry, low, binary, decimal in ADDER_TABLE:
            with self.subTest(a=a, b=b):
                self.assertEqual((carry, low), divmod(a + b, 2))
                self.assertEqual(binary, f"{a + b:02b}")
                self.assertEqual(decimal, a + b)

    def test_display_uses_carry_then_sum(self):
        """The binary display must keep both bits, including the leading zero."""
        signals = adder_circuit()
        self.assertEqual(signals["J6"], 'IF($B$8="READY",F6&H6,"-")')
        self.assertEqual(signals["H6"], 'IF($B$8="READY",N12,"-")')
