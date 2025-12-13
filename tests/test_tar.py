import logging
from pathlib import Path
import tarfile
import pytest
from src.services.OSconsole import OSConsoleService


@pytest.fixture
def console():
    return OSConsoleService(logging.getLogger("osconsole-test"))


def test_tar(fs, console):
    fs.create_dir("/data")
    fs.create_file("/data/a.txt", contents="1")
    console.tar("/data", "/data.tar")
    assert Path("/data.tar").is_file()
    with tarfile.open("/data.tar", "r") as tf:
        names = tf.getnames()
    assert any("a.txt" in n for n in names)


def test_tar_subdir(fs, console):
    fs.create_dir("/data/sub")
    fs.create_file("/data/sub/f.txt", contents="x")
    console.tar("/data", "/subdir.tar")
    with tarfile.open("/subdir.tar", "r") as tf:
        names = tf.getnames()
    assert any("sub/f.txt" in n or "sub\\f.txt" in n for n in names)


def test_tar_src_not_exists(fs, console):
    with pytest.raises(FileNotFoundError):
        console.tar("/no_such", "/x.tar")


def test_tar_on_file_raises(fs, console):
    fs.create_file("/file.txt")
    with pytest.raises(NotADirectoryError):
        console.tar("/file.txt", "/x.tar")
