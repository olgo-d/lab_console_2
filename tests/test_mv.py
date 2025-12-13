import logging
from pathlib import Path

import pytest

from src.services import OSconsole as osconsole_module
from src.services.OSconsole import OSConsoleService


@pytest.fixture
def console():
    return OSConsoleService(logging.getLogger("osconsole-test"))


def test_mv_rename(fs, console):
    fs.create_file("src.txt", contents="x")

    console.mv("src.txt", "dst.txt")

    assert not Path("src.txt").exists()
    assert Path("dst.txt").is_file()
    assert Path("dst.txt").read_text() == "x"


def test_mv_move_into_dir(fs, console):
    fs.create_file("file.txt", contents="data")
    fs.create_dir("target")

    console.mv("file.txt", "target")

    assert not Path("file.txt").exists()
    assert Path("target/file.txt").is_file()
    assert Path("target/file.txt").read_text() == "data"


def test_mv_use_shutil_move_when_dir(monkeypatch, fs, console):
    fs.create_file("f.txt")
    fs.create_dir("d")

    called = {}

    def fake_move(src, dst):
        called["src"] = Path(src)
        called["dst"] = Path(dst)

    monkeypatch.setattr(osconsole_module.shutil, "move", fake_move)

    console.mv("f.txt", "d")

    assert called["src"] == Path("f.txt")
    assert called["dst"] == Path("d")


def test_mv_src_nonexistent_raises(fs, console):
    with pytest.raises(FileNotFoundError):
        console.mv("src.txt", "dst.txt")
