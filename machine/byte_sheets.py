"""Presentation of the byte carry chain and the register clock trace."""

from .board import COLUMNS
from .bytes import BIT_COLUMNS, BIT_ROWS, PROGRAM, TICKS, byte_adder, registers
from .grid import Grid


def headings(grid, row, labels, columns=COLUMNS):
    """Place one label above each signal or trace column."""
    for col, label in zip(columns, labels, strict=True):
        grid.cell(f"{col}{row}", "label", label)


def byte_sheet(*, subtract=False):
    """Show the shared adder with operation-specific signals and readouts."""
    heights = [10, 42, 8, 24, 21, 40, 6, 25, 9, 24, 22] + [23] * 8
    heights += [28, 8, 25, 22] + [22] * 16
    grid = Grid(byte_adder(subtract=subtract), heights, [3] + [14, 2] * 7)
    cell = grid.cell
    title = "Subtraction" if subtract else "Byte adder"
    tag = "06" if subtract else "04"
    cell("B2:J2", "title", f"Excel Machine   /   {title}")
    cell("K2:N2", "tag", f"{tag}    /    ARITHMETIC")
    cell("B4:D4", "section", "UNSIGNED INPUTS")
    caption = "A − B    /    Borrow is 1 when A is less than B" if subtract else "8-BIT RESULT    /    Carry out is the ninth bit"
    cell("F4:N4", "section", caption)
    cell("B5", "input_label", "A")
    cell("D5", "input_label", "B")
    cell("F5:H5", "label", "BINARY")
    labels = ("BYTE", "BORROW", "EXACT") if subtract else ("BYTE", "CARRY", "TOTAL")
    headings(grid, 5, labels, "JLN")
    cell("B6", "input", 9 if subtract else 127)
    cell("D6", "input", 3 if subtract else 1)
    cell("F6:H6", "word")
    for col in "JLN":
        cell(col + "6", "lamp")
    cell("B8", "state")
    if subtract:
        cell("D8:N8", "help", "Enter whole numbers from 0 to 255.   Swap 9 and 3 to see a borrow.")
        cell("B10:N10", "section", "CARRY TRACE    /    Invert each bit of B and start with carry in = 1")
    else:
        cell("D8:N8", "help", "Enter whole numbers from 0 to 255.   Try changing A from 127 to 255.")
        cell("B10:N10", "section", "CARRY TRACE    /    Each carry out feeds the next row, starting with bit 0")
    headings(grid, 11, ("BIT", "A", "NOT B" if subtract else "B", "CARRY IN", "SUM", "CARRY OUT", "WEIGHT"))
    for bit, row in enumerate(BIT_ROWS):
        cell(f"B{row}", "label", bit)
        for col in "DFHJL":
            cell(f"{col}{row}", "value" if col == "J" else "bit")
        cell(f"N{row}", "bit", 1 << bit)
    if subtract:
        cell("B20", "label", "ZERO")
        cell("D20", "value")
        cell("F20", "label", "CARRY OUT")
        cell("H20", "value")
        cell("J20:N20", "help", "Borrow is the inverse of carry out.")
    else:
        cell("B20:N20", "help", "Read SUM from bottom to top.   The last carry is 1 when the total exceeds 255.")
    cell("B22:N22", "section", "GATE TRACE    /    Two half-adders per bit, in execution order")
    headings(grid, 23, ("BIT", "STAGE", "P", "Q", "R", "SUM", "CARRY"))
    for i in range(16):
        row = 24 + i
        cell(f"B{row}", "label", i // 2)
        cell(f"D{row}", "bit", i % 2 + 1)
        for col in "FHJLN":
            cell(f"{col}{row}", "bit")
    grid.highlight("L6 H12:H19 L12:L19 N24:N39" + (" D20 H20" if subtract else ""))
    grid.validate("B6 D6", byte=True)
    return grid.finish()


def register_sheet():
    """Render two independent write enables, a shared reset and the latched bits."""
    heights = [10, 42, 8, 24, 21, 40, 6, 25, 24, 22] + [26] * 8
    heights += [7, 24, 25] + ([25, 22] + [22] * 8 + [8]) * 2
    grid = Grid(registers(), heights, [3] + [11, 2] * 9, selection="D11")
    cell = grid.cell
    cell("B2:L2", "title", "Excel Machine   /   Registers")
    cell("M2:R2", "tag", "05    /    STORAGE")
    cell("B4:R4", "section", "AFTER TICK 8    /    Both registers start at zero")
    for ref, label in [("B5:D5", "R0 BINARY"), ("F5", "R0"), ("H5:J5", "R1 BINARY"),
                       ("L5", "R1"), ("N5:R5", "TRACE STATUS")]:
        cell(ref, "label", label)
    cell("B6:D6", "word")
    cell("F6", "lamp")
    cell("H6:J6", "word")
    cell("L6", "lamp")
    cell("N6:R6", "state")
    cell("B8:R8", "help", "Edit the amber cells.   Load 1 copies DATA, load 0 holds the previous byte.   Reset 1 clears both.")
    cell("B9:R9", "section", "CLOCK TRACE    /    One row per tick, with values shown after the clock edge")
    cell("B10", "label", "TICK")
    for col, label in zip("DFHJ", ("DATA", "LOAD R0", "LOAD R1", "RESET"), strict=True):
        cell(col + "10", "input_label", label)
    headings(grid, 10, ("R0", "R1"), "LN")
    cell("P10:R10", "label", "STATUS")
    for tick, (row, controls) in enumerate(zip(TICKS, PROGRAM, strict=True), 1):
        cell(f"B{row}", "label", tick)
        for col, value in zip("DFHJ", controls, strict=True):
            cell(f"{col}{row}", "switch", value)
        cell(f"L{row}", "value")
        cell(f"N{row}", "value")
        cell(f"P{row}:R{row}", "state")
    cell("B20:R20", "help", "At tick 3, change LOAD R0 to 1.   At tick 6, reset wins even with both loads enabled.")
    cell("B21:R21", "help", "DATA accepts 0 to 255.   Correct the first invalid row to resume the trace.")
    for label, start in [("R0", 24), ("R1", 35)]:
        cell(f"B{start-2}:R{start-2}", "section", f"{label}    /    Stored bits from most to least significant")
        headings(grid, start - 1, ["TICK"] + [f"BIT {i}" for i in range(7, -1, -1)], "B" + BIT_COLUMNS)
        for tick in range(8):
            cell(f"B{start+tick}", "label", tick + 1)
            for col in BIT_COLUMNS:
                cell(f"{col}{start+tick}", "bit")
    grid.highlight(" ".join(f"{col}{start}:{col}{start+7}" for start in (24, 35) for col in BIT_COLUMNS))
    grid.validate("D11:D18", byte=True)
    grid.validate("F11:F18 H11:H18 J11:J18")
    return grid.finish()
