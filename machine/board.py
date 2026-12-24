"""Wire the live circuit and its reference table to worksheet addresses."""

from .adders import HalfAdderPins, full_adder, half_adder
from .gates import invert, nand, valid_bit

INPUTS = ("B6", "D6")
COLUMNS = "BDFHJLN"
HEADERS = ("A", "B", "NAND", "NOT A", "AND", "OR", "XOR")
# Hand-derived reference values, independent of the live gate formulas.
TRUTH_TABLE = (
    (0, 0, 1, 1, 0, 0, 0),
    (0, 1, 1, 1, 0, 1, 1),
    (1, 0, 1, 0, 0, 1, 1),
    (1, 1, 0, 0, 1, 1, 0),
)


ADDER_HEADERS = ("A", "B", "CARRY", "SUM", "BINARY", "DECIMAL")
ADDER_TABLE = (
    (0, 0, 0, 0, "00", 0),
    (0, 1, 0, 1, "01", 1),
    (1, 0, 0, 1, "01", 1),
    (1, 1, 1, 0, "10", 2),
)


FULL_INPUTS = (*INPUTS, "F6")
FULL_HEADERS = ("A", "B", "CARRY IN", "CARRY OUT", "SUM", "BINARY", "DECIMAL")
FULL_TABLE = (
    (0, 0, 0, 0, 0, "00", 0),
    (0, 0, 1, 0, 1, "01", 1),
    (0, 1, 0, 0, 1, "01", 1),
    (0, 1, 1, 1, 0, "10", 2),
    (1, 0, 0, 0, 1, "01", 1),
    (1, 0, 1, 1, 0, "10", 2),
    (1, 1, 0, 1, 0, "10", 2),
    (1, 1, 1, 1, 1, "11", 3),
)


def guarded(signals: dict[str, str], inputs: tuple[str, ...] = INPUTS) -> dict[str, str]:
    """Disable every output unless all of the sheet's switches contain bits."""
    checks = ",".join(valid_bit(address) for address in inputs)
    valid = f"AND({checks})"
    formulas = {"B8": f'IFERROR(IF({valid},"READY","INVALID"),"INVALID")'}
    for address, expression in signals.items():
        formulas[address] = f'IF($B$8="READY",{expression},"-")'
    return formulas


def circuit() -> dict[str, str]:
    """Expose the shared NAND, AND and XOR signals alongside NOT and OR."""
    a, b = INPUTS
    signals = half_adder(a, b, p="B12", q="F12", r="J12", carry="J6", sum_bit="N12")
    signals.update({"F6": "B12", "H6": invert(a), "L6": nand("H6", invert(b)), "N6": "N12"})
    return guarded(signals)


def adder_circuit() -> dict[str, str]:
    """Show the carry and sum bits in place-value order, then decode them."""
    signals = half_adder(*INPUTS, p="B12", q="F12", r="J12", carry="F6", sum_bit="N12")
    # Only the display uses concatenation and decimal conversion.
    signals.update({"H6": "N12", "J6": "F6&H6", "N6": "IF(F6=1,2,H6)"})
    return guarded(signals)


def full_adder_circuit() -> dict[str, str]:
    """Map two visible stages to rows 12 and 13 and display their two-bit result."""
    signals = full_adder(
        *FULL_INPUTS,
        first=HalfAdderPins("F12", "H12", "J12", "L12", "N12"),
        second=HalfAdderPins("F13", "H13", "J13", "L13", "N13"),
        carry_out="H6",
    )
    signals.update({"J6": "L13", "L6": "H6&J6", "N6": "IF(H6=1,IF(J6=1,3,2),J6)"})
    return guarded(signals, FULL_INPUTS)
