import enum

import click
import pytest
from click.testing import CliRunner


class Color(enum.Enum):
    RED = 1
    GREEN = 2
    BLUE = 3


def _type(**kwargs):
    from click.types import EnumType

    return EnumType(Color, **kwargs)


def test_convert_by_name_case_insensitive_default():
    t = _type()
    assert t.convert("RED", None, None) is Color.RED
    assert t.convert("green", None, None) is Color.GREEN
    assert t.convert("Blue", None, None) is Color.BLUE


def test_convert_member_passthrough():
    assert _type().convert(Color.BLUE, None, None) is Color.BLUE


def test_case_sensitive_rejects_wrong_case():
    t = _type(case_sensitive=True)
    assert t.convert("RED", None, None) is Color.RED
    with pytest.raises(click.exceptions.BadParameter):
        t.convert("red", None, None)


def test_invalid_name_fails():
    with pytest.raises(click.exceptions.BadParameter):
        _type().convert("purple", None, None)


def test_info_dict_and_metavar():
    t = _type()
    info = t.to_info_dict()
    assert info["name"] == "enum"
    assert info["choices"] == ["RED", "GREEN", "BLUE"]
    assert info["case_sensitive"] is False
    assert t.get_metavar(None, None) == "[RED|GREEN|BLUE]"


def test_option_end_to_end_and_top_level_export():
    from click.types import EnumType

    assert click.EnumType is EnumType

    @click.command()
    @click.option("--color", type=click.EnumType(Color), default="RED")
    def cli(color):
        click.echo(color.name)

    r = CliRunner().invoke(cli, ["--color", "green"])
    assert r.exit_code == 0, r.output
    assert r.output.strip() == "GREEN"
    bad = CliRunner().invoke(cli, ["--color", "pink"])
    assert bad.exit_code == 2
