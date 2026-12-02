import io

import click


def _spinner(**kwargs):
    from click.termui import Spinner

    kwargs.setdefault("file", io.StringIO())
    kwargs.setdefault("frames", "ab")
    return Spinner(**kwargs)


def test_render_frame_cycles_and_includes_message():
    s = _spinner(message="Loading")
    assert s.render_frame(0) == "a Loading"
    assert s.render_frame(1) == "b Loading"
    assert s.render_frame(2) == "a Loading"
    assert s.render_frame() == "a Loading"


def test_render_frame_without_message_is_frame_only():
    s = _spinner()
    assert s.render_frame(1) == "b"


def test_spin_once_writes_carriage_return_frame_and_advances():
    buf = io.StringIO()
    s = _spinner(message="Work", file=buf)
    first = s.spin_once()
    second = s.spin_once()
    assert first == "a Work"
    assert second == "b Work"
    assert buf.getvalue() == "\ra Work\rb Work"


def test_disable_suppresses_output_but_still_steps():
    buf = io.StringIO()
    s = _spinner(file=buf, disable=True)
    assert s.spin_once() == "a"
    with s:
        pass
    assert buf.getvalue() == ""


def test_update_changes_message():
    s = _spinner(message="One")
    s.update("Two")
    assert s.render_frame(0) == "a Two"


def test_exit_clears_the_line():
    buf = io.StringIO()
    s = _spinner(message="Job", file=buf)
    s.spin_once()
    s.__exit__()
    assert buf.getvalue().endswith("\r" + " " * 5 + "\r")


def test_top_level_export():
    from click.termui import Spinner

    assert click.Spinner is Spinner
