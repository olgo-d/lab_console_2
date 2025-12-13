import logging
from pathlib import Path
import zipfile
import pytest
from src.services.OSconsole import OSConsoleService


@pytest.fixture
def console():
    return OSConsoleService(logging.getLogger("osconsole-test"))


def test_zip_dir(fs, console):
    fs.create_dir("/data")
    fs.create_file("/data/a.txt", contents="1")
    fs.create_file("/data/b.txt", contents="2")
    console.zip("/data", "/archive.zip")
    assert Path("/archive.zip").is_file()
    with zipfile.ZipFile("/archive.zip", "r") as zf:
        names = zf.namelist()
    assert any("a.txt" in n for n in names)
    assert any("b.txt" in n for n in names)


def test_zip_subdir(fs, console):
    fs.create_dir("/data/sub")
    fs.create_file("/data/sub/file.txt", contents="content")
    console.zip("/data", "/subdir.zip")
    with zipfile.ZipFile("/subdir.zip", "r") as arch:
        names = arch.namelist()
    assert any("sub/file.txt" in n for n in names)


def test_zip_non_exist(fs, console):
    with pytest.raises(FileNotFoundError):
        console.zip("/no_such_dir", "/archive.zip")


def test_zip_file_exception(fs, console):
    fs.create_file("/file.txt")
    with pytest.raises(NotADirectoryError):
        console.zip("/file.txt", "/archive.zip")
