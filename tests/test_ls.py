import logging
from pathlib import Path
import pytest
from src.services.OSconsole import OSConsoleService


@pytest.fixture
def console():
    return OSConsoleService(logging.getLogger("osconsole-test"))


def test_ls_empty_dir(fs, console):
    fs.create_dir("/work")
    result = console.ls("/work")
    assert result == []


def test_ls_simple(fs, console):
    fs.create_dir("/work")
    fs.create_file("/work/a.txt")
    fs.create_file("/work/b.log")
    fs.create_dir("/work/sub")

    result = console.ls("/work")
    assert "a.txt\n" in result
    assert "b.log\n" in result
    assert "sub\n" in result
    assert len(result) == 3


def test_ls_long_format(fs, console):
    fs.create_dir("/work")
    fs.create_file("/work/a.txt", contents="content")
    res = console.ls("/work", long_format=True)

    assert len(res) == 1
    assert "a.txt" in res[0]


def test_ls_non_exists(fs, console):
    with pytest.raises(FileNotFoundError):
        console.ls("/nonexistent")


def test_ls_uses_cwd_by_default(fs, console, monkeypatch):
    fs.create_dir("/work")
    fs.create_file("/work/a.txt")
    fs.create_file("/work/b.log")

    monkeypatch.chdir("/work")

    result = console.ls()

    assert "a.txt\n" in result
    assert "b.log\n" in result
    visible = [name for name in result if not name.lstrip().startswith(".")]
    assert len(visible) == 2