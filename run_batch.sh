#!/usr/bin/env bash
# Bash safety options; see run_tests.sh for details.
set -euo pipefail

# Resolve this script's directory; see run_tests.sh for details.
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DATA_DIR="$PROJECT_DIR/data"
OUT_DIR="$PROJECT_DIR/output"
SCRIPT="$PROJECT_DIR/src/xml_to_pdf.py"

# Create output/ if it does not exist. -p also creates missing parent
# directories and does not report an error if the directory already exists.
mkdir -p "$OUT_DIR"

# Bash expands an unquoted wildcard pattern such as *.xml to the matching
# filenames; this filename matching is commonly called "globbing." Normally,
# if there are no matches, Bash leaves the pattern unchanged as literal text.
# With nullglob enabled, an unmatched pattern expands to no words (an empty
# result) instead. The name means "null" (empty) result for an unmatched
# "glob" pattern. Without it, xml_files would contain a fake "*.xml" path,
# the empty-array check would miss the problem, and the loop would try to
# convert that nonexistent path. "shopt" is Bash's built-in "shell options"
# command (sh + opt), not a Linux-wide command. Its -s flag means "set"/enable
# the named Bash option.
shopt -s nullglob
# Build an indexed Bash array. In an assignment, write the array name without
# a leading $ and use parentheses to group its elements; separate elements
# with spaces or newlines, not commas. For example:
#   files=("first file.xml" "second.xml")
# Quotes keep "first file.xml" as one element. An empty array is valid too:
#   files=()
# Here, the wildcard expands to one pathname per matching file (or no
# pathnames when nullglob finds no matches). The quotes around DATA_DIR keep
# that directory path intact, while the unquoted *.xml remains a wildcard.
xml_files=("$DATA_DIR"/*.xml)

# [ is Bash's test command (with spaces required around its arguments and ]).
# ${#xml_files[@]} expands to the number of items in the xml_files array.
# -eq compares that integer with zero. If there are no XML files, run the
# commands after then; fi marks the end of the if block.
if [ ${#xml_files[@]} -eq 0 ]; then
    # Double quotes allow $DATA_DIR to expand while keeping its value together
    # as one argument; single quotes would print "$DATA_DIR" literally.
    echo "No XML files found in $DATA_DIR"
    exit 1
fi

# Print how many files will be handled. The array-length expression is
# expanded inside double quotes, so the count appears in the message.
echo "Converting ${#xml_files[@]} XML spec(s) to PDF..."

# Unlike the assignment above, expanding/reading an array uses $ with braces:
# "${xml_files[@]}" expands to each array element as its own word/argument.
# The quotes preserve spaces within each path; commas are not inserted between
# elements. The semicolon separates the loop header from "do" on the same line;
# "do" starts the body, and "done" closes it after every XML file is handled.
for xml in "${xml_files[@]}"; do
    # basename removes the directory path and the .xml suffix, leaving the
    # filename stem for the output PDF. $(...) captures its printed result.
    base=$(basename "$xml" .xml)
    # Run the converter once for this XML, passing the script, input path, and
    # output path as separate arguments. The quoted variables preserve spaces.
    python "$SCRIPT" "$xml" "$OUT_DIR/${base}.pdf"
done

# Report the output directory; the variable expands inside the double quotes.
echo "Done. PDFs saved to $OUT_DIR"
