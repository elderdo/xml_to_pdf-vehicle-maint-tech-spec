#!/usr/bin/env python3
"""Run the batch converter under the filename used by the project docs."""

try:
    # Package-style import used by tools that import "src.batch_runner".
    from .batch_rrunner import (
        convert_directory,
        main,
        print_verification_report,
    )
except ImportError:
    # Top-level import used by the test suite and direct script execution.
    from batch_rrunner import (  # type: ignore[no-redef]
        convert_directory,
        main,
        print_verification_report,
    )


if __name__ == "__main__":
    raise SystemExit(main())
