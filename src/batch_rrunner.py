#!/usr/bin/env python3
"""Batch-convert XML maintenance specs to PDF and verify generated outputs."""

import argparse
import sys
from pathlib import Path

# Prefer a package-relative import when this file is run as part of the
# "src" package.  The fallback lets it also work when run as a normal script.
try:
    from . import xml_to_pdf
except ImportError:
    import xml_to_pdf  # type: ignore[no-redef]


def convert_directory(data_dir: Path, out_dir: Path) -> list[Path]:
    """Convert all .xml files in data_dir into PDFs inside out_dir."""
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
    """Print a summary table of generated PDF files and validate PDF headers."""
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
    project_root = Path(__file__).resolve().parent.parent

    parser = argparse.ArgumentParser(
        description="Batch-convert vehicle maintenance XML specs into PDFs."
    )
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

    try:
        generated = convert_directory(args.input_dir, args.output_dir)
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if not generated:
        print(f"No XML files found in {args.input_dir}", file=sys.stderr)
        return 1

    print(f"Converted {len(generated)} XML spec(s) -> {args.output_dir}")
    if not args.no_verify:
        print_verification_report(generated)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
