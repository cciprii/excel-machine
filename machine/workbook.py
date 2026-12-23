"""Lay out the editable switches, signal probes and reference table in Excel."""

from pathlib import Path
from xml.etree import ElementTree as ET

from .board import (ADDER_HEADERS, ADDER_TABLE, COLUMNS, HEADERS, INPUTS,
                    TRUTH_TABLE, adder_circuit, circuit)
from .styles import STYLE, styles
from .xlsx import MAIN, save


def worksheet(*, title, tag, outputs, footer, columns, headers, table, formulas, lamps):
    """Render a two-switch circuit, its XOR probes and a reference table."""
    sheet = ET.Element("worksheet", xmlns=MAIN)
    ET.SubElement(ET.SubElement(sheet, "sheetPr"), "pageSetUpPr", fitToPage="1")
    view = ET.SubElement(ET.SubElement(sheet, "sheetViews"), "sheetView",
                         workbookViewId="0", showGridLines="0", zoomScale="90")
    ET.SubElement(view, "selection", activeCell="B6", sqref="B6")
    widths = ET.SubElement(sheet, "cols")
    for i, width in enumerate([3, 14, 2, 14, 4, 14, 2, 14, 2, 14, 2, 14, 2, 14, 3], 1):
        ET.SubElement(widths, "col", min=str(i), max=str(i), width=str(width), customWidth="1")

    data = ET.SubElement(sheet, "sheetData")
    heights = [10, 42, 8, 24, 21, 40, 6, 25, 9, 24, 23, 30, 8, 24, 22, 23, 23, 23, 23, 28]
    rows = {i: ET.SubElement(data, "row", r=str(i), ht=str(h), customHeight="1")
            for i, h in enumerate(heights, 1)}
    merges = []

    def cell(ref, style, value=None):
        """Write a literal or a live formula in the first cell of a range."""
        if ":" in ref:
            merges.append(ref)
        address = ref.split(":")[0]
        element = ET.SubElement(rows[int(address[1:])], "c", r=address, s=STYLE[style])
        if address in formulas:
            if address == "B8" or style == "binary":
                element.set("t", "str")
            ET.SubElement(element, "f").text = formulas[address]
        elif isinstance(value, int):
            ET.SubElement(element, "v").text = str(value)
        else:
            element.set("t", "inlineStr")
            ET.SubElement(ET.SubElement(element, "is"), "t").text = value

    def span(column, row):
        """Expand a column or horizontal span such as J:L into a row range."""
        return ":".join(f"{letter}{row}" for letter in column.split(":"))

    cell("B2:J2", "title", f"Excel Machine   /   {title}")
    cell("K2:N2", "tag", tag)
    cell("B4:D4", "section", "INPUT SWITCHES")
    cell("F4:N4", "section", outputs)
    for col, label in zip(columns, headers, strict=True):
        address = span(col, 6)
        switch = address in INPUTS
        cell(span(col, 5), "input_label" if switch else "label", label)
        if switch:
            cell(address, "input", int(address == INPUTS[0]))
        else:
            cell(address, "binary" if label == "BINARY" else "lamp")
    cell("B8", "state")
    cell("D8:N8", "help", "Enter 0 or 1 in the two amber cells.   A dash means an input is invalid.")
    cell("B10:N10", "section", "INSIDE XOR    /    Follow the four NAND gates from left to right")
    for ref, label in [("B:D", "P   =   A NAND B"), ("F:H", "Q   =   A NAND P"),
                       ("J:L", "R   =   B NAND P"), ("N", "Q NAND R")]:
        cell(span(ref, 11), "probe_label", label)
        cell(span(ref, 12), "probe")
    cell("B14:N14", "section", "TRUTH TABLE    /    The highlighted row matches your switches")
    for col, label in zip(columns, headers, strict=True):
        cell(span(col, 15), "label", label)
    for i, values in enumerate(table, 16):
        for col, value in zip(columns, values, strict=True):
            cell(span(col, i), "bit", value)
    cell("B20:N20", "help", footer)
    ET.SubElement(sheet, "sheetProtection", sheet="1", objects="1", scenarios="1")
    merged = ET.SubElement(sheet, "mergeCells", count=str(len(merges)))
    for ref in merges:
        ET.SubElement(merged, "mergeCell", ref=ref)
    high = ET.SubElement(sheet, "conditionalFormatting", sqref=lamps)
    rule = ET.SubElement(high, "cfRule", type="cellIs", operator="equal", priority="1", dxfId="0")
    ET.SubElement(rule, "formula").text = "1"
    active = ET.SubElement(sheet, "conditionalFormatting", sqref="B16:N19")
    rule = ET.SubElement(active, "cfRule", type="expression", priority="2", dxfId="1")
    ET.SubElement(rule, "formula").text = 'AND($B$8="READY",$B16=$B$6,$D16=$D$6)'
    check = ET.SubElement(ET.SubElement(sheet, "dataValidations", count="1"), "dataValidation",
                          type="list", sqref=" ".join(INPUTS), allowBlank="0", showErrorMessage="1",
                          errorStyle="stop", errorTitle="Invalid bit", error="Choose 0 or 1.")
    ET.SubElement(check, "formula1").text = '"0,1"'
    ET.SubElement(sheet, "pageMargins", left="0.25", right="0.25", top="0.3", bottom="0.3",
                  header="0", footer="0")
    ET.SubElement(sheet, "pageSetup", paperSize="9", orientation="landscape", fitToWidth="1", fitToHeight="1")
    return sheet


def build(path: Path):
    """Write a new workbook with the starting input pair (1, 0)."""
    logic = worksheet(
        title="Logic gates", tag="01    /    GATES", outputs="LIVE OUTPUTS",
        columns=COLUMNS, headers=HEADERS, table=TRUTH_TABLE, formulas=circuit(),
        lamps="F6 H6 J6 L6 N6",
        footer="Set both bits to 1.   Why does OR stay high while XOR drops to 0?",
    )
    adders = worksheet(
        title="Half-adder", tag="02    /    ADDERS", outputs="CARRY = AND      /      SUM = XOR",
        columns=("B", "D", "F", "H", "J:L", "N"), headers=ADDER_HEADERS, table=ADDER_TABLE,
        formulas=adder_circuit(), lamps="F6 H6",
        footer="Read carry first, then sum.   With both inputs at 1, the result is 10 in binary (2 in decimal).",
    )
    save(path, {"Logic": logic, "Adders": adders}, styles())
