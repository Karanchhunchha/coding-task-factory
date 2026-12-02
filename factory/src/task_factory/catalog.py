"""Task catalog: feature definitions mined from Click's API surface.

Each entry is data + a deterministic list of source edits. The factory
turns an entry into a Harbor package; the reference patch is *generated*
by applying the edits to a scratch copy and capturing ``git diff`` —
it is never a hand-written diff.
An edit is (relative_path, anchor, replacement): the anchor must occur
exactly once in the baseline file, otherwise generation fails loudly.
"""
from __future__ import annotations
from dataclasses import dataclass, field

@dataclass(frozen=True)
class Edit:
    path: str
    anchor: str
    replacement: str

@dataclass(frozen=True)
class TaskDef:
    task_id: str
    title: str
    difficulty: str
    category: str
    brief: str
    acceptance: tuple[str, ...]
    edits: tuple[Edit, ...]
    feature_tests: str
    regression_files: tuple[str, ...]
    mined_from: str

TASKS: tuple[TaskDef, ...] = (
 TaskDef(
  task_id="click-001-truncate-middle",
  title="Add click.utils.truncate_middle for long paths and labels",
  difficulty="easy", category="feature",
  brief=("Add `truncate_middle(text, max_length=80, placeholder='…')` to "
         "`click.utils` and export it as `click.truncate_middle`. When the text is "
         "longer than max_length, keep the start and end and replace the middle "
         "with the placeholder so the result is exactly max_length characters. "
         "Text that already fits is returned unchanged. A negative max_length "
         "raises ValueError; a max_length not larger than the placeholder returns "
         "the placeholder truncated to max_length."),
  acceptance=("len(result) == max_length whenever truncation happens",
              "short text returned unchanged (identity)",
              "ValueError on negative max_length",
              "click.truncate_middle is importable from the top level"),
  edits=(
   Edit("src/click/utils.py",
        "def format_filename(",
        '''def truncate_middle(text: str, max_length: int = 80, placeholder: str = "\\u2026") -> str:
    """Shorten ``text`` to at most ``max_length`` characters by replacing
    its middle with ``placeholder``, keeping the start and end visible.
    Useful for displaying long paths or labels in a fixed-width CLI.
    """
    if max_length < 0:
        raise ValueError("max_length must be non-negative")
    if len(text) <= max_length:
        return text
    if max_length <= len(placeholder):
        return placeholder[:max_length]
    keep = max_length - len(placeholder)
    left = (keep + 1) // 2
    right = keep // 2
    return text[:left] + placeholder + (text[-right:] if right else "")


def format_filename('''),
   Edit("src/click/__init__.py",
        "from .utils import format_filename as format_filename\n",
        "from .utils import format_filename as format_filename\nfrom .utils import truncate_middle as truncate_middle\n"),
  ),
  feature_tests='''import pytest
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
    assert "\\u2026" in out

def test_top_level_export():
    assert click.truncate_middle is truncate_middle

def test_negative_raises():
    with pytest.raises(ValueError):
        truncate_middle("abcdef", max_length=-1)

def test_tiny_max_length_returns_placeholder_prefix():
    assert truncate_middle("abcdef", max_length=1) == "\\u2026"
    assert truncate_middle("abcdef", max_length=0) == ""

def test_custom_placeholder():
    out = truncate_middle("0123456789ABCDEF", max_length=9, placeholder="...")
    assert out == "012...DEF"
''',
  regression_files=("tests/test_utils/test_format_filename.py", "tests/test_utils/test_echo.py"),
  mined_from="src/click/utils.py API surface (format_filename / echo neighbours); long-path display gap",
 ),
 TaskDef(
  task_id="click-002-separated-list-type",
  title="Add click.SeparatedList parameter type for delimited option values",
  difficulty="medium", category="feature",
  brief=("Add a `SeparatedList` parameter type in `click.types`, exported as "
         "`click.SeparatedList`. `SeparatedList(separator=',', strip=True, "
         "drop_empty=True)` converts a delimited string such as 'a, b,,c' into "
         "['a', 'b', 'c']. With strip=False whitespace is preserved; with "
         "drop_empty=False empty items are kept. It must work as the `type=` of "
         "a click option end-to-end and report name 'list' in its info dict "
         "together with its separator."),
  acceptance=("convert('a, b,,c') == ['a', 'b', 'c'] with defaults",
              "strip=False and drop_empty=False are honoured",
              "works as @click.option(type=click.SeparatedList()) via CliRunner",
              "to_info_dict() includes name and separator"),
  edits=(
   Edit("src/click/types.py",
        "class Tuple(CompositeParamType[tuple[t.Any, ...]]):",
        '''class SeparatedList(ParamType[list[str]]):
    """Convert a delimited string into a list of strings.

    :param separator: delimiter between items.
    :param strip: strip whitespace around each item.
    :param drop_empty: drop empty items after splitting/stripping.
    """

    name = "list"

    def __init__(self, separator: str = ",", strip: bool = True, drop_empty: bool = True) -> None:
        self.separator = separator
        self.strip = strip
        self.drop_empty = drop_empty

    def to_info_dict(self) -> t.Dict[str, t.Any]:  # type: ignore[override]
        return {"separator": self.separator, **super().to_info_dict()}

    def convert(self, value: t.Any, param: Parameter | None, ctx: Context | None) -> list[str]:
        if isinstance(value, (list, tuple)):
            return [str(v) for v in value]
        parts = str(value).split(self.separator)
        if self.strip:
            parts = [p.strip() for p in parts]
        if self.drop_empty:
            parts = [p for p in parts if p != ""]
        return parts


class Tuple(CompositeParamType[tuple[t.Any, ...]]):'''),
   Edit("src/click/__init__.py",
        "from .types import ParamType as ParamType\n",
        "from .types import ParamType as ParamType\nfrom .types import SeparatedList as SeparatedList\n"),
  ),
  feature_tests='''import click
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
''',
  regression_files=("tests/test_types/test_ParamType.py", "tests/test_types/test_convert_type.py", "tests/test_options.py"),
  mined_from="src/click/types.py ParamType family (Choice/Tuple neighbours); no delimited-list type exists",
 ),
 TaskDef(
  task_id="click-003-result-lines",
  title="Add stdout_lines / stderr_lines / output_lines to click.testing.Result",
  difficulty="easy", category="feature",
  brief=("Extend `click.testing.Result` with three read-only properties: "
         "`stdout_lines`, `stderr_lines` and `output_lines`, each returning the "
         "corresponding text split into lines with no trailing empty entry "
         "(i.e. exactly str.splitlines() semantics). Empty output yields []. "
         "Existing output/stdout/stderr behaviour must not change."),
  acceptance=("result.stdout_lines == result.stdout.splitlines()",
              "empty output gives [] for all three properties",
              "mixed stdout/stderr stay separate in stdout_lines/stderr_lines",
              "properties are read-only (assignment raises AttributeError)"),
  edits=(
   Edit("src/click/testing.py",
        "    def __repr__(self) -> str:\n        exc_str",
        '''    @property
    def stdout_lines(self) -> list[str]:
        """Standard output split into lines (splitlines semantics)."""
        return self.stdout.splitlines()

    @property
    def stderr_lines(self) -> list[str]:
        """Standard error split into lines (splitlines semantics)."""
        return self.stderr.splitlines()

    @property
    def output_lines(self) -> list[str]:
        """Combined output split into lines (splitlines semantics)."""
        return self.output.splitlines()

    def __repr__(self) -> str:
        exc_str'''),
  ),
  feature_tests='''import click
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
''',
  regression_files=("tests/test_testing.py",),
  mined_from="src/click/testing.py Result class; tests repeatedly hand-split runner output",
 ),
 TaskDef(
  task_id="click-004-formatter-write-table",
  title="Add HelpFormatter.write_table for aligned column output",
  difficulty="medium", category="feature",
  brief=("Add `HelpFormatter.write_table(rows, headers=None)` in "
         "`click.formatting`. It writes an aligned plain-text table into the "
         "formatter buffer: columns are separated by two spaces, each column is "
         "padded to its widest cell (headers included), trailing padding is "
         "stripped from each line, and when headers are given a separator line "
         "of dashes (one run per column, matching column widths, joined by two "
         "spaces) follows the header line. Every line ends with a newline. "
         "An empty rows iterable with no headers writes nothing."),
  acceptance=("two-column rows align on the widest cell",
              "header separator line matches column widths",
              "no trailing spaces on any line",
              "empty rows + no headers writes nothing"),
  edits=(
   Edit("src/click/formatting.py",
        "    def getvalue(self) -> str:",
        '''    def write_table(
        self,
        rows: cabc.Iterable[tuple[str, ...]],
        headers: tuple[str, ...] | None = None,
    ) -> None:
        """Write an aligned plain-text table into the buffer."""
        table = [tuple(str(c) for c in row) for row in rows]
        head = tuple(str(c) for c in headers) if headers is not None else None
        if head is None and not table:
            return
        all_rows = ([head] if head is not None else []) + table
        ncols = max(len(r) for r in all_rows)
        widths = [max(len(r[i]) if i < len(r) else 0 for r in all_rows) for i in range(ncols)]

        def _line(row: tuple[str, ...]) -> str:
            cells = [(row[i] if i < len(row) else "").ljust(widths[i]) for i in range(ncols)]
            return "  ".join(cells).rstrip() + "\\n"

        if head is not None:
            self.write(_line(head))
            self.write("  ".join("-" * w for w in widths).rstrip() + "\\n")
        for row in table:
            self.write(_line(row))

    def getvalue(self) -> str:'''),
  ),
  feature_tests='''from click.formatting import HelpFormatter

def test_aligns_columns():
    f = HelpFormatter()
    f.write_table([("name", "x"), ("longer", "yy")])
    assert f.getvalue() == "name    x\\nlonger  yy\\n"

def test_headers_and_separator():
    f = HelpFormatter()
    f.write_table([("a", "1"), ("bb", "22")], headers=("H1", "H2"))
    assert f.getvalue() == "H1  H2\\n--  --\\na   1\\nbb  22\\n"

def test_no_trailing_spaces():
    f = HelpFormatter()
    f.write_table([("a", "1"), ("long", "2")])
    for line in f.getvalue().splitlines():
        assert line == line.rstrip()

def test_empty_writes_nothing():
    f = HelpFormatter()
    f.write_table([])
    assert f.getvalue() == ""
''',
  regression_files=("tests/test_formatting.py",),
  mined_from="src/click/formatting.py HelpFormatter (write_dl/write_usage neighbours); no table writer exists",
 ),
 TaskDef(
  task_id="click-005-group-command-aliases",
  title="Add command aliases to click.Group (aliases={...})",
  difficulty="medium", category="feature",
  brief=("Add an `aliases` parameter to `click.Group`: a mapping of alias name "
         "to canonical subcommand name, e.g. Group(aliases={'ls': 'list'}). "
         "Invoking the group with the alias must run the canonical command. "
         "`Group.get_command` must resolve aliases, a new "
         "`Group.resolve_alias(name)` must return the canonical name (or the "
         "name unchanged when it is not an alias), aliases must NOT appear in "
         "`list_commands` (canonical names only, no duplicates in help), and an "
         "unknown command must still fail with exit code 2."),
  acceptance=("CliRunner: invoking via alias runs the canonical command",
              "get_command resolves alias to the same Command object",
              "resolve_alias passes non-alias names through unchanged",
              "list_commands contains canonical names only",
              "unknown command still exits with code 2"),
  edits=(
   Edit("src/click/core.py",
        "        chain: bool = False,\n        result_callback: t.Callable[..., t.Any] | None = None,\n        **kwargs: t.Any,",
        "        chain: bool = False,\n        result_callback: t.Callable[..., t.Any] | None = None,\n        aliases: cabc.Mapping[str, str] | None = None,\n        **kwargs: t.Any,"),
   Edit("src/click/core.py",
        "        self.subcommand_metavar = subcommand_metavar\n        self.chain = chain\n",
        "        self.subcommand_metavar = subcommand_metavar\n        self.chain = chain\n        #: Alias names mapped to canonical subcommand names.\n        self.aliases: dict[str, str] = dict(aliases) if aliases else {}\n"),
   Edit("src/click/core.py",
        '''    def get_command(self, ctx: Context, cmd_name: str) -> Command | None:
        """Given a context and a command name, this returns a :class:`Command`
        object if it exists or returns ``None``.
        """
        return self.commands.get(cmd_name)''',
        '''    def resolve_alias(self, cmd_name: str) -> str:
        """Return the canonical command name for ``cmd_name`` (aliases
        resolved; non-alias names are returned unchanged)."""
        return self.aliases.get(cmd_name, cmd_name)

    def get_command(self, ctx: Context, cmd_name: str) -> Command | None:
        """Given a context and a command name, this returns a :class:`Command`
        object if it exists or returns ``None``.
        """
        return self.commands.get(self.resolve_alias(cmd_name))'''),
  ),
  feature_tests='''import click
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
''',
  regression_files=("tests/test_commands.py", "tests/test_chain.py", "tests/test_basic.py"),
  mined_from="src/click/core.py Group.get_command/list_commands; alias support is a recurring CLI feature request pattern",
 ),
 TaskDef(
  task_id="click-006-enum-type",
  title="Add click.EnumType parameter type for Python Enum classes",
  difficulty="medium", category="feature",
  brief=("Add an `EnumType` parameter type in `click.types`, exported as "
         "`click.EnumType`. `EnumType(enum_type, case_sensitive=False)` takes "
         "an `enum.Enum` subclass and converts a member *name* into the member "
         "itself. Matching is case-insensitive unless case_sensitive=True. A "
         "value that is already a member passes through unchanged; an unknown "
         "name fails with BadParameter listing the valid names. "
         "`to_info_dict()` must report the member names under 'choices' and "
         "the case_sensitive flag; `get_metavar()` returns the names joined "
         "by '|' inside brackets, e.g. '[RED|GREEN|BLUE]'; shell completion "
         "offers member names matching the incomplete prefix."),
  acceptance=("convert('green') is Color.GREEN with default (case-insensitive) matching",
              "case_sensitive=True rejects 'red' for a member named RED",
              "a member instance passes convert() unchanged",
              "unknown name raises BadParameter",
              "to_info_dict() has name 'enum', the member names, and case_sensitive",
              "works as @click.option(type=click.EnumType(Color)) end-to-end via CliRunner"),
  edits=(
   Edit("src/click/types.py",
        "class DateTimeInfoDict(ParamTypeInfoDict):",
        '''class EnumTypeInfoDict(ParamTypeInfoDict):
    choices: list[str]
    case_sensitive: bool


class EnumType(ParamType[enum.Enum]):
    """Parameter type that converts a member *name* of an
    :class:`enum.Enum` class into the member itself.

    :param enum_type: the Enum subclass whose members are accepted.
    :param case_sensitive: if False (the default), member names are
        matched case-insensitively.

    .. versionadded:: 8.5
    """

    name = "enum"

    def __init__(
        self, enum_type: type[enum.Enum], case_sensitive: bool = False
    ) -> None:
        self.enum_type = enum_type
        self.case_sensitive = case_sensitive

    def _lookup(self) -> dict[str, enum.Enum]:
        if self.case_sensitive:
            return {member.name: member for member in self.enum_type}
        return {member.name.casefold(): member for member in self.enum_type}

    def to_info_dict(self) -> EnumTypeInfoDict:
        return {
            "choices": [member.name for member in self.enum_type],
            "case_sensitive": self.case_sensitive,
            **super().to_info_dict(),
        }

    def get_metavar(self, param: Parameter, ctx: Context) -> str | None:
        choices = "|".join(member.name for member in self.enum_type)
        return f"[{choices}]"

    def convert(
        self, value: t.Any, param: Parameter | None, ctx: Context | None
    ) -> enum.Enum:
        if isinstance(value, self.enum_type):
            return value

        key = str(value) if self.case_sensitive else str(value).casefold()

        try:
            return self._lookup()[key]
        except KeyError:
            choices = ", ".join(member.name for member in self.enum_type)
            self.fail(
                _("{value!r} is not one of {choices}.").format(
                    value=value, choices=choices
                ),
                param,
                ctx,
            )

    def shell_complete(
        self, ctx: Context, param: Parameter, incomplete: str
    ) -> list[CompletionItem]:
        from .shell_completion import CompletionItem

        return [
            CompletionItem(member.name)
            for member in self.enum_type
            if member.name.startswith(incomplete)
        ]


class DateTimeInfoDict(ParamTypeInfoDict):'''),
   Edit("src/click/__init__.py",
        "from .types import DateTime as DateTime\n",
        "from .types import DateTime as DateTime\nfrom .types import EnumType as EnumType\n"),
  ),
  feature_tests='''import enum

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
''',
  regression_files=("tests/test_types/test_Choice.py", "tests/test_types/test_convert_type.py", "tests/test_info_dict.py"),
  mined_from="src/click/types.py ParamType family (29 symbols mined); Choice special-cases enum values but no Enum-native type exists",
 ),
 TaskDef(
  task_id="click-007-termui-spinner",
  title="Add click.termui.Spinner, a context-manager terminal spinner",
  difficulty="medium", category="feature",
  brief=("Add a `Spinner` class in `click.termui`, exported as `click.Spinner`. "
         "`Spinner(message='', frames=<braille dots>, interval=0.1, file=None, "
         "disable=False)` is a context manager: while the block runs, a "
         "background thread writes the current frame (carriage return + frame "
         "text) to `file` (stderr by default) every `interval` seconds; on "
         "exit the line is cleared. `render_frame(index=None)` returns the "
         "frame text ('<frame> <message>', or just the frame when no message) "
         "for the given index (default: the internal counter, which starts "
         "at 0) without writing anything. `spin_once()` writes the next frame, "
         "advances the counter, and returns the frame text. `update(message)` "
         "changes the message. With disable=True nothing is ever written and "
         "no thread is started, but the step methods still work."),
  acceptance=("render_frame cycles frames and appends the message",
              "spin_once writes '\\r' + frame text and advances the frame",
              "disable=True suppresses all output while step methods still work",
              "leaving the context clears the line (carriage return + spaces + carriage return)",
              "update() changes the rendered message",
              "click.Spinner is importable from the top level"),
  edits=(
   Edit("src/click/termui.py",
        "def pause(info: str | None = None, err: bool = False) -> None:",
        '''class Spinner:
    """A simple terminal spinner, used as a context manager.

    While the wrapped block runs, an animated frame sequence is shown
    next to a message; the line is cleared when the block exits. Set
    ``disable=True`` (or drive :meth:`spin_once` manually) for
    deterministic, thread-free output.

    :param message: text shown next to the spinning frame.
    :param frames: the frame characters to cycle through.
    :param interval: seconds between frames while spinning.
    :param file: the stream to write to, defaults to stderr.
    :param disable: if True, nothing is written and no thread is
        started.

    .. versionadded:: 8.5
    """

    def __init__(
        self,
        message: str = "",
        frames: str = "\\u280b\\u2819\\u2839\\u2838\\u283c\\u2834\\u2826\\u2827\\u2807\\u280f",
        interval: float = 0.1,
        file: t.TextIO | None = None,
        disable: bool = False,
    ) -> None:
        self.message = message
        self.frames = frames
        self.interval = interval
        self.file = file if file is not None else sys.stderr
        self.disable = disable
        self._index = 0
        self._last_len = 0
        self._stop: t.Any = None
        self._thread: t.Any = None

    def render_frame(self, index: int | None = None) -> str:
        """Return the text for one frame without writing anything."""
        i = self._index if index is None else index
        frame = self.frames[i % len(self.frames)]
        return f"{frame} {self.message}" if self.message else frame

    def spin_once(self) -> str:
        """Write the next frame and advance. Returns the frame text."""
        text = self.render_frame()
        self._index += 1
        self._last_len = len(text)

        if not self.disable:
            self.file.write("\\r" + text)
            self.file.flush()

        return text

    def update(self, message: str) -> None:
        """Change the message shown next to the frame."""
        self.message = message

    def _spin(self) -> None:
        while not self._stop.is_set():
            self.spin_once()
            self._stop.wait(self.interval)

    def __enter__(self) -> Spinner:
        if not self.disable:
            import threading

            self._stop = threading.Event()
            self._thread = threading.Thread(target=self._spin, daemon=True)
            self._thread.start()

        return self

    def __exit__(self, *exc_info: t.Any) -> None:
        if self._stop is not None:
            self._stop.set()

        if self._thread is not None:
            self._thread.join(timeout=1.0)
            self._thread = None

        if not self.disable and self._last_len:
            self.file.write("\\r" + " " * self._last_len + "\\r")
            self.file.flush()


def pause(info: str | None = None, err: bool = False) -> None:'''),
   Edit("src/click/__init__.py",
        "from .termui import style as style\n",
        "from .termui import Spinner as Spinner\nfrom .termui import style as style\n"),
  ),
  feature_tests='''import io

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
    assert buf.getvalue() == "\\ra Work\\rb Work"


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
    assert buf.getvalue().endswith("\\r" + " " * 5 + "\\r")


def test_top_level_export():
    from click.termui import Spinner

    assert click.Spinner is Spinner
''',
  regression_files=("tests/test_termui.py",),
  mined_from="src/click/termui.py mined surface (22 symbols: prompt/confirm/progressbar/secho family); no spinner exists",
 ),
 TaskDef(
  task_id="click-008-group-default-command",
  title="Add a default command to click.Group (default_command=...)",
  difficulty="hard", category="feature",
  brief=("Add a `default_command` parameter to `click.Group` (also usable as "
         "`@click.group(default_command='run')`): the name of a registered "
         "subcommand that takes over when the group is invoked with no "
         "arguments at all, or when the first argument is not a known "
         "subcommand name. In the latter case the unrecognised first argument "
         "is passed through to the default command as its own first argument. "
         "Known subcommands keep priority; tokens that look like options "
         "(e.g. --help, --bogus) are never routed to the default command and "
         "behave exactly as before; help output and command listing are "
         "unchanged; a group without default_command behaves exactly as "
         "before. The resolved name is exposed as `Group.default_command` "
         "(None when unset) and `ctx.invoked_subcommand` reports the default "
         "command's name when it runs."),
  acceptance=("CliRunner: invoking the group with [] runs the default command",
              "invoking with an unknown first token passes it to the default command as its argument",
              "a known subcommand name still wins over the default",
              "--help still prints the group help (exit 0) and unknown options still fail",
              "Group.default_command is the configured name / None by default",
              "a group without default_command still errors on an unknown command (exit 2)"),
  edits=(
   Edit("src/click/core.py",
        "        chain: bool = False,\n        result_callback: t.Callable[..., t.Any] | None = None,\n        **kwargs: t.Any,\n    ) -> None:\n        super().__init__(name, **kwargs)\n",
        "        chain: bool = False,\n        result_callback: t.Callable[..., t.Any] | None = None,\n        default_command: str | None = None,\n        **kwargs: t.Any,\n    ) -> None:\n        super().__init__(name, **kwargs)\n"),
   Edit("src/click/core.py",
        "        self.subcommand_metavar = subcommand_metavar\n        self.chain = chain\n",
        "        self.subcommand_metavar = subcommand_metavar\n        self.chain = chain\n        #: Name of the subcommand invoked when no argument is given,\n        #: or when the first argument is not a known subcommand.\n        self.default_command = default_command\n"),
   Edit("src/click/core.py",
        "    def parse_args(self, ctx: Context, args: list[str]) -> list[str]:\n        if not args and self.no_args_is_help and not ctx.resilient_parsing:\n            raise NoArgsIsHelpError(ctx)\n\n        rest = super().parse_args(ctx, args)\n",
        "    def parse_args(self, ctx: Context, args: list[str]) -> list[str]:\n        if (\n            not args\n            and self.default_command is not None\n            and not ctx.resilient_parsing\n        ):\n            # No arguments at all: act as if the default command had\n            # been named, so it is resolved and invoked below.\n            args = [self.default_command]\n\n        if not args and self.no_args_is_help and not ctx.resilient_parsing:\n            raise NoArgsIsHelpError(ctx)\n\n        rest = super().parse_args(ctx, args)\n"),
   Edit("src/click/core.py",
        "        if cmd is None and not ctx.resilient_parsing:\n            if _split_opt(cmd_name)[0]:\n",
        "        if (\n            cmd is None\n            and self.default_command is not None\n            and not ctx.resilient_parsing\n            and not _split_opt(cmd_name)[0]\n        ):\n            default_cmd = self.get_command(ctx, self.default_command)\n\n            if default_cmd is not None:\n                return self.default_command, default_cmd, args\n\n        if cmd is None and not ctx.resilient_parsing:\n            if _split_opt(cmd_name)[0]:\n"),
  ),
  feature_tests='''import click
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
''',
  regression_files=("tests/test_commands.py", "tests/test_chain.py"),
  mined_from="src/click/core.py Group.parse_args/resolve_command/invoke flow; the mined core surface has no default-command mechanism (a long-standing click feature-request pattern)",
 ),
)

def get(task_id: str) -> TaskDef:
    for t in TASKS:
        if t.task_id == task_id:
            return t
    raise KeyError(task_id)

def apply_edits(workdir, task: TaskDef) -> None:
    """Apply a task's reference edits inside ``workdir`` (a click checkout)."""
    from pathlib import Path
    root = Path(workdir)
    for e in task.edits:
        p = root / e.path
        text = p.read_text(encoding="utf-8")
        n = text.count(e.anchor)
        if n != 1:
            raise ValueError(f"{task.task_id}: anchor occurs {n}x in {e.path}: {e.anchor[:60]!r}")
        p.write_text(text.replace(e.anchor, e.replacement), encoding="utf-8")
