import click
from click.testing import CliRunner
from click.types import SeparatedList

def test_defaults_split_strip_drop_empty():
    assert SeparatedList().convert("a, b,,c", None, None) == ["a", "b", "c"]

def test_custom_separator():
    assert SeparatedList(separator=";").convert("x;y; z", None, None) == ["x", "y", "z"]

def test_no_strip_no_drop():
    t = SeparatedList(strip=False, drop_empty=False)
    assert t.convert("a, b,,c", None, None) == ["a", " b", "", "c"]

def test_info_dict():
    d = SeparatedList(separator="|").to_info_dict()
    assert d["name"] == "list"
    assert d["separator"] == "|"

def test_option_end_to_end():
    @click.command()
    @click.option("--tags", type=click.SeparatedList(), default="")
    def cli(tags):
        click.echo(",".join(tags))
    r = CliRunner().invoke(cli, ["--tags", "red, green,,blue"])
    assert r.exit_code == 0, r.output
    assert r.output.strip() == "red,green,blue"
