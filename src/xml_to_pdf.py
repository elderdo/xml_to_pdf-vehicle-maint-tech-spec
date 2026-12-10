#!/usr/bin/env python3
"""Convert vehicle maintenance XML technical specifications into formatted PDFs."""

# These standard-library modules read command-line arguments, parse XML,
# create portable file paths, format the generated timestamp, and describe
# the expected dictionary fields for static type checking.
import sys
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from typing import TypedDict

# ReportLab's colors and LETTER page size control the PDF's appearance and
# paper dimensions. Its styles and inch unit make text and spacing consistent.
from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch

# These flowable objects are the building blocks placed into the PDF:
# paragraphs for text, spacers for gaps, and tables for structured information.
from reportlab.platypus import (
    Flowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


# TypedDict describes the keys expected in each record. It helps readers and
# code editors understand the data shape; it does not change the data at runtime.
class Fluid(TypedDict):
    """Fields collected for one approved fluid or capacity requirement."""

    code: str
    system: str
    spec: str
    capacity: str
    torque: str


class Task(TypedDict):
    """Fields collected for one inspection task."""

    code: str
    priority: str
    component: str
    procedure: str
    tolerance: str


class Spec(TypedDict):
    """Overall collection of details needed to build one maintenance PDF."""

    spec_id: str
    revision: str
    effective_date: str
    vehicle: dict[str, str]
    fluids: list[Fluid]
    tasks: list[Task]


def parse_spec(xml_path: Path) -> Spec:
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
        ValueError: If the required Vehicle section is missing.
    """
    # Parse the XML file into a tree, then start looking for data at its root.
    tree = ET.parse(xml_path)
    root = tree.getroot()

    # Find the Vehicle element, then turn its child elements into a dictionary.
    # For example, <Make>Ford</Make> becomes {"Make": "Ford"}.
    vehicle_el = root.find("Vehicle")
    # find() returns None when the XML has no Vehicle element. Check explicitly
    # so the error explains the missing data instead of failing during iteration.
    if vehicle_el is None:
        raise ValueError(f"Missing required <Vehicle> section in {xml_path}")

    # Some XML elements can have no text. "or ''" handles that case, and
    # strip() removes whitespace around values before they are stored.
    vehicle = {child.tag: (child.text or "").strip() for child in vehicle_el}

    # Find every fluid Item under FluidsAndCapacities and copy the fields used
    # in the PDF. The default "" keeps missing optional values as empty strings.
    fluids: list[Fluid] = []
    for item in root.findall("./FluidsAndCapacities/Item"):
        fluids.append({
            "code": item.attrib.get("code", ""),
            "system": item.findtext("System", "").strip(),
            "spec": item.findtext("Specification", "").strip(),
            "capacity": item.findtext("Capacity", "").strip(),
            "torque": item.findtext("TorqueSpec", "").strip(),
        })

    # Inspection tasks use the same approach: collect each task's attributes
    # and child text into a record with predictable field names.
    tasks: list[Task] = []
    for task in root.findall("./InspectionChecklist/Task"):
        tasks.append({
            "code": task.attrib.get("code", ""),
            "priority": task.attrib.get("priority", "STANDARD"),
            "component": task.findtext("Component", "").strip(),
            "procedure": task.findtext("Procedure", "").strip(),
            "tolerance": task.findtext("Tolerance", "").strip(),
        })

    # Return one normalized object so the PDF builder does not need to read XML.
    return {
        "spec_id": root.attrib.get("specId", "UNKNOWN"),
        "revision": root.attrib.get("revision", "1.0"),
        "effective_date": root.attrib.get("effectiveDate", ""),
        "vehicle": vehicle,
        "fluids": fluids,
        "tasks": tasks,
    }


def build_pdf(data: Spec, pdf_path: Path) -> None:
    """Create a formatted PDF document from parsed maintenance specification data.

    ReportLab receives the pieces of a document in a list called ``story``.
    Each piece is rendered into the PDF so that related information is grouped
    into a readable title block and tables.

    Args:
        data: Parsed specification data returned by :func:`parse_spec`.
        pdf_path: Destination path for the finished PDF file.
    """
    # Create the destination folder if needed; this allows paths such as
    # "output/spec.pdf" to work even when the output folder is not there yet.
    pdf_path.parent.mkdir(parents=True, exist_ok=True)

    # SimpleDocTemplate describes the page. Margins use inches for readability;
    # ReportLab converts those measurements to the units it uses internally.
    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=LETTER,
        leftMargin=0.6 * inch,
        rightMargin=0.6 * inch,
        topMargin=0.6 * inch,
        bottomMargin=0.6 * inch,
    )

    # Start with ReportLab's standard text styles, then customize the styles
    # used for this document so headings and table text look consistent.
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

    # "story" is the ordered list of content ReportLab will place on the page.
    # Adding paragraphs, tables, and spaces here builds the PDF from top to bottom.
    # A ReportLab Flowable is any item that can be placed in the document, such
    # as a paragraph, spacer, or table. Naming this type lets Pylance check that
    # the items appended below are valid and removes its "unknown append" errors.
    story: list[Flowable] = []
    v = data["vehicle"]

    # Header Block
    # Paragraph supports simple markup such as <b> for bold text.
    story.append(Paragraph("VEHICLE MAINTENANCE TECHNICAL SPECIFICATION", title_style))
    # Include source-specification details plus the current generation time so
    # readers can identify both the data version and when this PDF was created.
    meta_text = (
        f"<b>Spec ID:</b> {data['spec_id']} &nbsp;|&nbsp; "
        f"<b>Revision:</b> {data['revision']} &nbsp;|&nbsp; "
        f"<b>Effective:</b> {data['effective_date']} &nbsp;|&nbsp; "
        f"<b>Generated:</b> {datetime.now().strftime('%Y-%m-%d %H:%M')}"
    )
    story.append(Paragraph(meta_text, styles["Normal"]))
    # Add a small gap so the title block is visually separate from the tables.
    story.append(Spacer(1, 10))

    # Vehicle Identification Table
    story.append(Paragraph("1. Vehicle Identification & Service Interval", section_style))
    # Each inner list is one table row, and its values correspond to columns.
    # .get(key, "") supplies blank text if a vehicle field is not in the XML.
    veh_rows = [
        ["Unit Number", v.get("UnitNumber", ""), "Year / Make / Model", f"{v.get('Year', '')} {v.get('Make', '')} {v.get('Model', '')}"],
        ["VIN", v.get("VIN", ""), "Engine", v.get("Engine", "")],
        ["Service Interval", f"Every {v.get('ServiceIntervalMiles', '')} miles", "Status", "ACTIVE SPEC"],
    ]
    # Set column widths so longer details, such as the model, have room to fit.
    veh_table = Table(veh_rows, colWidths=[1.3 * inch, 2.1 * inch, 1.4 * inch, 2.5 * inch])
    # Each style rule is (setting, start cell, end cell, value). Table positions
    # are (column, row); -1 means the last column or row.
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
        # The first row contains column titles, not data from the XML.
        Paragraph("<b>Code</b>", cell_style),
        Paragraph("<b>System</b>", cell_style),
        Paragraph("<b>Specification</b>", cell_style),
        Paragraph("<b>Capacity</b>", cell_style),
        Paragraph("<b>Torque / Limit</b>", cell_style),
    ]]
    # Add one row per fluid so the table grows to match the XML contents.
    for f in data["fluids"]:
        fluid_rows.append([
            Paragraph(f["code"], cell_style),
            Paragraph(f["system"], cell_style),
            Paragraph(f["spec"], cell_style),
            Paragraph(f["capacity"], cell_style),
            Paragraph(f["torque"], cell_style),
        ])

    # The widths are tuned for this table's five columns and page size.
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
        # This heading row tells the reader what information each column holds.
        Paragraph("<b>Code</b>", cell_style),
        Paragraph("<b>Priority</b>", cell_style),
        Paragraph("<b>Component</b>", cell_style),
        Paragraph("<b>Inspection Procedure</b>", cell_style),
        Paragraph("<b>Pass Tolerance</b>", cell_style),
    ]]
    # Turn each parsed inspection task into a visible table row.
    for t in data["tasks"]:
        task_rows.append([
            Paragraph(t["code"], cell_style),
            Paragraph(f"<b>{t['priority']}</b>", cell_style),
            Paragraph(t["component"], cell_style),
            Paragraph(t["procedure"], cell_style),
            Paragraph(t["tolerance"], cell_style),
        ])

    # Allocate more width to the procedure and tolerance text, which is usually
    # longer than a task code or priority.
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

    # Render the ordered content and write the finished PDF to pdf_path.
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
    # sys.argv contains the command and any words passed after it. The XML path
    # is required; the PDF path is optional.
    if len(sys.argv) < 2:
        print("Usage: python src/xml_to_pdf.py <input.xml> [output.pdf]", file=sys.stderr)
        return 1

    # Convert command-line text into Path objects so file checks and path
    # operations use the standard library's cross-platform path handling.
    xml_path = Path(sys.argv[1])
    if not xml_path.is_file():
        print(f"Error: XML file not found: {xml_path}", file=sys.stderr)
        return 2

    # Use the caller's output path when provided; otherwise save under output/
    # using the input filename with a .pdf extension.
    pdf_path = Path(sys.argv[2]) if len(sys.argv) >= 3 else Path("output") / f"{xml_path.stem}.pdf"

    # First extract structured data from XML, then pass that data to the PDF
    # builder. Keeping these steps separate makes each one easier to reuse.
    spec_data = parse_spec(xml_path)
    build_pdf(spec_data, pdf_path)
    print(f"[OK] {xml_path} -> {pdf_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
