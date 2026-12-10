# Vehicle Maintenance XML-to-PDF Generator

[![CI](https://github.com/elderdo/xml_to_pdf-vehicle-maint-tech-spec/actions/workflows/ci.yml/badge.svg)](https://github.com/elderdo/xml_to_pdf-vehicle-maint-tech-spec/actions/workflows/ci.yml)

A Python command-line application that turns structured vehicle maintenance XML files into readable PDF specifications. It demonstrates a complete workflow: parse input data, organize it into typed Python structures, generate formatted documents, and verify outputs.

## Project Overview

Fleet maintenance information is often stored in structured data but needs to be easy for technicians to read and share. This project converts each XML specification into a PDF containing vehicle identification, service intervals, fluid and capacity details, and inspection tasks.

The processing flow is:

```text
XML files -> ElementTree parser -> typed Python data -> ReportLab PDF -> output/
```

The repository includes sample specifications for trucks, a van, and repair procedures. Generated PDFs are written to `output/`, which is excluded from version control.

## Features

- Parses XML with Python's built-in `xml.etree.ElementTree`.
- Converts vehicle details, fluid requirements, and inspection tasks into structured Python data.
- Uses `TypedDict` annotations to make the expected data fields clearer to developers and editor tools.
- Generates formatted PDFs with ReportLab, including headings, metadata, and tables.
- Converts a single XML file or processes all XML files in a directory.
- Creates missing output directories and reports clear errors for missing input folders or required vehicle data.
- Checks generated PDF files for a valid PDF header.
- Includes unit and integration tests plus a GitHub Actions workflow.

## Skills and Tools Demonstrated

- **Python:** functions, type annotations, `TypedDict`, modules, command-line arguments, exceptions, and `pathlib`.
- **XML processing:** finding elements and attributes, handling optional values, and reporting malformed or incomplete input.
- **Document generation:** using ReportLab styles, paragraphs, tables, page sizes, and spacing to produce readable PDFs.
- **Testing:** using `unittest`, temporary directories, and integration tests to verify parsing and generated files.
- **Automation:** GitHub Actions runs syntax checks, tests, and a batch-conversion check on pushes and pull requests to `main`.

## Project Structure

```text
.
├── .github/workflows/ci.yml       # Automated GitHub Actions checks
├── data/                          # Example maintenance XML specifications
├── output/                        # Generated PDFs (not committed)
├── src/
│   ├── batch_runner.py            # Converts a directory of XML files
│   └── xml_to_pdf.py              # Parses XML and builds a single PDF
├── tests/
│   └── test_xml_to_pdf.py         # Unit and integration tests
├── requirements.txt               # Python package dependencies
├── run_batch.sh                   # Optional Bash script for converting samples
└── run_tests.sh                   # Optional Bash script for running tests
```

## Getting Started

### Requirements

- Python
- `pip`

The CI workflow currently validates the project with Python 3.12. ReportLab is the external package listed in `requirements.txt`; the XML parser, command-line tools, and test framework use Python's standard library.

### Install

Create and activate a virtual environment (recommended), then install the project dependency:

```bash
python -m venv .venv
```

On Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Usage

### Convert all XML files in a directory

Run the batch converter from the project root. By default, it reads XML files from `data/`, writes PDFs to `output/`, and prints a verification summary:

```bash
python src/batch_runner.py
```

Choose different input and output folders with command-line options:

```bash
python src/batch_runner.py --input-dir data --output-dir output
```

Skip the PDF header summary when needed:

```bash
python src/batch_runner.py --no-verify
```

### Convert one XML file

Provide the XML input path and the desired PDF output path:

```bash
python src/xml_to_pdf.py data/fleet_truck_042.xml output/fleet_truck_042.pdf
```

If the output path is omitted, the PDF is saved under `output/` using the input filename:

```bash
python src/xml_to_pdf.py data/fleet_truck_042.xml
```

## Run Tests

Run the complete unit and integration test suite from the project root:

```bash
python -m unittest discover -s tests -v
```

The tests cover valid and malformed XML, missing required vehicle data, PDF generation, and batch conversion. The optional Bash wrapper is also available on systems with Bash:

```bash
./run_tests.sh
```

## Continuous Integration

The GitHub Actions workflow in `.github/workflows/ci.yml` runs when code is pushed to `main`, when a pull request targets `main`, or when manually requested. It installs dependencies, checks Python syntax, runs the test suite, and exercises the batch conversion.

## Design Notes

- XML parsing and PDF rendering are separate functions. This keeps data extraction reusable and makes the pieces easier to test.
- The batch runner sorts input files so conversions happen in a predictable order.
- The PDF check verifies the standard `%PDF-` header. It is a quick file-integrity check, not a full PDF conformance validator.
- Missing required vehicle information raises a clear error rather than failing later while building the document.

## Possible Next Step

Generated PDFs could be used by a companion application to index, search, and preview maintenance specifications. That would extend this converter into a broader document-management workflow.
