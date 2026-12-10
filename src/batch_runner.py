#!/usr/bin/env python3
"""Batch-convert XML maintenance specs to PDF and verify generated outputs."""

# These standard-library tools handle the command-line options, error output,
# and filesystem paths used by the batch workflow.
import argparse
import sys
from pathlib import Path

# The batch runner relies on xml_to_pdf for parsing XML and creating each PDF.
# The relative import is for package use (for example, in tests); the fallback
# is for running this file directly with "python src/batch_runner.py".
try:
    from . import xml_to_pdf
except ImportError:
    import xml_to_pdf  # type: ignore[no-redef]


def convert_directory(data_dir: Path, out_dir: Path) -> list[Path]:
    """Convert every XML file in a folder to a PDF.

    This function separates directory and file handling from the command-line
    interface.  Keeping it separate makes the same conversion logic reusable
    by scripts and tests.

    Args:
        data_dir: Folder that contains the XML maintenance specifications.
        out_dir: Folder where the generated PDF files will be written.

    Returns:
        A list of the PDF paths created during the conversion.

    Raises:
        FileNotFoundError: If ``data_dir`` does not exist or is not a folder.
    """
    # Raise a clear error instead of silently continuing with a bad folder.
    if not data_dir.is_dir():
        raise FileNotFoundError(f"Input directory not found: {data_dir}")

    # Sorting makes repeated runs produce a predictable, repeatable result.
    xml_files = sorted(data_dir.glob("*.xml"))
    if not xml_files:
        return []

    # mkdir(parents=True) also creates missing parent folders.  exist_ok=True
    # means an existing output folder is reused instead of causing an error.
    out_dir.mkdir(parents=True, exist_ok=True)
    generated: list[Path] = []

    for xml_path in xml_files:
        # Reuse the XML filename for the PDF, changing only the extension.
        pdf_path = out_dir / f"{xml_path.stem}.pdf"
        spec_data = xml_to_pdf.parse_spec(xml_path)
        xml_to_pdf.build_pdf(spec_data, pdf_path)
        generated.append(pdf_path)

    return generated


def print_verification_report(pdfs: list[Path]) -> None:
    """Print file sizes and verify that each PDF starts with a PDF header.

    The header check is a small safety check.  It does not prove that every
    page is valid, but it quickly identifies empty or incorrectly written
    files.

    Args:
        pdfs: Paths to the PDF files that should appear in the report.
    """
    # A PDF normally begins with "%PDF-", so checking these first bytes helps
    # catch an empty or incorrectly generated file.
    print(f"\n{'PDF File':<28} {'Size (Bytes)':>14} {'Header':>10}")
    print(f"{'-' * 28} {'-' * 14} {'-' * 10}")

    for pdf in pdfs:
        size = pdf.stat().st_size
        with pdf.open("rb") as pdf_file:
            valid_header = pdf_file.read(5) == b"%PDF-"
        status = "VALID" if valid_header and size > 0 else "INVALID"
        print(f"{pdf.name:<28} {size:>14,} {status:>10}")


def main() -> int:
    """Read command-line options, run the batch conversion, and show results.

    The function acts as the program's coordinator: it defines user-facing
    options, calls the conversion function, handles expected errors, and
    chooses an exit code for the operating system.

    Returns:
        Zero after a successful conversion; one when input is missing or invalid.
    """
    # Resolve paths from this script's location, not the shell's current folder.
    # This keeps the default data/ and output/ folders correct even when the
    # command is launched from somewhere else.
    project_root = Path(__file__).resolve().parent.parent

    parser = argparse.ArgumentParser(
        description="Batch-convert vehicle maintenance XML specs into PDFs."
    )
    # These options let users choose different folders while retaining useful
    # project defaults when they run the command without any options.
    parser.add_argument(
        "-i", "--input-dir",
        type=Path,
        default=project_root / "data",
        help="Directory containing input .xml files (default: ./data)",
    )
    parser.add_argument(
        "-o", "--output-dir",
        type=Path,
        default=project_root / "output",
        help="Directory for output .pdf files (default: ./output)",
    )
    parser.add_argument(
        "--no-verify",
        action="store_true",
        help="Skip the verification summary table after conversion",
    )
    args = parser.parse_args()

    # Keep expected input mistakes readable for users; other conversion errors
    # still surface normally so they are not mistaken for a successful run.
    try:
        generated = convert_directory(args.input_dir, args.output_dir)
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if not generated:
        print(f"No XML files found in {args.input_dir}", file=sys.stderr)
        return 1

    # A zero exit code tells shells and CI that conversion completed cleanly.
    print(f"Converted {len(generated)} XML spec(s) -> {args.output_dir}")
    if not args.no_verify:
        print_verification_report(generated)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
