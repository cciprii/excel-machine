"""Decode byte inputs, add or subtract with eight full-adders and clock two 8-bit registers."""

from .adders import HalfAdderPins, full_adder
from .gates import invert, nand, valid_bit

BIT_ROWS = range(12, 20)  # Least significant bit first
TICKS = range(11, 19)
BIT_COLUMNS = "DFHJLNPR"  # Most significant bit first on the register display
# Each clock edge samples data, load R0, load R1 and synchronous reset.
PROGRAM = (
    (127, 1, 0, 0),
    (1,   0, 1, 0),
    (99,  0, 0, 0),
    (128, 1, 0, 0),
    (255, 1, 1, 0),
    (42,  1, 1, 1),
    (13,  0, 1, 0),
    (7,   1, 0, 0),
)


def valid_byte(cell: str) -> str:
    """Require a literal integer byte even when paste bypasses validation."""
    return (f"AND(ISNUMBER({cell}),NOT(_xlfn.ISFORMULA({cell})),"
            f"{cell}>=0,{cell}<=255,{cell}=INT({cell}))")


def input_bit(cell: str, bit: int) -> str:
    """Decode one bit of an unsigned decimal input for the gate network."""
    return f"MOD(INT({cell}/{1 << bit}),2)"


def status(*checks: str) -> str:
    """Report a bad input or an upstream failure without showing sheet errors."""
    return f'IFERROR(IF(AND({",".join(checks)}),"READY","INVALID"),"INVALID")'


def when_ready(state: str, expression: str) -> str:
    """Blank an invalid signal with a dash, keeping it distinct from bit zero."""
    return f'IF({state}="READY",{expression},"-")'


def pins(row: int) -> HalfAdderPins:
    """Locate a half-adder's three NAND probes, sum and carry on one row."""
    return HalfAdderPins(*(f"{col}{row}" for col in "FHJLN"))


def byte_adder(*, subtract: bool = False) -> dict[str, str]:
    """Ripple carry through eight full-adders, optionally computing A + NOT B + 1.

    In subtraction mode, a missing final carry means unsigned borrow. The
    physical result is always the low byte, even when the exact difference
    falls outside the signed eight-bit range.
    """
    signals = {}
    carry_in = "1" if subtract else "0"
    for bit, row in enumerate(BIT_ROWS):
        first, second = pins(24 + 2 * bit), pins(25 + 2 * bit)
        signals[f"D{row}"] = input_bit("B6", bit)
        b = input_bit("D6", bit)
        signals[f"F{row}"] = invert(b) if subtract else b
        signals[f"H{row}"] = carry_in
        signals.update(full_adder(f"D{row}", f"F{row}", f"H{row}", first=first,
                                  second=second, carry_out=f"L{row}"))
        signals[f"J{row}"] = second.sum_bit
        carry_in = f"L{row}"
    # Display conversion only. Neither operand is used to calculate these readouts.
    signals["F6"] = "&".join(f"J{row}" for row in reversed(BIT_ROWS))
    signals["J6"] = "SUMPRODUCT(J12:J19,N12:N19)"
    if subtract:
        signals["L6"] = invert("L19")
        signals["N6"] = "J6-256*L6"
        signals["D20"] = "--NOT(OR(J12:J19))"
        signals["H20"] = "L19"
    else:
        signals["L6"] = "L19"
        signals["N6"] = "J6+256*L6"
    formulas = {address: when_ready("$B$8", value) for address, value in signals.items()}
    formulas["B8"] = status(valid_byte("B6"), valid_byte("D6"))
    return formulas


def register_bit(data: str, previous: str, load: str, reset: str) -> str:
    """Select incoming or held data with NAND gates, then apply active-high reset."""
    selected = nand(nand(load, data), nand(invert(load), previous))
    return invert(nand(selected, invert(reset)))


def registers() -> dict[str, str]:
    """Build a finite clock trace with simultaneous writes and a zero initial state."""
    formulas = {}
    for tick, row in enumerate(TICKS):
        inputs = [valid_byte(f"D{row}"), *(valid_bit(f"{col}{row}") for col in "FHJ")]
        if tick:
            inputs.append(f'P{row - 1}="READY"')
        formulas[f"P{row}"] = status(*inputs)
        for start, load, output in [(24, "F", "L"), (35, "H", "N")]:
            bits = []
            for bit, col in enumerate(reversed(BIT_COLUMNS)):
                address = f"{col}{start + tick}"
                previous = f"{col}{start + tick - 1}" if tick else "0"
                next_bit = register_bit(input_bit(f"D{row}", bit), previous, f"{load}{row}", f"J{row}")
                formulas[address] = when_ready(f"P{row}", next_bit)
                bits.append(f"{address}*{1 << bit}")
            formulas[f"{output}{row}"] = when_ready(f"P{row}", "+".join(bits))
    formulas["N6"] = "P18"
    for binary, decimal, last, source in [("B6", "F6", 31, "L18"), ("H6", "L6", 42, "N18")]:
        formulas[binary] = when_ready("N6", "&".join(f"{col}{last}" for col in BIT_COLUMNS))
        formulas[decimal] = when_ready("N6", source)
    return formulas
