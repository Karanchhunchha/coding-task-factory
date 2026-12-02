# Add stdout_lines / stderr_lines / output_lines to click.testing.Result

Extend `click.testing.Result` with three read-only properties: `stdout_lines`, `stderr_lines` and `output_lines`, each returning the corresponding text split into lines with no trailing empty entry (i.e. exactly str.splitlines() semantics). Empty output yields []. Existing output/stdout/stderr behaviour must not change.

## Acceptance criteria
- result.stdout_lines == result.stdout.splitlines()
- empty output gives [] for all three properties
- mixed stdout/stderr stay separate in stdout_lines/stderr_lines
- properties are read-only (assignment raises AttributeError)

## Base repository
pallets/click @ 08b803cf32ceb2ae6a772c62d5da42757a897d44

## Mined from
src/click/testing.py Result class; tests repeatedly hand-split runner output
