"""Half-adder and full-adder wiring and reference data checks."""

from itertools import product
import unittest

from machine.adders import HalfAdderPins, full_adder, half_adder
from machine.board import ADDER_TABLE, FULL_TABLE, adder_circuit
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


class FullAdderTest(unittest.TestCase):
    def test_second_stage_and_carry_gate(self):
        """Require the second half-adder to consume the first sum and the incoming bit."""
        first = HalfAdderPins("D1", "E1", "F1", "G1", "H1")
        second = HalfAdderPins("D2", "E2", "F2", "G2", "H2")
        gates = full_adder("A1", "B1", "C1", first=first, second=second, carry_out="I1")
        self.assertEqual(len(gates), 11)
        self.assertEqual(gates["D1"], nand("A1", "B1"))
        self.assertEqual(gates["D2"], nand("G1", "C1"))
        self.assertEqual(gates["G2"], nand("E2", "F2"))
        self.assertEqual(gates["I1"], nand(invert("H1"), invert("H2")))

    def test_full_adder_table(self):
        """Compare every reference row with arithmetic independent of the gates."""
        self.assertEqual([row[:3] for row in FULL_TABLE], list(product((0, 1), repeat=3)))
        for a, b, cin, carry, low, binary, decimal in FULL_TABLE:
            with self.subTest(a=a, b=b, cin=cin):
                value = a + b + cin
                self.assertEqual((carry, low), divmod(value, 2))
                self.assertEqual(binary, f"{value:02b}")
                self.assertEqual(decimal, value)
