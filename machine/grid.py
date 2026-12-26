"""Common construction of protected circuit worksheets."""

from xml.etree import ElementTree as ET

from .styles import STYLE
from .xlsx import MAIN


class Grid:
    """Collect cells, merged ranges, formatting and input rules in XLSX order."""

    def __init__(self, formulas, heights, widths, selection="B6"):
        """Create an empty printable worksheet with the supplied row and column sizes."""
        self.formulas = formulas
        self.sheet = ET.Element("worksheet", xmlns=MAIN)
        ET.SubElement(ET.SubElement(self.sheet, "sheetPr"), "pageSetUpPr", fitToPage="1")
        view = ET.SubElement(ET.SubElement(self.sheet, "sheetViews"), "sheetView",
                             workbookViewId="0", showGridLines="0", zoomScale="90")
        ET.SubElement(view, "selection", activeCell=selection, sqref=selection)
        cols = ET.SubElement(self.sheet, "cols")
        for i, width in enumerate(widths, 1):
            ET.SubElement(cols, "col", min=str(i), max=str(i), width=str(width), customWidth="1")
        data = ET.SubElement(self.sheet, "sheetData")
        self.rows = {i: ET.SubElement(data, "row", r=str(i), ht=str(h), customHeight="1")
                     for i, h in enumerate(heights, 1)}
        self.merges = []
        self.rules = []
        self.validations = []

    def cell(self, ref, style, value=None):
        """Write a literal or live formula at the top left of an optional merged range."""
        if ":" in ref:
            self.merges.append(ref)
        address = ref.split(":")[0]
        element = ET.SubElement(self.rows[int(address[1:])], "c", r=address, s=STYLE[style])
        if address in self.formulas:
            if style in ("state", "binary", "word"):
                element.set("t", "str")
            ET.SubElement(element, "f").text = self.formulas[address]
        elif isinstance(value, int):
            ET.SubElement(element, "v").text = str(value)
        else:
            element.set("t", "inlineStr")
            ET.SubElement(ET.SubElement(element, "is"), "t").text = value

    def highlight(self, ranges, expression=None):
        """Highlight high bits or use a custom expression to highlight a row."""
        block = ET.Element("conditionalFormatting", sqref=ranges)
        rule = ET.SubElement(block, "cfRule", priority=str(len(self.rules) + 1))
        if expression is None:
            rule.attrib.update(type="cellIs", operator="equal", dxfId="0")
        else:
            rule.attrib.update(type="expression", dxfId="1")
        ET.SubElement(rule, "formula").text = expression or "1"
        self.rules.append(block)

    def validate(self, ranges, *, byte=False):
        """Accept only whole bytes or offer a bit dropdown with a stop alert."""
        rule = ET.Element("dataValidation", sqref=ranges, allowBlank="0",
                          showErrorMessage="1", errorStyle="stop")
        if byte:
            rule.attrib.update(type="whole", operator="between", errorTitle="Invalid byte",
                               error="Enter a whole number from 0 to 255.")
            ET.SubElement(rule, "formula1").text = "0"
            ET.SubElement(rule, "formula2").text = "255"
        else:
            rule.attrib.update(type="list", errorTitle="Invalid bit", error="Choose 0 or 1.")
            ET.SubElement(rule, "formula1").text = '"0,1"'
        self.validations.append(rule)

    def finish(self):
        """Append protection, ranges, rules and print settings after cell data."""
        sheet = self.sheet
        ET.SubElement(sheet, "sheetProtection", sheet="1", objects="1", scenarios="1")
        merged = ET.SubElement(sheet, "mergeCells", count=str(len(self.merges)))
        for ref in self.merges:
            ET.SubElement(merged, "mergeCell", ref=ref)
        sheet.extend(self.rules)
        ET.SubElement(sheet, "dataValidations", count=str(len(self.validations))).extend(self.validations)
        ET.SubElement(sheet, "pageMargins", left="0.25", right="0.25", top="0.3", bottom="0.3",
                      header="0", footer="0")
        ET.SubElement(sheet, "pageSetup", paperSize="9", orientation="landscape", fitToWidth="1", fitToHeight="1")
        return sheet
