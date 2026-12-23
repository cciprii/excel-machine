"""One-bit arithmetic built from the same NAND gates as the logic circuit."""

from .gates import invert, nand


def half_adder(a: str, b: str, *, p: str, q: str, r: str,
               carry: str, sum_bit: str) -> dict[str, str]:
    """Wire a half-adder at the supplied cell addresses, with no carry input.

    The XOR path uses four NAND gates. Inverting its first signal P also
    gives A AND B, so the carry path needs only one additional gate.
    """
    return {
        p: nand(a, b),
        q: nand(a, p),
        r: nand(b, p),
        sum_bit: nand(q, r),
        carry: invert(p),
    }
