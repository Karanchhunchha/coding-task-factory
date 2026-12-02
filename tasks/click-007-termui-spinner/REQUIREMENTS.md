# Add click.termui.Spinner, a context-manager terminal spinner

Add a `Spinner` class in `click.termui`, exported as `click.Spinner`. `Spinner(message='', frames=<braille dots>, interval=0.1, file=None, disable=False)` is a context manager: while the block runs, a background thread writes the current frame (carriage return + frame text) to `file` (stderr by default) every `interval` seconds; on exit the line is cleared. `render_frame(index=None)` returns the frame text ('<frame> <message>', or just the frame when no message) for the given index (default: the internal counter, which starts at 0) without writing anything. `spin_once()` writes the next frame, advances the counter, and returns the frame text. `update(message)` changes the message. With disable=True nothing is ever written and no thread is started, but the step methods still work.

## Acceptance criteria
- render_frame cycles frames and appends the message
- spin_once writes '\r' + frame text and advances the frame
- disable=True suppresses all output while step methods still work
- leaving the context clears the line (carriage return + spaces + carriage return)
- update() changes the rendered message
- click.Spinner is importable from the top level

## Base repository
pallets/click @ 08b803cf32ceb2ae6a772c62d5da42757a897d44

## Mined from
src/click/termui.py mined surface (22 symbols: prompt/confirm/progressbar/secho family); no spinner exists
