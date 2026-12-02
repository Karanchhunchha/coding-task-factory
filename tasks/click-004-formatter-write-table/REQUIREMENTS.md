# Add HelpFormatter.write_table for aligned column output

Add `HelpFormatter.write_table(rows, headers=None)` in `click.formatting`. It writes an aligned plain-text table into the formatter buffer: columns are separated by two spaces, each column is padded to its widest cell (headers included), trailing padding is stripped from each line, and when headers are given a separator line of dashes (one run per column, matching column widths, joined by two spaces) follows the header line. Every line ends with a newline. An empty rows iterable with no headers writes nothing.

## Acceptance criteria
- two-column rows align on the widest cell
- header separator line matches column widths
- no trailing spaces on any line
- empty rows + no headers writes nothing

## Base repository
pallets/click @ 08b803cf32ceb2ae6a772c62d5da42757a897d44

## Mined from
src/click/formatting.py HelpFormatter (write_dl/write_usage neighbours); no table writer exists
