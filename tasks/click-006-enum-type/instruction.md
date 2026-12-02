# Add click.EnumType parameter type for Python Enum classes

Add an `EnumType` parameter type in `click.types`, exported as `click.EnumType`. `EnumType(enum_type, case_sensitive=False)` takes an `enum.Enum` subclass and converts a member *name* into the member itself. Matching is case-insensitive unless case_sensitive=True. A value that is already a member passes through unchanged; an unknown name fails with BadParameter listing the valid names. `to_info_dict()` must report the member names under 'choices' and the case_sensitive flag; `get_metavar()` returns the names joined by '|' inside brackets, e.g. '[RED|GREEN|BLUE]'; shell completion offers member names matching the incomplete prefix.

## Acceptance criteria
- convert('green') is Color.GREEN with default (case-insensitive) matching
- case_sensitive=True rejects 'red' for a member named RED
- a member instance passes convert() unchanged
- unknown name raises BadParameter
- to_info_dict() has name 'enum', the member names, and case_sensitive
- works as @click.option(type=click.EnumType(Color)) end-to-end via CliRunner

## Base repository
pallets/click @ 08b803cf32ceb2ae6a772c62d5da42757a897d44

## Mined from
src/click/types.py ParamType family (29 symbols mined); Choice special-cases enum values but no Enum-native type exists
