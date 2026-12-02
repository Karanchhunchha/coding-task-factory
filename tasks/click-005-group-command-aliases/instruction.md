# Add command aliases to click.Group (aliases={...})

Add an `aliases` parameter to `click.Group`: a mapping of alias name to canonical subcommand name, e.g. Group(aliases={'ls': 'list'}). Invoking the group with the alias must run the canonical command. `Group.get_command` must resolve aliases, a new `Group.resolve_alias(name)` must return the canonical name (or the name unchanged when it is not an alias), aliases must NOT appear in `list_commands` (canonical names only, no duplicates in help), and an unknown command must still fail with exit code 2.

## Acceptance criteria
- CliRunner: invoking via alias runs the canonical command
- get_command resolves alias to the same Command object
- resolve_alias passes non-alias names through unchanged
- list_commands contains canonical names only
- unknown command still exits with code 2

## Base repository
pallets/click @ 08b803cf32ceb2ae6a772c62d5da42757a897d44

## Mined from
src/click/core.py Group.get_command/list_commands; alias support is a recurring CLI feature request pattern
