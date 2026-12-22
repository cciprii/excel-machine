"""Unit tests for one-bit gates and their reference table."""

import unittest

from machine.board import TRUTH_TABLE, circuit
from machine.gates import invert, nand, valid_bit


class GatesTest(unittest.TestCase):
    def test_numeric_nand(self):
        """Check that the Excel expression converts the logical result to a bit."""
        self.assertEqual(nand("A1", "B1"), "--NOT(AND(A1,B1))")

    def test_inverter_ties_both_inputs(self):
        """Verify that inversion uses a NAND with identical operands."""
        self.assertEqual(invert("X2"), nand("X2", "X2"))

    def test_guard_checks_type_and_value(self):
        """Check that the guard requires literal numeric zero or one."""
        self.assertEqual(valid_bit("A1"), "AND(ISNUMBER(A1),NOT(_xlfn.ISFORMULA(A1)),OR(A1=0,A1=1))")

    def test_all_reference_rows(self):
        """Verify all input pairs and expected outputs using independent bit operations."""
        self.assertEqual([row[:2] for row in TRUTH_TABLE], [(0, 0), (0, 1), (1, 0), (1, 1)])
        for a, b, *outputs in TRUTH_TABLE:
            self.assertEqual(outputs, [1 - (a & b), 1 - a, a & b, a | b, a ^ b])

    def test_every_signal_is_guarded(self):
        """Require a validation check before every gate and probe calculation."""
        formulas = circuit()
        self.assertIn("IFERROR", formulas.pop("B8"))
        self.assertEqual(len(formulas), 9)
        for formula in formulas.values():
            self.assertTrue(formula.startswith('IF($B$8="READY",'))
