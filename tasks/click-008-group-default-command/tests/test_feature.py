import click
from click.testing import CliRunner


def _make():
    @click.group(default_command="run")
    def cli():
        pass

    @cli.command()
    @click.argument("target", required=False, default="world")
    def run(target):
        click.echo(f"running {target}")

    @cli.command()
    def list():
        click.echo("listing")

    return cli


def test_no_args_runs_default():
    r = CliRunner().invoke(_make(), [])
    assert r.exit_code == 0, r.output
    assert r.output.strip() == "running world"


def test_unknown_first_arg_goes_to_default_as_argument():
    r = CliRunner().invoke(_make(), ["mars"])
    assert r.exit_code == 0, r.output
    assert r.output.strip() == "running mars"


def test_known_command_still_wins():
    r = CliRunner().invoke(_make(), ["list"])
    assert r.exit_code == 0, r.output
    assert r.output.strip() == "listing"


def test_help_and_unknown_option_unchanged():
    cli = _make()
    r = CliRunner().invoke(cli, ["--help"])
    assert r.exit_code == 0, r.output
    assert "run" in r.output and "list" in r.output
    bad = CliRunner().invoke(cli, ["--bogus"])
    assert bad.exit_code == 2


def test_default_command_attribute():
    assert _make().default_command == "run"
    assert click.Group("plain").default_command is None


def test_group_without_default_unchanged():
    @click.group()
    def plain():
        pass

    @plain.command()
    def run():
        click.echo("ran")

    r = CliRunner().invoke(plain, ["bogus"])
    assert r.exit_code == 2
    r2 = CliRunner().invoke(plain, [])
    assert "Usage" in r2.output
    assert "ran" not in r2.output
