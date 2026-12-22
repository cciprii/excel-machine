"""Wire the live circuit and its reference table to worksheet addresses."""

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


def circuit() -> dict[str, str]:
    """Map each output and probe to its formula, without the leading '='."""
    a, b = INPUTS
    valid = f"AND({valid_bit(a)},{valid_bit(b)})"
    signals = {
        "F6": nand(a, b),
        "H6": invert(a),
        "J6": invert("F6"),
        "L6": nand("H6", invert(b)),
        "N6": "N12",
        "B12": "F6",
        "F12": nand(a, "B12"),
        "J12": nand(b, "B12"),
        "N12": nand("F12", "J12"),
    }
    formulas = {"B8": f'IFERROR(IF({valid},"READY","INVALID"),"INVALID")'}
    for address, expression in signals.items():
        formulas[address] = f'IF($B$8="READY",{expression},"-")'
    return formulas
