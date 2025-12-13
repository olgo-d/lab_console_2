import logging
import pytest
from src.services.OSconsole import OSConsoleService


def norm_path(p: str) -> str:
    return p.replace("\\", "/")


@pytest.fixture
def console():
    return OSConsoleService(logging.getLogger("osconsole-test"))


def test_grep(fs, console):
    fs.create_file("a.txt", contents="one\ntwo\nthree\n")
    res = console.grep("tw", "a.txt", recursion_flag=False, ignore_flag=False)

    res_norm = [[norm_path(r[0]), r[1], r[2]] for r in res]
    assert res_norm == [["a.txt", "2", "tw"]]


def test_grep_dir_non_recursive(fs, console):
    fs.create_dir("data")
    fs.create_file("data/a.txt", contents="foo\nbar")
    fs.create_file("data/b.txt", contents="zzz foo zzz")

    res = console.grep("foo", "data", recursion_flag=False, ignore_flag=False)
    files = {norm_path(row[0]) for row in res}

    assert "data/a.txt" in files
    assert "data/b.txt" in files


def test_grep_dir_recursive(fs, console):
    fs.create_dir("root/inner")
    fs.create_file("root/x.txt", contents="aaa\nbbb")
    fs.create_file("root/inner/y.txt", contents="bbb\nccc")

    res = console.grep("bb", "root", recursion_flag=True, ignore_flag=False)
    paths = {norm_path(row[0]) for row in res}

    assert "root/x.txt" in paths
    assert "root/inner/y.txt" in paths


def test_grep_ignore_case(fs, console):
    fs.create_file("text.txt", contents="Content\ncONTent\n")
    res = console.grep("content", "text.txt", recursion_flag=False, ignore_flag=True)

    assert len(res) == 2
    assert {r[1] for r in res} == {"1", "2"}


def test_grep_non_exists(fs, console):
    with pytest.raises(FileNotFoundError):
        console.grep("x", "nonexistent", recursion_flag=False, ignore_flag=False)


def test_grep_bad_pattern_raises(fs, console):
    fs.create_file("t.txt", contents="text")
    with pytest.raises(OSError):
        console.grep("(", "t.txt", recursion_flag=False, ignore_flag=False)
