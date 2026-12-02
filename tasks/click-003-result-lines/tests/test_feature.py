import click
import pytest
from click.testing import CliRunner

def _run():
    @click.command()
    def cli():
        click.echo("one")
        click.echo("two")
        click.echo("oops", err=True)
    return CliRunner().invoke(cli, [])

def test_stdout_lines():
    r = _run()
    assert r.exit_code == 0, r.output
    assert r.stdout_lines == ["one", "two"]

def test_stderr_and_output_lines():
    r = _run()
    assert r.stderr_lines == ["oops"]
    assert set(r.output_lines) == {"one", "two", "oops"}

def test_empty_output():
    @click.command()
    def cli():
        pass
    r = CliRunner().invoke(cli, [])
    assert r.stdout_lines == [] and r.stderr_lines == [] and r.output_lines == []

def test_read_only():
    r = _run()
    with pytest.raises(AttributeError):
        r.stdout_lines = ["x"]
