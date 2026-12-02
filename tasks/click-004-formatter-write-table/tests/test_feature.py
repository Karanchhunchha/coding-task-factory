from click.formatting import HelpFormatter

def test_aligns_columns():
    f = HelpFormatter()
    f.write_table([("name", "x"), ("longer", "yy")])
    assert f.getvalue() == "name    x\nlonger  yy\n"

def test_headers_and_separator():
    f = HelpFormatter()
    f.write_table([("a", "1"), ("bb", "22")], headers=("H1", "H2"))
    assert f.getvalue() == "H1  H2\n--  --\na   1\nbb  22\n"

def test_no_trailing_spaces():
    f = HelpFormatter()
    f.write_table([("a", "1"), ("long", "2")])
    for line in f.getvalue().splitlines():
        assert line == line.rstrip()

def test_empty_writes_nothing():
    f = HelpFormatter()
    f.write_table([])
    assert f.getvalue() == ""
