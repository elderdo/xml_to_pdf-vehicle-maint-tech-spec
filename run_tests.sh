#!/usr/bin/env bash
# The line above tells systems with Bash to use Bash to interpret this file.
# Invoke this script from a Bash-compatible shell, for example with ./run_tests.sh.

# Stop the script when a command fails (-e), when it uses an unset variable (-u),
# or when a command inside a pipeline fails (pipefail). Together these options
# help prevent a failed test run from appearing successful.
set -euo pipefail

# Find the directory containing this script, even if the caller runs it from
# somewhere else. ${BASH_SOURCE[0]} expands to this script's path; dirname
# removes the filename; cd enters that directory; and pwd prints its absolute
# path. The $(...) syntax runs those commands in a subshell and substitutes
# their output here. The $ starts the variable expansion, and the quotes keep
# the resulting path together as one value if it contains spaces.
# The && between cd and pwd means "run the command on the right only if the
# command on the left exits successfully (status 0)." Shells evaluate this
# left-to-right and short-circuit: if cd fails with a nonzero status, pwd is
# skipped, so it cannot mistakenly report a directory we did not enter. This
# operator works the same way with Linux shell commands generally; it decides
# whether the next command runs based on the previous command's exit status.
# It does not undo work already done, and a command that reports failure with
# status 0 will still let the next command run. Here, set -e also makes the
# failed directory calculation stop the script instead of running the tests.
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# The -m option is essential here: it tells Python to find the unittest module
# by its module name and execute it as the program, so unittest's command-line
# test runner can process the arguments that follow. Without -m, Python treats
# "unittest" as a script filename in the current directory and normally fails
# because there is no such file; it will not launch the standard-library test
# runner or discover these tests. "discover" tells that runner to find test
# modules and test cases; -s sets the search start directory to the project's
# tests/ folder; and -v prints each test name and its result. Quoting
# "$PROJECT_DIR/tests" keeps the directory path intact if it contains spaces.
# Keep run_tests.sh beside tests/ at the project root. In this repository,
# tests/ contains test_xml_to_pdf.py, which imports application code from src/;
# the batch integration test also uses sample files from data/ (and skips if
# that folder is absent). Discovery looks for test*.py files in tests/ and
# discoverable package subfolders; each file should define unittest.TestCase
# tests. This is the standard unittest discovery approach, though some
# projects use pytest or another test runner instead.
#
# "The environment used" means the shell session's setup: in particular, its
# PATH determines which executable the command `python` finds. Activating a
# virtual environment usually puts that environment's Python first on PATH;
# otherwise, the first matching Python on PATH is used. That interpreter uses
# its own installed packages (plus Python's standard library), so dependencies
# need to be installed for that same interpreter. For example, from the project
# root, `python -m pip install -r requirements.txt` installs this project's
# listed packages into the Python selected by `python`.
#
# This script does not choose or activate a virtual environment, install
# packages, or check requirements.txt in advance. It simply runs the tests
# with the Python selected by PATH. Tests import the packages they need, so a
# missing package (such as ReportLab) causes an import/test failure; the
# nonzero exit status then makes this script fail because of `set -e` above.
python -m unittest discover -s "$PROJECT_DIR/tests" -v
