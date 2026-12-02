# Add click.SeparatedList parameter type for delimited option values

Add a `SeparatedList` parameter type in `click.types`, exported as `click.SeparatedList`. `SeparatedList(separator=',', strip=True, drop_empty=True)` converts a delimited string such as 'a, b,,c' into ['a', 'b', 'c']. With strip=False whitespace is preserved; with drop_empty=False empty items are kept. It must work as the `type=` of a click option end-to-end and report name 'list' in its info dict together with its separator.

## Acceptance criteria
- convert('a, b,,c') == ['a', 'b', 'c'] with defaults
- strip=False and drop_empty=False are honoured
- works as @click.option(type=click.SeparatedList()) via CliRunner
- to_info_dict() includes name and separator

## Base repository
pallets/click @ 08b803cf32ceb2ae6a772c62d5da42757a897d44

## Mined from
src/click/types.py ParamType family (Choice/Tuple neighbours); no delimited-list type exists
