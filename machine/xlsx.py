"""Small XLSX writer. Cell formulas are evaluated by the spreadsheet."""

from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PACKAGE = "http://schemas.openxmlformats.org/package/2006"
MIME = "application/vnd.openxmlformats-officedocument.spreadsheetml."


def xml(root):
    """Serialize a complete XML part."""
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def relationships(*links):
    """Assign the relationship IDs in the order each part references them."""
    root = ET.Element("Relationships", xmlns=f"{PACKAGE}/relationships")
    for number, (kind, target) in enumerate(links, 1):
        ET.SubElement(root, "Relationship", Id=f"rId{number}", Type=f"{REL}/{kind}", Target=target)
    return xml(root)


def save(path: Path, worksheets: dict[str, ET.Element], styles: ET.Element):
    """Package named worksheets and shared styles with reproducible timestamps."""
    types = ET.Element("Types", xmlns=f"{PACKAGE}/content-types")
    ET.SubElement(types, "Default", Extension="rels", ContentType="application/vnd.openxmlformats-package.relationships+xml")
    ET.SubElement(types, "Default", Extension="xml", ContentType="application/xml")
    for part, kind in [("workbook", "sheet.main"), ("styles", "styles")]:
        ET.SubElement(types, "Override", PartName=f"/xl/{part}.xml", ContentType=f"{MIME}{kind}+xml")

    book = ET.Element("workbook", xmlns=MAIN, attrib={"xmlns:r": REL})
    sheets = ET.SubElement(book, "sheets")
    links = []
    parts = {}
    for number, (name, sheet) in enumerate(worksheets.items(), 1):
        target = f"worksheets/sheet{number}.xml"
        ET.SubElement(sheets, "sheet", name=name, sheetId=str(number), attrib={"r:id": f"rId{number}"})
        ET.SubElement(types, "Override", PartName=f"/xl/{target}", ContentType=f"{MIME}worksheet+xml")
        links.append(("worksheet", target))
        parts[f"xl/{target}"] = xml(sheet)
    ET.SubElement(book, "calcPr", calcMode="auto", fullCalcOnLoad="1")

    parts.update({
        "[Content_Types].xml": xml(types),
        "_rels/.rels": relationships(("officeDocument", "xl/workbook.xml")),
        "xl/workbook.xml": xml(book),
        "xl/_rels/workbook.xml.rels": relationships(*links, ("styles", "styles.xml")),
        "xl/styles.xml": xml(styles),
    })
    with ZipFile(path, "w") as archive:
        for name, data in parts.items():
            archive.writestr(ZipInfo(name), data, compress_type=ZIP_DEFLATED)
