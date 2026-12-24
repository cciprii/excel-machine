"""One-bit arithmetic built from the same NAND gates as the logic circuit."""

from dataclasses import asdict, dataclass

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


@dataclass(frozen=True)
class HalfAdderPins:
    """Cell addresses of the three internal NANDs and the two outputs."""

    p: str
    q: str
    r: str
    sum_bit: str
    carry: str


def full_adder(a: str, b: str, carry_in: str, *, first: HalfAdderPins,
               second: HalfAdderPins, carry_out: str) -> dict[str, str]:
    """Chain two half-adders and OR their carries using De Morgan's law.

    The first sum feeds the second stage, whose sum is the final low bit.
    Both carries remain available for display and inspection.
    """
    signals = half_adder(a, b, **asdict(first))
    signals.update(half_adder(first.sum_bit, carry_in, **asdict(second)))
    signals[carry_out] = nand(invert(first.carry), invert(second.carry))
    return signals
