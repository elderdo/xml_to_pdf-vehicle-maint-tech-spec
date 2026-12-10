#!/usr/bin/env python3
"""Convert vehicle maintenance XML technical specifications into formatted PDFs."""

import sys
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


def parse_spec(xml_path: Path) -> dict:
    """Read an XML maintenance specification into a Python dictionary.

    ElementTree parses the XML structure, and this function extracts only the
    fields needed by the PDF builder.  A dictionary provides a simple format
    that both the PDF code and future tests can use.

    Args:
        xml_path: Path to the XML file that should be parsed.

    Returns:
        A dictionary containing the specification ID, revision, effective date,
        vehicle details, fluid requirements, and inspection tasks.

    Raises:
        xml.etree.ElementTree.ParseError: If the XML syntax is malformed.
        OSError: If the XML file cannot be opened.
    """
    tree = ET.parse(xml_path)
    root = tree.getroot()

    vehicle_el = root.find("Vehicle")
    vehicle = {child.tag: (child.text or "").strip() for child in vehicle_el}

    fluids = []
    for item in root.findall("./FluidsAndCapacities/Item"):
        fluids.append({
            "code": item.attrib.get("code", ""),
            "system": item.findtext("System", "").strip(),
            "spec": item.findtext("Specification", "").strip(),
            "capacity": item.findtext("Capacity", "").strip(),
            "torque": item.findtext("TorqueSpec", "").strip(),
        })

    tasks = []
    for task in root.findall("./InspectionChecklist/Task"):
        tasks.append({
            "code": task.attrib.get("code", ""),
            "priority": task.attrib.get("priority", "STANDARD"),
            "component": task.findtext("Component", "").strip(),
            "procedure": task.findtext("Procedure", "").strip(),
            "tolerance": task.findtext("Tolerance", "").strip(),
        })

    return {
        "spec_id": root.attrib.get("specId", "UNKNOWN"),
        "revision": root.attrib.get("revision", "1.0"),
        "effective_date": root.attrib.get("effectiveDate", ""),
        "vehicle": vehicle,
        "fluids": fluids,
        "tasks": tasks,
    }


