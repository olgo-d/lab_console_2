import logging
from pathlib import Path

import pytest
from src.services.OSconsole import OSConsoleService


@pytest.fixture
def console():
    return OSConsoleService(logging.getLogger("osconsole-test"))


def test_rm_file_confirm_yes(fs, console, monkeypatch):
    fs.create_file("a.txt")
    monkeypatch.setattr("builtins.input", lambda _: "y")
    console.rm("a.txt")
    assert not Path("a.txt").exists()


def test_rm_file_confirm_no(fs, console, monkeypatch):
    fs.create_file("b.txt")
    monkeypatch.setattr("builtins.input", lambda _: "n")
    console.rm("b.txt")
    assert Path("b.txt").exists()


def test_rm_dir_recursive(fs, console, monkeypatch):
    fs.create_dir("dir/sub")
    fs.create_file("dir/sub/file.txt")
    monkeypatch.setattr("builtins.input", lambda _: "y")
    console.rm("dir", recursion_flag=True)
    assert not Path("dir").exists()


def test_rm_nonexistent(fs, console, monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "y")
    with pytest.raises(FileNotFoundError):
        console.rm("nonexistent")


def test_rm_empty_dir_without_recursion(fs, console, monkeypatch):
    fs.create_dir("empty")
    monkeypatch.setattr("builtins.input", lambda _: "y")

    console.rm("empty")

    assert not Path("empty").exists()


def test_rm_nonempty_dir_without_recursion_raises(fs, console, monkeypatch):
    fs.create_dir("d/sub")
    fs.create_file("d/sub/file.txt")
    monkeypatch.setattr("builtins.input", lambda _: "y")

    with pytest.raises(OSError):
        console.rm("d")

    assert Path("d").exists()


def test_rm_parent_dir_forbidden(fs, console, monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "y")

    with pytest.raises(PermissionError):
        console.rm("..")
