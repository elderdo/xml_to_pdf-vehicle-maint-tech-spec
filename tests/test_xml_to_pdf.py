#!/usr/bin/env python3
"""Unit and integration tests for the XML-to-PDF maintenance spec pipeline."""

# These standard-library modules let the tests adjust Python's import path,
# create temporary test files, run assertions, check XML parse errors, and
# construct filesystem paths safely.
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

# Allow importing modules from src/ when running unittest from project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

# Import the same functions that the application uses so tests can verify
# directory conversion, XML parsing, and PDF creation. E402 is expected here:
# src/ must be added to sys.path above before these project imports can work.
from batch_runner import convert_directory  # noqa: E402
from xml_to_pdf import build_pdf, parse_spec  # noqa: E402


SAMPLE_XML = """<?xml version="1.0" encoding="UTF-8"?>
<MaintenanceSpec specId="TEST-999" revision="2.0" effectiveDate="2026-12-09">
    <Vehicle>
        <UnitNumber>TST-999</UnitNumber>
        <Make>Kenworth</Make>
        <Model>T680</Model>
        <Year>2025</Year>
        <VIN>1XKYDP9X0SJ999999</VIN>
        <Engine>PACCAR MX-13</Engine>
        <ServiceIntervalMiles>25000</ServiceIntervalMiles>
    </Vehicle>
    <FluidsAndCapacities>
        <Item code="ENG-OIL">
            <System>Engine Crankcase</System>
            <Specification>SAE 10W-30 FA-4</Specification>
            <Capacity>40.0 Quarts</Capacity>
            <TorqueSpec>Drain Plug: 45 ft-lbs</TorqueSpec>
        </Item>
    </FluidsAndCapacities>
    <InspectionChecklist>
        <Task priority="CRITICAL" code="BRK-99">
            <Component>Air Dryer Cartridge</Component>
            <Procedure>Drain wet tank and check for moisture or oil carryover.</Procedure>
            <Tolerance>Zero liquid moisture</Tolerance>
        </Task>
    </InspectionChecklist>
</MaintenanceSpec>
"""


class TestXmlParsingUnit(unittest.TestCase):
    """Unit tests for parse_spec()."""

    def test_parse_valid_spec_extracts_all_sections(self) -> None:
        """Verify that valid XML fields are placed into the expected dictionary."""
        with tempfile.TemporaryDirectory() as tmp:
            xml_file = Path(tmp) / "valid.xml"
            xml_file.write_text(SAMPLE_XML, encoding="utf-8")

            parsed = parse_spec(xml_file)

            self.assertEqual(parsed["spec_id"], "TEST-999")
            self.assertEqual(parsed["revision"], "2.0")
            self.assertEqual(parsed["vehicle"]["UnitNumber"], "TST-999")
            self.assertEqual(parsed["vehicle"]["Make"], "Kenworth")
            self.assertEqual(len(parsed["fluids"]), 1)
            self.assertEqual(parsed["fluids"][0]["code"], "ENG-OIL")
            self.assertEqual(len(parsed["tasks"]), 1)
            self.assertEqual(parsed["tasks"][0]["priority"], "CRITICAL")

    def test_parse_malformed_xml_raises_parse_error(self) -> None:
        """Verify that malformed XML raises an ElementTree parsing error."""
        with tempfile.TemporaryDirectory() as tmp:
            bad_xml = Path(tmp) / "broken.xml"
            bad_xml.write_text("<MaintenanceSpec><Unclosed></MaintenanceSpec>", encoding="utf-8")

            with self.assertRaises(ET.ParseError):
                parse_spec(bad_xml)

    def test_parse_missing_vehicle_section_raises_clear_error(self) -> None:
        """Explain that the required Vehicle section is missing from valid XML."""
        with tempfile.TemporaryDirectory() as tmp:
            xml_file = Path(tmp) / "missing_vehicle.xml"
            xml_file.write_text("<MaintenanceSpec />", encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "Missing required <Vehicle> section"):
                parse_spec(xml_file)


class TestPdfGenerationIntegration(unittest.TestCase):
    """Integration tests for single-file and batch XML-to-PDF conversion."""

    def test_build_pdf_creates_non_empty_valid_pdf(self) -> None:
        """Verify that PDF generation creates a real, non-empty PDF file."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            xml_file = tmp_path / "spec.xml"
            pdf_file = tmp_path / "out" / "spec.pdf"
            xml_file.write_text(SAMPLE_XML, encoding="utf-8")

            data = parse_spec(xml_file)
            build_pdf(data, pdf_file)

            self.assertTrue(pdf_file.is_file())
            self.assertGreater(pdf_file.stat().st_size, 1000)
            with pdf_file.open("rb") as f:
                self.assertEqual(f.read(5), b"%PDF-")

    def test_batch_convert_directory_processes_sample_data(self) -> None:
        """Verify that every XML fixture produces a PDF in the batch workflow."""
        sample_data_dir = PROJECT_ROOT / "data"
        if not sample_data_dir.is_dir():
            self.skipTest("Sample data/ directory not present")

        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "batch_output"
            generated = convert_directory(sample_data_dir, out_dir)

            expected_xmls = list(sample_data_dir.glob("*.xml"))
            self.assertEqual(len(generated), len(expected_xmls))
            for pdf in generated:
                self.assertTrue(pdf.is_file())
                with pdf.open("rb") as f:
                    self.assertEqual(f.read(5), b"%PDF-")

    def test_batch_convert_missing_directory_raises_error(self) -> None:
        """Verify that batch conversion rejects an input folder that is missing."""
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "does_not_exist"
            with self.assertRaises(FileNotFoundError):
                convert_directory(missing, Path(tmp) / "out")


if __name__ == "__main__":
    unittest.main()