def build_pdf(data: dict, pdf_path: Path) -> None:
    """Create a formatted PDF document from parsed maintenance specification data.

    ReportLab receives the pieces of a document in a list called ``story``.
    Each piece is rendered into the PDF so that related information is grouped
    into a readable title block and tables.

    Args:
        data: Parsed specification data returned by :func:`parse_spec`.
        pdf_path: Destination path for the finished PDF file.
    """
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=LETTER,
        leftMargin=0.6 * inch,
        rightMargin=0.6 * inch,
        topMargin=0.6 * inch,
        bottomMargin=0.6 * inch,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "SpecTitle",
        parent=styles["Heading1"],
        fontSize=16,
        textColor=colors.HexColor("#1B365D"),
        spaceAfter=4,
    )
    section_style = ParagraphStyle(
        "SectionHeader",
        parent=styles["Heading2"],
        fontSize=12,
        textColor=colors.HexColor("#1B365D"),
        spaceBefore=12,
        spaceAfter=6,
    )
    cell_style = ParagraphStyle(
        "CellText",
        parent=styles["Normal"],
        fontSize=8.5,
        leading=11,
    )

    story = []
    v = data["vehicle"]

    # Header Block
    story.append(Paragraph("VEHICLE MAINTENANCE TECHNICAL SPECIFICATION", title_style))
    meta_text = (
        f"<b>Spec ID:</b> {data['spec_id']} &nbsp;|&nbsp; "
        f"<b>Revision:</b> {data['revision']} &nbsp;|&nbsp; "
        f"<b>Effective:</b> {data['effective_date']} &nbsp;|&nbsp; "
        f"<b>Generated:</b> {datetime.now().strftime('%Y-%m-%d %H:%M')}"
    )
    story.append(Paragraph(meta_text, styles["Normal"]))
    story.append(Spacer(1, 10))

    # Vehicle Identification Table
    story.append(Paragraph("1. Vehicle Identification & Service Interval", section_style))
    veh_rows = [
        ["Unit Number", v.get("UnitNumber", ""), "Year / Make / Model", f"{v.get('Year', '')} {v.get('Make', '')} {v.get('Model', '')}"],
        ["VIN", v.get("VIN", ""), "Engine", v.get("Engine", "")],
        ["Service Interval", f"Every {v.get('ServiceIntervalMiles', '')} miles", "Status", "ACTIVE SPEC"],
    ]
    veh_table = Table(veh_rows, colWidths=[1.3 * inch, 2.1 * inch, 1.4 * inch, 2.5 * inch])
    veh_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#E8EEF5")),
        ("BACKGROUND", (2, 0), (2, -1), colors.HexColor("#E8EEF5")),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#B0BEC5")),
        ("PADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(veh_table)

    # Fluids & Capacities Table
    story.append(Paragraph("2. Approved Fluids, Capacities & Torque Specs", section_style))
    fluid_rows = [[
        Paragraph("<b>Code</b>", cell_style),
        Paragraph("<b>System</b>", cell_style),
        Paragraph("<b>Specification</b>", cell_style),
        Paragraph("<b>Capacity</b>", cell_style),
        Paragraph("<b>Torque / Limit</b>", cell_style),
    ]]
    for f in data["fluids"]:
        fluid_rows.append([
            Paragraph(f["code"], cell_style),
            Paragraph(f["system"], cell_style),
            Paragraph(f["spec"], cell_style),
            Paragraph(f["capacity"], cell_style),
            Paragraph(f["torque"], cell_style),
        ])

    fluid_table = Table(fluid_rows, colWidths=[0.8 * inch, 1.4 * inch, 2.3 * inch, 1.3 * inch, 1.5 * inch])
    fluid_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1B365D")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7F9FC")]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#B0BEC5")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(fluid_table)

    # Inspection Checklist Table
    story.append(Paragraph("3. Scheduled Inspection Checklist & Tolerances", section_style))
    task_rows = [[
        Paragraph("<b>Code</b>", cell_style),
        Paragraph("<b>Priority</b>", cell_style),
        Paragraph("<b>Component</b>", cell_style),
        Paragraph("<b>Inspection Procedure</b>", cell_style),
        Paragraph("<b>Pass Tolerance</b>", cell_style),
    ]]
    for t in data["tasks"]:
        task_rows.append([
            Paragraph(t["code"], cell_style),
            Paragraph(f"<b>{t['priority']}</b>", cell_style),
            Paragraph(t["component"], cell_style),
            Paragraph(t["procedure"], cell_style),
            Paragraph(t["tolerance"], cell_style),
        ])

    task_table = Table(task_rows, colWidths=[0.7 * inch, 0.8 * inch, 1.5 * inch, 2.5 * inch, 1.8 * inch])
    task_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1B365D")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7F9FC")]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#B0BEC5")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(task_table)

    doc.build(story)


def main() -> int:
    """Validate command-line input and create one PDF from one XML file.

    This entry point provides a convenient way to run the program directly.
    It checks that enough arguments were supplied and that the XML file exists
    before parsing it, which prevents confusing errors later in the workflow.

    Returns:
        Zero when the PDF is created; one when arguments are missing; two when
        the requested XML file does not exist.
    """
    if len(sys.argv) < 2:
        print("Usage: python src/xml_to_pdf.py <input.xml> [output.pdf]", file=sys.stderr)
        return 1

    xml_path = Path(sys.argv[1])
    if not xml_path.is_file():
        print(f"Error: XML file not found: {xml_path}", file=sys.stderr)
        return 2

    pdf_path = Path(sys.argv[2]) if len(sys.argv) >= 3 else Path("output") / f"{xml_path.stem}.pdf"

    spec_data = parse_spec(xml_path)
    build_pdf(spec_data, pdf_path)
    print(f"[OK] {xml_path} -> {pdf_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
