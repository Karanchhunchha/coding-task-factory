import pytest
import click
from click.utils import truncate_middle

def test_short_text_unchanged():
    assert truncate_middle("hello", max_length=10) == "hello"
    assert truncate_middle("", max_length=5) == ""

def test_truncates_to_exact_length_and_keeps_ends():
    out = truncate_middle("abcdefghijklmnopqrstuvwxyz", max_length=11)
    assert len(out) == 11
    assert out.startswith("abc")
    assert out.endswith("xyz")
    assert "\u2026" in out

def test_top_level_export():
    assert click.truncate_middle is truncate_middle

def test_negative_raises():
    with pytest.raises(ValueError):
        truncate_middle("abcdef", max_length=-1)

def test_tiny_max_length_returns_placeholder_prefix():
    assert truncate_middle("abcdef", max_length=1) == "\u2026"
    assert truncate_middle("abcdef", max_length=0) == ""

def test_custom_placeholder():
    out = truncate_middle("0123456789ABCDEF", max_length=9, placeholder="...")
    assert out == "012...DEF"
