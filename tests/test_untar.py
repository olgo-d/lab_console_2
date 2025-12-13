import logging
from pathlib import Path
import tarfile
import pytest
from src.services.OSconsole import OSConsoleService


@pytest.fixture
def console():
    return OSConsoleService(logging.getLogger("osconsole-test"))


def test_untar(fs, console):
    fs.create_dir("/src")
    fs.create_file("/src/a.txt", contents="content")
    with tarfile.open("/archive.tar", "w") as tf:
        tf.add("/src", arcname="src")
    for p in Path("/src").rglob("*"):
        if p.is_file():
            p.unlink()
    Path("/src").rmdir()
    console.untar("/archive.tar")
    assert Path("src/a.txt").is_file()
    assert Path("src/a.txt").read_text() == "content"


def test_untar_nonexistent(fs, console):
    with pytest.raises(FileNotFoundError):
        console.untar("/nonexistent.tar")


def test_untar_dir_exception(fs, console):
    fs.create_dir("/dir")
    with pytest.raises(OSError):
        console.untar("/dir")
