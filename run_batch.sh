#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DATA_DIR="$PROJECT_DIR/data"
OUT_DIR="$PROJECT_DIR/output"
SCRIPT="$PROJECT_DIR/src/xml_to_pdf.py"

mkdir -p "$OUT_DIR"

shopt -s nullglob
xml_files=("$DATA_DIR"/*.xml)

if [ ${#xml_files[@]} -eq 0 ]; then
    echo "No XML files found in $DATA_DIR"
    exit 1
fi

echo "Converting ${#xml_files[@]} XML spec(s) to PDF..."
for xml in "${xml_files[@]}"; do
    base=$(basename "$xml" .xml)
    python "$SCRIPT" "$xml" "$OUT_DIR/${base}.pdf"
done

echo "Done. PDFs saved to $OUT_DIR"
