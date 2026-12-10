#!/usr/bin/env python3
"""Compatibility entry point for the XML-to-PDF implementation."""

import importlib.util
from pathlib import Path

# The original implementation has a hyphenated filename, which Python cannot
# import with normal dotted-import syntax.  This module loads it explicitly and
# re-exports its public functions so normal imports and scripts keep working.
implementation_path = Path(__file__).with_name(
    "xml_to_pdf-vehicle-maint-tech-spec.py"
)
implementation_spec = importlib.util.spec_from_file_location(
    "_xml_to_pdf_implementation",
    implementation_path,
)
if implementation_spec is None or implementation_spec.loader is None:
    raise ImportError(f"Could not load implementation from {implementation_path}")

implementation = importlib.util.module_from_spec(implementation_spec)
implementation_spec.loader.exec_module(implementation)

parse_spec = implementation.parse_spec
build_pdf = implementation.build_pdf