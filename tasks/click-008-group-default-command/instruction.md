# Add a default command to click.Group (default_command=...)

Add a `default_command` parameter to `click.Group` (also usable as `@click.group(default_command='run')`): the name of a registered subcommand that takes over when the group is invoked with no arguments at all, or when the first argument is not a known subcommand name. In the latter case the unrecognised first argument is passed through to the default command as its own first argument. Known subcommands keep priority; tokens that look like options (e.g. --help, --bogus) are never routed to the default command and behave exactly as before; help output and command listing are unchanged; a group without default_command behaves exactly as before. The resolved name is exposed as `Group.default_command` (None when unset) and `ctx.invoked_subcommand` reports the default command's name when it runs.

## Acceptance criteria
- CliRunner: invoking the group with [] runs the default command
- invoking with an unknown first token passes it to the default command as its argument
- a known subcommand name still wins over the default
- --help still prints the group help (exit 0) and unknown options still fail
- Group.default_command is the configured name / None by default
- a group without default_command still errors on an unknown command (exit 2)

## Base repository
pallets/click @ 08b803cf32ceb2ae6a772c62d5da42757a897d44

## Mined from
src/click/core.py Group.parse_args/resolve_command/invoke flow; the mined core surface has no default-command mechanism (a long-standing click feature-request pattern)
