"""Visual conventions for circuit worksheets. Only amber input cells are unlocked."""

from xml.etree import ElementTree as ET

from .xlsx import MAIN

INK = "10233B"
NAVY = "1B3653"
TEAL = "0D736C"
MINT = "9AF2D3"
ICE = "E7EFF6"
WHITE = "FFFFFF"
AMBER = "FFCE72"

# Foreground, fill, point size, bold, alignment
THEME = {
    "normal": (INK, WHITE, 11, False, "center"),
    "title": (WHITE, INK, 22, True, "left"),
    "tag": (MINT, INK, 11, True, "right"),
    "section": (TEAL, WHITE, 11, True, "left"),
    "input_label": (INK, AMBER, 10, True, "center"),
    "input": (INK, AMBER, 25, True, "center"),
    "label": (WHITE, NAVY, 10, True, "center"),
    "lamp": (WHITE, NAVY, 25, True, "center"),
    "binary": (MINT, INK, 25, True, "center"),
    "state": (WHITE, TEAL, 10, True, "center"),
    "help": (NAVY, WHITE, 11, False, "left"),
    "probe_label": (INK, ICE, 10, True, "center"),
    "probe": (INK, ICE, 17, True, "center"),
    "bit": (INK, ICE, 12, False, "center"),
    "switch": (INK, AMBER, 13, True, "center"),
    "word": (MINT, INK, 18, True, "center"),
    "value": (WHITE, NAVY, 13, True, "center"),
}
STYLE = {name: str(i) for i, name in enumerate(THEME)}


def styles():
    """Create shared formats and conditional colors for high signals and active rows."""
    root = ET.Element("styleSheet", xmlns=MAIN)
    fonts = ET.SubElement(root, "fonts", count=str(len(THEME)))
    fills = ET.SubElement(root, "fills")
    for pattern in ("none", "gray125"):
        ET.SubElement(ET.SubElement(fills, "fill"), "patternFill", patternType=pattern)
    ET.SubElement(ET.SubElement(root, "borders", count="1"), "border")
    base = dict(numFmtId="0", fontId="0", fillId="0", borderId="0")
    ET.SubElement(ET.SubElement(root, "cellStyleXfs", count="1"), "xf", **base)
    formats = ET.SubElement(root, "cellXfs", count=str(len(THEME)))
    for name, (fg, bg, size, bold, align) in THEME.items():
        font = ET.SubElement(fonts, "font")
        if bold:
            ET.SubElement(font, "b")
        ET.SubElement(font, "sz", val=str(size))
        ET.SubElement(font, "color", rgb="FF" + fg)
        ET.SubElement(font, "name", val="Calibri")
        fill = ET.SubElement(ET.SubElement(fills, "fill"), "patternFill", patternType="solid")
        ET.SubElement(fill, "fgColor", rgb="FF" + bg)
        fmt = ET.SubElement(formats, "xf", xfId="0", numFmtId="1" if name in ("lamp", "probe", "bit", "value") else "0",
                            applyNumberFormat="1", borderId="0",
                            fontId=STYLE[name], fillId=str(len(fills) - 1),
                            applyFont="1", applyFill="1", applyAlignment="1")
        ET.SubElement(fmt, "alignment", horizontal=align, vertical="center",
                      indent="0" if align == "center" else "1")
        if name in ("input", "switch"):
            fmt.set("applyProtection", "1")
            ET.SubElement(fmt, "protection", locked="0")
    fills.set("count", str(len(fills)))
    ET.SubElement(ET.SubElement(root, "cellStyles", count="1"), "cellStyle", name="Normal", xfId="0", builtinId="0")
    dxfs = ET.SubElement(root, "dxfs", count="2")
    for fg, bg in [(INK, MINT), (WHITE, TEAL)]:
        dxf = ET.SubElement(dxfs, "dxf")
        ET.SubElement(ET.SubElement(dxf, "font"), "color", rgb="FF" + fg)
        pattern = ET.SubElement(ET.SubElement(dxf, "fill"), "patternFill")
        ET.SubElement(pattern, "bgColor", rgb="FF" + bg)
    return root
