# xml-to-pdf-maintenance-specs

[![CI](https://github.com/elderdo/xml_to_pdf-vehicle-maint-tech-spec/actions/workflows/ci.yml/badge.svg)](https://github.com/elderdo/xml_to_pdf-vehicle-maint-tech-spec/actions/workflows/ci.yml)

A Python-driven XML-to-PDF technical specification generator for fleet vehicle maintenance work orders. Built with Python's standard library (xml.etree.ElementTree, unittest, pathlib) and reportlab, accompanied by thin Bash wrapper scripts and automated unit/integration tests.

Project Structure

```shell
xml-to-pdf-maintenance-specs/
├── .gitignore
├── README.md
├── requirements.txt
├── run_batch.sh              # Thin wrapper invoking src/batch_runner.py
├── run_tests.sh              # Thin wrapper invoking Python unittest discovery
├── data/
│   ├── fleet_truck_042.xml   # Heavy-duty diesel truck maintenance spec
│   └── fleet_van_108.xml     # Commercial cargo van maintenance spec
├── src/
│   ├── __init__.py
│   ├── xml_to_pdf.py         # XML parser & ReportLab PDF document builder
│   └── batch_runner.py       # Batch directory converter & PDF header verifier
├── tests/
│   └── test_xml_to_pdf.py    # Unit and integration test suite
└── output/                   # Generated PDF work orders (gitignored)
```

Setup

Install the PDF generation dependency (reportlab):

```bash
pip install -r requirements.txt
chmod +x run_batch.sh run_tests.sh
```

Use code with caution.

Usage

Batch Convert XML Specs to PDF

Run the batch runner via the Bash wrapper or directly with Python:

```bash
./run_batch.sh
# or directly via Python:
python src/batch_runner.py
```

Use code with caution.

Custom input and output directories are also supported:

```bash
python src/batch_runner.py --input-dir data --output-dir output
```

Use code with caution.

Convert a Single XML File

```bash
python src/xml_to_pdf.py data/fleet_truck_042.xml output/fleet_truck_042.pdf
```

Use code with caution.

Running Unit & Integration Tests

Execute the full unittest suite (covering XML parsing, malformed XML handling, single-PDF generation, and end-to-end batch conversion):

```bash
./run_tests.sh
# or directly via Python:
python -m unittest discover -s tests -v
```

Use code with caution.

Next Phase

The PDF work orders generated in output/ serve as the data source for Part 2 (maintenance-pdf-tracker), a lightweight web application for indexing, searching, and previewing maintenance spec PDFs.
