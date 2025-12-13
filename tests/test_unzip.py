import logging
from pathlib import Path
import zipfile
import pytest
from src.services.OSconsole import OSConsoleService


@pytest.fixture
def console():
    return OSConsoleService(logging.getLogger("osconsole-test"))


def test_unzip(fs, console):
    fs.create_file("/inner.txt", contents="content")
    with zipfile.ZipFile("/test.zip", "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write("/inner.txt", arcname="inner.txt")
    Path("/inner.txt").unlink()
    console.unzip("/test.zip")
    assert Path("inner.txt").is_file()
    assert Path("inner.txt").read_text() == "content"


def test_unzip_nonexistent(fs, console):
    with pytest.raises(FileNotFoundError):
        console.unzip("/nonexistent.zip")


def test_unzip_dir(fs, console):
    fs.create_dir("/dir")
    with pytest.raises(OSError):
        console.unzip("/dir")
