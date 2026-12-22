"""One-bit gates, expressed as Excel formulas in terms of NAND."""


def nand(a: str, b: str) -> str:
    """Return a numeric bit. Both operands must already be validated bits."""
    return f"--NOT(AND({a},{b}))"


def invert(a: str) -> str:
    """Tie both inputs of one NAND gate to the same signal."""
    return nand(a, a)


def valid_bit(cell: str) -> str:
    """Accept only literal numeric bits and reject formula inputs."""
    return f"AND(ISNUMBER({cell}),NOT(_xlfn.ISFORMULA({cell})),OR({cell}=0,{cell}=1))"
