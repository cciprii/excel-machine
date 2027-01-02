"""Structural tests for the gate wiring, independent of Calc."""

import unittest
from machine.bytes import (BIT_COLUMNS, BIT_ROWS, TICKS, byte_adder, input_bit,
                           register_bit, registers, valid_byte, when_ready)
from machine.gates import invert, nand


class ByteCircuitTest(unittest.TestCase):
    def test_decoding_and_validation(self):
        """Check the input boundary and the two extreme bit weights."""
        self.assertEqual(input_bit("A1", 0), "MOD(INT(A1/1),2)")
        self.assertEqual(input_bit("A1", 7), "MOD(INT(A1/128),2)")
        self.assertEqual(valid_byte("A1"),
                         "AND(ISNUMBER(A1),NOT(_xlfn.ISFORMULA(A1)),A1>=0,A1<=255,A1=INT(A1))")

    def test_carry_chain(self):
        """Check every stage's carry connection, two sum paths and terminal carry."""
        gates = byte_adder()
        self.assertEqual(gates["H12"], when_ready("$B$8", "0"))
        for bit, row in enumerate(BIT_ROWS):
            with self.subTest(bit=bit):
                first = 24 + 2 * bit
                if bit:
                    self.assertEqual(gates[f"H{row}"], when_ready("$B$8", f"L{row - 1}"))
                self.assertEqual(gates[f"F{first}"], when_ready("$B$8", nand(f"D{row}", f"F{row}")))
                self.assertEqual(gates[f"F{first+1}"], when_ready("$B$8", nand(f"L{first}", f"H{row}")))
                self.assertEqual(gates[f"J{row}"], when_ready("$B$8", f"L{first+1}"))
        self.assertEqual(gates["L6"], when_ready("$B$8", "L19"))

    def test_subtraction_reuses_the_carry_chain(self):
        """Only B inversion, the initial carry and result interpretation change."""
        addition = byte_adder()
        subtraction = byte_adder(subtract=True)
        self.assertEqual(subtraction["H12"], when_ready("$B$8", "1"))
        for bit, row in enumerate(BIT_ROWS):
            inverted = invert(input_bit("D6", bit))
            self.assertEqual(subtraction[f"F{row}"], when_ready("$B$8", inverted))
        changed = {ref for ref in addition if subtraction[ref] != addition[ref]}
        self.assertEqual(changed, {"H12", "L6", "N6"} | {f"F{row}" for row in BIT_ROWS})
        self.assertEqual(subtraction["L6"], when_ready("$B$8", invert("L19")))
        self.assertEqual(subtraction["H20"], when_ready("$B$8", "L19"))
        self.assertEqual(subtraction["D20"], when_ready("$B$8", "--NOT(OR(J12:J19))"))

    def test_register_mux_and_reset(self):
        """Require load selection before the active-high reset gate."""
        selected = nand(nand("E", "D"), nand(invert("E"), "Q"))
        self.assertEqual(register_bit("D", "Q", "E", "R"), invert(nand(selected, invert("R"))))

    def test_previous_state(self):
        """Each stored bit starts at zero and takes feedback from only its own previous tick."""
        formulas = registers()
        for start, enable in [(24, "F"), (35, "H")]:
            for tick, row in enumerate(TICKS):
                for bit, col in enumerate(reversed(BIT_COLUMNS)):
                    previous = f"{col}{start+tick-1}" if tick else "0"
                    expected = register_bit(input_bit(f"D{row}", bit), previous, f"{enable}{row}", f"J{row}")
                    self.assertEqual(formulas[f"{col}{start+tick}"], when_ready(f"P{row}", expected))
