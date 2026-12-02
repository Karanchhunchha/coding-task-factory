import click
from click.testing import CliRunner

def _make():
    @click.group(aliases={"ls": "list", "rm": "remove"})
    def cli():
        pass

    @cli.command("list")
    def list_cmd():
        click.echo("listing")

    @cli.command("remove")
    def remove_cmd():
        click.echo("removing")
    return cli

def test_alias_invokes_canonical():
    r = CliRunner().invoke(_make(), ["ls"])
    assert r.exit_code == 0, r.output
    assert r.output.strip() == "listing"
    r2 = CliRunner().invoke(_make(), ["rm"])
    assert r2.output.strip() == "removing"

def test_canonical_still_works():
    r = CliRunner().invoke(_make(), ["list"])
    assert r.exit_code == 0 and r.output.strip() == "listing"

def test_get_command_and_resolve_alias():
    cli = _make()
    ctx = click.Context(cli)
    assert cli.get_command(ctx, "ls") is cli.get_command(ctx, "list")
    assert cli.resolve_alias("ls") == "list"
    assert cli.resolve_alias("list") == "list"
    assert cli.resolve_alias("nope") == "nope"

def test_aliases_not_in_list_commands():
    cli = _make()
    ctx = click.Context(cli)
    assert cli.list_commands(ctx) == ["list", "remove"]

def test_unknown_still_fails():
    r = CliRunner().invoke(_make(), ["bogus"])
    assert r.exit_code == 2
