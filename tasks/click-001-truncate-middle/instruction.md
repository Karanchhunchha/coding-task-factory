# Add click.utils.truncate_middle for long paths and labels

Add `truncate_middle(text, max_length=80, placeholder='…')` to `click.utils` and export it as `click.truncate_middle`. When the text is longer than max_length, keep the start and end and replace the middle with the placeholder so the result is exactly max_length characters. Text that already fits is returned unchanged. A negative max_length raises ValueError; a max_length not larger than the placeholder returns the placeholder truncated to max_length.

## Acceptance criteria
- len(result) == max_length whenever truncation happens
- short text returned unchanged (identity)
- ValueError on negative max_length
- click.truncate_middle is importable from the top level

## Base repository
pallets/click @ 08b803cf32ceb2ae6a772c62d5da42757a897d44

## Mined from
src/click/utils.py API surface (format_filename / echo neighbours); long-path display gap
